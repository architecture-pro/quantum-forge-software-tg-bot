import os
from pathlib import Path

import requests
from dotenv import load_dotenv


ROOT_DIR = Path(__file__).resolve().parents[2]

load_dotenv(ROOT_DIR / ".env")

FOLDER_ID = os.environ["YANDEX_FOLDER_ID"]
API_KEY = os.environ["YANDEX_API_KEY"]

URL = "https://llm.api.cloud.yandex.net/foundationModels/v1/completion"

response = requests.post(
    URL,
    headers={
        "Authorization": f"Api-Key {API_KEY}",
        "Content-Type": "application/json"
    },
    json={
        "modelUri": f"gpt://{FOLDER_ID}/yandexgpt/latest",
        "completionOptions": {
            "stream": False,
            "temperature": 0.1,
            "maxTokens": 500
        },
        "messages": [
            {
                "role": "system",
                "text": "Ты справочный помощник. Отвечай кратко."
            },
            {
                "role": "user",
                "text": "Что такое RAG?"
            }
        ]
    },
    timeout=60
)

print("Status:", response.status_code)

if not response.ok:
    print("Error:", response.text)

response.raise_for_status()

data = response.json()

print(data["result"]["alternatives"][0]["message"]["text"])