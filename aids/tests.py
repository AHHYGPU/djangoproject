import unittest
from unittest.mock import patch
from aids.client import get_deepseek_api_key


class DeepSeekClientConfigTests(unittest.TestCase):
    def test_get_deepseek_api_key_returns_trimmed_value(self):
        api_key = get_deepseek_api_key({"DEEPSEEK_API_KEY": "  test-key  "})
        self.assertEqual(api_key, "test-key")

    def test_get_deepseek_api_key_raises_without_value(self):
        with self.assertRaises(RuntimeError):
            get_deepseek_api_key({})

    @patch.dict("os.environ", {"DEEPSEEK_API_KEY": "env-key"}, clear=True)
    def test_get_deepseek_api_key_reads_from_process_env(self):
        self.assertEqual(get_deepseek_api_key(), "env-key")
