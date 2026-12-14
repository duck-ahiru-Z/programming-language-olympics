import json
import unittest
from pathlib import Path
from src.championship_impl import EVENTS

ROOT = Path(__file__).resolve().parents[1]

class ChampionshipTests(unittest.TestCase):
    def test_registry_has_all_51_events(self):
        spec = json.loads((ROOT / "src/championship.json").read_text())
        self.assertEqual(set(EVENTS), set(spec["events"]))
        self.assertEqual(len(EVENTS), 51)

    def test_known_independent_vectors(self):
        vectors = json.loads((ROOT / "src/oracle_vectors.json").read_text())
        for event, cases in vectors.items():
            for n, expected in cases.items():
                with self.subTest(event=event, size=int(n)):
                    self.assertEqual(EVENTS[event](int(n)), expected)

    def test_output_domain_and_input_minimums(self):
        spec = json.loads((ROOT / "src/championship.json").read_text())
        for event, sizes in spec["events"].items():
            with self.subTest(event=event):
                self.assertTrue(sizes)
                self.assertTrue(all(isinstance(n, int) and n >= 0 for n in sizes))
                self.assertTrue(all(isinstance(EVENTS[event](n), int) for n in sizes[:1]))

    def test_catalog_is_truthful_and_source_backed(self):
        catalog = json.loads((ROOT / "src/championship_manifest.json").read_text())
        spec = json.loads((ROOT / "src/championship.json").read_text())
        self.assertEqual(len(catalog["implementations"]), len(spec["languages"]))
        for item in catalog["implementations"]:
            self.assertEqual(item["verification_status"], "unverified")
            self.assertTrue((ROOT / item["source"]).is_file())
            self.assertEqual(set(item["events"]), set(spec["events"]))

if __name__ == "__main__":
    unittest.main()
