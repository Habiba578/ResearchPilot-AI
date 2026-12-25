
import requests


class OllamaClient:

    def __init__(
        self,
        model="granite3.3:2b",
        base_url="http://localhost:11434"
    ):
        self.model = model
        self.url = f"{base_url}/api/chat"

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
