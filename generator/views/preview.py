import json
from django.http import HttpResponse
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework import status
from rest_framework.response import Response

from generator.permissions.page import IsNodeOrPageMaintainer

from generator.models import XMLPage
from generator.utils.transpiler import (
    generate_html,
    get_html_path_from_xml_path,
)
from generator.utils.write_xml import write_xml


class PreviewDraftPageView(APIView):
    """
    Class View to preview a draft page

    """

    http_method_names = ["get", ]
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
        html_content = ""

        try:
            write_xml(json.loads(page_data), xml_page_obj.draft_file.path)
            
            # Below thw output path to generate_html can be
            # anything as the output will be served on stdout
            html_content = generate_html(
                xml_page_obj.draft_file.path, "path", True)
        except Exception as e:
            return Response({"msg": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return HttpResponse(html_content, content_type='text/html')
