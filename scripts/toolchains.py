#!/usr/bin/env python3
"""Manage explicitly trusted, local toolchain bundles without root privileges."""
import argparse
import fcntl
import hashlib
import json
import os
import re
import shlex
import shutil
import stat
import tempfile
import zipfile
from pathlib import Path

NAME = re.compile(r"[a-zA-Z0-9][a-zA-Z0-9_.+-]{0,79}\Z")


def name(value):
    if not isinstance(value, str) or not NAME.fullmatch(value) or value in (".", ".."):
        raise ValueError("invalid package name or version")
    return value


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def relative(value):
    if not isinstance(value, str) or "\\" in value or ":" in value:
        raise ValueError("invalid relative path")
    p = Path(value)
    if p.is_absolute() or not p.parts or any(x in (".", "..") for x in p.parts):
        raise ValueError("unsafe relative path")
    return p


def contained(root, value):
    p = root / relative(value)
    if not p.resolve().is_relative_to(root.resolve()):
        raise ValueError("path escapes root")
    return p


def load_manifest(path):
    data = json.loads(path.read_text(encoding="utf-8"))
    if data.get("schema") != 1 or not isinstance(data.get("packages"), dict):
        raise ValueError("unsupported manifest")
    for key, p in data["packages"].items():
        name(key)
        name(p["version"])
        relative(p["archive"])
        if not re.fullmatch(r"[0-9a-f]{64}", p["sha256"]):
            raise ValueError("invalid SHA-256")
        if not isinstance(p["unpacked_bytes"], int) or p["unpacked_bytes"] < 0:
            raise ValueError("invalid size")
        if not p.get("license") or not p.get("source"):
            raise ValueError("license and source are required")
        for exe in p["executables"]:
            relative(exe)
    return data


def archive_path(manifest, package):
    path = contained(manifest.parent, package["archive"])
    if not path.is_file() or digest(path) != package["sha256"]:
        raise ValueError("archive missing or SHA-256 mismatch: " + package["archive"])
    return path


def inspect_archive(path, package):
    seen, total = set(), 0
    with zipfile.ZipFile(path) as z:
        for info in z.infolist():
            p = relative(info.filename.rstrip("/"))
            key = p.as_posix()
            mode = info.external_attr >> 16
            if key == ".olympics-receipt.json" or key in seen or stat.S_ISLNK(mode):
                raise ValueError("duplicate, reserved or symlink entry: " + key)
            if stat.S_IFMT(mode) not in (0, stat.S_IFREG, stat.S_IFDIR):
                raise ValueError("special file: " + key)
            seen.add(key)
            total += info.file_size
            if total > package["unpacked_bytes"]:
                raise ValueError("archive exceeds declared unpacked size")
        if total != package["unpacked_bytes"]:
            raise ValueError("archive size differs from manifest")
        if not set(package["executables"]).issubset(seen):
            raise ValueError("missing executable")
    return total


def pack(args):
    source, dest = args.directory.resolve(), args.destination.resolve()
    if not source.is_dir() or dest.exists() or dest.is_relative_to(source):
        raise ValueError("destination must be new and outside source")
    key, version = name(args.package), name(args.version)
    executables = [relative(p).as_posix() for p in args.executable]
    dest.mkdir(parents=True)
    archive = dest / (key + "-" + version + ".zip")
    total = 0
    try:
        with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED) as z:
            for p in sorted(source.rglob("*")):
                if p.is_symlink():
                    raise ValueError("symlinks are not supported: " + str(p))
                if p.is_dir():
                    continue
                if not p.is_file():
                    raise ValueError("special file: " + str(p))
                rel = p.relative_to(source).as_posix()
                if rel == ".olympics-receipt.json":
                    raise ValueError("reserved file")
                info = zipfile.ZipInfo(rel, (1980, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_DEFLATED
                info.external_attr = (stat.S_IFREG | (0o755 if rel in executables else 0o644)) << 16
                with p.open("rb") as src, z.open(info, "w") as out:
                    shutil.copyfileobj(src, out)
                total += p.stat().st_size
        package = dict(version=version, archive=archive.name, sha256=digest(archive),
                       unpacked_bytes=total, executables=executables,
                       license=args.license, source=args.source)
        inspect_archive(archive, package)
        (dest / "manifest.json").write_text(json.dumps(dict(schema=1, packages={key:package}),
                                                        indent=2) + "\n", encoding="utf-8")
    except BaseException:
        shutil.rmtree(dest)
        raise
    print(dest / "manifest.json")


def verify_install(target, package, archive):
    receipt = target / ".olympics-receipt.json"
    if not receipt.is_file() or receipt.is_symlink():
        return False
    data = json.loads(receipt.read_text(encoding="utf-8"))
    if data.get("archive_sha256") != package["sha256"]:
        return False
    expected_files = {}
    with zipfile.ZipFile(archive) as z:
        for info in z.infolist():
            if info.is_dir():
                continue
            rel = relative(info.filename).as_posix()
            h = hashlib.sha256()
            with z.open(info) as f:
                for block in iter(lambda: f.read(1024 * 1024), b""):
                    h.update(block)
            expected_files[rel] = h.hexdigest()
    if data["files"] != expected_files:
        return False
    for rel, expected in expected_files.items():
        path = contained(target, rel)
        if path.is_symlink() or not path.is_file() or digest(path) != expected:
            return False
    return True


def install(args):
    manifest = args.manifest.resolve()
    packages = load_manifest(manifest)["packages"]
    root = args.root.resolve()
    root.mkdir(parents=True, exist_ok=True)
    with (root / ".install.lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        for key in args.package:
            if key not in packages:
                raise ValueError("unknown package: " + key)
            p = packages[key]
            archive = archive_path(manifest, p)
            inspect_archive(archive, p)
            target = contained(root, key + "/" + p["version"])
            if target.exists():
                if verify_install(target, p, archive):
                    print(key, "already installed")
                    continue
                raise ValueError("existing installation differs; choose a new root or inspect it")
            if shutil.disk_usage(root).free < p["unpacked_bytes"] + 16 * 1024 * 1024:
                raise ValueError("insufficient free space")
            target.parent.mkdir(parents=True, exist_ok=True)
            # A failed package is retried from the beginning; completed packages remain usable.
            with tempfile.TemporaryDirectory(prefix=".stage-", dir=target.parent) as tmp:
                stage = Path(tmp) / "payload"
                stage.mkdir()
                files = {}
                with zipfile.ZipFile(archive) as z:
                    for info in z.infolist():
                        rel = relative(info.filename.rstrip("/")).as_posix()
                        out = contained(stage, rel)
                        if info.is_dir():
                            out.mkdir(parents=True, exist_ok=True)
                            continue
                        out.parent.mkdir(parents=True, exist_ok=True)
                        with z.open(info) as src, out.open("xb") as dst:
                            shutil.copyfileobj(src, dst)
                        out.chmod(0o755 if rel in p["executables"] else 0o644)
                        files[rel] = digest(out)
                (stage / ".olympics-receipt.json").write_text(
                    json.dumps(dict(archive_sha256=p["sha256"], files=files), sort_keys=True),
                    encoding="utf-8")
                os.rename(stage, target)
            print(key, "installed", target)


def backup(args):
    manifest = args.manifest.resolve()
    data = load_manifest(manifest)
    dest = args.destination.resolve()
    if dest.exists():
        raise ValueError("backup destination must not exist")
    archives = [archive_path(manifest, p) for p in data["packages"].values()]
    for p, archive in zip(data["packages"].values(), archives):
        inspect_archive(archive, p)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".backup-", dir=dest.parent) as tmp:
        stage = Path(tmp) / "bundle"
        stage.mkdir()
        for p, archive in zip(data["packages"].values(), archives):
            out = contained(stage, p["archive"])
            out.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(archive, out)
            if digest(out) != p["sha256"]:
                raise ValueError("backup verification failed")
        shutil.copyfile(manifest, stage / "manifest.json")
        os.rename(stage, dest)
    print(dest)


def status(args):
    manifest = args.manifest.resolve()
    for key, p in load_manifest(manifest)["packages"].items():
        target = contained(args.root.resolve(), key + "/" + p["version"])
        archive = archive_path(manifest, p)
        inspect_archive(archive, p)
        good = target.exists() and verify_install(target, p, archive)
        print(key, p["version"], "verified" if good else "missing_or_changed")
        if good:
            for directory in sorted({str((target / relative(x)).parent) for x in p["executables"]}):
                print("export PATH=" + shlex.quote(directory) + ':"$PATH"')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("pack")
    p.add_argument("directory", type=Path)
    p.add_argument("destination", type=Path)
    for flag in ("package", "version", "license", "source"):
        p.add_argument("--" + flag, required=True)
    p.add_argument("--executable", action="append", required=True)
    for command in ("status", "install", "backup"):
        p = sub.add_parser(command)
        p.add_argument("--manifest", type=Path, required=True)
        if command == "backup":
            p.add_argument("destination", type=Path)
        else:
            p.add_argument("--root", type=Path, default=Path.home() / ".local/share/olympics/toolchains")
        if command == "install":
            p.add_argument("--package", action="append", required=True)
    args = parser.parse_args()
    try:
        {"pack":pack, "status":status, "install":install, "backup":backup}[args.command](args)
    except (ValueError, OSError, KeyError, zipfile.BadZipFile) as exc:
        parser.exit(1, "toolchains: " + str(exc) + "\n")


if __name__ == "__main__":
    main()
