from rest_framework import exceptions


def check_permission(request, view, permission, *args):
    if not permission.has_object_permission(permission, request, view, *args):
        message = getattr(permission, 'message', None)
        code = getattr(permission, 'code', None)
        if request.authenticators and not request.successful_authenticator:
            raise exceptions.NotAuthenticated()
        raise exceptions.PermissionDenied(detail=message, code=code)
