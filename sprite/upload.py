"""Receive browser uploads behind the workstation's authenticated Caddy route."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import os
import re
from tempfile import NamedTemporaryFile
from urllib.parse import unquote

LIMIT = 50 * 1024 * 1024


class Upload(BaseHTTPRequestHandler):
    def do_GET(self):
        home = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "proof-friends"
        if self.path == "/space-info":
            manifest = home / "space/manifest.json"
            context = manifest if manifest.is_file() else home / "space-context.json"
            try:
                data = json.loads(context.read_text())
                name = data["name" if context == manifest else "space"]
                if not isinstance(name, str) or not name:
                    raise ValueError("Missing space name")
                data = {"space": name}
            except (OSError, ValueError, KeyError, TypeError):
                return self.send_error(503, "Space name unavailable")
        elif self.path == "/files":
            uploads = Path("uploads")
            data = [str(file) for batch in sorted(uploads.glob("[a-f0-9]" * 32), reverse=True)
                    if batch.is_dir() and not batch.is_symlink()
                    for file in sorted(batch.iterdir()) if file.is_file() and not file.is_symlink()]
        elif self.path == "/tokens" and (home / "host.json").is_file():
            data = []
            for token in sorted((home / "inbox").glob("*.token")):
                if not re.fullmatch(r"[a-f0-9]{8}\.token", token.name) or token.is_symlink():
                    continue
                try:
                    info = json.loads(token.with_suffix(".json").read_text())
                    if not isinstance(info, dict):
                        info = {}
                except (OSError, ValueError):
                    info = {}
                data.append({"id": token.stem, "kind": info.get("kind", "Other"),
                             "purpose": info.get("purpose", "")})
        else:
            return self.send_error(404)
        body = json.dumps(data).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_DELETE(self):
        home = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "proof-friends"
        match = re.fullmatch(r"/tokens/([a-f0-9]{8})", self.path)
        if not match or not (home / "host.json").is_file() or self.headers.get("X-PF-Token") != "1":
            return self.send_error(404)
        token = home / "inbox" / (match[1] + ".token")
        token.unlink(missing_ok=True)
        token.with_suffix(".json").unlink(missing_ok=True)
        self.send_response(204)
        self.end_headers()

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
            kind = unquote(self.headers.get("X-PF-Kind", "Other"))
            purpose = unquote(self.headers.get("X-PF-Purpose", ""))
            if (len(kind) > 80 or len(purpose) > 200 or
                    re.search(r"[\x00-\x1f\x7f]", kind + purpose)):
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
            if self.headers.get("X-PF-Token"):
                try:
                    (folder / name).with_suffix(".json").write_text(json.dumps({"kind": kind, "purpose": purpose}))
                except OSError:
                    (folder / name).unlink(missing_ok=True)
                    raise
            else:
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
