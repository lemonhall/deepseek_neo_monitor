import http.server
import socketserver
import threading
import unittest

from deepseek_neo_monitor import hf


class _Handler(http.server.BaseHTTPRequestHandler):
    def do_HEAD(self) -> None:  # noqa: N802
        self.send_response(200)
        self.end_headers()

    def log_message(self, format: str, *args: object) -> None:  # noqa: A003
        return


class TestHeadOk(unittest.TestCase):
    def test_head_ok_200(self) -> None:
        with socketserver.TCPServer(("127.0.0.1", 0), _Handler) as httpd:
            port = httpd.server_address[1]
            t = threading.Thread(target=httpd.serve_forever, daemon=True)
            t.start()
            ok, code, reason = hf.head_ok(f"http://127.0.0.1:{port}/")
            httpd.shutdown()
        self.assertTrue(ok)
        self.assertEqual(code, 200)
        self.assertIsNone(reason)

