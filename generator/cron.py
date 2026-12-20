import os
import subprocess

from rest_framework import status
from rest_framework.response import Response

from chakra_backend.settings import BASE_DIR
from generator.models import XMLPage
from generator.utils.parse_xml import parse_xml_file
from generator.utils.transpiler import generate_html, get_html_path_from_xml_path


def my_scheduled_job():
    sh_script = os.path.join(BASE_DIR, 'tmp_clear.sh')
    subprocess.call(['sh', sh_script])


def notice_list_publish_cron():
    """
    Cron function to dynamically publish noticelist pages after every 12 hours

    """

    for xml_page_obj in XMLPage.objects.all():
        if xml_page_obj.file is None:
            continue

        tree = parse_xml_file(xml_page_obj.file.path)
        root = tree.getroot()

        if root.find('.//NoticeList') is not None:
            html_path = get_html_path_from_xml_path(
                xml_page_obj.file.path,
            )
            try:
                generate_html(xml_page_obj.file.path, html_path, False)
            except Exception as e:
                return Response({'msg': str(e)}, status=status.HTTP_400_BAD_REQUEST)
