import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def call(script, *args, ok=True):
    result = subprocess.run([sys.executable, str(ROOT / "scripts" / script), *map(str,args)],
                            capture_output=True, text=True)
    if ok and result.returncode:
        raise AssertionError(result.stderr)
    if not ok and not result.returncode:
        raise AssertionError("expected failure")
    return result


class BundleTests(unittest.TestCase):
    def test_install_resume_backup_and_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "source"
            (source / "bin").mkdir(parents=True)
            (source / "bin/demo").write_text("#!/bin/sh\necho demo\n")
            call("toolchains.py", "pack", source, root / "bundle", "--package", "demo",
                 "--version", "1.0", "--license", "MIT", "--source", "local-test",
                 "--executable", "bin/demo")
            manifest = root / "bundle/manifest.json"
            dest = root / "installed"
            args = ("install", "--manifest", manifest, "--root", dest, "--package", "demo")
            call("toolchains.py", *args)
            self.assertTrue(os.access(dest / "demo/1.0/bin/demo", os.X_OK))
            self.assertIn("already installed", call("toolchains.py", *args).stdout)
            call("toolchains.py", "backup", "--manifest", manifest, root / "backup")
            call("toolchains.py", "install", "--manifest", root / "backup/manifest.json",
                 "--root", root / "restored", "--package", "demo")
            (dest / "demo/1.0/bin/demo").write_text("changed")
            call("toolchains.py", *args, ok=False)
            archive = next((root / "bundle").glob("*.zip"))
            archive.write_bytes(b"bad")
            call("toolchains.py", "install", "--manifest", manifest, "--root",
                 root / "fresh", "--package", "demo", ok=False)

    def test_checkpoint_detects_tamper(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "results"
            (source / "trials").mkdir(parents=True)
            (source / "manifest.json").write_text("{}")
            (source / "trials/one.json").write_text('{"status":"ok"}')
            call("checkpoint.py", "snapshot", source, root / "backup")
            call("checkpoint.py", "restore", root / "backup", root / "restored")
            self.assertEqual((root / "restored/trials/one.json").read_text(), '{"status":"ok"}')
            (root / "backup/trials/one.json").write_text("changed")
            call("checkpoint.py", "restore", root / "backup", root / "bad", ok=False)
            self.assertFalse((root / "bad").exists())

    def test_plan_shards(self):
        with tempfile.TemporaryDirectory() as tmp:
            plan = Path(tmp) / "plan.json"
            call("plan-experiment.py", "create", "--output", plan, "--environment-id", "lab-a",
                 "--languages", "python-cpython", "--events", "integer", "--sizes", "integer=10000",
                 "--per-shard", "1")
            data = json.loads(plan.read_text())
            self.assertEqual(data["shards"], [["python-cpython"]])
            self.assertEqual(data["sizes"]["integer"], [10000])


if __name__ == "__main__":
    unittest.main()
