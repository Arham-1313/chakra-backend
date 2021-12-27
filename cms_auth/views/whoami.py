from rest_framework import generics, permissions

from cms_auth.serializers import CMSUserSerializer


class WhoAmIView(generics.RetrieveAPIView):
    permission_classes = [permissions.IsAuthenticated ]
    serializer_class = CMSUserSerializer

    def get_object(self):
        return self.request.user
