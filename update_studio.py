"""Install a trusted, extracted SkyHowl release into an existing installation."""
import argparse
import ast
from pathlib import Path
import re
import shutil
import socket
import tempfile

FILES = (
    "LICENSE", "release_repo.txt", "UPSTREAM-NOTICE.md", "README.md", "README.en.md", "SKYHOWL.md", "CHANGELOG.md",
    "requirements.txt", "RELEASE_TEMPLATE.md", "package_release.py", "update_studio.py", "Update SkyHowl.cmd",
    "启动 SkyHowl Tela.cmd", "studio/__init__.py",
    "studio/app.py", "studio/auto_update.py", "studio/updater.py", "studio/task_queue.py", "studio/mcp_server.py", "studio/engine_update.py", "studio/bootstrap.ps1", "studio/model_registry.py", "studio/i18n.py",
    "studio/h3_prompt_skill.py", "studio/skills/h3-prompt-writing/SKILL.md",
    "studio/skills/h3-prompt-writing/references/base-en.txt",
    "studio/skills/h3-prompt-writing/references/ref-en.txt",
    "studio/static/i18n.css", "studio/static/i18n.js",
    "studio/static/locales/en.json", "studio/static/locales/zh-CN.json", "studio/static/locales/zh-TW.json",
    "studio/static/index.html", "studio/static/skyhowl.css", "studio/static/skyhowl-mark.svg",
)


def version(tag):
    match = re.fullmatch(r"v?([0-9]+)\.([0-9]+)\.([0-9]+)", tag)
    if not match:
        raise ValueError("Expected a stable version such as v0.1.3")
    return tuple(map(int, match.groups()))


def installed_version(root):
    module = ast.parse((root / "studio/app.py").read_text(encoding="utf-8"))
    for statement in module.body:
        if isinstance(statement, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "STUDIO_VERSION"
            for target in statement.targets
        ):
            return version(ast.literal_eval(statement.value))
    raise ValueError("Studio version was not found")


def checked_path(root, name):
    path = root / name
    for part in (path, *path.parents):
        if part == root:
            break
        if part.is_symlink() or getattr(part, "is_junction", lambda: False)():
            raise ValueError(f"Linked application path: {part}")
        if getattr(part.lstat() if part.exists() else None, "st_reparse_tag", 0):
            raise ValueError(f"Reparse point in application path: {part}")
    if not path.resolve().is_relative_to(root):
        raise ValueError(f"Application path leaves the installation: {path}")
    return path


def check_stopped():
    for port in range(18774, 18824):
        with socket.socket() as connection:
            connection.settimeout(0.1)
            if connection.connect_ex(("127.0.0.1", port)) == 0:
                raise RuntimeError(f"Close Studio before updating (local port {port} is in use)")


def install(source, target):
    source, target = source.resolve(), target.resolve()
    if source == target or target in source.parents or source in target.parents:
        raise ValueError("Extract the new package to a separate directory")
    check_stopped()
    sources = [checked_path(source, name) for name in FILES]
    targets = [checked_path(target, name) for name in FILES]
    if not all(path.is_file() for path in sources):
        raise ValueError("The release package is incomplete")
    if installed_version(source) <= installed_version(target):
        raise ValueError("The package must be newer than the installed version")
    backup = Path(tempfile.mkdtemp(prefix="skyhowl-backup-", dir=target.parent))
    originals = set()
    for name, path in zip(FILES, targets):
        if path.exists():
            saved = backup / name
            saved.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(path, saved)
            originals.add(name)
    updated = []
    try:
        for name, origin, destination in zip(FILES, sources, targets):
            replace(origin, destination)
            updated.append((name, destination))
    except Exception:
        print(f"Previous app files: {backup}")
        for name, destination in reversed(updated):
            if name in originals:
                replace(backup / name, destination)
            else:
                destination.unlink()
        raise
    return backup


def replace(origin, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as temp:
        temporary = Path(temp.name)
    try:
        shutil.copyfile(origin, temporary)
        temporary.replace(destination)
    finally:
        temporary.unlink(missing_ok=True)


def launch_linux():
    import os, sys, subprocess, shlex
    root = Path(__file__).resolve().parent
    os.chdir(root)
    base = Path(os.environ.get("TELA_ROOT") or root).expanduser().resolve()
    supplied = os.environ.get("TELA_EXE") or os.environ.get("SKYHOWL_TELA_EXE")
    choices = [Path(supplied).expanduser().resolve()] if supplied else [
        d / p for d in (base,base/"tela-linux-x86_64-cu134",base/"tela-linux-x86_64-cu128")
        for p in ("bin/tela","tela")]
    exe = next((x for x in choices if x.is_file() and os.access(x,os.X_OK)),None)
    if not exe:
        sys.exit("Set TELA_EXE to your executable Linux tela binary")
    os.environ["SKYHOWL_TELA_EXE"] = str(exe)
    os.environ["LD_LIBRARY_PATH"] = ":".join(filter(None,[str(exe.parent),str(exe.parent.parent/"lib"),os.environ.get("LD_LIBRARY_PATH")]))
    os.environ["PATH"] = str(exe.parent)+":"+os.environ["PATH"]
    python = root/".venv/bin/python"
    if not python.exists():
        subprocess.check_call([sys.executable,"-m","venv",".venv"])
    if not (root/".venv/.sts-ready").exists():
        subprocess.check_call([str(python),"-m","pip","install","-r","requirements.txt"])
        (root/".venv/.sts-ready").touch()
    shortcut=root/"start-sts.sh"
    if not shortcut.exists():
        with shortcut.open("x") as f:
            f.write('#!/bin/sh\ncd "$(dirname "$0")" || exit 1\nexport TELA_EXE='+shlex.quote(str(exe))+'\nexec python3 update_studio.py --linux\n')
        shortcut.chmod(0o755)
    os.execv(str(python),[str(python),"-m","uvicorn","studio.app:app","--host","127.0.0.1","--port","18774"])


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["--linux"] and sys.platform.startswith("linux"):
        launch_linux()

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("installation", type=Path)
    args = parser.parse_args()
    try:
        backup = install(Path(__file__).resolve().parent, args.installation)
    except (OSError, RuntimeError, ValueError) as error:
        parser.exit(1, f"Update failed: {error}\n")
    print(f"Update complete. Previous app files: {backup}")
