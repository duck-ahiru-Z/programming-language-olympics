import unittest
from src.extended_oracle import edit, full_reference


class FullOracleTests(unittest.TestCase):
    def test_bit_parallel(self):
        self.assertEqual(edit("kitten", "sitting"), 3)
        self.assertEqual(edit("ABCBDAB", "BDCABA", True), 4)
        self.assertEqual(edit("", "abc"), 3)

    def test_registered_only(self):
        with self.assertRaises(ValueError):
            full_reference("sieve", 123)
        with self.assertRaises(ValueError):
            full_reference("unknown", 1)
        self.assertEqual(full_reference("sieve", 10000), 1229)
