"""Local preview server that applies the security headers declared in dist/.htaccess.

Python's http.server ignores .htaccess, so this helper parses every
`Header always set NAME "VALUE"` line and adds it to each response. It lets the
browser tests run with the real Content-Security-Policy before deployment.
Usage: python3 tests/serve_with_headers.py [port]   (default 8804, serves dist/)
"""
import functools, http.server, re, sys
from pathlib import Path

DIST = Path(__file__).resolve().parent.parent / "dist"
HEADERS = []
for line in (DIST / ".htaccess").read_text(encoding="utf-8").splitlines():
    m = re.match(r'\s*Header always set ([\w-]+) "([^"]*)"', line)
    if m and m.group(1) != "Strict-Transport-Security":  # HSTS is meaningless on plain http
        HEADERS.append((m.group(1), m.group(2)))


class Handler(http.server.SimpleHTTPRequestHandler):
    def end_headers(self):
        for k, v in HEADERS:
            self.send_header(k, v)
        super().end_headers()

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8804
    print("Applying headers:", ", ".join(k for k, _ in HEADERS))
    http.server.ThreadingHTTPServer(("127.0.0.1", port), functools.partial(Handler, directory=str(DIST))).serve_forever()
