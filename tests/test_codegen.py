import ast
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CodegenTests(unittest.TestCase):
    def test_generated_output_names_are_unique(self):
        tree = ast.parse((ROOT / "src/championship_codegen.py").read_text())
        main = next(node for node in tree.body if isinstance(node, ast.FunctionDef) and node.name == "main")
        mappings = [
            node for node in ast.walk(main)
            if isinstance(node, ast.Dict)
            and all(isinstance(value, ast.Constant) and isinstance(value.value, str) for value in node.values)
            and any(isinstance(key, ast.Constant) and key.value == "objc" for key in node.keys)
        ]
        self.assertEqual(len(mappings), 1)
        outputs = [ast.literal_eval(value) for value in mappings[0].values]
        self.assertEqual(len(outputs), len(set(outputs)), "Generated files must not overwrite each other")

    def test_championship_generates_every_target(self):
        tree = ast.parse((ROOT / "src/championship_codegen.py").read_text())
        choices = next(
            node.value for node in ast.walk(tree)
            if isinstance(node, ast.keyword) and node.arg == "choices"
            and isinstance(node.value, ast.Tuple)
        )
        expected = set(ast.literal_eval(choices))
        for path in ("championship.py", "scripts/check-championship.py"):
            with self.subTest(path=path):
                source = ast.parse((ROOT / path).read_text())
                targets = set()
                for node in ast.walk(source):
                    if isinstance(node, (ast.For, ast.comprehension)):
                        if isinstance(node.target, ast.Name) and node.target.id == "target":
                            if isinstance(node.iter, ast.Tuple):
                                targets.update(ast.literal_eval(node.iter))
                if path.startswith("scripts/"):
                    targets.add("python")  # The checker generates the default target separately.
                self.assertEqual(expected, targets)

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
