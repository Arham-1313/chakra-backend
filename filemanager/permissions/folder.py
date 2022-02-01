from filemanager.models.folder import Folder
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
            persons = folder.permissions.filter(
                role=JOSH_USER).values_list('user', flat=True).distinct()
            if user.id in persons:
                return True
            folder = folder.parent
        return False


class HasFolderMoveCopyPermission(permissions.IsAuthenticated):
    def has_object_permission(self, request, view, source: Folder, destination: Folder):

        # normal folder should not be copied or moved into static folder
        if not destination.is_website_uploadable and source.is_website_uploadable:
            return False

        # A folder should not be copied or moved into it's own child.
        current_destination = destination
        while current_destination is not None:
            if current_destination == source:
                return False
            current_destination = current_destination.parent

        return True
