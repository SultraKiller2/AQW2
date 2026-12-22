"""Resolve only the language pair requested by the local translator."""
from pathlib import Path
import json
import os
import sys

BASE = Path(__file__).resolve().parent
MODELS = json.loads((BASE / "models.json").read_text(encoding="utf-8"))


def complete(folder, spec):
    try:
        return all((folder / name).stat().st_size == size for name, size in spec["files"].items())
    except OSError:
        return False


def model_folder(key):
    spec = MODELS[key]
    bundled = BASE / "mt" / spec["root"] if key == "enpt" else BASE / "ChatMT" / key
    if complete(bundled, spec):
        return bundled
    root = Path(os.environ["LOCALAPPDATA"]) / "Mugetsu" / "Models"
    dest = root / (key + "-" + spec["sha256"][:16])
    if complete(dest, spec):
        return dest
    # Control lines are consumed only by the local launcher. No chat text goes online.
    print("@model-start", flush=True)
    try:
        _install(root, dest, spec)
    finally:
        print("@model-end", flush=True)
    return dest


def _install(root, dest, spec):
    import hashlib
    import shutil
    import tempfile
    import urllib.request

    root.mkdir(parents=True, exist_ok=True)
    # Delete-on-close also releases the large archive if the game closes mid-download.
    with tempfile.TemporaryFile(dir=root) as archive:
        digest = hashlib.sha256()
        total = 0
        req = urllib.request.Request(spec["url"], headers={"User-Agent": "Mugetsu/1.0 (Argos Translate model downloader)"})
        with urllib.request.urlopen(req, timeout=45) as stream:
            if not stream.geturl().startswith("https://"):
                raise ValueError("Insecure model redirect")
            while chunk := stream.read(512 * 1024):
                total += len(chunk)
                if total > spec["size"]:
                    raise ValueError("Unexpected model size")
                digest.update(chunk)
                archive.write(chunk)
        if total != spec["size"] or digest.hexdigest() != spec["sha256"]:
            raise ValueError("Invalid model download")
        archive.seek(0)
        with tempfile.TemporaryDirectory(dir=root, prefix=".install-") as tmp:
            stage = Path(tmp)
            if spec["url"].endswith(".tar.gz"):
                import tarfile
                package = tarfile.open(fileobj=archive, mode="r:gz")
                reader = package.extractfile
            else:
                import zipfile
                package = zipfile.ZipFile(archive)
                reader = package.open
            with package:
                for name in spec["files"]:
                    path = stage / name
                    path.parent.mkdir(exist_ok=True, parents=True)
                    with reader(spec["root"] + "/" + name) as src, path.open("xb") as dst:
                        shutil.copyfileobj(src, dst, 512 * 1024)
            if not complete(stage, spec):
                raise ValueError("Incomplete model")
            if complete(dest, spec):
                return
            if dest.exists():
                # Repair only the known files of an incomplete cached package.
                for name in spec["files"]:
                    (dest / name).parent.mkdir(exist_ok=True, parents=True)
                    (stage / name).replace(dest / name)
            else:
                try:
                    stage.rename(dest)
                except OSError:
                    if not complete(dest, spec):
                        raise
