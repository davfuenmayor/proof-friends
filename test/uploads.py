"""Run with python3 test/uploads.py. All requests stay on loopback."""
from http.client import HTTPConnection
import fcntl
import json
import os
from pathlib import Path
from subprocess import Popen, run
from tempfile import TemporaryDirectory
from time import sleep
from urllib.parse import quote


def request(method, path, headers=None, body=None):
    conn = HTTPConnection("127.0.0.1", 8091, timeout=3)
    conn.request(method, path, body=body, headers=headers or {})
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
    (user_home / "pf-share").symlink_to(script.parent / "share")
    (user_home / "pf-service").symlink_to("/bin/true")
    examples = user_home / ".local/lib/proof-friends/examples"
    examples.mkdir(parents=True)
    (examples / "logic").symlink_to(script.parents[1] / "examples/logic")
    env["PATH"] = str(user_home) + ":" + env["PATH"]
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
        home.mkdir()
        assert request("GET", "/pf-livebook") == (200, b'"stopped"')
        assert request("POST", "/pf-livebook")[0] == 403
        def open_example(name):
            return request("POST", "/pf-livebook", {"X-PF-Start": "1", "X-PF-Example": name})[0]
        assert open_example("../groups.livemd") == 400
        for name in ("datalog.livemd", "prolog.livemd", "groups.livemd"):
            assert open_example(name) == 200
            copy = Path(root) / "examples/logic" / name
            assert copy.read_bytes() == (examples / "logic" / name).read_bytes()
        copy = Path(root) / "examples/logic/groups.livemd"
        copy.write_text("# My edits")
        assert open_example("groups.livemd") == 200
        assert copy.read_text() == "# My edits"
        assert send("token", b"key", token=True) == 403
        assert request("GET", "/tokens")[0] == 404
        assert request("DELETE", "/tokens/aaaaaaaa", {"X-PF-Token": "1"})[0] == 404
        assert json.loads(request("GET", "/files")[1]) == []
        (home / "destinations.json").write_text(json.dumps([dict(engine="lean", version="4.26.0",
            name="lab", provider="fly", url="https://private.example", secret="private-key")]))
        (home / "space-context.json").write_text(json.dumps({"space": "logic-club", "guest": "Ada", "host": "Chris", "members": ["Zoe", "Ada"], "about": "private"}))
        conn = HTTPConnection("127.0.0.1", 8091, timeout=3)
        conn.request("GET", "/space-info")
        response = conn.getresponse()
        assert response.status == 200 and json.loads(response.read()) == {
            "space": "logic-club", "host": "Chris", "guest": "Ada", "members": ["Ada", "Zoe"],
            "sharing": {"state": "unavailable"},
            "provers": [dict(engine="lean", version="4.26.0", name="lab", provider="fly")]}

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
        assert "sharing" not in json.loads(request("GET", "/space-info?summary")[1])
        assert sharing() == {"state": "not_synced"}
        refresh = {"X-PF-Refresh": "1"}
        assert request("POST", "/refresh-shared")[0] == 403
        assert request("POST", "/refresh-shared", refresh)[0] == 204
        assert sharing() == {"state": "ready", "files": ["published.lean"]}
        clone = Path(root) / "shared"
        (clone / "private.txt").write_text("private")
        (clone / "unpublished.txt").write_text("unpublished")
        assert request("GET", "/download/shared/private.txt")[0] == 404
        assert request("GET", "/download/shared/.git/config")[0] == 404
        git("add", "unpublished.txt", cwd=clone)
        git("commit", "-m", "not pushed", cwd=clone)
        share("get")
        assert sharing() == {"state": "ready", "files": ["published.lean"]}
        git("reset", "--hard", "origin/main", cwd=clone)
        (clone / "new.lean").write_text("new")
        record = clone / ".pf/checks/report.json"
        record.parent.mkdir(parents=True)
        record.write_text("private proof history")
        (clone / "private.txt").unlink()
        share("publish", ".")
        assert record.is_file()
        assert git("ls-tree", "-r", "--name-only", "main", cwd=remote).stdout.splitlines() == [
            b"new.lean", b"published.lean"]
        assert sharing() == {"state": "ready", "files": ["new.lean", "published.lean"]}
        (home / "share").write_text(str(Path(root) / "missing"))
        failed = run(["bash", str(script.parent / "share"), "get"], cwd=root, env=env, capture_output=True)
        assert failed.returncode != 0
        assert sharing() == {"state": "ready", "files": ["new.lean", "published.lean"]}
        (home / "share").write_text(str(remote))
        git("pull", "--ff-only", "origin", "main", cwd=seed)
        (seed / "elsewhere.lean").write_text("elsewhere")
        (seed / "published.lean").write_text("remote change")
        git("add", "elsewhere.lean", "published.lean", cwd=seed)
        git("commit", "-m", "elsewhere", cwd=seed)
        git("push", cwd=seed)
        (clone / "published.lean").write_text("my edits")
        assert request("POST", "/refresh-shared", refresh)[0] == 503
        assert sharing()["edited"] == ["published.lean"]
        assert request("GET", "/download/shared/published.lean") == (200, b"my edits")
        assert request("GET", "/published/shared/published.lean") == (200, b"published")
        assert (clone / "published.lean").read_text() == "my edits"
        git("restore", "published.lean", cwd=clone)
        assert sharing() == {"state": "ready", "files": ["new.lean", "published.lean"]}
        share("get")
        assert sharing() == {"state": "ready", "files": ["elsewhere.lean", "new.lean", "published.lean"]}
        project = clone / "Foundations"
        (project / "Lemmas").mkdir(parents=True)
        (project / "ROOT").write_text("root")
        (project / "Lemmas/A.thy").write_text("published")
        (project / "Lemmas/B.thy").write_text("other")
        share("publish", "Foundations")
        (project / "Lemmas/A.thy").write_text("local")
        (project / "Lemmas/B.thy").unlink()
        (project / "unpublished.txt").write_text("private")
        assert sharing() == {"state": "ready", "files": ["elsewhere.lean", "new.lean", "published.lean"],
                             "folders": {"Foundations": {"count": 3, "edited": 2}}}
        assert request("GET", "/download/shared/Foundations/Lemmas/A.thy") == (200, b"local")
        assert request("GET", "/published/shared/Foundations/Lemmas/A.thy") == (200, b"published")
        assert request("GET", "/download/shared/Foundations/unpublished.txt")[0] == 404
        git("update-ref", "-d", "refs/proof-friends/shared", cwd=clone)
        assert sharing() == {"state": "not_synced"}
        (home / "share").write_text("")
        assert sharing() == {"state": "unavailable"}
        (home / "space").mkdir()
        (home / "space/manifest.json").write_text(json.dumps({"name": "restored-space", "host": "Chris", "secrets": "private", "sprites": {"guest-ada": {"person": "Ada", "key": "private"}, "guest-pending": {"person": "Pending", "pending": True}}}))
        conn = HTTPConnection("127.0.0.1", 8091, timeout=3)
        conn.request("GET", "/space-info")
        response = conn.getresponse()
        assert response.status == 200 and json.loads(response.read()) == {
            "space": "restored-space", "host": "Chris", "members": ["Ada"],
            "sharing": {"state": "ready", "files": []}, "provers": [], "progress": None,
            "guests": [dict(name="Ada", login="ada", state="configured"),
                       dict(name="Pending", login="pending", state="pending")]}
        conn.close()
        manifest = json.loads((home / "space/manifest.json").read_text())
        manifest.update(share="enabled", workers={"lean": {"state": "created"}},
                        plan={"workers": {"lean": {"provider": "fly", "version": "4.26.0", "token": "private"}}})
        (home / "space/manifest.json").write_text(json.dumps(manifest))
        assert sharing() == {"state": "ready", "files": ["elsewhere.lean", "new.lean", "published.lean"],
                             "folders": {"Foundations": {"count": 3, "edited": 0}}}
        assert request("GET", "/download/shared/published.lean") == (200, b"remote change")
        (home / "host.json").touch()
        assert request("POST", "/pf-livebook", {"X-PF-Start": "1"})[0] == 403
        assert request("POST", "/refresh-shared", refresh)[0] == 403
        with (home / "space.lock").open("w") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            (home / "progress.json").write_text(json.dumps("Preparing Lean…"))
            info = json.loads(request("GET", "/space-info")[1])
            assert info["progress"] == "Preparing Lean…"
            assert info["provers"] == [dict(engine="lean", provider="fly", state="unavailable", version="4.26.0")]
        (home / "space/managed-lean.env").write_text("secret")
        info = json.loads(request("GET", "/space-info")[1])
        assert info["progress"] is None and info["provers"][0]["state"] == "configured"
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
        assert send("Example.lean") == 201
        latest = home / "latest-import.json"
        assert sorted(f.name for f in (Path(root) / "uploads").iterdir()) == ["Example.lean", "π proof.thy"]
        assert json.loads(latest.read_text())["files"] == ["uploads/π proof.thy", "uploads/Example.lean"]
        assert send("π proof.thy", b"second", batch="b" * 32) == 201
        assert json.loads(latest.read_text())["files"] == ["uploads/π proof (2).thy"]
        assert (Path(root) / "uploads/π proof.thy").read_bytes() == data
        assert (Path(root) / "uploads/π proof (2).thy").read_bytes() == b"second"
        status, body = request("GET", "/files")
        assert status == 200
        assert json.loads(body) == ["uploads/Example.lean", "uploads/π proof (2).thy", "uploads/π proof.thy"]
        assert request("DELETE", "/tokens/aaaaaaaa", {"X-PF-Token": "1"})[0] == 204
        assert not (home / "inbox/aaaaaaaa.token").exists()
        assert not (home / "inbox/aaaaaaaa.json").exists()
        assert json.loads(request("GET", "/tokens")[1]) == []
        assert request("GET", "/download/uploads/" + quote("π proof.thy")) == (200, data)
        assert send("paper.pdf", b"%PDF-test") == 201
        assert send("notes.djvu", b"djvu") == 201
        for name, kind, expected in (("paper.pdf", "application/pdf", b"%PDF-test"),
                                     ("notes.djvu", "image/vnd.djvu", b"djvu")):
            conn = HTTPConnection("127.0.0.1", 8091, timeout=3)
            conn.request("GET", "/view/uploads/" + name)
            response = conn.getresponse()
            assert response.status == 200 and response.getheader("Content-Type") == kind
            assert response.getheader("Content-Disposition").startswith("inline;")
            assert response.read() == expected
            conn.close()
        assert request("GET", "/view/uploads/Example.lean")[0] == 404
        assert request("GET", "/view/uploads/%2E%2E/paper.pdf")[0] == 404
        assert request("GET", "/download/uploads/%2E%2E/user/private")[0] == 404
        (Path(root) / "uploads/link").symlink_to(home / "destinations.json")
        assert request("GET", "/download/uploads/link")[0] == 404
        assert send(".gitignore", b"_build/") == 201
        assert "uploads/.gitignore" in json.loads(request("GET", "/files")[1])
        assert send("token", b"flattened", token=True, kind="SSH key") == 400
        assert send("token", b"first\r\nsecond\r\n", token=True, kind="SSH key") == 201
        assert (home / "inbox/aaaaaaaa.token").read_bytes() == b"first\nsecond\n"
        assert request("POST", "/share", {"X-PF-Share": "1"})[0] == 403
        (home / "host.json").unlink()
        (home / "space/manifest.json").unlink()
        (home / "share").write_text(str(remote))
        assert request("POST", "/share")[0] == 403

        def publish(action, *names, revision=None, expected=200):
            status, body = request("POST", "/share", {"X-PF-Share": "1"},
                                   json.dumps(dict(action=action, names=names, revision=revision)))
            assert status == expected, (status, body)
            return json.loads(body)

        for name in ("../escape", ".git", "link", "missing", "Foundations/ROOT"):
            publish("copy", name, expected=400)
        names = ["Example.lean", "π proof.thy"]
        (home / "share").write_text(str(Path(root) / "offline"))
        publish("copy", *names, expected=503)
        assert not (clone / names[0]).exists()
        (home / "share").write_text(str(remote))
        assert publish("copy", *names)["published"] == names
        assert git("show", "main:π proof.thy", cwd=remote).stdout == data
        assert (project / "Lemmas/A.thy").read_text() == "local"
        assert not git("ls-tree", "main", "Foundations/unpublished.txt", cwd=remote).stdout
        clash = publish("copy", names[0], expected=409)
        assert clash["replaceable"] and clash["conflicts"] == [names[0]]
        (clone / names[0]).write_text("local edits")
        assert not publish("replace", names[0], revision=clash["revision"], expected=409)["replaceable"]
        assert publish("keep", names[0])["published"] == ["Example (2).lean"]
        assert (clone / names[0]).read_text() == "local edits"
        publish("publish", names[0])
        assert git("show", "main:Example.lean", cwd=remote).stdout == b"local edits"
        assert (Path(root) / "uploads" / names[0]).read_bytes() == b""
        newer = publish("replace", names[0], revision=clash["revision"], expected=409)
        publish("replace", names[0], revision=newer["revision"])
        assert git("show", "main:Example.lean", cwd=remote).stdout == b""
        git("add", "Foundations/unpublished.txt", cwd=clone)
        git("commit", "-m", "private", cwd=clone)
        publish("copy", names[0], expected=409)
        assert not git("ls-tree", "main", "Foundations/unpublished.txt", cwd=remote).stdout
        print("Upload and shared-file checks passed")
    finally:
        server.terminate()
        server.wait()
