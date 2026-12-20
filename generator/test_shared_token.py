import hmac
from unittest.mock import patch

from rest_framework import status
from rest_framework.test import APIRequestFactory, APITestCase
from rest_framework.views import APIView

from generator.permissions.publish import FacultyProfilePermission

TOKEN = 'facapp-test-token'  # stands in for FACULTY_PROFILE_TOKEN
CONFIGURED = 'generator.permissions.publish.FACULTY_PROFILE_TOKEN'


class SharedTokenTests(APITestCase):
    def allowed(self, **body):
        request = APIView().initialize_request(APIRequestFactory().post('/', body, format='json'))
        return FacultyProfilePermission().has_permission(request, None)

    @patch(CONFIGURED, TOKEN)
    def test_right_token_passes(self):
        self.assertIs(self.allowed(token=TOKEN), True)

    @patch(CONFIGURED, TOKEN)
    def test_wrong_empty_and_missing_tokens_are_refused(self):
        self.assertIs(self.allowed(token='facapp-test-tokem'), False)
        self.assertIs(self.allowed(token=TOKEN + 'x'), False)
        self.assertIs(self.allowed(token=''), False)
        self.assertIs(self.allowed(token=None), False)
        self.assertIs(self.allowed(), False)

    @patch(CONFIGURED, TOKEN)
    def test_token_that_is_not_text_is_refused(self):
        self.assertIs(self.allowed(token=[TOKEN]), False)
        self.assertIs(self.allowed(token=12345), False)
        self.assertIs(self.allowed(token='t\u00f6ken'), False)

    def test_empty_configured_token_never_authorises(self):
        for configured in ('', None):
            with patch(CONFIGURED, configured):
                self.assertIs(self.allowed(token=''), False)
                self.assertIs(self.allowed(token=None), False)
                self.assertIs(self.allowed(token=TOKEN), False)
                self.assertIs(self.allowed(), False)

    @patch(CONFIGURED, 't\u00f6ken')
    def test_configured_token_may_hold_any_characters(self):
        self.assertIs(self.allowed(token='t\u00f6ken'), True)
        self.assertIs(self.allowed(token='token'), False)

    @patch(CONFIGURED, TOKEN)
    def test_comparison_takes_constant_time(self):
        with patch('generator.permissions.publish.hmac.compare_digest', wraps=hmac.compare_digest) as compare:
            self.assertIs(self.allowed(token=TOKEN), True)
            self.assertIs(self.allowed(token='wrong'), False)

        self.assertEqual(compare.call_count, 2)
        for call in compare.call_args_list:
            self.assertTrue(all(isinstance(arg, bytes) for arg in call.args))

    @patch(CONFIGURED, TOKEN)
    def test_endpoints_refuse_a_wrong_token(self):
        for url in ('/generator/keywords/', '/generator/publish_faculty_profile/', '/confman/faculty_shorturls/'):
            response = self.client.post(url, {'token': 'wrong'})
            self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN, url)
