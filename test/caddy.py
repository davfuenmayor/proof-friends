"""Check browser authentication and Livebook Smart Cell asset routing."""
import base64
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import socket
import subprocess
import tempfile
import threading
import time
import urllib.error
import urllib.request


class Livebook(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', 'https://livebookusercontent.com')
        self.end_headers()
        self.wfile.write(self.path.encode())

    def log_message(self, *_):
        pass


def fetch(url, auth=False):
    headers = {'Origin': 'https://livebookusercontent.com'}
    if auth:
        headers['Authorization'] = 'Basic ' + base64.b64encode(b'friend:password').decode()
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=2) as response:
            return response.status, response.headers, response.read()
    except urllib.error.HTTPError as error:
        return error.code, error.headers, error.read()


upstream = ThreadingHTTPServer(('127.0.0.1', 0), Livebook)
threading.Thread(target=upstream.serve_forever, daemon=True).start()
hash_value = subprocess.check_output(['caddy', 'hash-password', '--plaintext', 'password'], text=True).strip()
with socket.socket() as sock:
    sock.bind(('127.0.0.1', 0))
    port = sock.getsockname()[1]
base = f'http://127.0.0.1:{port}'
assets = ['/livebook/public/sessions/abc123/assets/hash456/cell.js',
          '/livebook/public/sessions/node/abc123/assets/hash456/cell.js']
template = Path('sprite/Caddyfile').read_text()
with tempfile.TemporaryDirectory() as tmp:
    config = Path(tmp) / 'Caddyfile'
    for role in ('guest', 'host'):
        source = template.replace(f'  #{role} ', '  ')
        source = source.replace(':8080 {', f'http://127.0.0.1:{port} {{')
        source = source.replace('127.0.0.1:4098', f'127.0.0.1:{upstream.server_port}')
        source = source.replace('BROWSER_USERNAME', 'friend').replace('BROWSER_PASSWORD_HASH', hash_value)
        config.write_text(source)
        process = subprocess.Popen(['caddy', 'run', '--config', str(config), '--adapter', 'caddyfile'],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        try:
            for _ in range(100):
                if process.poll() is not None:
                    raise RuntimeError(process.stderr.read().decode())
                try:
                    fetch(base + '/')
                    break
                except urllib.error.URLError:
                    time.sleep(.05)
            else:
                raise RuntimeError('Caddy did not start')
            for path in ('/', '/editor/', '/livebook/', '/pf-livebook', '/view/uploads/test.pdf',
                         '/livebook/public/sessions/abc123',
                         '/livebook/public/sessions/abc123/assets',
                         '/livebook/public/sessions/abc123/not-assets/hash456/cell.js'):
                result = fetch(base + path)
                assert result[0] == 401, (role, path, result)
            for asset in assets:
                status, headers, body = fetch(base + asset)
                if role == 'guest':
                    assert status == 200 and body == asset.removeprefix('/livebook').encode()
                    assert headers['Access-Control-Allow-Origin'] == 'https://livebookusercontent.com'
                else:
                    assert status == 401
            if role == 'guest':
                assert fetch(base + '/livebook/', auth=True)[0] == 200
        finally:
            process.terminate()
            process.wait(timeout=5)
upstream.shutdown()
print('Caddy authentication and Livebook assets passed')
