import os, json
from hashlib import sha256
from pathlib import Path
from PIL import Image
from rest_framework import status, viewsets
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from django.http import HttpResponse
from django.shortcuts import render
from generator.utils.write_xml import write_xml
from generator.utils.parse_xml import json_from_file
from generator.utils.transpiler import (
    generate_html,
    get_html_path_from_xml_path,
)
from cms_auth.models import (
    Permission,
    CMSUser,
)
from generator.models import EditLog, Page, XMLPage
from cms_auth.permissions import IsNodeOrPageMaintainer, XMLPagePermission
from cms_auth.constants import (
    XML_ROOT_URL,
    PAGE_MAINTAINER,
    MODIFIED,
    PUBLISHED,
)


class XMLPageViewset(viewsets.ModelViewSet):
    """
    Class Viewset to deal with CRUD for XML Page
    """

    queryset = XMLPage.objects.all()
    http_method_names = ["get", "post", "put", "delete"]
    permission_classes = (IsAuthenticated, XMLPagePermission)

    def retrieve(self, request, pk):
        """
        Returns the JSON for XML Page
        """
        try:
            xml_page_obj = XMLPage.objects.get(pk=pk)
        except XMLPage.DoesNotExist:
            return Response({"msg": "XMLPage does not exist"}, status=status.HTTP_404_NOT_FOUND)
        
        self.check_object_permissions(request, xml_page_obj)
        
        # If the draft file exists, return the draft file
        # If it does noit exist, then check for published page xml
        # If it also does not exist, then return empty json
        
        if os.path.exists(f"{xml_page_obj.path}.draft"):
            xml_path = f"{xml_page_obj.path}.draft"
            return Response(json_from_file(xml_path), status=status.HTTP_200_OK)
        elif os.path.exists(xml_page_obj.path):
            xml_path = xml_page_obj.path
            return Response(json_from_file(xml_path), status=status.HTTP_200_OK)
        else:
            return Response({}, status=status.HTTP_200_OK)
    
    def create(self, request):
        """
        POST request body

        data = {
            "filename": "/index",
            "node_path" : "/{node}",
            "page_maintainers":1,2,3
        }

        Creates a new XMLPage object and assign the page maintainers
        """

        node_path = request.data.get('node_path', None)
        filename = request.data.get('filename', None)
        page_maintainers = request.data.get('page_maintainers', [])
        page_maintainers = page_maintainers.split(',')

        if(node_path is None or filename is None):
            return Response({"msg": "Missing parameter filename or node_path"}, status=status.HTTP_400_BAD_REQUEST)
        
        if node_path[0] != '/' or filename[0] != '/':
            return Response({"msg": "node_path and filename should start with '/'"}, status=status.HTTP_400_BAD_REQUEST)
        
        xml_page_url = f"{XML_ROOT_URL}{node_path}{filename}.xml"

        if(XMLPage.objects.filter(path=xml_page_url).exists()):
            return Response({"msg": "XMLPage already exists with the given path"}, status=status.HTTP_400_BAD_REQUEST)

        for _pk in page_maintainers:
            try:
                cms_user_obj = CMSUser.objects.get(pk=int(_pk))
            except CMSUser.DoesNotExist:
                return Response({"msg": f"CMSUser with id {_pk} does not exist"}, status=status.HTTP_404_NOT_FOUND)
            
            Permission.objects.create(
                user=cms_user_obj,
                path=xml_page_url,
                role=PAGE_MAINTAINER
            )
        try:
            XMLPage.objects.create(
                path = xml_page_url,
            )
        except Exception as e:
            return Response({"msg": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return Response({"msg": "XMLPage created"}, status=status.HTTP_201_CREATED)
    
    def update(self, request, pk):
        """
        PUT request body
        
        data = {
            "page_data":{
                
                This structure similar to as
                mentioned in write_xml.py

            }
        }

        Save the XML for the Draft Page 
        """

        try:
            xml_page_obj = XMLPage.objects.get(pk=pk)
        except XMLPage.DoesNotExist:
            return Response({"msg": "XMLPage does not exist"}, status=status.HTTP_404_NOT_FOUND)
        
        self.check_object_permissions(request, xml_page_obj)

        page_data = request.data.get('page_data', {})
        if not page_data:
            return Response({"msg": "Missing parameter page_data"}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            write_xml(json.loads(page_data), f"{xml_page_obj.path}.draft")
        except Exception as e:
            return Response({"msg": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        
        EditLog.objects.create(
            user=request.user,
            page=xml_page_obj,
            action=MODIFIED
        )

        return Response({"msg": "XMLPage updated"}, status=status.HTTP_200_OK)
    
    def destroy(self, request, pk):
        try:
            xml_page_obj = XMLPage.objects.get(pk=pk)
        except XMLPage.DoesNotExist:
            return Response({"msg": "XMLPage does not exist"}, status=status.HTTP_404_NOT_FOUND)
        
        self.check_object_permissions(request, xml_page_obj)

        if os.path.exists(xml_page_obj.path):
            os.remove(xml_page_obj.path)
        if os.path.exists(f"{xml_page_obj.path}.draft"):
            os.remove(f"{xml_page_obj.path}.draft")
        if os.path.exists(f"{xml_page_obj.page.path}"):
            os.remove(f"{xml_page_obj.page.path}")
        
        
        # Remove images from XML as well as HTML folder
        html_path = xml_page_obj.page.path
        html_node = str(Path(html_path).parent.as_posix())
        xml_node = str(Path(xml_page_obj.path).parent.as_posix())
        html_node_images = html_node + "/assets/"
        xml_node_images = xml_node + "/assets/"

        for image in os.listdir(html_node_images):
            if(image.startswith(sha256(str(pk).encode('utf-8')).hexdigest())):
                image_path = os.path.join(html_node_images, image)
                os.remove(image_path)

        for image in os.listdir(xml_node_images):
            if(image.startswith(sha256(str(pk).encode('utf-8')).hexdigest())):
                image_path = os.path.join(xml_node_images, image)
                os.remove(image_path)

        xml_page_obj.page.delete()

        return Response({
            "msg": "XMLPage deleted successfully",
        }, status=status.HTTP_200_OK)


