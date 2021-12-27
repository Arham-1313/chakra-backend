from django.contrib.auth import login
from cms_auth.utils.oauth import exchange_code
from cms_auth.utils.auth_creds import CLIENT_ID, REDIRECT_URI
from rest_framework.views import APIView, Response
from cms_auth.authentications import CheckUser
from django.middleware.csrf import get_token
from cms_auth.serializers import CMSUserSerializer
from django.contrib.auth import logout

from rest_framework import status, generics, permissions



class LoginAPIView(APIView):
    """
    Class view for authentication with omniport
    """

    def get(self, request):
        """VIEW to serve GET requests for authentication

        :param request: the request that is to responded to
        :return: user data if authenticated, otherwise error msg
        """
        if request.user.is_authenticated:
            return Response({'user': request.user.username}, status=status.HTTP_200_OK)
        code = request.GET.get('code')
        user, msg = exchange_code(code)
        if user is not None:
            user_ = CheckUser().authenticate(request=request, user_json=user)
            login(request, user_, backend='django.contrib.auth.backends.ModelBackend')
            return Response({"user": CMSUserSerializer(user_).data, "msg": msg}, status=status.HTTP_202_ACCEPTED)
        
        else:
            return Response({"msg": msg, "user": None}, status=status.HTTP_400_BAD_REQUEST)

class LogoutAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        logout(request)
        return Response(
            "Successfully logged out",
            status=status.HTTP_200_OK
        )
