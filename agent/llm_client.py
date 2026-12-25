
import os
import requests


class OllamaClient:

    def __init__(self, model=None, base_url=None):

        self.model = model or os.getenv(
            "OLLAMA_MODEL",
            "granite3.3:2b"
        )

        self.base_url = (
            base_url
            or os.getenv(
                "OLLAMA_BASE_URL",
                "http://localhost:11434"
            )
        ).rstrip("/")

        self.url = f"{self.base_url}/api/chat"

    def chat(self, messages, tools):

        payload = {
            "model": self.model,
            "messages": messages,
            "tools": tools,
            "stream": False,
            "options": {
                "temperature": 0.1
            }
        }

        response = requests.post(
            self.url,
            json=payload,
            timeout=(10, 300)
        )

        response.raise_for_status()

        return response.json()
