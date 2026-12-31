"""Supply the guest Julia runtime independently of optional packages."""
from pathlib import Path
import shutil
import subprocess

from local_setup import DATA, MACHINE, configure, settings, setup, stage, unpack

RELEASE = "julia-1.12.7"
KEY = "julia.executablePath"


def runtime():
    selected = settings(MACHINE).get(KEY) or settings().get(KEY)
    found = selected or shutil.which("julia")
    if found:
        return found
    root = DATA / RELEASE
    if not root.exists():
        stage(f"Downloading {RELEASE}")
        with unpack(f"https://julialang-s3.julialang.org/bin/linux/x64/1.12/{RELEASE}-linux-x86_64.tar.gz",
                    "4e7e9e776634d24835250de67cde39b0d4af15bc432eb20697e6be6c28ea69e8") as tmp:
            (tmp / RELEASE).rename(root)
    link = Path.home() / ".local/bin/julia"
    link.parent.mkdir(parents=True, exist_ok=True)
    if not link.exists():
        link.symlink_to(root / "bin/julia")
    return str(link)


def main():
    previous = settings(MACHINE).get(KEY)
    binary = runtime()
    subprocess.run([binary, "--version"], check=True)
    configure(KEY, previous, binary, MACHINE, {"julia.juliaup.install.hint": False})


if __name__ == "__main__":
    setup(main)
