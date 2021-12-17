import os, json
from rest_framework import status, viewsets
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from django.shortcuts import render
from generator.utils.write_xml import write_xml
from generator.utils.parse_xml import json_from_file
from generator.utils.transpiler import (
    communicate_transpiler,
    get_html_path_from_xml_path,
    get_xml_path_from_html_path
)
from cms_auth.models import Page
from generator.models import EditLog
from cms_auth.permissions import PagePermission
from cms_auth.constants import XML_ROOT_URL, HTML_ROOT_URL
from hashlib import sha256
from django.http import HttpResponse


class PageViewSet(viewsets.ModelViewSet):
    """
    Class View to deal with CRUD for a Page

    """
    
    queryset = Page.objects.all()
    http_method_names = ["get", "post", "put", "delete"]
    permission_classes = (IsAuthenticated, PagePermission)

    def retrieve(self, request, pk):

        page_obj = Page.objects.get(pk=pk)
        self.check_object_permissions(request, page_obj)

        return Response(json_from_file(get_xml_path_from_html_path(page_obj.path)), status=status.HTTP_200_OK)
        

    def create(self, request):
        
        """
        POST request body

        data = {
            "filename": "/index",
            "node_path" : "/{node}",
            "page_data":{
                
                This structure similar to as
                mentioned in write_xml.py

            }
        }
        """

        node_path = request.data.get('node_path', None)
        filename = request.data.get('filename', None)
        
        if(node_path is None):
            return Response({"msg": "Path not found"}, status=status.HTTP_400_BAD_REQUEST)
        
        page_data = request.data.get('page_data', None)
        
        # Writing the XML to file
        page_path = XML_ROOT_URL+node_path+filename+".xml"
        xml_tree = write_xml(data=json.loads(page_data), path=page_path)

        _page = Page.objects.create(path=get_html_path_from_xml_path(page_path))
        EditLog.objects.create(
            action="p",
            page=_page,
            user=request.user
        )

        # Using this XML to transpile and store HTML
        communicate_transpiler(page_path, get_html_path_from_xml_path(page_path))

        # Remove Draft file
        if os.path.exists(page_path+".draft"):
            os.remove(page_path+".draft")
        
        return Response({
            "msg": "Page created successfully",
        }, status=status.HTTP_201_CREATED)


    def delete(self, request, pk=None):

           
        page = Page.objects.get(pk=pk)
        os.remove(page.path)
        page.delete()

        return Response({
            "msg": "Page deleted successfully",
        }, status=status.HTTP_200_OK)

    
    def update(self, request, pk=None):
        
        """
        PUT request body
        
        data = {
            "page_data":{  
                This structure similar to as
                mentioned in write_xml.py

            }
        }
        """

        page_obj = Page.objects.get(pk=pk)
        self.check_object_permissions(request, page_obj)
        page_data = request.data.get('page_data', None)

         # Writing the XML to file

        xml_tree = write_xml(data=json.loads(page_data), path=get_xml_path_from_html_path(page_obj.path))

        EditLog.objects.create(
            action="m",
            page=page_obj,
            user=request.user
        )

        # Using this XML to transpile and store HTML

        communicate_transpiler(get_xml_path_from_html_path(page_obj.path), page_obj.path) 

        return Response({
            "msg": "Page updated successfully",
        }, status=status.HTTP_201_CREATED)


class PreviewDraftPageView(APIView):
    """
    Class View to preview a draft page

    """
    http_method_names = ["post", "get"]
    permissiom_classes = (IsAuthenticated, PagePermission)

    def get(self, requets, format=None):
        node_path = requets.query_params.get('node_path', None)
        filename = requets.query_params.get('filename', None)
        if(node_path is None):
            return Response({"msg": "Path not found"}, status=status.HTTP_400_BAD_REQUEST)
        
        page_path = XML_ROOT_URL+node_path+filename+".xml.draft"
        print(page_path)
        if not os.path.exists(page_path):
            return Response({"msg": "Draft not found"}, status=status.HTTP_404_NOT_FOUND)
        
        josn_data = json_from_file(page_path)
        return Response(josn_data, status=status.HTTP_200_OK)

    def post(self, request, format=None):
        """
        POST request body

        data = {
            "filename": "/index",
            "node_path" : "/{node}",
            "page_data":{
                
                This structure similar to as
                mentioned in write_xml.py

            }
        }
        """

        ndoe_path = request.data.get('node_path', None)
        filename = request.data.get('filename', None)
        if(ndoe_path is None):
            return Response({"msg": "Path not found"}, status=status.HTTP_400_BAD_REQUEST)

        page_data = request.data.get('page_data', None)
        
        # Add Draft Path 
        page_path = XML_ROOT_URL+ndoe_path+filename+".xml.draft"
        
        # Writing the XML to file
        xml_tree = write_xml(data=json.loads(page_data), path= page_path)

        # Using this XML to transpile and return HTML 
        temp_html = XML_ROOT_URL+ndoe_path+'/'+sha256(page_path.replace(".xml.draft", ".html").encode('utf-8')).hexdigest()
        communicate_transpiler(page_path, temp_html)
        temp_html_content = ""
        with open(temp_html, 'r') as f:
            temp_html_content = f.read()
        
        os.remove(temp_html)
        
        return HttpResponse(temp_html_content, content_type='text/html')


class ImageUploadView(APIView):
    """
    Class View to upload image
    """

    http_method_names = ["post"]
    permissiom_classes = (IsAuthenticated, PagePermission)

    def post(self, request, format=None):
        """
        POST request body

        data = {
            "image": "image_data"
            "node_path" : "/{node}",
        }
        """
        
        image = request.FILES['image']
        node_path = request.data.get('node_path', None)

        if(image is None or node_path is None):
            return Response({"msg": "Missing Parameter"}, status=status.HTTP_400_BAD_REQUEST)

        image_path = HTML_ROOT_URL+node_path+"/assets/"+sha256(image.name.encode('utf-8')).hexdigest()+".jpg"
        
        with open(image_path, 'wb') as f:
            for chunk in image.chunks():
                f.write(chunk)

        return Response({
            "msg": "Image uploaded successfully",
        }, status=status.HTTP_201_CREATED)
