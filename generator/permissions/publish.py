import hmac

from rest_framework.permissions import BasePermission

from chakra_backend.settings import FACULTY_PROFILE_TOKEN


class FacultyProfilePermission(BasePermission):
    def has_permission(self, request, view):
        token = request.data.get('token')

        # TODO: also verify the request origin IP here.

        # A missing or empty token on either side never matches.
        if not token or not FACULTY_PROFILE_TOKEN or not isinstance(token, str):
            return False

        return hmac.compare_digest(token.encode(), FACULTY_PROFILE_TOKEN.encode())
