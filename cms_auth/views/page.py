import os, json
from django.db.models import Q
from rest_framework import status, viewsets
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from django.shortcuts import render
from generator.utils.write_xml import write_xml
from cms_auth.models import Page
from generator.models import EditLog
from cms_auth.permissions import PagePermission
from cms_auth.constants import XML_ROOT_URL, HTML_ROOT_URL


class PageViewSet(viewsets.ModelViewSet):
    """
    Class View to deal with CRUD for a Page

    """
    
    queryset = Page.objects.all()
    http_method_names = ["post", "put", "delete"]
    permission_classes = (IsAuthenticated, PagePermission)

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

        _page = Page.objects.create(path=page_path)
        EditLog.objects.create(
            action="p",
            page=_page,
            user=request.user
        )

        #TODO: Using this XML to transpile and store HTML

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
        POST request body
        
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

        xml_tree = write_xml(data=json.loads(page_data), path=page_obj.path)

        EditLog.objects.create(
            action="m",
            page=page_obj,
            user=request.user
        )

        #TODO: Using this XML to transpile and store HTML

        return Response({
            "msg": "Page updated successfully",
        }, status=status.HTTP_201_CREATED)


class PreviewDraftPageView(APIView):
    """
    Class View to preview a draft page

    """
    http_method_names = ["post"]
    permissiom_classes = (IsAuthenticated, PagePermission)

    def post(self, request, format=None):

        path = request.query_params.get('path', None)
        filename = request.query_params.get('filename', None)
        if(path is None):
            return Response({"msg": "Path not found"}, status=status.HTTP_400_BAD_REQUEST)

        page_data = request.data.get('page_data', None)
        xml_file_name = XML_ROOT_URL+path+filename+".xml" 
        file = open(xml_file_name, "w")
        
        # Writing the XML to file

        xml_tree = write_xml(data=json.loads(page_data), path=XML_ROOT_URL+path+filename+".xml")

        #TODO: Using this XML to transpile and return HTML 

        return render(request, HTML_ROOT_URL+path+filename+".html")
