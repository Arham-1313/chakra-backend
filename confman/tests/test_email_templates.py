from types import SimpleNamespace
from unittest import mock

from django.test import SimpleTestCase

import chakra_backend.urls  # noqa: F401  importing confman.views before the URLconf hits a circular import
from chakra_backend.settings import CONFMAN_BASE_URL
from confman.views import shorturl, subdomain

EMAIL_VIEWS = [
    (subdomain.SubdomainViewset, subdomain, '/subdomain'),
    (shorturl.ShorturlViewSet, shorturl, '/shorturls'),
    (shorturl.ShortURLFacultyProfile, shorturl, '/shorturls'),
]


class EmailTemplateTests(SimpleTestCase):
    def test_email_links_to_confman(self):
        instance = SimpleNamespace(content_object=SimpleNamespace(link='https://iitr.ac.in/page'))
        for view, module, path in EMAIL_VIEWS:
            with self.subTest(view=view.__name__):
                with mock.patch.object(module, 'render_to_string', return_value='') as render:
                    view().generate_email_template(file='approve', instance=instance)
                self.assertEqual(render.call_args.args[1]['conf_url'], CONFMAN_BASE_URL + path)
