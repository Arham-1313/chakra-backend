from rest_framework import permissions
from chakra_auth.constants import JOSH_USER, USER_ROLES

class HasFolderOwnerPermission(permissions.IsAuthenticated):
    def has_object_permission(self, request, view, obj):
        """
          Checks if the user is the owner of the folder
        """

        user = request.user
        if user is None:
            return False
        if user.is_chakra_admin:
            return True
        folder = obj
        while folder:
            persons = folder.permissions.filter(role=JOSH_USER).values_list('user', flat=True).distinct()
            if user.id in persons:
                return True
            folder = folder.parent
        return False
