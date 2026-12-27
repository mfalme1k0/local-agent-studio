import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class OllamaError(Exception):
    """Raised when communication with Ollama fails."""


class OllamaClient:

    def __init__(
        self,
        model: str,
        base_url: str = "http://localhost:11434",
        timeout: int = 180,
        num_ctx: int = 4096,
        num_predict: int = 512,
    ):
        self.model = model
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.num_ctx = num_ctx
        self.num_predict = num_predict

    def chat(self, system: str, user: str) -> str:
        payload = {
            "model": self.model,
            "stream": False,
            "keep_alive": 0,
            "think": False,
            "options": {
                "num_ctx": self.num_ctx,
                "num_predict": self.num_predict,
            },
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
        }

        request = Request(
            url=f"{self.base_url}/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )

        try:
            with urlopen(request, timeout=self.timeout) as response:
                result = json.loads(response.read().decode("utf-8"))

            content = result.get("message", {}).get("content")

            if not isinstance(content, str):
                raise OllamaError("Ollama returned no valid message content.")

            return content

        except OllamaError:
            raise
        except (HTTPError, URLError, TimeoutError, OSError) as error:
            raise OllamaError(f"Ollama request failed: {error}") from error
        except (json.JSONDecodeError, UnicodeDecodeError) as error:
            raise OllamaError(f"Invalid response from Ollama: {error}") from error
