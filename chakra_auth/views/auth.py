from django.conf import settings
from django.contrib.auth import login, logout
from rest_framework import permissions, status
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView, Response

from chakra_auth.authentications import CheckUser
from chakra_auth.serializers import ChakraUserSerializer
from chakra_auth.utils.oauth import exchange_code

# Sent by the login page once it has matched the callback to the login it started.
LOGIN_STATE_HEADER = 'X-Chakra-Login-State'


class LoginAPIView(APIView):
    """
    Class view for authentication with omniport
    """

    # The OAuth callback is the one endpoint that must stay reachable by an
    # unauthenticated caller, so it opts out of DEFAULT_PERMISSION_CLASSES.
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = 'login'

    def get(self, request):
        """VIEW to serve GET requests for authentication

        :param request: the request that is to responded to
        :return: user data if authenticated, otherwise error msg
        """
        if request.user.is_authenticated:
            return Response({'user': request.user.username}, status=status.HTTP_200_OK)
        if settings.OAUTH_LOGIN_STATE_REQUIRED and not request.headers.get(LOGIN_STATE_HEADER):
            return Response({'msg': 'Login state is missing', 'user': None}, status=status.HTTP_400_BAD_REQUEST)
        code = request.GET.get('code')
        user, msg = exchange_code(code)
        if user is not None:
            user_ = CheckUser().authenticate(request=request, user_json=user)
            login(request, user_, backend='django.contrib.auth.backends.ModelBackend')
            return Response({'user': ChakraUserSerializer(user_).data, 'msg': msg}, status=status.HTTP_202_ACCEPTED)

        else:
            return Response({'msg': msg, 'user': None}, status=status.HTTP_400_BAD_REQUEST)


class LogoutAPIView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        logout(request)
        return Response('Successfully logged out', status=status.HTTP_200_OK)
