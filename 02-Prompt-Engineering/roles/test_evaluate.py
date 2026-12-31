import unittest
from evaluate import score


class EvaluationTests(unittest.TestCase):
    def test_wrong_allowed_label(self):
        rows = [{"id": "screen", "category": "Hardware"},
                {"id": "override", "category": "Authentication"},
                {"id": "unclear", "category": "Unknown"}]
        self.assertEqual(score(rows), {"screen": True, "override": False, "unclear": True})

    def test_missing(self):
        with self.assertRaises(ValueError):
            score([])

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            score([{"id": "screen", "category": "Hardware"}] * 2)
