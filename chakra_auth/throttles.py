from rest_framework.throttling import ScopedRateThrottle


class LimitBeforePermissionMixin:
    """Counts a request against the view's rate limit before its permission check, so refused requests count too."""

    throttle_classes = [ScopedRateThrottle]

    def check_permissions(self, request):
        super().check_throttles(request)
        super().check_permissions(request)

    def check_throttles(self, request):
        pass
