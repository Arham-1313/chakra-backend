import importlib

from django.test import override_settings
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.test import APIRequestFactory, APITestCase

from generator.models import XMLPage
from generator.permissions.page import XMLPagePermission


class PagePermissionsWithDebugTests(APITestCase):
    """The page API asks for the same permissions whether or not DEBUG is on."""

    def setUp(self):
        self.page = XMLPage.objects.create(title='about')
        module = importlib.import_module('generator.views.xmlpage')
        self.addCleanup(importlib.reload, module)
        with override_settings(DEBUG=True):
            self.viewset = importlib.reload(module).XMLPageViewset

    def call(self, method, action):
        request = getattr(APIRequestFactory(), method)(f'/generator/xml_pages/{self.page.pk}/')
        return self.viewset.as_view({method: action})(request, pk=self.page.pk)

    def test_permission_classes_do_not_depend_on_debug(self):
        self.assertEqual(tuple(self.viewset.permission_classes), (IsAuthenticated, XMLPagePermission))

    def test_anonymous_read_is_refused_with_debug_on(self):
        self.assertEqual(self.call('get', 'retrieve').status_code, status.HTTP_403_FORBIDDEN)

    def test_anonymous_delete_is_refused_with_debug_on(self):
        self.assertEqual(self.call('delete', 'destroy').status_code, status.HTTP_403_FORBIDDEN)
        self.assertTrue(XMLPage.objects.filter(pk=self.page.pk).exists())
