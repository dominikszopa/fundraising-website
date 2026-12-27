from unittest.mock import patch

from django.db import OperationalError
from django.test import TestCase
from django.urls import reverse


class HealthCheckTests(TestCase):
    """ Test the endpoint Railway uses to check a deploy """

    def test_healthy(self):
        response = self.client.get(reverse('health_check'))
        self.assertEqual(response.status_code, 200)

    def test_database_unavailable(self):
        with patch('fundraiser.views.connection.cursor', side_effect=OperationalError), \
                self.assertLogs('fundraiser.views', level='ERROR'):
            response = self.client.get(reverse('health_check'))
        self.assertEqual(response.status_code, 503)
