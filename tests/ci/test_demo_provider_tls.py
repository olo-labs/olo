# Copyright 2026 OLO Labs; SPDX-License-Identifier: Apache-2.0
"""Exercise the provider entrypoint's TLS settings without binding a listener."""
import http.server
from pathlib import Path
import runpy
import ssl
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[2]


class DemoProviderTlsTests(unittest.TestCase):
    def test_server_entrypoint_requires_tls12_or_later_and_wraps_the_listener(self):
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain = Mock()
        context.wrap_socket = Mock(return_value=object())
        factory = Mock(return_value=context)
        module = SimpleNamespace(SSLContext=factory, PROTOCOL_TLS_SERVER=ssl.PROTOCOL_TLS_SERVER,
                                 TLSVersion=ssl.TLSVersion)
        server = Mock()
        original_socket = server.socket
        with patch.dict(sys.modules, {'ssl': module}), \
                patch.object(http.server, 'ThreadingHTTPServer', return_value=server), \
                patch.object(sys, 'argv', ['demo_provider.py', 'serve']):
            runpy.run_path(str(ROOT / 'tools/workflows/demo_provider.py'), run_name='__main__')
        factory.assert_called_once_with(ssl.PROTOCOL_TLS_SERVER)
        self.assertGreaterEqual(context.minimum_version, ssl.TLSVersion.TLSv1_2)
        context.load_cert_chain.assert_called_once()
        context.wrap_socket.assert_called_once_with(original_socket, server_side=True)
        self.assertIs(context.wrap_socket.return_value, server.socket)
        server.serve_forever.assert_called_once_with()


if __name__ == '__main__':
    unittest.main()
