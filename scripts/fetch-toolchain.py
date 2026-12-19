#!/usr/bin/env python3
"""Fetch pinned Linux toolchain archives into a user-owned cache."""
import argparse
import hashlib
import json
import os
import platform
import re
import shutil
import tempfile
import urllib.parse
import urllib.request
import zipfile
from pathlib import Path

import toolchains

ROOT = Path(__file__).resolve().parents[1]
RECIPES = ROOT / "src/toolchain-recipes.json"


def prepare(key, recipe, cache, offline=False):
    toolchains.name(key)
    version = toolchains.name(recipe["version"])
    url = urllib.parse.urlsplit(recipe["url"])
    if url.scheme != "https" or url.hostname != "github.com" or url.username or url.password:
        raise ValueError("recipe must use a GitHub HTTPS release URL")
    if not re.fullmatch(r"[0-9a-f]{64}", recipe["sha256"]):
        raise ValueError("invalid SHA-256")
    cache = cache.resolve()
    cache.mkdir(parents=True, exist_ok=True)
    target = cache / (key + "-" + version)
    manifest = target / "manifest.json"
    if target.exists():
        packages = toolchains.load_manifest(manifest)["packages"]
        package = packages[key]
        if (package["sha256"] != recipe["sha256"] or package["version"] != version
                or package["archive"] != "archive.zip"
                or package["executables"] != recipe["executables"]
                or package["license"] != recipe["license"] or package["source"] != recipe["url"]
                or package["unpacked_bytes"] > recipe["max_unpacked_bytes"]):
            raise ValueError("cached manifest differs from recipe")
        archive = toolchains.archive_path(manifest, package)
        toolchains.inspect_archive(archive, package)
        return manifest
    if offline:
        raise ValueError("pinned archive is not cached")
    maximum = recipe["max_archive_bytes"]
    unpack_limit = recipe["max_unpacked_bytes"]
    if shutil.disk_usage(cache).free < maximum + unpack_limit + 16 * 1024**2:
        raise ValueError("insufficient space for archive and installation")
    with tempfile.TemporaryDirectory(prefix=".download-", dir=cache) as tmp:
        stage = Path(tmp) / "bundle"
        stage.mkdir()
        archive = stage / "archive.zip"
        h, size = hashlib.sha256(), 0
        with urllib.request.urlopen(recipe["url"], timeout=60) as response, archive.open("xb") as out:
            for chunk in iter(lambda: response.read(1024 * 1024), b""):
                size += len(chunk)
                if size > maximum:
                    raise ValueError("archive exceeds download limit")
                h.update(chunk)
                out.write(chunk)
            out.flush()
            os.fsync(out.fileno())
        if h.hexdigest() != recipe["sha256"]:
            raise ValueError("download SHA-256 mismatch")
        with zipfile.ZipFile(archive) as z:
            unpacked = sum(info.file_size for info in z.infolist())
        if unpacked > unpack_limit:
            raise ValueError("archive exceeds unpack limit")
        package = dict(version=version, archive="archive.zip", sha256=recipe["sha256"],
                       unpacked_bytes=unpacked, executables=recipe["executables"],
                       license=recipe["license"], source=recipe["url"])
        toolchains.inspect_archive(archive, package)
        (stage / "manifest.json").write_text(json.dumps(
            {"schema": 1, "packages": {key: package}}, indent=2) + "\n", encoding="utf-8")
        os.rename(stage, target)
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["fetch", "install"])
    parser.add_argument("package")
    parser.add_argument("--cache", type=Path, default=Path.home() / ".cache/olympics/toolchains")
    parser.add_argument("--root", type=Path, default=Path.home() / ".local/share/olympics/toolchains")
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    recipes = json.loads(RECIPES.read_text(encoding="utf-8"))
    if args.package not in recipes:
        parser.error("unknown package; available: " + ", ".join(recipes))
    recipe = recipes[args.package]
    if platform.system() != recipe["system"] or platform.machine() != recipe["machine"]:
        parser.error("recipe does not match this platform")
    manifest = prepare(args.package, recipe, args.cache, args.offline)
    print("Verified bundle:", manifest)
    if args.command == "install":
        toolchains.install(argparse.Namespace(manifest=manifest, root=args.root, package=[args.package]))
        toolchains.status(argparse.Namespace(manifest=manifest, root=args.root))


if __name__ == "__main__":
    main()
