from rest_framework import status
from rest_framework.response import Response

from filemanager.models import Folder
from filemanager.utils.folder import folder_is_hindi
from generator.models import XMLPage


def get_faculty_details(dept, emp_id, exclude_draft=False):
    """
    Returns a tuple of four elements : (fac_prof_xml, republish (used only in publishing), Error , Error Response)
    """

    republish = False
    # Channeli's department names can differ in case from the folder names, e.g. "for" vs "For".
    folder_qs = Folder.objects.get(folder_name='XML').descendents.filter(folder_name__iexact=dept)

    if not folder_qs.exists():
        return (None, republish, True, Response(status=status.HTTP_400_BAD_REQUEST, data='Incorrect dept name'))

    dept_folder = None
    for folder in sorted(folder_qs, key=lambda folder: folder.folder_name != dept):
        if folder_is_hindi(folder):
            continue
        dept_folder = folder
        break
    if dept_folder is None:
        return (None, republish, True, Response(status=status.HTTP_400_BAD_REQUEST, data='Incorrect dept name'))

    fac_folder = dept_folder.descendents.get(folder_name='Faculty')

    try:
        if exclude_draft is False:
            fac_prof_xml = XMLPage.objects.get(
                draft_file__in=fac_folder.files.all(), draft_file__file_name__icontains=emp_id
            )
        else:
            fac_prof_xml = XMLPage.objects.get(file__in=fac_folder.files.all(), file__file_name__icontains=emp_id)

    except XMLPage.DoesNotExist:
        try:
            fac_prof_xml = XMLPage.objects.get(file__in=fac_folder.files.all(), file__file_name__icontains=emp_id)
            republish = True
        except XMLPage.DoesNotExist:
            return (
                None,
                republish,
                True,
                Response(status=status.HTTP_400_BAD_REQUEST, data='Faculty Profile does not exist'),
            )

    return (fac_prof_xml, republish, False, None)
