import unittest
from prediction_lab import choose, distribution


class PredictionTests(unittest.TestCase):
    def test_known_probability(self):
        self.assertAlmostEqual(distribution({"open": 6, "closed": 3, "pending": 1})["open"], 0.6)

    def test_normalized(self):
        self.assertAlmostEqual(sum(distribution({"open": 6, "closed": 3}).values()), 1)

    def test_greedy(self):
        self.assertEqual(choose({"open": 6, "closed": 3}), "open")

    def test_changed_observations(self):
        self.assertEqual(choose({"open": 1, "closed": 9}), "closed")

    def test_empty(self):
        with self.assertRaises(ValueError):
            distribution({})

    def test_zero(self):
        with self.assertRaises(ValueError):
            distribution({"open": 0})

    def test_negative(self):
        with self.assertRaises(ValueError):
            distribution({"open": -1})


if __name__ == "__main__":
    unittest.main()
