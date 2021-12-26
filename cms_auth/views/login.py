from rest_framework.decorators import api_view
from rest_framework.views import Response
from rest_framework import status
from cms_auth.serializers import CMSUserSerializer

@api_view(("GET", ))
def check_login(request):
    '''
    Check login status of user
    '''
    if request.user.is_authenticated:
        return Response({"loggedIn": True, "user": CMSUserSerializer(request.user).data}, status=status.HTTP_200_OK)
    else:
        return Response({"loggedIn": False, "user": None}, status=status.HTTP_200_OK)
