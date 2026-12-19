import json
import unittest
from pathlib import Path
from src.independent_oracle import REFERENCES
from src.championship_impl import EVENTS

ROOT = Path(__file__).resolve().parents[1]


class IndependentOracleTests(unittest.TestCase):
    def test_fixed_vectors_and_implementations(self):
        vectors = json.loads((ROOT / "src/oracle_vectors.json").read_text())
        for event, reference in REFERENCES.items():
            self.assertGreaterEqual(len(vectors[event]), 2)
            for n, expected in vectors[event].items():
                with self.subTest(event=event, n=n):
                    self.assertEqual(reference(int(n)), expected)
                    self.assertEqual(EVENTS[event](int(n)), expected)


if __name__ == "__main__":
    unittest.main()
