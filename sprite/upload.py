"""Handle workspace requests behind the authenticated Caddy route."""

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import fcntl
import sqlite3
import zipfile
import workspace
import json
import shutil
import os
import re
import subprocess
from threading import Lock, Thread
from socket import create_connection
from tempfile import NamedTemporaryFile, TemporaryDirectory, TemporaryFile
from urllib.parse import quote, unquote

LIMIT = 50 * 1024 * 1024
VIEW_TYPES = {
    ".pdf": "application/pdf", ".djvu": "image/vnd.djvu", ".djv": "image/vnd.djvu",
    ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
    ".gif": "image/gif", ".webp": "image/webp", ".avif": "image/avif",
    ".mp3": "audio/mpeg", ".wav": "audio/wav", ".mp4": "video/mp4",
    ".webm": "video/webm", ".ogg": "audio/ogg",
    ".epub": "application/epub+zip", ".doc": "application/msword",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".odt": "application/vnd.oasis.opendocument.text", ".xls": "application/vnd.ms-excel",
    ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    ".ppt": "application/vnd.ms-powerpoint",
    ".pptx": "application/vnd.openxmlformats-officedocument.presentationml.presentation",
}
imports = Lock()
sync = Lock()
livebook_lock = Lock()
home = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config")) / "proof-friends"


def run_livebook():
    try:
        with (home / "livebook.log").open("w") as log:
            subprocess.run(["pf-service", "livebook"], stdin=subprocess.DEVNULL,
                           stdout=log, stderr=subprocess.STDOUT)
    finally:
        livebook_lock.release()


def livebook_state(start=False):
    try:
        with create_connection(("127.0.0.1", 4098), timeout=1):
            return "ready"
    except OSError:
        if start and livebook_lock.acquire(blocking=False):
            Thread(target=run_livebook, daemon=True).start()
        return "starting" if livebook_lock.locked() else "stopped"


def import_file(temp, folder, name, batch):
    with imports:
        home.mkdir(parents=True, exist_ok=True)
        original = folder / name
        target = original
        number = 1
        while True:
            try:
                target.hardlink_to(temp.name)
                break
            except FileExistsError:
                number += 1
                target = original.with_name(f"{original.stem} ({number}){original.suffix}")

        latest = home / "latest-import.json"
        try:
            previous = json.loads(latest.read_text()) if not latest.is_symlink() else None
        except (OSError, ValueError):
            previous = None
        files = previous["files"] if isinstance(previous, dict) and previous.get("batch") == batch else []
        with NamedTemporaryFile(dir=home, delete=False, mode="w") as marker:
            json.dump({"batch": batch, "files": [*files, str(target)]}, marker, ensure_ascii=False)
        os.replace(marker.name, latest)
        return target.name


def shared_files(manifest, *, overview=False):
    if manifest is not None:
        if not manifest.get("share"):
            return {"state": "ready", "files": []}
        repo, ref = Path.home() / "projects.git", "HEAD"
    else:
        try:
            if not (home / "share").read_text().strip():
                return {"state": "unavailable"}
        except OSError:
            return {"state": "unavailable"}
        repo, ref = Path("shared/.git"), "refs/proof-friends/shared"
        if not repo.is_dir():
            return {"state": "not_synced"}

    try:
        if manifest is None:
            present = subprocess.run(["git", f"--git-dir={repo}", "show-ref", "--verify", "--quiet", ref],
                                     timeout=5)
            if present.returncode == 1:
                return {"state": "not_synced"}
            present.check_returncode()
        result = subprocess.run(["git", f"--git-dir={repo}", "ls-tree", "-rz", "--name-only", ref],
                                capture_output=True, check=True, timeout=5)
        files = [name.decode("utf-8", errors="replace") for name in result.stdout.split(b"\0") if name]
        details = {"state": "ready", "files": files}
        if not overview:
            return details

        changed = set()
        if manifest is None:
            diff = subprocess.run(["git", "-C", "shared", "diff", "--no-renames", "--name-only", "-z", ref, "--"],
                                  capture_output=True, check=True, timeout=5)
            changed = set(diff.stdout.split(b"\0"))

        # Only the top level travels to Space. Counts refer to the published tree.
        folders = {}
        top = []
        for path in files:
            name, slash, _ = path.partition("/")
            if slash:
                folder = folders.setdefault(name, {"count": 0, "edited": 0})
                folder["count"] += 1
                folder["edited"] += path.encode() in changed
            else:
                top.append(name)
        details["files"] = top
        if folders:
            details["folders"] = folders
        edited = [f for f in top if f.encode() in changed]
        if edited:
            details["edited"] = edited
            details["removed"] = [f for f in edited if not (Path("shared") / f).is_file()]
        return details
    except (OSError, subprocess.SubprocessError):
        return {"state": "unavailable"}


def share_files(data):
    names, action = data.get("names"), data.get("action")
    if (action not in ("copy", "keep", "replace", "publish")
            or not isinstance(names, list) or not names
            or any(not isinstance(n, str) or not n or n.startswith(".") or len(n.encode()) > 255
                   or re.search(r"[/\\\x00-\x1f\x7f]", n) for n in names)
            or len(set(names)) != len(names)):
        raise ValueError

    def run(*cmd):
        return subprocess.run(cmd, check=True, capture_output=True, timeout=60).stdout

    shared = Path("shared")
    if shared.is_symlink() or Path("uploads").is_symlink():
        raise ValueError
    if action == "publish":
        if len(names) != 1 or names[0] not in shared_files(None, overview=True).get("edited", []):
            raise ValueError
        file = shared / names[0]
        if not file.is_file() or file.is_symlink():
            raise ValueError
        run("pf-share", "get")
        run("pf-share", "publish", *names)
        return {"published": names}

    sources = [Path("uploads") / n for n in names]
    if any(p.is_symlink() or not p.is_file() for p in sources):
        raise ValueError
    run("pf-share", "get")
    revision = run("git", "-C", shared, "rev-parse", "HEAD").decode().strip()
    if revision != run("git", "-C", shared, "rev-parse", "refs/proof-friends/shared").decode().strip():
        return {"error": "Ask your assistant to review unpublished commits before sharing."}

    snapshot = shared_files(None, overview=True)
    if snapshot["state"] != "ready":
        raise OSError
    published = set(snapshot["files"])
    occupied = published | {p.name for p in shared.iterdir()}
    conflicts = [n for n in names if n in occupied]
    if conflicts:
        replaceable = all(n in published and n not in snapshot.get("edited", [])
                          and (shared / n).is_file() and not (shared / n).is_symlink()
                          for n in conflicts)
        if replaceable:
            # Staged edits can differ even when the working file looks unchanged.
            replaceable = not run("git", "--literal-pathspecs", "-C", shared, "status",
                                  "--porcelain", "--", *conflicts)
        if action == "copy" or (action == "replace" and
                               (not replaceable or data.get("revision") != revision)):
            return {"conflicts": conflicts, "replaceable": replaceable, "revision": revision}

    targets = []
    for src in sources:
        name = src.name
        if action == "keep" and name in occupied:
            number = 2
            while name in occupied or name in names:
                name = f"{src.stem} ({number}){src.suffix}"
                number += 1
        occupied.add(name)
        targets.append(name)
    with TemporaryDirectory(dir=shared) as staging:
        for src, name in zip(sources, targets):
            shutil.copyfile(src, Path(staging) / name)
        for name in targets:
            if action == "replace" and name in conflicts:
                os.replace(Path(staging) / name, shared / name)
            else:
                os.link(Path(staging) / name, shared / name)
    run("pf-share", "publish", *targets)
    return {"published": targets}


def read_json(path, default=None):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return default


def host_details(manifest):
    missing = read_json(home / "missing.json", [])
    guests = []
    for key, row in manifest.get("sprites", {}).items():
        if key.startswith("guest-"):
            state = "unavailable" if key in missing else "pending" if row.get("pending") else "configured"
            guests.append(dict(name=row["person"], login=key[6:], state=state))
    provers = []
    for engine, spec in manifest.get("plan", {}).get("workers", {}).items():
        ready = (home / "space" / f"managed-{engine}.env").is_file()
        state = "configured" if ready else "unavailable"
        if engine in missing:
            state = "unavailable"
        elif manifest["workers"][engine]["state"] in ("new", "creating"):
            state = "pending"
        provers.append(dict(engine=engine, provider=spec["provider"], version=spec.get("version"), state=state))
    provers.extend(dict(row, state="configured") for row in manifest.get("external", []))
    progress = None
    try:
        with (home / "space.lock").open() as lock:
            fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
    except BlockingIOError:
        progress = read_json(home / "progress.json", "Updating the space…")
    except FileNotFoundError:
        pass
    return dict(guests=guests, provers=provers, progress=progress)


def guest_details(context):
    entries = read_json(home / "destinations.json")
    # Explicitly select display fields. Credentials and private notes stay off the page.
    provers = [{key: d.get(key) for key in ("engine", "provider", "version", "name")}
               for d in entries if isinstance(d, dict) and d.get("engine") in ("lean", "isabelle")
               and d.get("url") and d.get("secret")] if isinstance(entries, list) else None
    return dict(guest=context.get("guest"), provers=provers)


def download(path, published):
    file = Path(path)
    if file.is_absolute() or ".." in file.parts or len(file.parts) < 2:
        raise ValueError
    if file.parts[0] == "shared":
        manifest = read_json(home / "space/manifest.json")
        name = str(file.relative_to("shared"))
        if name not in shared_files(manifest).get("files", []):
            raise ValueError
        if published or manifest is not None:
            repo, ref = (Path.home() / "projects.git", "HEAD") if manifest is not None else (
                Path("shared/.git"), "refs/proof-friends/shared")
            output = TemporaryFile()
            try:
                subprocess.run(["git", f"--git-dir={repo}", "cat-file", "blob", f"{ref}:{name}"],
                               stdout=output, stderr=subprocess.DEVNULL, check=True, timeout=30)
                output.seek(0)
                return output
            except Exception:
                output.close()
                raise
    elif file.parts[0] != "uploads" or len(file.parts) != 2:
        raise ValueError
    if file.resolve() != file.absolute() or not file.is_file():
        raise ValueError
    return file.open("rb")


class Upload(BaseHTTPRequestHandler):
    def receive(self, stream, left):
        while left:
            chunk = self.rfile.read(min(left, 65536))
            if not chunk:
                return False
            stream.write(chunk)
            left -= len(chunk)
        return True

    def workspace(self, restore=False):
        try:
            with TemporaryFile() as stream, (home / "space.lock").open("a") as lock:
                if restore:
                    if self.headers.get("X-PF-Restore") != "1":
                        return self.send_error(403)
                    left = int(self.headers.get("Content-Length", "0"))
                    if left <= 0:
                        return self.send_error(411)
                    if not self.receive(stream, left):
                        return self.send_error(400)
                    stream.seek(0)
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
                with imports, sync:
                    if restore:
                        return self.reply(workspace.restore(home, stream))
                    workspace.download(home, stream)
                fcntl.flock(lock, fcntl.LOCK_UN)
                role = "host" if (home / "host.json").exists() else "guest"
                self.send_response(200)
                self.send_header("Content-Type", "application/zip")
                self.send_header("Content-Disposition", f'attachment; filename="{role}-workspace.zip"')
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(stream.tell()))
                self.end_headers()
                stream.seek(0)
                shutil.copyfileobj(stream, self.wfile)
        except BlockingIOError:
            self.reply("Workspace busy. Retry when setup finishes.", 409)
        except (BrokenPipeError, ConnectionResetError):
            return
        except (ValueError, KeyError, TypeError, AttributeError, RuntimeError,
                zipfile.BadZipFile, sqlite3.Error, OSError) as exc:
            self.reply(str(exc) if type(exc) is ValueError else "Could not read the workspace. Check the ZIP and free space.", 400)

    def do_GET(self):
        if self.path == "/workspace.zip":
            return self.workspace()
        if self.path.startswith(("/download/", "/view/", "/published/")):
            path = unquote(self.path.split("/", 2)[2])
            viewing = self.path.startswith("/view/")
            content_type = VIEW_TYPES.get(Path(path).suffix.lower()) if viewing else "application/octet-stream"
            if not content_type:
                return self.send_error(404)
            try:
                stream = download(path, self.path.startswith("/published/"))
            except (ValueError, OSError, subprocess.SubprocessError):
                return self.send_error(404)
            with stream:
                self.send_response(200)
                self.send_header("Content-Type", content_type)
                self.send_header("Content-Disposition", ("inline" if viewing else "attachment") + "; filename*=UTF-8''" + quote(Path(path).name))
                self.send_header("X-Content-Type-Options", "nosniff")
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(os.fstat(stream.fileno()).st_size))
                self.end_headers()
                shutil.copyfileobj(stream, self.wfile)
            return
        if self.path == "/pf-livebook" and not (home / "host.json").exists():
            data = livebook_state()
        elif self.path in ("/space-info", "/space-info?summary"):
            manifest = home / "space/manifest.json"
            context = manifest if manifest.is_file() else home / "space-context.json"
            try:
                data = json.loads(context.read_text())
                name = data["name" if context == manifest else "space"]
                if not isinstance(name, str) or not name:
                    raise ValueError("Missing space name")
                host = data.get("host", "")
                if context == manifest:
                    members = [row.get("person") for key, row in data.get("sprites", {}).items()
                               if key.startswith("guest-") and not row.get("pending")]
                else:
                    members = data.get("members", [])
                if not isinstance(host, str) or not isinstance(members, list) or not all(isinstance(x, str) for x in members):
                    raise ValueError("Invalid space information")
                admin = data if context == manifest else None
                data = {"space": name, "host": host, "members": sorted(members, key=str.casefold),
                        **(host_details(admin) if admin is not None else guest_details(data))}
                if self.path == "/space-info":
                    data["sharing"] = shared_files(admin, overview=True)
            except (OSError, ValueError, KeyError, TypeError):
                return self.send_error(503, "Space name unavailable")
        elif self.path == "/files":
            uploads = Path("uploads")
            data = sorted(str(file) for file in uploads.glob("*")
                          if file.is_file() and not file.is_symlink())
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
        self.reply(data)

    def reply(self, data, status=200):
        body = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_DELETE(self):
        match = re.fullmatch(r"/tokens/([a-f0-9]{8})", self.path)
        if not match or not (home / "host.json").is_file() or self.headers.get("X-PF-Token") != "1":
            return self.send_error(404)
        token = home / "inbox" / (match[1] + ".token")
        token.unlink(missing_ok=True)
        token.with_suffix(".json").unlink(missing_ok=True)
        self.send_response(204)
        self.end_headers()

    def do_POST(self):
        if self.path == "/workspace.zip":
            return self.workspace(restore=True)
        if self.path == "/pf-livebook":
            if (home / "host.json").exists() or self.headers.get("X-PF-Start") != "1":
                return self.send_error(403)
            name = self.headers.get("X-PF-Example")
            if name:
                if not re.fullmatch(r"[a-z]+\.livemd", name):
                    return self.send_error(400)
                dest = Path("examples/logic") / name
                if dest.resolve() != dest.absolute():
                    return self.send_error(400)
                try:
                    source = Path.home() / ".local/lib/proof-friends" / dest
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    with NamedTemporaryFile(dir=dest.parent) as tmp:
                        tmp.write(source.read_bytes())
                        tmp.flush()
                        os.link(tmp.name, dest)
                except FileExistsError:
                    pass
                except OSError:
                    return self.send_error(503)
            return self.reply(livebook_state(start=True))
        if self.path in ("/refresh-shared", "/share"):
            refresh = self.path == "/refresh-shared"
            header = "X-PF-Refresh" if refresh else "X-PF-Share"
            if (home / "host.json").exists() or self.headers.get(header) != "1":
                return self.send_error(403)
            if not sync.acquire(blocking=False):
                return self.reply({"error": "Sharing is busy. Try again shortly."}, 409)
            try:
                if not refresh:
                    size = int(self.headers.get("Content-Length", "0"))
                    if not 0 < size <= 65536:
                        raise ValueError
                    data = json.loads(self.rfile.read(size))
                    if not isinstance(data, dict):
                        raise ValueError
                    result = share_files(data)
                    return self.reply(result, 200 if "published" in result else 409)
                subprocess.run(["pf-share", "get"], capture_output=True, check=True, timeout=60)
            except ValueError:
                return self.reply({"error": "Select an existing, non-hidden file and try again."}, 400)
            except (OSError, subprocess.SubprocessError):
                return self.reply({"error": "Couldn’t confirm sharing. Check Space or ask your assistant to review the changes."}, 503)
            finally:
                sync.release()
            self.send_response(204)
            self.end_headers()
            return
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

        folder = Path("uploads")
        if self.headers.get("X-PF-Token"):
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
            with TemporaryDirectory(dir=folder) as staging, NamedTemporaryFile(dir=staging) as temp:
                if self.headers.get("X-PF-Token") and kind == "SSH key":
                    raw = self.rfile.read(left)
                    key = raw.replace(b"\r\n", b"\n").strip()
                    if len(raw) != left or not key or b"\n" not in key:
                        return self.send_error(400)
                    temp.write(key + b"\n")
                    left = 0
                if not self.receive(temp, left):
                    return self.send_error(400)
                temp.flush()
                if self.headers.get("X-PF-Token"):
                    (folder / name).hardlink_to(temp.name)
                else:
                    name = import_file(temp, folder, name, batch)
            if self.headers.get("X-PF-Token"):
                try:
                    (folder / name).with_suffix(".json").write_text(json.dumps({"kind": kind, "purpose": purpose}))
                except OSError:
                    (folder / name).unlink(missing_ok=True)
                    raise
        except FileExistsError:
            return self.send_error(409)
        except OSError:
            return self.send_error(500)
        self.reply(name, 201)


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8091), Upload).serve_forever()
