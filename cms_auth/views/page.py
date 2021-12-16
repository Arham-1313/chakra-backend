import os
from django.db.models import Q
from rest_framework import status, viewsets
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from django.shortcuts import render
from generator.utils import write_xml
from cms_auth.models import Page
from generator.models import EditLog
from cms_auth.permissions import PagePermission
from cms_auth.constants import XML_ROOT_URL, HTML_ROOT_URL


class PageViewSet(viewsets.ModelViewSet):
    """
    Class View to deal with CRUD for a Page

    """
    
    queryset = Page.objects.all()
    http_method_names = ["post", "delete", "update"]
    permission_classes = (IsAuthenticated, PagePermission)

    def create(self, request):
        
        """
        data = {
            "filename": "index",
            "path" : "{node}/",
            "page_data":{
                
                This structure similar to as
                mentioned in write_xml.py

            }
        }
        """

        path = request.data.get('path', None)
        filename = request.data.get('filename', None)
        
        if(path is None):
            return Response({"msg": "Path not found"}, status=status.HTTP_400_BAD_REQUEST)
        
        page_data = request.data.get('page_data', None)
        
        # Writing the XML to file

        xml_tree = write_xml(data=page_data)
        xml_file_name = XML_ROOT_URL+path+filename+".xml" 
        file = open(xml_file_name, "w")
        file.write(xml_tree)
        file.close()

        _page = Page.objects.create(path=path)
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
        data = {
            "page_data":{  
                This structure similar to as
                mentioned in write_xml.py

            }
        }
        """

        page_obj = Page.objects.get(pk=pk)
        page_data = request.data.get('page_data', None)

         # Writing the XML to file

        xml_tree = write_xml(data=page_data)
        xml_file_name = page_obj.path 
        file = open(xml_file_name, "w")
        file.write(xml_tree)
        file.close()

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
    http_method_names = ["get"]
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

        xml_tree = write_xml(data=page_data)
        xml_file_name = +path+filename+".xml" 
        file = open(xml_file_name, "w")
        file.write(xml_tree)
        file.close()

        #TODO: Using this XML to transpile and store HTML 

        return render(request, HTML_ROOT_URL+path+filename+".html")
