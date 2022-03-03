import os
import shutil
import re
from hashlib import sha256
from pathlib import Path

from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework import status
from rest_framework.response import Response

from generator.permissions.page import IsNodeOrPageMaintainer
from chakra_auth.constants import (
    PUBLISHED,
)
from filemanager.utils.file import create_file
from generator.utils.transpiler import (
    generate_html,
    get_html_path_from_xml_path,
    get_html_folder_from_xml_folder,
)
from generator.utils.write_xml import write_xml
from generator.models import EditLog, Page, XMLPage

XML_DRAFT_REGEX = "\.xml\.draft$"


class PublishPageView(APIView):
    """
    Class View to publish a page

    """

    http_method_names = ["post", ]
    permission_classes = (IsAuthenticated, IsNodeOrPageMaintainer)

    def post(self, request):
        """
        POST request body

        data = {
            "xml_page_pk": pk of the XMLPage object,
        }
        """

        xml_page_pk = request.data.get('xml_page_pk', None)
        page_data = request.data.get('page_data', None)

        try:
            xml_page_obj = XMLPage.objects.get(pk=int(xml_page_pk))
        except XMLPage.DoesNotExist:
            return Response({"msg": "XMLPage does not exist"}, status=status.HTTP_404_NOT_FOUND)

        self.check_object_permissions(request, xml_page_obj)

        try:
            xml_file = create_file(
                parent_folder=xml_page_obj.get_folder,
                file_name=f"{xml_page_obj.draft_file.file_name.strip('.draft')}",
            )
            if page_data is not None:
                write_xml(page_data, xml_file.path)
            else:
                if xml_page_obj.draft_file is not None:
                    shutil.copy(xml_page_obj.draft_file.path, xml_file.path)
                else:
                    return Response({"msg": "Draft file does not exist"}, status=status.HTTP_404_NOT_FOUND)
            html_folder = get_html_folder_from_xml_folder(
                xml_page_obj.get_folder,
            )
            html_file = create_file(
                parent_folder=html_folder,
                file_name=f'{re.sub(XML_DRAFT_REGEX, "", xml_page_obj.draft_file.file_name)}.html',
            )
            generate_html(xml_file.path, html_file.path, False)
        except Exception as e:
            return Response({"msg": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        if xml_page_obj.draft_file:
            xml_page_obj.draft_file.delete()

        xml_page_obj.file = xml_file
        xml_page_obj.draft_file = None

        try:
            page_obj = Page.objects.create(
                file=html_file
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
        html_node = page_obj.get_folder.path
        xml_node = xml_page_obj.get_folder.path
        html_node_images = html_node + "/assets/"
        xml_node_images = xml_node + "/assets/"

        # Delete existing images in HTML folder for that page
        if os.path.exists(html_node_images):
            for image in os.listdir(html_node_images):
                if image.startswith(sha256(str(xml_page_pk).encode('utf-8')).hexdigest()):
                    source = os.path.join(html_node_images, image)
                    os.remove(source)

        for image in os.listdir(xml_node_images):
            if(image.startswith(sha256(str(xml_page_pk).encode('utf-8')).hexdigest())):
                source = os.path.join(xml_node_images, image)
                destination = os.path.join(html_node_images, image)
                if os.path.isfile(source):
                    shutil.copyfile(source, destination)

        return Response({"msg": "Page published successfully"}, status=status.HTTP_200_OK)
