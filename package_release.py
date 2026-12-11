"""Build a source-only candidate or release archive."""
import argparse
import ast
import hashlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from update_studio import FILES

ROOT = Path(__file__).resolve().parent
MODULE = ast.parse((ROOT / "studio/app.py").read_text("utf8"))
VERSION = next(ast.literal_eval(node.value) for node in MODULE.body
               if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name)
               and node.targets[0].id == "STUDIO_VERSION")
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--release", action="store_true", help="Use the public release asset name")
options = parser.parse_args()
suffix = "" if options.release else "-candidate"
archive = ROOT.parent / f"SkyHowl-Tela-Studio-{VERSION}{suffix}.zip"
with ZipFile(archive, "w", ZIP_DEFLATED) as output:
    for name in FILES:
        output.write(ROOT / name, f"SkyHowl-Tela-Studio-{VERSION}/{name}")
with ZipFile(archive) as output:
    expected = [f"SkyHowl-Tela-Studio-{VERSION}/{name}" for name in FILES]
    if output.testzip() is not None or output.namelist() != expected or len(expected) != len(set(expected)):
        raise ValueError("Release ZIP does not match the Studio updater file list")
print(archive.name, hashlib.sha256(archive.read_bytes()).hexdigest())
