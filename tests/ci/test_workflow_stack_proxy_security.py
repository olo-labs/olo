# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Operator proxy framing, authority and response boundaries without live services."""
from email.message import Message
import io
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / 'deploy/compose/WorkflowStack/scripts'
sys.path.insert(0, str(SCRIPTS))
import admin_server


class ProxySecurityTests(unittest.TestCase):
    def handler(self, *, path='/api/control/v1/workflows', method='GET', headers=(), body=b''):
        handler = object.__new__(admin_server.Handler)
        handler.path, handler.command = path, method
        handler.server = SimpleNamespace(controller=SimpleNamespace(state={
            'console': 'http://127.0.0.1:18090/console/'}))
        handler.headers = Message()
        handler.headers['Host'] = f'127.0.0.1:{admin_server.PORT}'
        for key, value in headers:
            handler.headers[key] = value
        handler.rfile, handler.wfile = io.BytesIO(body), io.BytesIO()
        handler.send = Mock()
        handler.send_response, handler.send_header, handler.end_headers = Mock(), Mock(), Mock()
        return handler

    def upstream(self, headers=()):
        response = Mock(status=200)
        response.getheaders.return_value = list(headers)
        response.read.side_effect = [b'{}', b'']
        connection = Mock()
        connection.getresponse.return_value = response
        return connection

    def test_control_authorization_cookies_query_and_body_are_preserved_once(self):
        handler = self.handler(path='/api/control/v1/workflows?name=a%20b', method='POST', headers=[
            ('Origin', admin_server.ORIGIN), ('Content-Length', '2'),
            ('Authorization', 'Bearer fictional-control-token'),
            ('Cookie', 'workflow_stack=fictional-operator-token; toolgate-session=control-cookie'),
            ('X-WorkflowStack-CSRF', 'fictional-csrf')], body=b'{}')
        connection = self.upstream([('Content-Type', 'application/json'),
            ('Set-Cookie', 'workflow_stack=untrusted'), ('Set-Cookie', 'toolgate-session=current')])
        with patch.object(admin_server.http.client, 'HTTPConnection', return_value=connection) as factory:
            handler.proxy()
        factory.assert_called_once_with('127.0.0.1', 18090, timeout=60)
        connection.request.assert_called_once()
        args, kwargs = connection.request.call_args
        self.assertEqual(('POST', '/api/control/v1/workflows?name=a%20b'), args)
        self.assertEqual(b'{}', kwargs['body'])
        self.assertEqual('Bearer fictional-control-token', kwargs['headers']['Authorization'])
        self.assertNotIn('fictional-operator-token', str(kwargs))
        self.assertNotIn('fictional-csrf', str(kwargs))
        self.assertIn('toolgate-session=control-cookie', kwargs['headers']['Cookie'])
        self.assertNotIn('workflow_stack=untrusted', str(handler.send_header.call_args_list))
        self.assertIn('toolgate-session=current', str(handler.send_header.call_args_list))
        self.assertEqual(b'{}', handler.wfile.getvalue())
        connection.close.assert_called_once()

    def test_duplicate_lengths_transfer_encoding_and_invalid_lengths_never_dispatch(self):
        cases = [[('Content-Length', '2'), ('Content-Length', '3')],
                 [('Transfer-Encoding', 'chunked')], [('Content-Length', '-1')],
                 [('Content-Length', 'invalid')]]
        for headers in cases:
            with self.subTest(headers=headers):
                handler = self.handler(method='POST', headers=[('Origin', admin_server.ORIGIN), *headers], body=b'{}')
                with patch.object(admin_server.http.client, 'HTTPConnection') as factory:
                    handler.proxy()
                factory.assert_not_called()
                self.assertEqual(400, handler.send.call_args.args[0])

    def test_incomplete_body_does_not_dispatch_a_partial_mutation(self):
        handler = self.handler(method='POST', headers=[('Origin', admin_server.ORIGIN), ('Content-Length', '5')], body=b'{}')
        with patch.object(admin_server.http.client, 'HTTPConnection') as factory:
            handler.proxy()
        factory.assert_not_called()
        self.assertEqual(400, handler.send.call_args.args[0])

    def test_control_characters_in_request_headers_are_refused_before_connection(self):
        for header in [('X-Test', 'value\r\nInjected: yes'), ('Bad\nName', 'value'), ('X-Test', 'value\x00')]:
            with self.subTest(header=header):
                handler = self.handler(headers=[header])
                with patch.object(admin_server.http.client, 'HTTPConnection') as factory:
                    handler.proxy()
                factory.assert_not_called()
                self.assertEqual(400, handler.send.call_args.args[0])

    def test_control_characters_and_non_origin_form_request_targets_are_refused(self):
        for path in ['/api/control/v1/items\r\nInjected: yes', '//example.test/api/control/v1/items',
                     'https://example.test/api/control/v1/items']:
            with self.subTest(path=path):
                handler = self.handler(path=path)
                with patch.object(admin_server.http.client, 'HTTPConnection') as factory:
                    handler.proxy()
                factory.assert_not_called()
                self.assertIn(handler.send.call_args.args[0], (400, 404))

    def test_invalid_upstream_headers_are_not_written_to_the_client(self):
        for header in [('X-Test', 'ok\r\nInjected: yes'), ('Bad\nName', 'value')]:
            with self.subTest(header=header):
                handler = self.handler()
                connection = self.upstream([header])
                with patch.object(admin_server.http.client, 'HTTPConnection', return_value=connection):
                    handler.proxy()
                handler.send_header.assert_not_called()
                handler.send_response.assert_not_called()
                self.assertTrue(handler.close_connection)
                connection.request.assert_called_once()
                connection.close.assert_called_once()

    def test_connection_nominated_headers_are_removed_in_both_directions(self):
        handler = self.handler(headers=[('Connection', 'X-Private-Hop'), ('X-Private-Hop', 'request-hop'),
            ('Authorization', 'Bearer fictional-control-token')])
        connection = self.upstream([('Connection', 'X-Upstream-Hop'), ('X-Upstream-Hop', 'response-hop'),
            ('Content-Type', 'application/json')])
        with patch.object(admin_server.http.client, 'HTTPConnection', return_value=connection):
            handler.proxy()
        self.assertNotIn('X-Private-Hop', connection.request.call_args.kwargs['headers'])
        self.assertEqual('Bearer fictional-control-token', connection.request.call_args.kwargs['headers']['Authorization'])
        self.assertNotIn('X-Upstream-Hop', str(handler.send_header.call_args_list))

    def test_remote_credentials_and_fragment_in_console_origin_are_refused(self):
        for origin in ['http://example.test:18090/console/', 'http://user:password@127.0.0.1:18090/console/',
                       'http://127.0.0.1:18090/console/#fragment', 'http://127.0.0.1:bad/console/']:
            with self.subTest(origin=origin):
                handler = self.handler()
                handler.server.controller.state['console'] = origin
                with patch.object(admin_server.http.client, 'HTTPConnection') as factory:
                    handler.proxy()
                factory.assert_not_called()
                self.assertEqual(503, handler.send.call_args.args[0])

    def test_transport_failure_never_retries_the_mutation(self):
        handler = self.handler(method='POST', headers=[('Origin', admin_server.ORIGIN), ('Content-Length', '2')], body=b'{}')
        connection = self.upstream()
        connection.request.side_effect = OSError('fictional transport failure')
        with patch.object(admin_server.http.client, 'HTTPConnection', return_value=connection):
            handler.proxy()
        connection.request.assert_called_once()
        connection.close.assert_called_once()
        self.assertTrue(handler.close_connection)
        handler.send_header.assert_not_called()

    def test_cookie_case_variants_never_forward_the_operator_cookie(self):
        handler = self.handler(headers=[('Cookie', 'toolgate-session=control-cookie'),
            ('cookie', 'workflow_stack=fictional-operator-token')])
        connection = self.upstream()
        with patch.object(admin_server.http.client, 'HTTPConnection', return_value=connection):
            handler.proxy()
        self.assertNotIn('fictional-operator-token', str(connection.request.call_args))
        cookies = [(key, value) for key, value in connection.request.call_args.kwargs['headers'].items()
                   if key.lower() == 'cookie']
        self.assertEqual([('Cookie', 'toolgate-session=control-cookie')], cookies)

    def test_split_control_cookies_are_preserved_while_all_operator_cookies_are_removed(self):
        handler = self.handler(headers=[('Cookie', 'view=compact'),
            ('cookie', 'toolgate-session=control-cookie; workflow_stack=fictional-operator-token')])
        connection = self.upstream()
        with patch.object(admin_server.http.client, 'HTTPConnection', return_value=connection):
            handler.proxy()
        forwarded = connection.request.call_args.kwargs['headers']
        self.assertIn('view=compact', forwarded['Cookie'])
        self.assertIn('toolgate-session=control-cookie', forwarded['Cookie'])
        self.assertNotIn('fictional-operator-token', str(forwarded))
        self.assertEqual(1, sum(key.lower() == 'cookie' for key in forwarded))

    def test_invalid_cookie_names_are_refused_before_connecting(self):
        handler = self.handler(headers=[('Cookie', 'bad@key=value')])
        with patch.object(admin_server.http.client, 'HTTPConnection') as factory:
            handler.proxy()
        factory.assert_not_called()
        self.assertEqual(400, handler.send.call_args.args[0])

    def test_connection_nominated_cookie_origin_and_referer_are_not_restored(self):
        handler = self.handler(headers=[('Connection', 'Cookie, Origin, Referer'),
            ('Cookie', 'toolgate-session=hop-cookie'), ('Origin', admin_server.ORIGIN),
            ('Referer', admin_server.ORIGIN + '/console/')])
        connection = self.upstream()
        with patch.object(admin_server.http.client, 'HTTPConnection', return_value=connection):
            handler.proxy()
        forwarded = {key.lower() for key in connection.request.call_args.kwargs['headers']}
        self.assertTrue({'cookie', 'origin', 'referer'}.isdisjoint(forwarded))


if __name__ == '__main__':
    unittest.main()
