from django.conf import settings
from rest_framework.permissions import BasePermission

from chakra_backend.settings import FACULTY_PROFILE_TOKEN


class FacultyProfilePermission(BasePermission):

    def has_permission(self, request, view):

        token = request.data.get("token")

        # TODO: Add a check for request origin
        # IP Address in this permission.
        
        if FACULTY_PROFILE_TOKEN is not None and token == FACULTY_PROFILE_TOKEN:
            return True

        return False
