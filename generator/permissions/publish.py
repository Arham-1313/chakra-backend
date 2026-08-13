from rest_framework.permissions import BasePermission

from chakra_backend.settings import FACULTY_PROFILE_TOKEN


class FacultyProfilePermission(BasePermission):
    def has_permission(self, request, view):
        token = request.data.get('token')

        # TODO: also verify the request origin IP here.

        if FACULTY_PROFILE_TOKEN is not None and token == FACULTY_PROFILE_TOKEN:
            return True

        return False
