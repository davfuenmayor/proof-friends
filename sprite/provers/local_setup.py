"""Common entry point for guest-side mathematical tool installers."""
from collections import deque
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile
import time

START = time.monotonic()
NAME = Path(sys.argv[0]).name.capitalize().replace("Hol4", "HOL4").replace("Oscar", "OSCAR")
DATA = Path.home() / ".local/share/proof-friends"
EDITOR = Path.home() / ".local/share/code-server"
USER = EDITOR / "User/settings.json"
MACHINE = EDITOR / "Machine/settings.json"


def stage(message):
    print(f"[{int(time.monotonic() - START)}s] {NAME} · {message}", file=sys.stderr, flush=True)


def setup(main):
    try:
        DATA.mkdir(parents=True, exist_ok=True)
        with (DATA / "prepare.lock").open("a") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                sys.exit("Another local tool setup is running. Retry when it finishes.")
            main()
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        sys.exit(f"{NAME} setup failed: {error}")


def worker_version(engine):
    config = Path(os.getenv("XDG_CONFIG_HOME", Path.home() / ".config"))
    path = config / "proof-friends/destinations.json"
    if path.exists():
        for entry in json.loads(path.read_text()):
            if entry["engine"] == engine:
                return (entry.get("version") or "").removeprefix("v")


def packages(*names):
    subprocess.run(["sudo", "apt-get", "update", "-qq"], check=True)
    subprocess.run(["sudo", "env", "DEBIAN_FRONTEND=noninteractive", "apt-get",
                    "install", "-y", "--no-install-recommends", *names],
                   check=True, stdout=subprocess.DEVNULL)


def build_step(log, *cmd, **kwargs):
    # Keep compiler output off the host connection but show the actual failure.
    with log.open("w+") as output:
        try:
            subprocess.run(cmd, check=True, stdout=output, stderr=subprocess.STDOUT, **kwargs)
        except subprocess.CalledProcessError:
            output.seek(0)
            print("".join(deque(output, 24)), file=sys.stderr)
            raise


def capacity():
    cpus = len(os.sched_getaffinity(0))
    info = Path("/proc/meminfo").read_text()
    total = int(info.split("MemTotal:")[1].split()[0]) * 1024
    memory = int(info.split("MemAvailable:")[1].split()[0]) * 1024
    group = Path("/sys/fs/cgroup")
    if (group / "cpu.max").exists():
        quota, period = (group / "cpu.max").read_text().split()
        if quota != "max":
            cpus = min(cpus, int(quota) // int(period))
    if (group / "memory.max").exists():
        limit = (group / "memory.max").read_text().strip()
        if limit != "max":
            total = min(total, int(limit))
            memory = min(memory, int(limit) - int((group / "memory.current").read_text()))
    return cpus, max(0, memory), total


def check_space(gb):
    free = shutil.disk_usage(DATA).free
    if free < gb * 10**9:
        stage(f"{free / 1e9:.1f} GB of disk space available. Allow about {gb} GB for installation.")


def workers():
    cpus, memory, _ = capacity()
    return max(1, min(4, cpus, memory // (1024 ** 3)))


def download(url, checksum):
    # A disconnected or interrupted guest can resume a large release download.
    archive = DATA / f"{checksum}.part"
    curl = ["curl", "-fsSL", "--retry", "3", "-o", archive, url]
    if archive.exists():
        stage("Resuming download")
        result = subprocess.run([*curl, "--continue-at", "-"])
        if result.returncode in (22, 33):  # Some mirrors reject range requests.
            subprocess.run(curl, check=True)
        else:
            result.check_returncode()
    else:
        subprocess.run(curl, check=True)
    stage("Verifying download")
    digest = hashlib.sha256()
    with archive.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    if digest.hexdigest() != checksum:
        archive.unlink()
        sys.exit("Checksum mismatch. Discarded the download. Check the release and retry.")
    return archive


@contextmanager
def unpack(url, checksum):
    archive = download(url, checksum)
    stage("Unpacking")
    with tempfile.TemporaryDirectory(dir=DATA) as directory:
        subprocess.run(["tar", "-xf", archive, "-C", directory], check=True)
        archive.unlink()
        yield Path(directory)


def settings(path=USER):
    return json.loads(path.read_text()) if path.exists() else {}


def configure(key, previous, value, path=USER, defaults=None):
    current = settings(path)
    if current.get(key) != previous:
        sys.exit(f"{key} changed during setup. Check the editor selection and retry.")
    updated = {**(defaults or {}), **current, key: value}
    if updated != current:
        path.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile("w", dir=path.parent, delete=False) as tmp:
            tmp.write(json.dumps(updated, indent=2) + "\n")
        os.replace(tmp.name, path)
