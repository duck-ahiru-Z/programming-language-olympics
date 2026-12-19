import importlib.util
import unittest
from pathlib import Path

spec = importlib.util.spec_from_file_location("shards", Path(__file__).resolve().parents[1]/"scripts/report-shards.py")
shards = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shards)


class ShardReportTests(unittest.TestCase):
    def test_settings_and_duplicates(self):
        a = {key: "same" for key in shards.COMPARABLE}
        a["languages"] = {"a": {}}
        b = dict(a, languages={"b": {}})
        self.assertEqual(shards.validate([a, b]), {"a", "b"})
        with self.assertRaises(ValueError):
            shards.validate([a, a])
        with self.assertRaises(ValueError):
            shards.validate([a, dict(b, seed=99)])

    def test_ranks_are_recomputed_and_blocked_if_incomplete(self):
        rows = [dict(event="x", size=1, rank_eligible=True, exclusion_reasons=[],
                     median_wall_ms=n, median_max_rss_kib=n) for n in (3, 1)]
        shards.rank_rows(rows, True)
        self.assertEqual([r["speed_rank"] for r in rows], [2, 1])
        shards.rank_rows(rows, False)
        self.assertTrue(all(not r["rank_eligible"] and r["speed_rank"] is None for r in rows))
