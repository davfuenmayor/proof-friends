"""Run with python3 test/uploads.py. All requests stay on loopback."""
from http.client import HTTPConnection
import os
from pathlib import Path
from subprocess import Popen
from tempfile import TemporaryDirectory
from time import sleep
from urllib.parse import quote


def send(name, data=b"", batch="a" * 32, token=False):
    conn = HTTPConnection("127.0.0.1", 8091, timeout=3)
    headers = {"X-PF-Batch": batch, "X-PF-Name": quote(name)}
    if token:
        headers["X-PF-Token"] = "1"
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
        home.mkdir()
        (home / "host.json").touch()
        assert send("token", token=True) == 400
        assert send("token", b"key", token=True) == 201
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
        print("Upload checks passed")
    finally:
        server.terminate()
        server.wait()
