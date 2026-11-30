import importlib.util
import json
import pathlib
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

spec = importlib.util.spec_from_file_location(
    "exporter", pathlib.Path(__file__).resolve().parent.parent / "observability/cpi-exporter/exporter.py")
exporter = importlib.util.module_from_spec(spec)
spec.loader.exec_module(exporter)


class FakeTenant(BaseHTTPRequestHandler):
    def _json(self, payload):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(json.dumps(payload).encode())

    def do_POST(self):
        self.rfile.read(int(self.headers["Content-Length"]))
        self._json({"access_token": "t"})

    def do_GET(self):
        assert self.path.startswith("/api/v1/MessageProcessingLogs?") and "LogEnd%20gt%20datetime" in self.path
        assert self.headers["Authorization"] == "Bearer t"
        row = {"IntegrationFlowName": "f", "Status": "FAILED"}
        self._json({"d": {"results": [row, row]}})

    def log_message(self, *args):
        pass


def test_exporter_counts_messages_from_the_odata_shape():
    server = HTTPServer(("127.0.0.1", 0), FakeTenant)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"
    token = exporter.get_token(base + "/oauth/token", "id", "secret")
    assert exporter.count(exporter.fetch(base, token, 60)) == {("f", "FAILED"): 2}
    server.shutdown()
