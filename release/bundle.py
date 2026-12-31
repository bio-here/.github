"""Package and smoke-test a prebuilt native Bio-Here release."""

import argparse
import os
import re
import subprocess
import tarfile
import tempfile
import tomllib
import zipfile
from pathlib import Path

WINDOWS = "x86_64-pc-windows-msvc"
TARGETS = (WINDOWS, "x86_64-unknown-linux-gnu", "aarch64-apple-darwin")
CREDIT = ("PLACE © National Institute of Agrobiological Sciences licensed under "
          "CC Attribution-Share Alike 2.1 Japan")


def smoke_test(binary, name, version):
    def run(flag):
        return subprocess.run(
            [binary.resolve(), flag], cwd=binary.parent, check=True, timeout=30,
            stdout=subprocess.PIPE, encoding="utf-8",
        ).stdout

    actual = run("--version").rstrip("\n")
    if actual != f"{name} {version}":
        raise ValueError(f"expected {name} {version}, got {actual!r}")
    if not run("--help").strip():
        raise ValueError("empty --help output")
    if name == "placecare":
        info = run("--data-info")
        if CREDIT not in info:
            raise ValueError("--data-info lacks the full PLACE credit")
        for doc in ("LICENSE", "PLACE-DATA.md"):
            text = (binary.parent / doc).read_text(encoding="utf-8")
            if not text.strip() or text not in info:
                raise ValueError(f"--data-info lacks the full {doc} text")


def bundle(target):
    with open("Cargo.toml", "rb") as manifest:
        package = tomllib.load(manifest)["package"]
    name, version = package["name"], package["version"]
    if name not in ("placecare", "seq-here"):
        raise ValueError(f"unsupported package: {name!r}")
    if not isinstance(version, str) or not re.fullmatch(r"[0-9A-Za-z.+-]+", version):
        raise ValueError(f"invalid package version: {version!r}")

    windows = target == WINDOWS
    exe = name + (".exe" if windows else "")
    docs = ["LICENSE", "README.md", "CHANGELOG.md"]
    if name == "placecare":
        docs.extend(["PLACE-DATA.md", "README-zh.md"])
    files = {exe: Path("target", target, "release", exe)}
    files.update({doc: Path(doc) for doc in docs})
    for path in files.values():
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"expected regular file: {path}")

    root = f"{name}-v{version}-{target}"
    dist = Path("target/dist")
    dist.mkdir(parents=True, exist_ok=True)
    # Publish only after checking the archive itself, not the build tree.
    with tempfile.TemporaryDirectory(dir=dist) as staging, tempfile.TemporaryDirectory() as tmp:
        archive = Path(staging, root + (".zip" if windows else ".tar.gz"))
        members = {f"{root}/{key}": path for key, path in files.items()}
        if windows:
            with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as out:
                for member, path in members.items():
                    out.write(path, member)
            with zipfile.ZipFile(archive) as src:
                if sorted(src.namelist()) != sorted(members):
                    raise ValueError("unexpected ZIP contents")
                src.extractall(tmp)
        else:
            with tarfile.open(archive, "w:gz") as out:
                for member, path in members.items():
                    out.add(path, member, recursive=False)
            with tarfile.open(archive, "r:gz") as src:
                if sorted(src.getnames()) != sorted(members) or not all(m.isfile() for m in src):
                    raise ValueError("unexpected tar contents")
                if not src.getmember(f"{root}/{exe}").mode & 0o100:
                    raise ValueError(f"missing executable bit: {exe}")
                src.extractall(tmp, filter="data")

        for member, path in members.items():
            if Path(tmp, member).read_bytes() != path.read_bytes():
                raise ValueError(f"archive byte mismatch: {member}")
        binary = Path(tmp, root, exe)
        if not windows and not os.access(binary, os.X_OK):
            raise ValueError(f"not executable: {binary}")
        smoke_test(binary, name, version)
        archive.replace(dist / archive.name)
    print(dist / archive.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("TARGET", choices=TARGETS)
    try:
        bundle(parser.parse_args().TARGET)
    except (OSError, ValueError, KeyError, subprocess.SubprocessError,
            tarfile.TarError, zipfile.BadZipFile) as error:
        parser.exit(1, f"bundle: {error}\n")
