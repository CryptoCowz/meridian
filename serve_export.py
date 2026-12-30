#!/usr/bin/env python3
"""Static export host with the same /guides/ redirect contract as .htaccess."""
import os
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
ROOT = Path(os.environ.get('EXPORT_DIR', Path(__file__).resolve().parent / 'dist')).resolve()
class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)
    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache')
        super().end_headers()
    def do_GET(self):
        if self.path == '/guides' or self.path.startswith('/guides/') or self.path.startswith('/guides?'):
            suffix = self.path[len('/guides'):]
            self.send_response(301)
            self.send_header('Location', '/resources/' + suffix.lstrip('/'))
            self.end_headers()
        else:
            super().do_GET()
    def do_HEAD(self):
        if self.path == '/guides' or self.path.startswith('/guides/'):
            self.send_response(301)
            self.send_header('Location', '/resources/' + self.path[len('/guides'):].lstrip('/'))
            self.end_headers()
        else:
            super().do_HEAD()
    def log_message(self, *args):
        pass
if __name__ == '__main__':
    ThreadingHTTPServer(('127.0.0.1', int(os.environ.get('PORT', '3003'))), Handler).serve_forever()
