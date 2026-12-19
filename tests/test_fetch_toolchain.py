import io
import json
import hashlib
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import importlib
fetch = importlib.import_module("fetch-toolchain")


class FetchTests(unittest.TestCase):
    def setUp(self):
        stream = io.BytesIO()
        with zipfile.ZipFile(stream, "w") as z:
            z.writestr("deno", b"example")
        self.data = stream.getvalue()
        self.recipe = dict(version="1", url="https://github.com/example/releases/deno.zip",
            sha256=hashlib.sha256(self.data).hexdigest(), executables=["deno"],
            max_archive_bytes=1024*1024, max_unpacked_bytes=1024*1024, license="MIT")

    def test_fetch_and_offline_reuse(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(fetch.urllib.request, "urlopen", return_value=io.BytesIO(self.data)):
                manifest = fetch.prepare("demo", self.recipe, Path(tmp))
            self.assertTrue(manifest.is_file())
            self.assertEqual(fetch.prepare("demo", self.recipe, Path(tmp), True), manifest)

    def test_bad_hash_leaves_no_bundle(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(fetch.urllib.request, "urlopen", return_value=io.BytesIO(self.data)):
                with self.assertRaises(ValueError):
                    fetch.prepare("demo", dict(self.recipe, sha256="0"*64), Path(tmp))
            self.assertEqual(list(Path(tmp).iterdir()), [])

    def test_offline_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                fetch.prepare("demo", self.recipe, Path(tmp), True)
