import json
import unittest
from unittest.mock import MagicMock, patch
from urllib.error import URLError

from ollama_client import OllamaClient, OllamaError


class OllamaClientTests(unittest.TestCase):

    def setUp(self):
        self.client = OllamaClient(
            model="qwen3:1.7b",
            base_url="http://localhost:11434",
            timeout=60,
        )

    @patch("ollama_client.urlopen")
    def test_chat_returns_assistant_content(self, mock_urlopen):
        response = MagicMock()
        response.read.return_value = json.dumps({
            "message": {
                "role": "assistant",
                "content": "Five research dimensions."
            }
        }).encode("utf-8")

        mock_urlopen.return_value.__enter__.return_value = response

        result = self.client.chat(
            system="You are a researcher.",
            user="Identify five research dimensions.",
        )

        self.assertEqual(result, "Five research dimensions.")

    @patch("ollama_client.urlopen")
    def test_chat_sends_expected_configuration(self, mock_urlopen):
        response = MagicMock()
        response.read.return_value = json.dumps({
            "message": {
                "role": "assistant",
                "content": "Done."
            }
        }).encode("utf-8")

        mock_urlopen.return_value.__enter__.return_value = response

        self.client.chat(
            system="System prompt",
            user="User prompt",
        )

        request = mock_urlopen.call_args.args[0]
        payload = json.loads(request.data.decode("utf-8"))

        self.assertEqual(payload["model"], "qwen3:1.7b")
        self.assertEqual(payload["messages"][0]["role"], "system")
        self.assertEqual(payload["messages"][1]["role"], "user")
        self.assertFalse(payload["stream"])
        self.assertEqual(payload["options"]["num_ctx"], 4096)

    @patch("ollama_client.urlopen")
    def test_connection_failure_raises_ollama_error(self, mock_urlopen):
        mock_urlopen.side_effect = URLError("Connection refused")

        with self.assertRaises(OllamaError):
            self.client.chat(system="System", user="Hello")

    @patch("ollama_client.urlopen")
    def test_invalid_response_raises_ollama_error(self, mock_urlopen):
        response = MagicMock()
        response.read.return_value = b"not valid json"

        mock_urlopen.return_value.__enter__.return_value = response

        with self.assertRaises(OllamaError):
            self.client.chat(system="System", user="Hello")


if __name__ == "__main__":
    unittest.main()
