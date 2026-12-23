import os
from pathlib import Path

import requests
from dotenv import load_dotenv


ROOT_DIR = Path(__file__).resolve().parent.parent

load_dotenv(ROOT_DIR / ".env")


class YandexLLM:
    URL = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"

    def __init__(self):
        self.folder_id = os.environ["YANDEX_FOLDER_ID"]
        self.api_key = os.environ["YANDEX_API_KEY"]

    def generate(self, system_prompt: str, user_prompt: str) -> str:
        response = requests.post(
            self.URL,
            headers={
                "Authorization": f"Api-Key {self.api_key}",
                "Content-Type": "application/json"
            },
            json={
                "modelUri": f"gpt://{self.folder_id}/yandexgpt/latest",
                "completionOptions": {
                    "stream": False,
                    "temperature": 0.1,
                    "maxTokens": 1000
                },
                "messages": [
                    {
                        "role": "system",
                        "text": system_prompt
                    },
                    {
                        "role": "user",
                        "text": user_prompt
                    }
                ]
            },
            timeout=60
        )

        response.raise_for_status()

        return response.json()["result"]["alternatives"][0]["message"]["text"]