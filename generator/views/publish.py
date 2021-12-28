import os
import json
from hashlib import sha256
from pathlib import Path

from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework import status
from rest_framework.response import Response

from cms_auth.permissions import IsNodeOrPageMaintainer
from cms_auth.constants import (
    PUBLISHED,
)
from generator.utils.transpiler import (
    generate_html,
    get_html_path_from_xml_path,
)
from generator.utils.write_xml import write_xml
from generator.models import EditLog, Page, XMLPage


class PublishPageView(APIView):
    """
    Class View to publish a page

    """

    http_method_names = ["post", ]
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
            generate_html(xml_page_obj.path, get_html_path_from_xml_path(
                xml_page_obj.path), False)
        except Exception as e:
            return Response({"msg": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        if os.path.exists(f"{xml_page_obj.path}.draft"):
            os.remove(f"{xml_page_obj.path}.draft")

        try:
            page_obj = Page.objects.create(
                path=f"{get_html_path_from_xml_path(xml_page_obj.path)}",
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
                source = os.path.join(xml_node_images, image)
                destination = os.path.join(html_node_images, image)
                if os.path.isfile(source):
                    os.rename(source, destination)

        return Response({"msg": "Page published successfully"}, status=status.HTTP_200_OK)
