import unittest
from budget_lab import budget


class BudgetTests(unittest.TestCase):
    def test_fits(self): self.assertEqual(budget(8, 6, 20), (True, 6))
    def test_exact_fit(self): self.assertEqual(budget(14, 6, 20), (True, 0))
    def test_overflow(self): self.assertEqual(budget(15, 6, 20), (False, -1))
    def test_empty(self): self.assertEqual(budget(0, 0, 20), (True, 20))
    def test_large(self): self.assertEqual(budget(2147483647, 2147483647, 2147483647), (False, -2147483647))
    def test_invalid(self):
        for values in [(-1, 6, 20), (8, -1, 20), (8, 6, 0), (8.5, 6, 20), (True, 6, 20)]:
            with self.subTest(values=values), self.assertRaises(ValueError): budget(*values)


if __name__ == "__main__": unittest.main()
