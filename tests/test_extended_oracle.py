import json
import unittest
from pathlib import Path
from src.championship_impl import EVENTS
from src.extended_oracle import reference

ROOT = Path(__file__).resolve().parents[1]


class ExtendedOracleTests(unittest.TestCase):
    def test_all_events_against_independent_definitions(self):
        events = json.loads((ROOT / "src/championship.json").read_text())["events"]
        self.assertEqual(set(events), set(EVENTS))
        for event in events:
            sizes = [1, 2, 3, 7, 8, 15, 16, 17, 23, 32, 47, 64]
            if event in ("substring_naive", "kmp", "rolling_hash"):
                sizes = [n for n in sizes if n >= 8]
            if event == "sliding_window":
                sizes = [n for n in sizes if n >= 16]
            if event in ("startup", "integer", "fibonacci"):
                sizes.insert(0, 0)
            for n in sizes:
                with self.subTest(event=event, size=n):
                    self.assertEqual(reference(event, n), EVENTS[event](n))

    def test_bounds(self):
        for event, n in [("rolling_hash", 7), ("sliding_window", 15),
                         ("gcd", 0), ("integer", 65), ("integer", -1)]:
            with self.subTest(event=event, size=n):
                with self.assertRaises(ValueError):
                    reference(event, n)


if __name__ == "__main__":
    unittest.main()
