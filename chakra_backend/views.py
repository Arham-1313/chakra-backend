import logging

from django.db import connection
from django.http import JsonResponse

logger = logging.getLogger(__name__)


def health_check(request):
    """Liveness probe — always returns 200 if the process is up."""
    return JsonResponse({'status': 'ok'})


def readiness_check(request):
    """Readiness probe — returns 200 only if the DB is reachable."""
    try:
        connection.ensure_connection()
        return JsonResponse({'status': 'ok', 'database': 'reachable'})
    except Exception as e:
        logger.exception('Database readiness check failed: %s', e)
        return JsonResponse(
            {'status': 'unavailable', 'database': 'unreachable'},
            status=503,
        )
