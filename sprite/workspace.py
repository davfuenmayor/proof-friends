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


def chat_history(snapshot, current=None):
    # Only edit the staged copy. OpenCode 2.6.6 stores logins alongside messages.
    with ExitStack() as stack:
        db = stack.enter_context(closing(sqlite3.connect(snapshot)))
        local = stack.enter_context(closing(sqlite3.connect(current))) if current and current.exists() else None
        for table in ("credential", "env_secret", "account_state", "account", "control_account", "machine"):
            if not db.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (table,)).fetchone():
                continue
            db.execute(f'DELETE FROM "{table}"')
            if local:
                rows = local.execute(f'SELECT * FROM "{table}"')
                placeholders = ",".join("?" for _ in rows.description)
                db.executemany(f'INSERT INTO "{table}" VALUES ({placeholders})', rows)
        db.commit()
        if not current:
            db.execute("VACUUM")  # Omit deleted records and free pages from the ZIP.


def paths(config):
    home = Path.home()
    data = home / ".local/share"
    paths = {
        "projects": Path.cwd(),
        "preferences/editor.json": data / "code-server/User/settings.json",
        "preferences/opencode.json": config.parent / "opencode/opencode.json",
        "chat/opencode.db": data / "opencode/opencode.db",
        "settings/latest-import.json": config / "latest-import.json",
    }
    if (config / "host.json").is_file():
        paths.update({
            # The rest of space/ includes guest logins, worker endpoints and keys.
            "space/manifest.json": config / "space/manifest.json",
            "shared.git": home / "projects.git",
            "settings/host.json": config / "host.json",
        })
    else:
        paths["settings/space-context.json"] = config / "space-context.json"
    return paths


def download(config, stream):
    roots = paths(config)
    role = "host" if "settings/host.json" in roots else "guest"
    with TemporaryDirectory() as tmp, zipfile.ZipFile(stream, "w", zipfile.ZIP_DEFLATED,
                                                       compresslevel=1, strict_timestamps=False) as archive:
        archive.writestr("manifest.json", json.dumps(dict(version=1, role=role)))
        for name, root in roots.items():
            if root.is_symlink() or not root.exists():
                continue
            if name == "chat/opencode.db":
                database(root, Path(tmp) / "chat.db")
                root = Path(tmp) / "chat.db"
                chat_history(root)
            for item in chain((root,), root.rglob("*") if root.is_dir() else ()):
                if item.is_symlink() or not (item.is_file() or item.is_dir()):
                    continue
                archive.write(item, Path(name) / item.relative_to(root))


def unpack(stream, stage, roots):
    role = "host" if "settings/host.json" in roots else "guest"
    with zipfile.ZipFile(stream) as archive:
        if "manifest.json" not in archive.namelist() or json.loads(archive.read("manifest.json")) != dict(version=1, role=role):
            raise ValueError(f"Choose a ProofFriends {role} workspace ZIP.")
        for item in archive.infolist():
            if item.filename == "manifest.json":
                continue
            path = Path(item.filename)
            if path.is_absolute() or ".." in path.parts or not path.parts or not any(
                    path == Path(name) or (name in ("projects", "shared.git") and path.is_relative_to(name))
                    for name in roots):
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


def keep_local_tools(saved, current):
    # Tool installations belong to the receiving Sprite, outside the ZIP.
    if not saved.is_file():
        return
    try:
        prefs = json.loads(saved.read_text())
        local = json.loads(current.read_text()) if current.is_file() else {}
    except (UnicodeError, json.JSONDecodeError):
        return  # Preserve custom settings with comments verbatim.
    if not isinstance(prefs, dict) or not isinstance(local, dict):
        return
    for key in ("hol4-mode.holdir", "isabelle.home", "vsrocq.path",
                "julia.environmentPath", "julia.executablePath", "sagemath-for-vscode.sage.condaEnvPath",
                "sagemath-for-vscode.sage.condaPath", "sagemath-for-vscode.sage.useGlobalEnv"):
        prefs.pop(key, None)
        if key in local:
            prefs[key] = local[key]
    saved.write_text(json.dumps(prefs, indent=2) + "\n")


def restore(config, stream):
    roots = paths(config)
    with TemporaryDirectory(dir=config) as tmp, ExitStack() as rollback:
        stage = Path(tmp)
        unpack(stream, stage, roots)
        review = "settings/host.json" in roots and prepare_host(stage, config)
        if "settings/space-context.json" in roots:
            keep_local_tools(stage / "preferences/editor.json", roots["preferences/editor.json"])
        # Keep the receiving Sprite's identity, credentials and membership.
        roots.pop("settings/host.json", None)
        roots.pop("settings/space-context.json", None)
        db = roots.pop("chat/opencode.db")
        projects = roots.pop("projects")
        for child in (stage / "projects").iterdir():
            roots["projects/" + child.name] = projects / child.name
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
            chat_history(stage / "chat/opencode.db", db)
            database(stage / "chat/opencode.db", db)
        rollback.pop_all()
    return ("Restored. Reconnect credentials before asking host chat to check the recovered space and resume it." if review else
            "Workspace restored. Reload your tabs to see the changes.")
