from django.contrib.auth import login
from rest_framework.views import Response
from cms_auth.utils.oauth import exchange_code
from rest_framework.views import APIView
from rest_framework import status
from cms_auth.authentications import CheckUser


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
        user = exchange_code(code)
        if user is not None:
            user_ = CheckUser().authenticate(request=request, user_json=user)
            login(request, user_, backend='django.contrib.auth.backends.ModelBackend')
            return Response(user, status=status.HTTP_202_ACCEPTED)
        else:
            msg = "Some Error Occured"
            return Response({"msg": msg}, status=status.HTTP_400_BAD_REQUEST)
