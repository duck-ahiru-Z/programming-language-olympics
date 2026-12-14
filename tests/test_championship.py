import json
import unittest
from pathlib import Path
from src.championship_impl import EVENTS

class ChampionshipTests(unittest.TestCase):
    def test_registry(self):
        spec = json.loads((Path(__file__).resolve().parents[1]/"src/championship.json").read_text())
        self.assertEqual(set(EVENTS), set(spec["events"]))
        self.assertGreaterEqual(len(EVENTS), 50)
    def test_known(self):
        self.assertEqual(EVENTS["startup"](0), 42)
        self.assertEqual(EVENTS["sieve"](10000), 1229)
        self.assertEqual(EVENTS["fibonacci"](10), 55)
        self.assertEqual(EVENTS["popcount"](4), 4)
    def test_first_size(self):
        spec = json.loads((Path(__file__).resolve().parents[1]/"src/championship.json").read_text())
        for name, sizes in spec["events"].items():
            with self.subTest(name=name):
                self.assertIsInstance(EVENTS[name](sizes[0]), int)

if __name__ == "__main__":
    unittest.main()
