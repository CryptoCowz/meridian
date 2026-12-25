#!/usr/bin/env python3
"""Serve the self-contained Meridian prototype; no application backend is included."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent


class PrototypeHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache')
        super().end_headers()

    def do_GET(self):
        route = self.path.split('?', 1)[0]
        if route == '/health':
            self.respond_json({'ok': True, 'mode': 'local-prototype', 'production': False})
        elif route == '/manus-routes.json':
            self.respond_json(json.loads((ROOT / 'public/manus-routes.json').read_text()))
        elif route in ('/guides', '/guides/'):
            self.send_response(301)
            self.send_header('Location', '/resources/' + (self.path.split('?', 1)[1] if '?' in self.path else ''))
            self.end_headers()
        elif route.startswith('/resources/'):
            self.path = self.path.replace('/resources/', '/dist/resources/', 1)
            super().do_GET()
        elif route == '/resources':
            self.send_response(301)
            self.send_header('Location', '/resources/')
            self.end_headers()
        else:
            super().do_GET()

    def do_HEAD(self):
        route = self.path.split('?', 1)[0]
        if route == '/resources':
            self.send_response(301)
            self.send_header('Location', '/resources/')
            self.end_headers()
        else:
            if route in ('/guides', '/guides/'):
                self.send_response(301)
                self.send_header('Location', '/resources/')
                self.end_headers()
                return
            if route.startswith('/resources/'):
                self.path = self.path.replace('/resources/', '/dist/resources/', 1)
            super().do_HEAD()

    def respond_json(self, payload):
        data = (json.dumps(payload) + '\n').encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt, *args):
        print(f'{self.address_string()} - {fmt % args}', flush=True)


def main():
    port = int(os.environ.get('PORT', '3000'))
    server = ThreadingHTTPServer(('0.0.0.0', port), PrototypeHandler)
    print(f'Meridian local prototype: http://0.0.0.0:{port} (no production services)', flush=True)
    server.serve_forever()


if __name__ == '__main__':
    main()
