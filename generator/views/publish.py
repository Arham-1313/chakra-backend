from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework import status
from rest_framework.response import Response

from filemanager.models import Folder
from generator.permissions.page import IsNodeOrPageMaintainer
from generator.permissions.publish import FacultyProfilePermission
from chakra_auth.constants import (
    PUBLISHED,
)
from generator.models import EditLog, XMLPage
from generator.serializers import XMLPageSerializer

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

        published, message = xml_page_obj.publish(republish=False)

        res_status = status.HTTP_200_OK

        if published is False:
            res_status = status.HTTP_400_BAD_REQUEST

        EditLog.objects.create(
            user=request.user,
            page=xml_page_obj,
            action=PUBLISHED
        )

        return Response({"msg": message}, status=res_status)


class PublishFacultyProfileView(APIView):
    """
        This APIView is for fac_app and chakra interaction to publish faculty profiles
    """

    permission_classes = [FacultyProfilePermission]
    http_method_name = ['post']

    def post(self, request):
        """
            This method accepts employee_id and dept_name in order to publish 
            the page from fac_app on channeli
        """

        emp_id = request.data.get('employee_id', None)
        dept = request.data.get('dept', None)

        try:
            dept_folder = Folder.objects.get(
                folder_name="XML").descendents.get(folder_name=dept)
        except Folder.DoesNotExist:
            return Response(status=status.HTTP_400_BAD_REQUEST, data="Incorrect dept name")

        fac_folder = dept_folder.descendents.get(folder_name="Faculty")

        try:
            fac_prof_xml = XMLPage.objects.get(
                draft_file__in=fac_folder.files.all(), draft_file__file_name__icontains=emp_id)
            success, msg = fac_prof_xml.publish(republish=False)
        except XMLPage.DoesNotExist:
            try:
                fac_prof_xml = XMLPage.objects.get(
                    file__in=fac_folder.files.all(), file__file_name__icontains=emp_id)
                success, msg = fac_prof_xml.publish(republish=True)
            except XMLPage.DoesNotExist:
                return Response(status=status.HTTP_400_BAD_REQUEST, data="Faculty Profile does not exist")

        if success:
            return Response(status=status.HTTP_200_OK, data={'url': XMLPageSerializer(fac_prof_xml).data.get('link', None)})
        else:
            return Response(status=status.HTTP_400_BAD_REQUEST, data=msg)
