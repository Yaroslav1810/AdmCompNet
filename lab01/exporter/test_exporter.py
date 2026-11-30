import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from exporter import collect

class Endpoint(BaseHTTPRequestHandler):
    code = 200
    payload = {}
    def do_GET(self):
        self.send_response(self.code)
        self.end_headers()
        self.wfile.write(json.dumps(self.payload).encode())
    def log_message(self, *args):
        pass

class ExporterTests(unittest.TestCase):
    def setUp(self):
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), Endpoint)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.url = f'http://127.0.0.1:{self.server.server_port}'
        Endpoint.code = 200
        Endpoint.payload = dict(installed=True, maintenance=False, needsDbUpgrade=False)
    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
    def test_healthy(self):
        self.assertEqual(collect(self.url)['nextcloud_healthy'], 1)
    def test_maintenance_with_http_503(self):
        Endpoint.code = 503
        Endpoint.payload['maintenance'] = True
        values = collect(self.url)
        self.assertEqual(values['nextcloud_maintenance'], 1)
        self.assertEqual(values['nextcloud_healthy'], 0)
    def test_invalid_response(self):
        Endpoint.payload = {'message': 'not Nextcloud'}
        values = collect(self.url)
        self.assertEqual(values['nextcloud_status_up'], 0)
        self.assertNotIn('nextcloud_maintenance', values)
    def test_upgrade_required(self):
        Endpoint.payload['needsDbUpgrade'] = True
        self.assertEqual(collect(self.url)['nextcloud_healthy'], 0)
    def test_connection_failure(self):
        self.server.shutdown()
        self.server.server_close()
        self.assertEqual(collect(self.url)['nextcloud_status_up'], 0)

if __name__ == '__main__':
    unittest.main()
