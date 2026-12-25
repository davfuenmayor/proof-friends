"""Run with python3 test/uploads.py. All requests stay on loopback."""
from http.client import HTTPConnection
import json
import os
from pathlib import Path
from subprocess import Popen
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
    server = Popen(["python3", script], cwd=root, env=dict(os.environ, XDG_CONFIG_HOME=root))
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
        (home / "space-context.json").write_text(json.dumps({"space": "logic-club", "host": "Chris", "about": "private"}))
        conn = HTTPConnection("127.0.0.1", 8091, timeout=3)
        conn.request("GET", "/space-info")
        response = conn.getresponse()
        assert response.status == 200 and json.loads(response.read()) == {"space": "logic-club"}
        conn.close()
        (home / "space").mkdir()
        (home / "space/manifest.json").write_text(json.dumps({"name": "restored-space", "secrets": "private"}))
        conn = HTTPConnection("127.0.0.1", 8091, timeout=3)
        conn.request("GET", "/space-info")
        response = conn.getresponse()
        assert response.status == 200 and json.loads(response.read()) == {"space": "restored-space"}
        conn.close()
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
        print("Upload checks passed")
    finally:
        server.terminate()
        server.wait()
