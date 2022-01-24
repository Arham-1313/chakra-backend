from chakra_auth.constants import JOSH_USER
from rest_framework import permissions

class HasFileOwnerPermission(permissions.IsAuthenticated):
    def has_object_permission(self, request, view, obj):
        """
          Checks if the user is the owner of the file
        """

        user = request.user
        if user is None:
            return False
        if user.is_chakra_admin:
            return True
        persons = obj.permissions.filter(role=JOSH_USER).values_list('user', flat=True).distinct()
        if user.id in persons:
            return True
        folder = obj.folder
        while folder:
            persons = folder.permissions.filter(role=JOSH_USER).values_list('user', flat=True).distinct()
            if user.id in persons:
                return True
            folder = folder.parent
        return False