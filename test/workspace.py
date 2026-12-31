"""Loopback workspace ZIP round trips for both roles, using isolated homes."""
from contextlib import closing
from http.client import HTTPConnection
from io import BytesIO
from pathlib import Path
from subprocess import Popen
from tempfile import TemporaryDirectory
from time import sleep
from zipfile import ZipFile
import json
import os
import sqlite3

server = Path(__file__).resolve().parents[1] / "sprite/upload.py"


def call(data=None, headers=None):
    connection = HTTPConnection("127.0.0.1", 8091, timeout=5)
    connection.request("GET" if data is None else "POST", "/workspace.zip", body=data,
                       headers={"X-PF-Restore": "1"} if headers is None else headers)
    response = connection.getresponse()
    content = response.read()
    connection.close()
    return response.status, content


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def exercise(root, role, other=None):
    user = root / "user"
    config = user / ".config/proof-friends"
    projects = root / "projects"
    proof = projects / "λ/P.lean"
    write(proof, "proof")
    write(projects / ".git/HEAD", "commit")
    write(projects / "shared/Draft.livemd", "local edit")
    write(config / "browser-password", "login")
    write(user / ".ssh/worker", "secret-ssh")
    write(user / ".aws/credentials", "secret-aws")
    write(user / ".local/share/opencode/auth.json", "secret-api")
    write(user / ".config/opencode/AGENTS.md", "internal")
    (projects / "link").symlink_to(user / ".config")
    editor = user / ".local/share/code-server/User/settings.json"
    write(editor, json.dumps({"isabelle.home": "/previous", "vsrocq.path": "/missing",
                              "julia.environmentPath": "/old", "sagemath-for-vscode.sage.condaPath": "/missing",
                              "editor.fontSize": 17}))
    db = user / ".local/share/opencode/opencode.db"

    if role == "host":
        host = dict(id="old", org="lab", label="old-label")
        write(config / "host.json", json.dumps(host))
        space = dict(version=1, plan=dict(org="lab"), workers={}, sprites={}, sharing_installed=True)
        write(config / "space/manifest.json", json.dumps(space))
        write(config / "inbox/example.token", "AI key")
        write(config / "sprites.token", "admin")
        write(root / "downloads/ada.txt", "secret-invitation")
        write(config / "space/guest-ada/login", "secret-login")
        write(config / "space/guest-ada/chat.key", "secret-ai")
        write(config / "space/managed-lean.env", "secret-endpoint")
        write(config / "space/fly.token", "secret-fly")
        write(user / "projects.git/HEAD", "published")
    else:
        write(config / "space-context.json", '{"space":"lab"}')
        write(config / "destinations.json", "endpoint")
    proc = Popen(["python3", server], env=dict(os.environ, HOME=str(user),
                 XDG_CONFIG_HOME=str(user / ".config")), cwd=projects)
    try:
        for _ in range(60):
            try:
                assert call(b"", {})[0] == 403
                break
            except ConnectionRefusedError:
                sleep(.05)
        with closing(sqlite3.connect(db)) as chat:
            chat.execute("pragma journal_mode=wal")
            chat.execute("create table credential (value text)")
            chat.execute("insert into credential values ('secret-provider')")
            chat.execute("create table session_message (data text)")
            chat.execute("insert into session_message values ('example')")
            chat.commit()
            status, data = call()
            assert status == 200
            with ZipFile(BytesIO(data)) as archive:
                assert archive.read("projects/λ/P.lean") == b"proof"
                names = archive.namelist()
                assert not any(name.startswith(("credentials/", "invitations/", "projects/link"))
                               or "AGENTS.md" in name for name in names)
                assert not any(b"secret-" in archive.read(name) for name in names)
                if role == "host":
                    assert [n for n in names if n.startswith("space/")] == ["space/manifest.json"]
                    assert archive.read("shared.git/HEAD") == b"published"
                else:
                    assert "settings/destinations.json" not in names
            proof.write_text("changed")
            write(editor, '{"isabelle.home":"/here","hol4-mode.holdir":"/installed"}')
            chat.execute("update credential set value='current'")
            chat.execute("delete from session_message")
            chat.commit()
            write(config / "browser-password", "current")
            assert call(b"bad zip")[0] == 400
            if other:
                assert call(other)[0] == 400
            injected = BytesIO(data)
            with ZipFile(injected, "a") as archive:
                archive.writestr("space/fly.token" if role == "host" else "settings/destinations.json", "bad")
            assert call(injected.getvalue())[0] == 400
            unsafe = BytesIO(data)
            with ZipFile(unsafe, "a") as archive:
                archive.writestr("projects/../../escape", "bad")
            assert call(unsafe.getvalue())[0] == 400
            assert not (root / "escape").exists() and proof.read_text() == "changed"
            if role == "host":
                write(config / "host.json", json.dumps(dict(host, id="replacement")))
                write(config / "sprites.token", "replacement token")
                write(config / "inbox/example.token", "replacement key")
                write(config / "space/fly.token", "replacement token")
            else:
                write(config / "space-context.json", '{"space":"new"}')
                write(config / "destinations.json", "current endpoint")
            broken = BytesIO(data)
            with ZipFile(broken, "a") as archive:
                archive.writestr("projects/unrelated", "new")
            # A failure during installation must roll back earlier replacements.
            db.rename(db.with_suffix(".old"))
            db.mkdir()
            try:
                assert call(broken.getvalue())[0] == 400
                assert proof.read_text() == "changed" and not (projects / "unrelated").exists()
            finally:
                db.rmdir()
                db.with_suffix(".old").rename(db)
            assert call(data)[0] == 200
            assert proof.read_text() == "proof"
            assert (config / "browser-password").read_text() == "current"
            assert chat.execute("select value from credential").fetchone() == ("current",)
            assert chat.execute("select data from session_message").fetchone() == ("example",)
            if role == "host":
                assert (config / "sprites.token").read_text() == "replacement token"
                assert (config / "inbox/example.token").read_text() == "replacement key"
                assert (config / "space/fly.token").read_text() == "replacement token"
                assert json.loads((config / "space/manifest.json").read_text())["review"]
            else:
                assert json.loads(editor.read_text()) == {
                    "isabelle.home": "/here", "hol4-mode.holdir": "/installed", "editor.fontSize": 17}
                assert (config / "destinations.json").read_text() == "current endpoint"
                assert json.loads((config / "space-context.json").read_text())["space"] == "new"
            return data
    finally:
        proc.terminate()
        proc.wait()


with TemporaryDirectory() as tmp:
    guest = exercise(Path(tmp) / "guest", "guest")
    exercise(Path(tmp) / "host", "host", guest)
    print("Guest and host workspace ZIP checks passed")
