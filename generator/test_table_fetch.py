import io
import ipaddress
import socket
from unittest.mock import patch

import requests
from django.test import SimpleTestCase

from generator.constants import CSV_FETCH_TIMEOUT_SECONDS
from generator.utils import parse_csv

PUBLIC = '93.184.216.34'
OTHER_PUBLIC = '142.250.70.33'
NOT_PUBLIC = [
    '127.0.0.1',
    '10.0.0.5',
    '172.16.0.1',
    '192.168.1.1',
    '169.254.169.254',
    '100.64.0.1',
    '0.0.0.0',
    '224.0.0.1',
    '240.0.0.1',
    '::1',
    '::',
    'fe80::1',
    'fc00::1',
    'ff02::1',
    '::ffff:127.0.0.1',
    '::ffff:169.254.169.254',
    '2002:7f00:1::',
    '64:ff9b::a00:5',
]
LOAD_ERROR = "Couldn't load the Google Sheet for a table. Check the link and try again."


def http_reply(status='200 OK', body=b'', headers=()):
    lines = [f'HTTP/1.1 {status}', f'Content-Length: {len(body)}', 'Connection: close', *headers]
    return '\r\n'.join(lines).encode() + b'\r\n\r\n' + body


def is_address(host):
    try:
        ipaddress.ip_address(host)
    except ValueError:
        return False
    return True


class TableFetchTestCase(SimpleTestCase):
    """Runs the real requests and urllib3 stack over in-memory sockets and a fake resolver."""

    def setUp(self):
        self.dns = {}
        self.replies = []
        self.peers = []
        resolver = patch('socket.getaddrinfo', side_effect=self.resolve)
        connector = patch('urllib3.util.connection.create_connection', side_effect=self.connect)
        self.getaddrinfo = resolver.start()
        self.create_connection = connector.start()
        self.addCleanup(resolver.stop)
        self.addCleanup(connector.stop)

    def resolve(self, host, port, *args, **kwargs):
        if is_address(host):
            answers = [host]
        elif host in self.dns:
            answers = self.dns[host]
        else:
            raise socket.gaierror('Name or service not known')
        return [
            (socket.AF_INET6 if ':' in answer else socket.AF_INET, socket.SOCK_STREAM, 6, '', (answer, port))
            for answer in answers
        ]

    def connect(self, address, *args, **kwargs):
        client, peer = socket.socketpair()
        peer.sendall(self.replies.pop(0))
        self.peers.append(peer)
        self.addCleanup(peer.close)
        self.addCleanup(client.close)
        return client

    def connected_to(self):
        return [call.args[0] for call in self.create_connection.call_args_list]

    def test_public_host_is_fetched_from_the_checked_address(self):
        self.dns['tables.example'] = [PUBLIC]
        self.replies.append(http_reply(body=b'Name\nA\n'))

        self.assertEqual(parse_csv.fetch_csv('http://tables.example/t.csv'), b'Name\nA\n')
        self.assertEqual(self.connected_to(), [(PUBLIC, 80)])

    def test_surrounding_whitespace_is_ignored(self):
        self.dns['tables.example'] = [PUBLIC]
        self.replies.append(http_reply(body=b'Name\nA\n'))

        self.assertEqual(parse_csv.fetch_csv('\thttp://tables.example/t.csv \n'), b'Name\nA\n')
        self.assertEqual(self.connected_to(), [(PUBLIC, 80)])

    def test_hosts_with_non_public_addresses_are_not_contacted(self):
        for scheme in ('http', 'https'):
            for address in NOT_PUBLIC:
                with self.subTest(scheme=scheme, address=address):
                    self.dns['tables.example'] = [address]
                    with self.assertRaisesMessage(ValueError, LOAD_ERROR):
                        parse_csv.fetch_csv(f'{scheme}://tables.example/t.csv')
                    self.assertEqual(self.connected_to(), [])

    def test_literal_non_public_addresses_are_not_contacted(self):
        for url in ('http://127.0.0.1:8000/', 'http://[::1]/', 'http://169.254.169.254/t.csv', 'https://10.0.0.5/'):
            with self.subTest(url=url):
                with self.assertRaisesMessage(ValueError, LOAD_ERROR):
                    parse_csv.fetch_csv(url)
                self.assertEqual(self.connected_to(), [])

    def test_one_non_public_answer_refuses_the_host(self):
        self.dns['tables.example'] = [PUBLIC, '10.0.0.5']

        with self.assertRaisesMessage(ValueError, LOAD_ERROR):
            parse_csv.fetch_csv('http://tables.example/t.csv')
        self.assertEqual(self.connected_to(), [])

    def test_redirect_to_public_host_is_followed(self):
        self.dns['tables.example'] = [PUBLIC]
        self.dns['data.example'] = [OTHER_PUBLIC]
        self.replies.append(http_reply('307 Temporary Redirect', headers=['Location: http://data.example/pub.csv']))
        self.replies.append(http_reply(body=b'Name\nA\n'))

        self.assertEqual(parse_csv.fetch_csv('http://tables.example/t.csv'), b'Name\nA\n')
        self.assertEqual(self.connected_to(), [(PUBLIC, 80), (OTHER_PUBLIC, 80)])

    def test_redirect_target_is_checked(self):
        self.dns['tables.example'] = [PUBLIC]
        self.dns['inner.example'] = ['10.0.0.5']
        self.replies.append(http_reply('302 Found', headers=['Location: http://inner.example/']))

        with self.assertRaisesMessage(ValueError, LOAD_ERROR):
            parse_csv.fetch_csv('http://tables.example/t.csv')
        self.assertEqual(self.connected_to(), [(PUBLIC, 80)])

    def test_redirect_to_another_scheme_is_refused(self):
        self.dns['tables.example'] = [PUBLIC]
        self.replies.append(http_reply('302 Found', headers=['Location: ftp://tables.example/t.csv']))

        with self.assertRaisesMessage(ValueError, LOAD_ERROR):
            parse_csv.fetch_csv('http://tables.example/t.csv')
        self.assertEqual(self.connected_to(), [(PUBLIC, 80)])

    def test_redirects_stop_at_the_hop_limit(self):
        self.dns['tables.example'] = [PUBLIC]
        self.replies.extend([http_reply('302 Found', headers=['Location: /t.csv'])] * 40)

        with self.assertRaisesMessage(ValueError, LOAD_ERROR):
            parse_csv.fetch_csv('http://tables.example/t.csv')
        self.assertEqual(len(self.connected_to()), parse_csv.CSV_MAX_REDIRECTS + 1)

    def test_other_schemes_are_refused(self):
        for url in ('file:///etc/hostname', 'ftp://tables.example/t.csv', 'gopher://tables.example/', 'tables.example'):
            with self.subTest(url=url):
                with self.assertRaisesMessage(ValueError, LOAD_ERROR):
                    parse_csv.fetch_csv(url)
                self.assertEqual(self.connected_to(), [])

    def test_response_over_the_size_cap_is_refused(self):
        self.dns['tables.example'] = [PUBLIC]
        self.replies.append(http_reply(body=b'x' * 11))

        with patch.object(parse_csv, 'CSV_MAX_BYTES', 10), self.assertRaisesMessage(ValueError, LOAD_ERROR):
            parse_csv.fetch_csv('http://tables.example/t.csv')

    def test_refusal_reason_is_logged(self):
        self.dns['tables.example'] = ['10.0.0.5']

        with self.assertLogs('generator.utils.parse_csv', 'WARNING') as logs, self.assertRaises(ValueError):
            parse_csv.fetch_csv('http://tables.example/t.csv')
        self.assertIn('tables.example resolves to 10.0.0.5', logs.output[0])

    def test_unknown_host_fails_like_an_unreachable_one(self):
        with self.assertRaisesMessage(ValueError, LOAD_ERROR):
            parse_csv.fetch_csv('http://missing.example/t.csv')

    def test_refused_connection_tries_the_next_address_then_fails(self):
        self.dns['tables.example'] = [PUBLIC, OTHER_PUBLIC]
        self.create_connection.side_effect = ConnectionRefusedError()

        with self.assertRaisesMessage(ValueError, LOAD_ERROR):
            parse_csv.fetch_csv('http://tables.example/t.csv')
        self.assertEqual(self.connected_to(), [(PUBLIC, 80), (OTHER_PUBLIC, 80)])

    def test_connect_timeout_is_reported_as_a_timeout(self):
        self.dns['tables.example'] = [PUBLIC]
        self.create_connection.side_effect = TimeoutError()

        with self.assertRaisesMessage(ValueError, f'timed out after {CSV_FETCH_TIMEOUT_SECONDS}s'):
            parse_csv.fetch_csv('http://tables.example/t.csv')

    def test_check_accepts_public_host_without_reading_the_body(self):
        self.dns['tables.example'] = [PUBLIC]
        head = b'HTTP/1.1 200 OK\r\nContent-Length: 1000000\r\n\r\n'
        self.replies.append(head)

        self.assertEqual(parse_csv.check_table_url(' http://tables.example/t.csv'), (True, 'ok'))
        self.assertEqual(self.connected_to(), [(PUBLIC, 80)])

    def test_check_reports_why_a_link_is_refused(self):
        self.dns['tables.example'] = ['10.0.0.5']
        self.dns['gone.example'] = [PUBLIC]
        self.replies.append(http_reply('404 Not Found'))

        ok, reason = parse_csv.check_table_url('https://tables.example/t.csv')
        self.assertFalse(ok)
        self.assertIn('resolves to 10.0.0.5', reason)
        ok, reason = parse_csv.check_table_url('http://gone.example/t.csv')
        self.assertFalse(ok)
        self.assertIn('404', reason)
        ok, reason = parse_csv.check_table_url('file:///etc/hostname')
        self.assertFalse(ok)
        self.assertIn('only http and https', reason)
        self.assertEqual(self.connected_to(), [(PUBLIC, 80)])


class TableFetchOptionsTestCase(SimpleTestCase):
    def reply(self):
        response = requests.Response()
        response.status_code = 200
        response.raw = io.BytesIO(b'Name\nA\n')
        return response

    def test_certificates_are_verified_and_the_fetch_is_bounded(self):
        with patch.object(requests.Session, 'send', return_value=self.reply()) as send:
            self.assertEqual(parse_csv.fetch_csv('https://tables.example/t.csv'), b'Name\nA\n')

        options = send.call_args.kwargs
        self.assertIs(options['verify'], True)
        self.assertEqual(options['timeout'], CSV_FETCH_TIMEOUT_SECONDS)
        self.assertIs(options['allow_redirects'], False)
        self.assertIs(options['stream'], True)

    def test_certificate_failure_fails_like_an_unreachable_link(self):
        with patch.object(requests.Session, 'send', side_effect=requests.exceptions.SSLError('certificate')):
            with self.assertLogs('generator.utils.parse_csv', 'WARNING') as logs:
                with self.assertRaisesMessage(ValueError, LOAD_ERROR):
                    parse_csv.fetch_csv('https://tables.example/t.csv')
        self.assertIn('SSLError', logs.output[0])
