import ast
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CodegenTests(unittest.TestCase):
    def test_generated_output_names_are_unique(self):
        tree = ast.parse((ROOT / "src/championship_codegen.py").read_text())
        main = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "generate")
        mappings = [
            node for node in ast.walk(main)
            if isinstance(node, ast.Dict)
            and all(isinstance(value, ast.Constant) and isinstance(value.value, str) for value in node.values)
            and any(isinstance(key, ast.Constant) and key.value == "objc" for key in node.keys)
        ]
        self.assertEqual(len(mappings), 1)
        outputs = [ast.literal_eval(value) for value in mappings[0].values]
        self.assertEqual(len(outputs), len(set(outputs)), "Generated files must not overwrite each other")

    def test_all_targets_generate_from_clean_checkout(self):
        tree = ast.parse((ROOT / "src/championship_codegen.py").read_text())
        main = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "generate")
        mapping = next(node for node in ast.walk(main) if isinstance(node, ast.Dict)
                       and any(isinstance(k, ast.Constant) and k.value == "objc" for k in node.keys)
                       and all(isinstance(v, ast.Constant) for v in node.values))
        outputs = {ast.literal_eval(v) for v in mapping.values}
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            shutil.copytree(ROOT / "src", root / "src", ignore=shutil.ignore_patterns("__pycache__"))
            self.assertFalse((root / "build").exists())
            p = subprocess.run([sys.executable, str(root / "src/championship_codegen.py"), "--all"],
                               cwd=root, capture_output=True, text=True, timeout=120)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual({f.name for f in (root / "build").iterdir() if f.is_file()}, outputs)
            p = subprocess.run([sys.executable, str(root / "build/championship_generated.py"), "startup", "0"],
                               capture_output=True, text=True, timeout=10)
            self.assertEqual((p.returncode, p.stdout), (0, "42\n"))

    def test_manifest_matches_registered_participants_and_events(self):
        spec = json.loads((ROOT / "src/championship.json").read_text())
        manifest = json.loads((ROOT / "src/championship_manifest.json").read_text())
        rows = manifest["implementations"]
        ids = [row["id"] for row in rows]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(set(ids), set(spec["languages"]))
        for row in rows:
            with self.subTest(runtime=row["id"]):
                self.assertEqual(set(row["events"]), set(spec["events"]))
                self.assertTrue((ROOT / row["source"]).is_file())


if __name__ == "__main__":
    unittest.main()
