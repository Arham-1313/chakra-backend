import json
from os import stat
from unicodedata import name
from django.core.cache import cache
from celery.result import AsyncResult
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from rest_framework import status
from rest_framework.response import Response
from rest_framework.decorators import action

from django_celery_results.models import TaskResult

from filemanager.models import Folder
from filemanager.utils.folder import folder_is_hindi
from generator.permissions.page import IsNodeOrPageMaintainer, IsNodeMaintainer
from generator.permissions.publish import FacultyProfilePermission
from chakra_auth.constants import (
    PUBLISHED,
)
from generator.models import EditLog, XMLPage
from generator.serializers import XMLPageSerializer
from generator.tasks import publish_for_a_folder
from generator.constants import CACHE_PUBLISH_ALL_TIMEOUT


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

        if (published, message) == (False, "Draft doesn't exist"):
            published, message = xml_page_obj.publish()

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

        folder_qs = Folder.objects.get(
            folder_name="XML").descendents.filter(folder_name=dept)

        if not folder_qs.exists():
            return Response(status=status.HTTP_400_BAD_REQUEST, data="Incorrect dept name")

        dept_folder = None
        for folder in folder_qs:
            if folder_is_hindi(folder):
                continue
            dept_folder = folder
            break
        if dept_folder is None:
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


class PublishAllPageView(APIView):
    """
    API View to publish all pages
    Corresponds to the masspublish command
    """

    http_method_names = ["post", ]
    permission_classes = (IsAuthenticated, IsNodeMaintainer)

    def post(self, request):
        """
        POST request body

        data = {

            "folder_pk" : pk of the folder which needs to be published
            "include_draft": boolean to publish draft too
            "all": boolean to Publish in pages as well as descendants

        }
        """

        folder_pk = request.data.get('folder_pk', None)
        all = True
        include_draft = request.data.get('include_draft', False)

        try:
            folder_obj = Folder.objects.get(pk=folder_pk)
        except Folder.DoesNotExist:
            return Response({"msg": "Foldr does not exist"}, status=status.HTTP_404_NOT_FOUND)

        self.check_object_permissions(request, folder_obj)
        task = publish_for_a_folder.delay(
            folder_pk=folder_obj.pk, level=0, all_pages=all, include_draft=include_draft, **{'folder_id': folder_pk})
        cache.set(str(folder_pk), task.id, CACHE_PUBLISH_ALL_TIMEOUT)

        return Response(
            {"msg": "Publishing folder in progress"},
            status=status.HTTP_200_OK
        )


class PollStateAPIView(APIView):

    http_method_names = ["get", ]
    permission_classes = (IsAuthenticated, )

    def get(self, request):
        folder_id = request.GET['folder_id']
        if folder_id:
            if cache.get(str(folder_id)):
                task = AsyncResult(cache.get(str(folder_id)))
                data = task.result or task.state
            else:
                return Response({"msg": "SUCCESS"}, status=status.HTTP_200_OK)
        else:
            return Response({"msg": "No folder_id in parametrs"}, status=status.HTTP_400_BAD_REQUEST)

        if(data != "PENDING"):
            return Response({"msg": "SUCCESS"}, status=status.HTTP_200_OK)
        else:
            return Response({"msg": "PENDING"}, status=status.HTTP_200_OK)
