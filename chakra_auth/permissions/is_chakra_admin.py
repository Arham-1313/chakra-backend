from rest_framework.permissions import IsAuthenticated

from chakra_auth.models.user import ChakraUser


class IsChakraAdmin(IsAuthenticated):
    """
    Provides permission to chakra admins
    """

    def has_permission(self, request, view):
        """Checks whether user chakra-admin or not and
        gives permission

        Returns:
            Boolean: true/false
        """
        if request.user.is_authenticated:
            user = ChakraUser.objects.get(username=request.user.username)
            return user.is_chakra_admin
        return False
