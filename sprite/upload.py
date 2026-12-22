"""Receive browser uploads behind the workstation's authenticated Caddy route."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import os
import re
from tempfile import NamedTemporaryFile
from urllib.parse import unquote

LIMIT = 50 * 1024 * 1024


class Upload(BaseHTTPRequestHandler):
    def do_POST(self):
        # A custom header requires cross-origin callers to pass a preflight.
        batch = self.headers.get("X-PF-Batch", "")
        name = unquote(self.headers.get("X-PF-Name", ""))
        if (self.path != "/upload" or not re.fullmatch(r"[a-f0-9]{32}", batch)
                or name in ("", ".", "..") or len(name.encode()) > 255
                or re.search(r"[/\\\x00-\x1f\x7f]", name)):
            return self.send_error(400)
        size = self.headers.get("Content-Length", "")
        if not re.fullmatch(r"[0-9]{1,16}", size):
            return self.send_error(411)
        left = int(size)
        if left > LIMIT:
            return self.send_error(413)

        folder = Path("uploads") / batch
        if self.headers.get("X-PF-Token"):
            home = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "proof-friends"
            if not (home / "host.json").is_file():
                return self.send_error(403)
            if not 0 < left <= 16384:
                return self.send_error(400)
            folder = home / "inbox"
            name = batch[:8] + ".token"
        try:
            folder.mkdir(parents=True, exist_ok=True)
            if folder.resolve() != folder.absolute():
                return self.send_error(400)
            with NamedTemporaryFile(dir=folder) as temp:
                while left:
                    chunk = self.rfile.read(min(left, 65536))
                    if not chunk:
                        return self.send_error(400)
                    temp.write(chunk)
                    left -= len(chunk)
                temp.flush()
                (folder / name).hardlink_to(temp.name)
            if not self.headers.get("X-PF-Token"):
                with NamedTemporaryFile(dir=folder.parent, delete=False) as latest:
                    latest.write((str(folder) + "\n").encode())
                os.replace(latest.name, folder.parent / ".latest")
        except FileExistsError:
            return self.send_error(409)
        except OSError:
            return self.send_error(500)
        self.send_response(201)
        self.end_headers()


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8091), Upload).serve_forever()
