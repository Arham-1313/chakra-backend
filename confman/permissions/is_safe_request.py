from rest_framework import permissions


class IsRequestedMethodSafe(permissions.BasePermission):
    """
    Check if the requested method is in safe methods (GET, HEAD, OPTIONS)
    """

    def has_permission(self, request, view):
        return request.method in permissions.SAFE_METHODS
