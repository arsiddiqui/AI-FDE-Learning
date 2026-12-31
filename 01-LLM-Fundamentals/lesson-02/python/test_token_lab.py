import unittest
import tiktoken
from token_lab import SAMPLES, inspect


class TokenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.encoding = tiktoken.get_encoding("cl100k_base")

    def test_known_ids(self):
        self.assertEqual(inspect("hello world", self.encoding)["ids"], [15339, 1917])

    def test_round_trips(self):
        for sample in SAMPLES:
            with self.subTest(text=sample):
                self.assertEqual(inspect(sample, self.encoding)["decoded"], sample)

    def test_empty(self):
        self.assertEqual(inspect("", self.encoding)["count"], 0)

    def test_spacing(self):
        self.assertNotEqual(self.encoding.encode("hello world"), self.encoding.encode("hello  world"))

    def test_unknown_encoding(self):
        with self.assertRaises(ValueError):
            tiktoken.get_encoding("not_a_real_encoding")


if __name__ == "__main__":
    unittest.main()
