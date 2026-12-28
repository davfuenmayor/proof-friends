"""Portable workspace ZIPs. Only the authenticated workspace service calls these."""
from contextlib import closing, ExitStack
from itertools import chain
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import shutil
import sqlite3
import stat
import zipfile


def database(source, target):
    # Include committed WAL contents and keep the live database inode on restore.
    with closing(sqlite3.connect(source)) as src, closing(sqlite3.connect(target)) as dst:
        src.backup(dst)


def paths(config):
    home = Path.home()
    data = home / ".local/share"
    paths = {
        "projects": Path.cwd(),
        "preferences/editor.json": data / "code-server/User/settings.json",
        "preferences/opencode.json": config.parent / "opencode/opencode.json",
        "chat/opencode.db": data / "opencode/opencode.db",
        "credentials/auth.json": data / "opencode/auth.json",
        "credentials/ssh": home / ".ssh",
        "credentials/aws": home / ".aws",
        "credentials/browser-password": config / "browser-password",
        "settings/latest-import.json": config / "latest-import.json",
    }
    if (config / "host.json").is_file():
        paths.update({
            "space": config / "space",
            "shared.git": home / "projects.git",
            "invitations": Path.cwd().parent / "downloads",
            "credentials/inbox": config / "inbox",
            "credentials/sprites.token": config / "sprites.token",
            "settings/host.json": config / "host.json",
        })
    else:
        for name in ("space-context.json", "destinations.json", "share"):
            paths["settings/" + name] = config / name
    return paths


def download(config, stream):
    roots = paths(config)
    role = "host" if "space" in roots else "guest"
    with TemporaryDirectory() as tmp, zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED,
                                                       compresslevel=1, strict_timestamps=False) as archive:
        archive.writestr("manifest.json", json.dumps(dict(version=1, role=role)))
        for name, root in roots.items():
            if root.is_symlink() or not root.exists():
                continue
            if name == "chat/opencode.db":
                database(root, Path(tmp) / "chat.db")
                root = Path(tmp) / "chat.db"
            for item in chain((root,), root.rglob("*") if root.is_dir() else ()):
                if item.is_symlink() or not (item.is_file() or item.is_dir()):
                    continue
                if name == "invitations" and item != root and item.name != "people.json" and item.suffix != ".txt":
                    continue
                archive.write(item, Path(name) / item.relative_to(root))


def unpack(stream, stage, roots):
    role = "host" if "space" in roots else "guest"
    with zipfile.ZipFile(stream) as archive:
        if "manifest.json" not in archive.namelist() or json.loads(archive.read("manifest.json")) != dict(version=1, role=role):
            raise ValueError(f"Choose a ProofFriends {role} workspace ZIP.")
        for item in archive.infolist():
            if item.filename == "manifest.json":
                continue
            path = Path(item.filename)
            if path.is_absolute() or ".." in path.parts or not path.parts or not any(
                    path.is_relative_to(name) for name in roots):
                raise ValueError("Unexpected file in workspace ZIP.")
            target = stage / path
            if item.is_dir():
                target.mkdir(parents=True, exist_ok=True)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(item) as src, target.open("xb") as dst:
                    shutil.copyfileobj(src, dst)
                target.chmod(0o600 | (item.external_attr >> 16 & stat.S_IXUSR))
    if not (stage / "projects").is_dir():
        raise ValueError("Workspace ZIP is missing its projects.")


def prepare_host(stage, config):
    current = json.loads((config / "host.json").read_text())
    previous = json.loads((stage / "settings/host.json").read_text())
    manifest = stage / "space/manifest.json"
    saved = json.loads(manifest.read_text())
    active = json.loads((config / "space/manifest.json").read_text())
    if saved["version"] != 1 or saved["plan"]["org"] != current["org"]:
        raise ValueError("The host ZIP must belong to this Fly organization.")
    replacing = previous["id"] != current["id"]
    if replacing:
        if active["sprites"] or active["workers"] or active.get("review"):
            raise ValueError("Restore a different space on a fresh host.")
        if saved.pop("sharing_installed", False):
            saved["previous_host"] = previous["label"]
            saved.pop("share", None)
        saved["review"] = True
        manifest.write_text(json.dumps(saved))
    else:
        def inventory(data):
            return {(group, k): v.get("id") for group in ("sprites", "workers")
                    for k, v in data[group].items()}

        if inventory(active) != inventory(saved):
            raise ValueError("The guest or prover inventory has changed. Use a fresh host.")
    return replacing


def restore(config, stream):
    roots = paths(config)
    with TemporaryDirectory(dir=config) as tmp, ExitStack() as rollback:
        stage = Path(tmp)
        unpack(stream, stage, roots)
        review = "space" in roots and prepare_host(stage, config)
        # Keep the receiving Sprite's identity, login and space membership.
        for key in ("credentials/browser-password", "settings/host.json", "settings/space-context.json",
                    "settings/share", "credentials/sprites.token"):
            roots.pop(key, None)
        db = roots.pop("chat/opencode.db")
        # Keep the working directory and machine-specific SSH access in place.
        for folder in ("projects", "credentials/ssh"):
            dest = roots.pop(folder)
            if (stage / folder).is_dir():
                for child in (stage / folder).iterdir():
                    if folder == "credentials/ssh" and child.name == "authorized_keys":
                        continue
                    roots[folder + "/" + child.name] = dest / child.name
        for key, target in roots.items():
            source = stage / key
            if not source.exists():
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            if target.parent.resolve() != target.parent:
                raise ValueError("A workspace destination is a symbolic link.")
            if target.exists() or target.is_symlink():
                old = stage / "old" / key
                old.parent.mkdir(parents=True, exist_ok=True)
                target.rename(old)
                rollback.callback(old.rename, target)
            source.rename(target)
            rollback.callback(target.rename, source)
        if (stage / "chat/opencode.db").is_file():
            db.parent.mkdir(parents=True, exist_ok=True)
            database(stage / "chat/opencode.db", db)
        rollback.pop_all()
    return ("Restored. Ask host chat to check the recovered space and resume it." if review else
            "Workspace restored. Reload your tabs to see the changes.")
