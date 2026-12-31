import unittest
from unittest.mock import patch
from urllib.error import HTTPError, URLError
from local_lab import generate, validate


class LocalTests(unittest.TestCase):
    def test_valid(self): self.assertEqual(validate({"done": True, "response": "closed"})["response"], "closed")
    def test_bad_response(self):
        for value in [{}, {"done": False, "response": "partial"}, {"done": True, "response": 4}, []]:
            with self.subTest(value=value), self.assertRaises(ValueError): validate(value)
    def test_bad_temperature(self):
        with self.assertRaises(ValueError): generate(-1)
    @patch("local_lab.request", return_value={"done": True, "response": "closed", "eval_count": 10, "eval_duration": 2_000_000_000})
    def test_rate_and_request(self, request):
        self.assertEqual(generate(0)["tokens_per_second"], 5)
        self.assertFalse(request.call_args.args[1]["think"])
        self.assertEqual(request.call_args.args[1]["options"]["num_predict"], 64)
    @patch("local_lab.request", return_value={"done": True, "response": "", "eval_duration": 0})
    def test_zero_duration(self, request): self.assertIsNone(generate(0)["tokens_per_second"])
    def test_transport_errors(self):
        for error in [URLError("offline"), TimeoutError("timeout"), HTTPError("local", 404, "missing model", {}, None)]:
            with self.subTest(error=error), patch("local_lab.request", side_effect=error), self.assertRaises(type(error)):
                generate(0)


if __name__ == "__main__": unittest.main()
