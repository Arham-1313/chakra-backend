from rest_framework.decorators import api_view
from rest_framework import status
from cms_auth.serializers import CMSUserSerializer
from rest_framework.views import APIView, Response

class CheckLoginAPIView(APIView):
    '''
    Check login status of user
    '''
    def get(self, request):
        if request.user.is_authenticated:
            return Response({"loggedIn": True, "user": CMSUserSerializer(request.user).data}, status=status.HTTP_200_OK)
        else:
            return Response({"loggedIn": False, "user": None}, status=status.HTTP_200_OK)
