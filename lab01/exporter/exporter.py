import json
import os
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import urlopen

URL = os.environ.get("NEXTCLOUD_URL", "http://nextcloud/status.php")

def collect(url=URL):
    started = time.monotonic()
    values = {"nextcloud_status_up": 0, "nextcloud_healthy": 0}
    try:
        try:
            response = urlopen(url, timeout=5)
        except HTTPError as error:
            response = error
        with response:
            status_code = response.code
            data = json.load(response)
        for key in ("installed", "maintenance", "needsDbUpgrade"):
            if not isinstance(data.get(key), bool):
                raise ValueError("Invalid Nextcloud status response")
        values.update({
            "nextcloud_status_up": 1,
            "nextcloud_installed": int(data["installed"]),
            "nextcloud_maintenance": int(data["maintenance"]),
            "nextcloud_needs_db_upgrade": int(data["needsDbUpgrade"]),
            "nextcloud_healthy": int(status_code == 200 and data["installed"] and not data["maintenance"] and not data["needsDbUpgrade"]),
        })
    except (OSError, ValueError, TypeError) as error:
        print(f"Nextcloud probe failed: {error}", flush=True)
    values["nextcloud_probe_duration_seconds"] = time.monotonic() - started
    return values

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path != "/metrics":
            self.send_error(404)
            return
        body = "".join(f"{name} {value}\n" for name, value in collect().items()).encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; version=0.0.4")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 9100), Handler).serve_forever()
