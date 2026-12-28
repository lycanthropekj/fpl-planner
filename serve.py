#!/usr/bin/env python3
"""Serve index.html (and the Android apps) on the local network behind a login (HTTP Basic auth).

Login lives in .login (user:password, mode 600). Only ROUTES are served;
everything else is 404, so no file listing and no data.json.
"""
import base64, hmac, os, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.expanduser("~")
PORT = int(os.environ.get("FPL_PORT", "8765"))
with open(os.path.join(HERE, ".login")) as f:
    EXPECTED = "Basic " + base64.b64encode(f.read().strip().encode()).decode()


PAGE = (os.path.join(HERE, "index.html"), "text/html; charset=utf-8")
ROUTES = {
    "/": PAGE,
    "/index.html": PAGE,
    "/watchtower.apk": (os.path.join(HOME, "signal_duo/dist/watchtower.apk"), "application/vnd.android.package-archive"),
    "/squadsense.apk": (os.path.join(HOME, "squadsense/dist/squadsense.apk"), "application/vnd.android.package-archive"),
    "/watchtower-review.zip": (os.path.join(HOME, "Downloads/watchtower-review.zip"), "application/zip"),
}


class H(BaseHTTPRequestHandler):
    def _authed(self):
        return hmac.compare_digest(self.headers.get("Authorization", ""), EXPECTED)

    def _open_window(self):
        """Paths temporarily open without login: .open_until holds '<epoch> <path>' lines; expired lines are ignored."""
        try:
            with open(os.path.join(HERE, ".open_until")) as f:
                lines = [l.split() for l in f if l.strip()]
        except FileNotFoundError:
            return False
        path = self.path.split("?")[0]
        return any(len(l) == 2 and l[1] == path and time.time() < float(l[0]) for l in lines)

    def do_GET(self):
        if not self._authed() and not self._open_window():
            time.sleep(1)  # slow down guessing
            self.send_response(401)
            self.send_header("WWW-Authenticate", 'Basic realm="planner"')
            self.end_headers()
            return
        route = ROUTES.get(self.path.split("?")[0])
        if route is None or not os.path.exists(route[0]):
            self.send_response(404)
            self.end_headers()
            return
        with open(route[0], "rb") as f:  # re-read: refresh = reload
            body = f.read()
        self.send_response(200)
        self.send_header("Content-Type", route[1])
        if route[1].startswith("application/vnd.android"):
            self.send_header("Content-Disposition", f'attachment; filename="{os.path.basename(route[0])}"')
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", PORT), H).serve_forever()
