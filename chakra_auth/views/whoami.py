from rest_framework import generics, permissions

from chakra_auth.serializers import ChakraUserSerializer


class WhoAmIView(generics.RetrieveAPIView):
    permission_classes = [permissions.IsAuthenticated ]
    serializer_class = ChakraUserSerializer

    def get_object(self):
        return self.request.user
