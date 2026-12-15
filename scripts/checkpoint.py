#!/usr/bin/env python3
"""Copy resumable experiment files with SHA-256 verification. Never overwrites."""
import argparse
import hashlib
import json
import os
import shutil
import tempfile
from pathlib import Path

ROOT_FILES = ("manifest.json", "build_status.json", "summary.csv")
DIRECTORIES = ("trials", "build_logs", "calibration")


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for part in iter(lambda: f.read(1024 * 1024), b""):
            h.update(part)
    return h.hexdigest()


def safe(root, rel):
    p = Path(rel)
    if p.is_absolute() or not p.parts or any(x in (".", "..") for x in p.parts):
        raise ValueError("unsafe checkpoint path")
    if not (len(p.parts) == 1 and p.name in ROOT_FILES or
            len(p.parts) == 2 and p.parts[0] in DIRECTORIES and p.suffix == ".json"):
        raise ValueError("unexpected checkpoint file: " + rel)
    out = root / p
    if out.is_symlink() or not out.resolve().is_relative_to(root.resolve()):
        raise ValueError("symlink or escaped checkpoint path")
    return out


def files(root):
    for name in ROOT_FILES:
        p = safe(root, name)
        if p.is_file():
            yield name, p
    for directory in DIRECTORIES:
        base = root / directory
        if base.is_symlink():
            raise ValueError("symlink directory")
        if base.is_dir():
            for p in sorted(base.glob("*.json")):
                rel = p.relative_to(root).as_posix()
                yield rel, safe(root, rel)


def transfer(source, destination, restore):
    source, destination = source.resolve(), destination.resolve()
    if destination.exists() or destination.is_relative_to(source):
        raise ValueError("destination must be new and outside source")
    if restore:
        index = json.loads((source / "checkpoint.json").read_text(encoding="utf-8"))
        if index.get("schema") != 1:
            raise ValueError("unsupported checkpoint")
        entries = [(rel, safe(source, rel), sha) for rel, sha in index["files"].items()]
    else:
        if not (source / "manifest.json").is_file():
            raise ValueError("experiment manifest missing")
        entries = [(rel, path, digest(path)) for rel, path in files(source)]
    if not any(rel == "manifest.json" for rel, _, _ in entries):
        raise ValueError("checkpoint manifest missing")
    destination.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".checkpoint-", dir=destination.parent) as tmp:
        stage = Path(tmp) / "data"
        stage.mkdir()
        checks = {}
        for rel, src, expected in entries:
            dst = safe(stage, rel)
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, dst)
            if digest(dst) != expected:
                raise ValueError("file changed during copy or checksum mismatch: " + rel)
            checks[rel] = expected
        if not restore:
            (stage / "checkpoint.json").write_text(json.dumps(dict(schema=1, files=checks),
                                                               sort_keys=True, indent=2) + "\n", encoding="utf-8")
        os.rename(stage, destination)
    print(destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("snapshot", "restore"))
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        transfer(args.source, args.destination, args.mode == "restore")
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(1, "checkpoint: " + str(exc) + "\n")


if __name__ == "__main__":
    main()
