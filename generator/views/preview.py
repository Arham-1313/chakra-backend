import json
import os, shutil
from hashlib import sha256
from django.http import HttpResponse
from generator.utils.preview_xml import get_preview_xml
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework import status
from rest_framework.response import Response
from generator.constants import TMP_FOLDER_PATH

from generator.permissions.page import IsNodeOrPageMaintainer

from generator.models import XMLPage
from generator.utils.transpiler import (
    generate_html,
    get_html_path_from_xml_path,
)
from generator.utils.write_xml import write_xml
from filemanager.utils.file import create_file


class PreviewDraftPageView(APIView):
    """
    Class View to preview a draft page

    """

    http_method_names = ["get", ]
    permission_classes = (IsAuthenticated, IsNodeOrPageMaintainer)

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
        html_content = ""

        try:
            if page_data is not None:
                if not xml_page_obj.draft_file:
                    draft_file = create_file(
                        parent_folder=xml_page_obj.get_folder,
                        file_name=f"{xml_page_obj.title}.xml.draft",
                    )
                    xml_page_obj.draft_file = draft_file
                    xml_page_obj.save()
                write_xml(json.loads(page_data), xml_page_obj.draft_file.path)

            # Below thw output path to generate_html can be
            # anything as the output will be served on stdout

            draft_file = xml_page_obj.draft_file
            path = ""
            if draft_file is None:
                path = xml_page_obj.file.path
            else:
                path = draft_file.path
            xml_content = get_preview_xml(path)
            html_content = generate_html(
                xml_content, "path", True)
            
            xml_node = xml_page_obj.get_folder.path
            xml_node_images = xml_node+"/assets/"
            
            for image in os.listdir(xml_node_images):
                if(image.startswith(sha256(str(xml_page_pk).encode('utf-8')).hexdigest())):
                    source = os.path.join(xml_node_images, image)
                    destination = os.path.join(TMP_FOLDER_PATH, image)
                    if os.path.isfile(source):
                        shutil.copyfile(source, destination)

        except Exception as e:
            return Response({"msg": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return HttpResponse(html_content, content_type='text/html')
