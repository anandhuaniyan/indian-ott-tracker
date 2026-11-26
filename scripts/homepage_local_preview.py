"""Local-only built frontend and captured public responses; no production writes."""
import json
from pathlib import Path
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / 'output/homepage-regression-20261015'

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT / 'frontend/dist'), **kwargs)

    def do_GET(self):
        url = urlparse(self.path)
        if url.path.startswith('/api/'):
            if url.path == '/api/v1/home':
                language = parse_qs(url.query).get('language', ['all'])[0]
                data = json.loads((EVIDENCE / f'live-home-{language}.json').read_text(encoding='utf-8'))
                if language == 'all':
                    data['popular'] = data['trending'] = json.loads((EVIDENCE / 'corrected-popular.json').read_text(encoding='utf-8-sig'))
                self.send_response(200)
            elif url.path.endswith('/auth/me'):
                data = {'detail': 'Unauthenticated'}
                self.send_response(401)
            else:
                data = {'items': [], 'stats': {}, 'enabled': False}
                self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(data).encode())
            return
        if url.path.startswith('/media/'):
            file = (ROOT / url.path.lstrip('/')).resolve()
            if file.is_relative_to(ROOT / 'media') and file.is_file():
                self.send_response(200)
                self.send_header('Content-Type', 'image/jpeg')
                self.end_headers()
                self.wfile.write(file.read_bytes())
                return
        if not (ROOT / 'frontend/dist' / url.path.lstrip('/')).is_file():
            self.path = '/index.html'
        super().do_GET()

print('Local homepage regression preview: http://127.0.0.1:5297', flush=True)
ThreadingHTTPServer(('127.0.0.1', 5297), Handler).serve_forever()
