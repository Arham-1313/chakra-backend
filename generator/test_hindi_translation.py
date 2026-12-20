from unittest.mock import Mock, patch

import requests
from django.test import SimpleTestCase

from generator.constants import HINDI_TRANSLATION_TIMEOUT
from generator.utils.write_xml import json_to_xml, to_hindi


class HindiTranslationTimeoutTests(SimpleTestCase):
    def test_request_carries_the_shared_timeout(self):
        reply = Mock()
        reply.json.return_value = {'translatedText': 'namaste'}
        with patch('generator.utils.write_xml.requests.post', return_value=reply) as post:
            self.assertEqual(to_hindi('hello'), 'namaste')
        self.assertEqual(post.call_args.kwargs['timeout'], HINDI_TRANSLATION_TIMEOUT)

    def test_unreachable_service_keeps_the_english_text(self):
        with patch('generator.utils.write_xml.requests.post', side_effect=requests.Timeout):
            node = json_to_xml({'label': 'Para', 'innerText': 'Hello'}, is_hindi=True)
        self.assertEqual(node.text, 'Hello')
