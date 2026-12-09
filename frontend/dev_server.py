"""
dev_server.py - Local static server for the frontend.

It applies the same clean-URL rewrites as vercel.json (/login, /dashboard, ...),
so links behave locally exactly as they do on Vercel.

    python dev_server.py            # http://localhost:5500
    python dev_server.py 8080       # another port
"""
import http.server
import json
import os
import sys
from urllib.parse import urlsplit

ROOT = os.path.dirname(os.path.abspath(__file__))

with open(os.path.join(ROOT, 'vercel.json'), encoding='utf-8') as fh:
    REWRITES = {r['source']: r['destination'] for r in json.load(fh).get('rewrites', [])}


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def _rewrite(self):
        parts = urlsplit(self.path)
        target = REWRITES.get(parts.path.rstrip('/') or '/')
        if target:
            self.path = target + ('?' + parts.query if parts.query else '')

    def do_GET(self):
        self._rewrite()
        super().do_GET()

    def do_HEAD(self):
        self._rewrite()
        super().do_HEAD()

    def end_headers(self):
        # Always serve fresh files while developing.
        self.send_header('Cache-Control', 'no-store')
        super().end_headers()


if __name__ == '__main__':
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 5500
    with http.server.ThreadingHTTPServer(('127.0.0.1', port), Handler) as server:
        print(f'Frontend running at http://localhost:{port}  (Ctrl+C to stop)')
        server.serve_forever()
