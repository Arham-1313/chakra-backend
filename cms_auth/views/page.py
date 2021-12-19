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
    Page,
    XMLPage,
    Permission,
    CMSUser,
)
from generator.models import EditLog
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


class PublishPageView(APIView):
    """
    Class View to publish a page

    """
    
    http_method_names = ["post",]
    permissiom_classes = (IsAuthenticated, IsNodeOrPageMaintainer)

    def post(self, request):
        """
        POST request body

        data = {
            "xml_page_pk": pk of the XMLPage object,
            "page_data":{
                
                This structure similar to as
                mentioned in write_xml.py

            }
        }
        """
        
        xml_page_pk = request.data.get('xml_page_pk', None)
        page_data = request.data.get('page_data', None)
        
        try:
            xml_page_obj = XMLPage.objects.get(pk=int(xml_page_pk))
        except XMLPage.DoesNotExist:
            return Response({"msg": "XMLPage does not exist"}, status=status.HTTP_404_NOT_FOUND)
        
        self.check_object_permissions(request, xml_page_obj)

        if not page_data:
            return Response({"msg": "Missing parameter page_data"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            write_xml(json.loads(page_data), xml_page_obj.path)
            generate_html(xml_page_obj.path, get_html_path_from_xml_path(xml_page_obj.path), False)
        except Exception as e:
            return Response({"msg": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        
        if os.path.exists(f"{xml_page_obj.path}.draft"):
            os.remove(f"{xml_page_obj.path}.draft")
        
        try:
            page_obj = Page.objects.create(
                path = f"{get_html_path_from_xml_path(xml_page_obj.path)}",
            )
            xml_page_obj.page = page_obj
            xml_page_obj.save()

            EditLog.objects.create(
                user=request.user,
                page=xml_page_obj,
                action=PUBLISHED
            )
        except Exception as e:
            return Response({"msg": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        
        # Transfer Images for that page
        html_path = xml_page_obj.page.path
        html_node = str(Path(html_path).parent.as_posix())
        xml_node = str(Path(xml_page_obj.path).parent.as_posix())
        html_node_images = html_node + "/assets/"
        xml_node_images = xml_node + "/assets/"

        for image in os.listdir(xml_node_images):
            if(image.startswith(sha256(xml_page_pk.encode('utf-8')).hexdigest())):    
                source= os.path.join(xml_node_images, image)
                destination = os.path.join(html_node_images, image)
                if os.path.isfile(source):
                    os.rename(source, destination)
        

        return Response({"msg": "Page published successfully"}, status=status.HTTP_200_OK)

class PreviewDraftPageView(APIView):
    """
    Class View to preview a draft page

    """
    
    http_method_names = ["get",]
    permissiom_classes = (IsAuthenticated, IsNodeOrPageMaintainer)

    def get(self, request, format=None):
        """
        GET request params

        data = {
            "xml_page_pk": pk of the XMLPage object,
            "page_data":{
                
                This structure similar to as
                mentioned in write_xml.py

            }
        }
        """

        xml_page_pk = request.query_params.get('xml_page_pk', None)
        page_data = request.query_params.get('page_data', None)
        
        try:
            xml_page_obj = XMLPage.objects.get(pk=int(xml_page_pk))
        except XMLPage.DoesNotExist:
            return Response({"msg": "XMLPage does not exist"}, status=status.HTTP_404_NOT_FOUND)
        
        self.check_object_permissions(request, xml_page_obj)
        html_content=""

        try:
            write_xml(json.loads(page_data), f"{xml_page_obj.path}.draft")
            html_content = generate_html(xml_page_obj.path, get_html_path_from_xml_path(xml_page_obj.path), True)
        except Exception as e:
            return Response({"msg": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        
        
        return HttpResponse(html_content, content_type='text/html')


class ImageView(APIView):
    """
    Class View to upload image
    """

    http_method_names = ["get", "post"]
    permissiom_classes = (IsAuthenticated, IsNodeOrPageMaintainer)

    def get(self, request):
        """
        Returns the image name and path of a page
        
        params = {
            "xml_page_pk" : pk of the XMLPage object
        }
        """

        xml_page_pk = request.query_params.get('xml_page_pk', None)
        try:
            xml_page_obj = XMLPage.objects.get(pk=xml_page_pk)
        except XMLPage.DoesNotExist:
            return Response({"msg": "XMLPage does not exist"}, status=status.HTTP_404_NOT_FOUND)
        self.check_object_permissions(request, xml_page_obj)

        # Retrieve Images from XML page and HTML page
        
        xml_node = str(Path(xml_page_obj.path).parent.as_posix())
        xml_node_images = xml_node + "/assets/"
        
        images_dict = {}

        for image in os.listdir(xml_node_images):
            if(image.startswith(sha256(xml_page_pk.encode('utf-8')).hexdigest())):    
                source= os.path.join(xml_node_images, image)
                if os.path.isfile(source):
                    images_dict.update({image: source})
        if xml_page_obj.page:
            html_path = xml_page_obj.page.path                
            html_node = str(Path(html_path).parent.as_posix())
            html_node_images = html_node + "/assets/"
            for image in os.listdir(html_node_images):
                if(image.startswith(sha256(xml_page_pk.encode('utf-8')).hexdigest())):    
                    source= os.path.join(html_node_images, image)
                    if os.path.isfile(source):
                        images_dict.update({image: source})
            
        return Response({"images": images_dict}, status=status.HTTP_200_OK)

    def post(self, request, format=None):
        """
        POST request body

        data = {
            "image": "image_data"
            "node_path" : "/{node}",
            "xml_page_pk": pk of the XMLPage object,
        }
        """
        
        image = None
        if 'image' in request.FILES:
            image = request.FILES['image']
        
        node_path = request.data.get('node_path', None)
        xml_page_pk = request.data.get('xml_page_pk', None)
        try:
            xml_page_obj = XMLPage.objects.get(pk=xml_page_pk)
        except XMLPage.DoesNotExist:
            return Response({"msg": "XMLPage does not exist"}, status=status.HTTP_404_NOT_FOUND)
        self.check_object_permissions(request, xml_page_obj)
        if(image is None or node_path is None or xml_page_pk is None):
            return Response({"msg": "Missing Parameter"}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            img = Image.open(image)
            img.verify()
        except:
            return Response({"msg": "Invalid Image"}, status=status.HTTP_400_BAD_REQUEST)

        filename = f"{sha256(xml_page_pk.encode('utf-8')).hexdigest()}_{image.name}"
        image_path = f"{XML_ROOT_URL}{node_path}/assets/{filename}"
        
        if os.path.exists(image_path):
            return Response({"msg": "Image with this name already exists"}, status=status.HTTP_400_BAD_REQUEST)
        
        # TODO: Make a asynchrous call to save image
        with open(image_path, 'wb') as f:
            for chunk in image.chunks():
                f.write(chunk)

        return Response({
            "msg": "Image uploaded successfully",
        }, status=status.HTTP_201_CREATED)
