"""Run the actual guide snippets in separate, disposable projects."""
import argparse
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("guide", type=Path, nargs="?", default=Path("sprite/tools.md"))
parser.add_argument("--isabelle", action="store_true", help="Also contact the guest’s configured Isabelle worker")
args = parser.parse_args()
guide = args.guide.read_text()
scripts = re.findall(r"^```elixir\n(.*?)^```$", guide, re.M | re.S)
assert len(scripts) == 4
with tempfile.TemporaryDirectory() as work:
    for source in scripts:
        name = re.search(r":(\w+)_elixir\b", source)[1]
        script = Path(work) / f"{name}.exs"
        script.write_text(source)
        print(f"Checking {name}…", flush=True)
        subprocess.run(["elixir", script], cwd=work, check=True, timeout=180)
    root = args.guide.parent
    if not (root / "examples").is_dir():
        root = root.parent
    pair = root / "examples/investigations"
    for name in ("involutions", "prerequisites"):
        subprocess.run(["elixir", (pair / f"{name}.exs").resolve()], cwd=work, check=True, timeout=180)
        shutil.copy(pair / f"{name.capitalize()}.thy", work)
    if args.isabelle:
        theory = Path(work) / "Identity.thy"
        theory.write_text(re.search(r"^```isabelle\n(.*?)^```$", guide, re.M | re.S)[1])
        for file in sorted(Path(work).glob("*.thy")):
            subprocess.run(["pf-guest", "isabelle", "check", file], cwd=work, check=True, timeout=180)
