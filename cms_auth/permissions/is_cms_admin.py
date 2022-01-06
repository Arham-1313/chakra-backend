from rest_framework.permissions import BasePermission

from cms_auth.models.user import CMSUser


class IsCMSAdmin(BasePermission):
    """
    Provides permission to cms admins
    """

    def has_permission(self, request, view):
        """Checks whether user cms-admin or not and
        gives permission

        Returns:
            Boolean: true/false
        """
        if request.user.is_authenticated:
            user = CMSUser.objects.get(username=request.user.username)
            return user.is_cms_admin
        return False
