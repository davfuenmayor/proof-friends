"""Run with python3 test/uploads.py. All requests stay on loopback."""
from http.client import HTTPConnection
import json
import os
from pathlib import Path
from subprocess import Popen, run
from tempfile import TemporaryDirectory
from time import sleep
from urllib.parse import quote


def request(method, path, headers=None):
    conn = HTTPConnection("127.0.0.1", 8091, timeout=3)
    conn.request(method, path, headers=headers or {})
    response = conn.getresponse()
    result = response.status, response.read()
    conn.close()
    return result


def send(name, data=b"", batch="a" * 32, token=False, kind="Other", purpose=""):
    conn = HTTPConnection("127.0.0.1", 8091, timeout=3)
    headers = {"X-PF-Batch": batch, "X-PF-Name": quote(name)}
    if token:
        headers.update({"X-PF-Token": "1", "X-PF-Kind": quote(kind), "X-PF-Purpose": quote(purpose)})
    conn.request("POST", "/upload", data, headers)
    response = conn.getresponse()
    response.read()
    conn.close()
    return response.status


with TemporaryDirectory() as root:
    script = Path(__file__).resolve().parents[1] / "sprite/upload.py"
    user_home = Path(root) / "user"
    user_home.mkdir()
    env = dict(os.environ, XDG_CONFIG_HOME=root, HOME=str(user_home), PF_PROJECTS_DIR=root)
    server = Popen(["python3", script], cwd=root, env=env)

    def git(*args, cwd=root):
        return run(["git", *map(str, args)], cwd=cwd, env=env, check=True, capture_output=True)

    def sharing():
        return json.loads(request("GET", "/space-info")[1])["sharing"]

    def share(action, *paths):
        return run(["bash", str(script.parent / "share"), action, *paths], cwd=root, env=env,
                   check=True, capture_output=True)
    try:
        for _ in range(50):
            try:
                assert send("bad", batch="") == 400
                break
            except ConnectionRefusedError:
                sleep(.05)
        conn = HTTPConnection("127.0.0.1", 8091, timeout=3)
        conn.request("POST", "/upload", headers={"X-PF-Batch": "a" * 32,
                     "X-PF-Name": "big", "Content-Length": str(50 * 1024**2 + 1)})
        assert conn.getresponse().status == 413
        conn.close()
        assert send("../escape") == 400
        assert send("Proof.lean", batch="../escape") == 400
        home = Path(root) / "proof-friends"
        assert send("token", b"key", token=True) == 403
        assert request("GET", "/tokens")[0] == 404
        assert request("DELETE", "/tokens/aaaaaaaa", {"X-PF-Token": "1"})[0] == 404
        assert json.loads(request("GET", "/files")[1]) == []
        home.mkdir()
        (home / "space-context.json").write_text(json.dumps({"space": "logic-club", "host": "Chris", "members": ["Zoe", "Ada"], "about": "private"}))
        conn = HTTPConnection("127.0.0.1", 8091, timeout=3)
        conn.request("GET", "/space-info")
        response = conn.getresponse()
        assert response.status == 200 and json.loads(response.read()) == {"space": "logic-club", "host": "Chris", "members": ["Ada", "Zoe"], "sharing": {"state": "disabled"}}
        conn.close()
        # The guest sees a published snapshot, never private or unpublished files.
        remote = user_home / "projects.git"
        seed = Path(root) / "seed"
        seed.mkdir()
        git("init", "--bare", "--initial-branch=main", remote)
        git("init", "--initial-branch=main", cwd=seed)
        git("config", "user.name", "Test", cwd=seed)
        git("config", "user.email", "test@example.org", cwd=seed)
        (seed / "published.lean").write_text("published")
        git("add", ".", cwd=seed)
        git("commit", "-m", "first", cwd=seed)
        git("remote", "add", "origin", remote, cwd=seed)
        git("push", "-u", "origin", "main", cwd=seed)
        (home / "share").write_text(str(remote))
        assert sharing() == {"state": "not_synced"}
        share("get")
        assert sharing() == {"state": "ready", "files": ["published.lean"]}
        clone = Path(root) / "shared"
        (clone / "private.txt").write_text("private")
        (clone / "unpublished.txt").write_text("unpublished")
        git("add", "unpublished.txt", cwd=clone)
        git("commit", "-m", "not pushed", cwd=clone)
        share("get")
        assert sharing() == {"state": "ready", "files": ["published.lean"]}
        git("reset", "--hard", "origin/main", cwd=clone)
        (clone / "new.lean").write_text("new")
        share("publish", "new.lean")
        assert sharing() == {"state": "ready", "files": ["new.lean", "published.lean"]}
        (home / "share").write_text(str(Path(root) / "missing"))
        failed = run(["bash", str(script.parent / "share"), "get"], cwd=root, env=env, capture_output=True)
        assert failed.returncode != 0
        assert sharing() == {"state": "ready", "files": ["new.lean", "published.lean"]}
        (home / "share").write_text(str(remote))
        git("pull", "--ff-only", "origin", "main", cwd=seed)
        (seed / "elsewhere.lean").write_text("elsewhere")
        git("add", "elsewhere.lean", cwd=seed)
        git("commit", "-m", "elsewhere", cwd=seed)
        git("push", cwd=seed)
        assert sharing() == {"state": "ready", "files": ["new.lean", "published.lean"]}
        share("get")
        assert sharing() == {"state": "ready", "files": ["elsewhere.lean", "new.lean", "published.lean"]}
        git("update-ref", "-d", "refs/proof-friends/shared", cwd=clone)
        assert sharing() == {"state": "not_synced"}
        (home / "share").write_text("")
        assert sharing() == {"state": "disabled"}
        (home / "space").mkdir()
        (home / "space/manifest.json").write_text(json.dumps({"name": "restored-space", "host": "Chris", "secrets": "private", "sprites": {"guest-ada": {"person": "Ada", "key": "private"}, "guest-pending": {"person": "Pending", "pending": True}}}))
        conn = HTTPConnection("127.0.0.1", 8091, timeout=3)
        conn.request("GET", "/space-info")
        response = conn.getresponse()
        assert response.status == 200 and json.loads(response.read()) == {"space": "restored-space", "host": "Chris", "members": ["Ada"], "sharing": {"state": "disabled"}}
        conn.close()
        manifest = json.loads((home / "space/manifest.json").read_text())
        manifest["share"] = "enabled"
        (home / "space/manifest.json").write_text(json.dumps(manifest))
        assert sharing() == {"state": "ready", "files": ["elsewhere.lean", "new.lean", "published.lean"]}
        (home / "host.json").touch()
        assert send("token", token=True) == 400
        assert send("token", b"key", token=True, kind="Fly", purpose="Isabelle app") == 201
        status, body = request("GET", "/tokens")
        assert status == 200 and json.loads(body) == [{"id": "aaaaaaaa", "kind": "Fly", "purpose": "Isabelle app"}]
        assert b"key" not in body
        assert request("DELETE", "/tokens/aaaaaaaa")[0] == 404
        assert send("token", b"other", token=True) == 409
        assert (home / "inbox/aaaaaaaa.token").read_bytes() == b"key"
        assert not (Path(root) / "uploads").exists()
        data = bytes(range(256)) * 300
        assert send("π proof.thy", data) == 201
        assert send("π proof.thy") == 409
        assert send("Example.lean") == 201
        latest = Path(root) / "uploads/.latest"
        assert latest.read_text().strip() == "uploads/" + "a" * 32
        assert send("π proof.thy", batch="b" * 32) == 201
        assert send("Example.lean") == 409
        assert latest.read_text().strip() == "uploads/" + "b" * 32
        assert (Path(root) / "uploads" / ("a" * 32) / "π proof.thy").read_bytes() == data
        status, body = request("GET", "/files")
        assert status == 200
        files = json.loads(body)
        assert "uploads/" + "a" * 32 + "/π proof.thy" in files
        assert "uploads/" + "b" * 32 + "/π proof.thy" in files
        assert request("DELETE", "/tokens/aaaaaaaa", {"X-PF-Token": "1"})[0] == 204
        assert not (home / "inbox/aaaaaaaa.token").exists()
        assert not (home / "inbox/aaaaaaaa.json").exists()
        assert json.loads(request("GET", "/tokens")[1]) == []
        print("Upload and shared-file checks passed")
    finally:
        server.terminate()
        server.wait()
