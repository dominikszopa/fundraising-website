import logging

from django.db import DatabaseError, connection
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.views import View
from team_fundraising.models import Campaign

logger = logging.getLogger(__name__)


def health_check(request: HttpRequest) -> HttpResponse:
    """Return 200 if the app can query the database, otherwise 503.

    Railway calls this after each deploy. The path is set in the Railway service settings.
    """
    try:
        with connection.cursor() as cursor:
            cursor.execute('SELECT 1')
    except DatabaseError:
        logger.exception('Health check failed: database unavailable')
        return HttpResponse('database unavailable', status=503, content_type='text/plain')
    return HttpResponse('ok', content_type='text/plain')


class IndexView(View):
    # Show the list of active and inactive campaigns

    def get(self, request):

        active = Campaign.objects.filter(active=True)
        inactive = Campaign.objects.filter(active=False)
        template = 'index.html'

        context = {
            'active': active,
            'inactive': inactive,
        }

        return render(request, template, context)
