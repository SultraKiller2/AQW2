"""Cria uma distribuição Windows em uma pasta nova, fora dos fontes."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import urllib.request
import zipfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SRC = ROOT / "src"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def download(cache, name, spec):
    path = cache / name
    if not path.is_file():
        print("Baixando", name, flush=True)
        with tempfile.TemporaryDirectory(dir=cache) as tmp:
            part = Path(tmp) / name
            with (
                urllib.request.urlopen(spec["url"], timeout=60) as response,
                part.open("wb") as out,
            ):
                shutil.copyfileobj(response, out)
            if digest(part) != spec["sha256"]:
                raise ValueError(f"Download inválido: {name}")
            part.rename(path)
    if digest(path) != spec["sha256"]:
        raise ValueError(f"Verifique o arquivo em cache: {path}")
    return path


def prepare(cache, work, runtime):
    packages = json.loads((HERE / "dependencies.json").read_text())
    wanted = set((HERE / "runtime-files.txt").read_text().splitlines())
    for name, spec in packages.items():
        path = download(cache, name, spec)
        with zipfile.ZipFile(path) as archive:
            if name.startswith("Mugetsu-"):
                (entry,) = [n for n in archive.namelist() if n.endswith("Mugetsu.exe")]
                (work / "original.exe").write_bytes(archive.read(entry))
            elif name.startswith("python-"):
                archive.extractall(runtime / "engine")
                with (runtime / "engine/python312._pth").open("ab") as config:
                    config.write(b"..\\lib\r\n..\r\n")
            elif name.startswith("pefile-"):
                archive.extractall(work / "src/Core")
            else:
                keep = wanted.intersection(archive.namelist())
                archive.extractall(runtime / "lib", members=sorted(keep))
                wanted.difference_update(keep)
    if wanted:
        raise ValueError(sorted(wanted))


def run(*cmd, cwd):
    subprocess.run(cmd, cwd=cwd, check=True)


def build(cache, dist):
    cache.mkdir(exist_ok=True, parents=True)
    dist.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=dist) as tmp:
        work = Path(tmp)
        app = work / "AQW2"
        runtime = app / "Core/SkillLocal"
        shutil.copytree(
            SRC / "Translators",
            runtime,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
        shutil.copytree(SRC / "Enhanced", app / "Core/Enhanced")
        shutil.copytree(ROOT / "LICENSES", app / "LICENSES")
        for file in ("README.md", "CHANGELOG.md", "LICENSE"):
            shutil.copyfile(ROOT / file, app / file)
        (app / "assets").mkdir()
        shutil.copyfile(ROOT / "assets/icon.png", app / "assets/icon.png")
        shutil.copytree(ROOT / "docs", app / "docs")
        prepare(cache, work, runtime)
        for file in ("branding.py", "build.py", "native.json"):
            shutil.copyfile(SRC / "Core" / file, work / "src/Core" / file)
        shutil.copytree(SRC / "Core/avm", work / "src/Core/avm")
        shutil.copytree(
            SRC / "Launcher",
            work / "src/Launcher",
            ignore=shutil.ignore_patterns("bin", "obj"),
        )
        shutil.copytree(ROOT / "assets", work / "assets")
        # O montador localiza assets/ e Launcher/ relativamente a src/Core.
        source = work / "src"
        run(
            "haxe",
            "-cp",
            SRC / "Core",
            "-main",
            "ChatUI",
            "-swf",
            "ChatUI.swf",
            "-swf-version",
            "32",
            "-dce",
            "full",
            cwd=work,
        )
        run(
            sys.executable,
            "-B",
            "-X",
            "utf8",
            source / "Core/build.py",
            "original.exe",
            "ChatUI.swf",
            app / "Core/AQW2Core.exe",
            cwd=work,
        )
        run(
            "dotnet",
            "publish",
            "AQW2.csproj",
            "-p:EnableSourceControlManagerQueries=false",
            "-p:IncludeSourceRevisionInInformationalVersion=false",
            "-c",
            "Release",
            "-o",
            work / "publish",
            cwd=source / "Launcher",
        )
        shutil.copyfile(work / "publish/AQW2.exe", app / "AQW2.exe")
        run(
            runtime / "engine/python.exe",
            "-B",
            "-c",
            "import ctranslate2,numpy,sentencepiece,model_store;assert len(model_store.MODELS)==5",
            cwd=runtime,
        )
        package = work / "AQW2-windows-x64.zip"
        with zipfile.ZipFile(package, "x", zipfile.ZIP_DEFLATED, compresslevel=5) as z:
            for f in sorted(app.rglob("*")):
                if f.is_file():
                    if f.name == "model.bin" or f.suffix.lower() in {
                        ".sol",
                        ".bak",
                        ".pyc",
                        ".log",
                        ".tmp",
                        ".pdb",
                    }:
                        raise ValueError(f)
                    z.write(f, f.relative_to(work))
        with zipfile.ZipFile(package) as z:
            if z.testzip() is not None:
                raise ValueError("Falha no ZIP")
        final = dist / package.name
        package.replace(final)
        checksum = digest(final)
        (dist / "SHA256SUMS.txt").write_text(
            f"{checksum}  {final.name}\n", encoding="ascii"
        )
        print(final, checksum)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path, default=ROOT / ".cache")
    p.add_argument("--dist", type=Path, default=ROOT / "dist")
    args = p.parse_args()
    build(args.cache.resolve(), args.dist.resolve())
