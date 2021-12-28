from generator.models import EditLog, Page, XMLPage
from cms_auth.permissions import IsNodeOrPageMaintainer, XMLPagePermission
from cms_auth.constants import (
    XML_ROOT_URL,
    PAGE_MAINTAINER,
    MODIFIED,
    PUBLISHED,
)
from rest_framework import status
from rest_framework.response import Response
from hashlib import sha256
from pathlib import Path
import json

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
