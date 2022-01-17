import json

from django.utils.deprecation import MiddlewareMixin

from chakra_backend.settings import CSRF_COOKIE_NAME


class ExtractCookieMiddleware(MiddlewareMixin):
    def process_request(self, request):
        if CSRF_COOKIE_NAME in request.COOKIES:
            request.META['HTTP_X_CSRFTOKEN'] = request.COOKIES[CSRF_COOKIE_NAME]
