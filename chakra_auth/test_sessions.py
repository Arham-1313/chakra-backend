from importlib import import_module
from unittest.mock import patch

from django.apps import apps
from django.conf import settings
from django.contrib.auth import BACKEND_SESSION_KEY, HASH_SESSION_KEY, SESSION_KEY
from django.contrib.sessions.backends.signed_cookies import SessionStore as SignedCookieStore
from django.contrib.sessions.models import Session
from django.core.management import call_command
from django.test import TestCase

from chakra_auth.models import ChakraUser

LOGIN_URL = '/chakra_auth/oauth_redirect/'
LOGOUT_URL = '/chakra_auth/logout/'
WHOAMI_URL = '/chakra_auth/whoami/'
MODEL_BACKEND = 'django.contrib.auth.backends.ModelBackend'

OAUTH_USER = {
    'userId': 4242,
    'person': {'fullName': 'Test Editor', 'roles': [], 'displayPicture': ''},
    'contactInformation': {'instituteWebmailAddress': 'test.editor@example.com'},
}


def oauth_login(client):
    with patch('chakra_auth.views.auth.exchange_code', return_value=(OAUTH_USER, 'success')):
        return client.get(LOGIN_URL, {'code': 'abc'})


class DatabaseSessionTests(TestCase):
    def test_login_creates_a_session_row_and_logout_removes_it(self):
        self.assertEqual(oauth_login(self.client).status_code, 202)
        session_key = self.client.cookies[settings.SESSION_COOKIE_NAME].value
        self.assertTrue(Session.objects.filter(session_key=session_key).exists())
        self.assertEqual(self.client.get(WHOAMI_URL).status_code, 200)

        self.assertEqual(self.client.get(LOGOUT_URL).status_code, 200)
        self.assertFalse(Session.objects.filter(session_key=session_key).exists())
        self.assertEqual(self.client.get(WHOAMI_URL).status_code, 403)

    def test_deleting_the_session_row_signs_the_user_out(self):
        oauth_login(self.client)
        Session.objects.all().delete()
        self.assertEqual(self.client.get(WHOAMI_URL).status_code, 403)

    def test_cookie_in_the_previous_format_is_not_accepted(self):
        user = ChakraUser.objects.create_user(username='editor', password='a-long-test-passphrase')
        store = SignedCookieStore()
        store[SESSION_KEY] = str(user.pk)
        store[BACKEND_SESSION_KEY] = MODEL_BACKEND
        store[HASH_SESSION_KEY] = user.get_session_auth_hash()
        store.save()
        self.client.cookies[settings.SESSION_COOKIE_NAME] = store.session_key
        self.assertEqual(self.client.get(WHOAMI_URL).status_code, 403)

    def test_expired_sessions_are_cleared_by_the_scheduled_command(self):
        self.assertIn(('0 3 * * *', 'django.core.management.call_command', ['clearsessions']), settings.CRONJOBS)
        oauth_login(self.client)
        Session.objects.update(expire_date='2000-01-01T00:00:00Z')
        call_command('clearsessions')
        self.assertEqual(Session.objects.count(), 0)


class OAuthUserPasswordTests(TestCase):
    def test_user_created_by_oauth_login_has_no_usable_password(self):
        oauth_login(self.client)
        self.assertFalse(ChakraUser.objects.get(pk=OAUTH_USER['userId']).has_usable_password())

    def test_oauth_login_keeps_the_password_of_an_existing_user(self):
        user = ChakraUser.objects.create_user(
            id=OAUTH_USER['userId'], username='existing', password='a-long-test-passphrase'
        )
        self.assertEqual(oauth_login(self.client).status_code, 202)
        user.refresh_from_db()
        self.assertTrue(user.check_password('a-long-test-passphrase'))

    def test_admin_login_with_a_password_still_works(self):
        ChakraUser.objects.create_superuser(username='root', password='a-long-test-passphrase')
        response = self.client.post(
            '/admin/login/', {'username': 'root', 'password': 'a-long-test-passphrase', 'next': '/admin/'}
        )
        self.assertEqual(response.status_code, 302)
        self.assertEqual(self.client.get('/admin/').status_code, 200)
        session_key = self.client.cookies[settings.SESSION_COOKIE_NAME].value
        self.assertTrue(Session.objects.filter(session_key=session_key).exists())

    def test_migration_marks_only_empty_passwords_unusable(self):
        blank = ChakraUser.objects.create(username='blank')
        with_password = ChakraUser.objects.create_user(username='staff', password='a-long-test-passphrase')
        self.assertEqual(blank.password, '')

        migration = import_module('chakra_auth.migrations.0003_mark_empty_passwords_unusable')
        migration.mark_empty_passwords_unusable(apps, None)

        blank.refresh_from_db()
        with_password.refresh_from_db()
        self.assertFalse(blank.has_usable_password())
        self.assertTrue(with_password.check_password('a-long-test-passphrase'))
