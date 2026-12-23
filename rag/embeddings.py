import os
from pathlib import Path

import requests
from dotenv import load_dotenv
from langchain_core.embeddings import Embeddings


ROOT_DIR = Path(__file__).resolve().parent.parent

load_dotenv(ROOT_DIR / ".env")


class YandexEmbeddings(Embeddings):
    URL = "https://llm.api.cloud.yandex.net/foundationModels/v1/textEmbedding"

    def __init__(self):
        self.folder_id = os.environ["YANDEX_FOLDER_ID"]
        self.api_key = os.environ["YANDEX_API_KEY"]

    def _embed(self, text: str, model: str) -> list[float]:
        response = requests.post(
            self.URL,
            headers={
                "Authorization": f"Api-Key {self.api_key}",
                "Content-Type": "application/json"
            },
            json={
                "modelUri": f"emb://{self.folder_id}/{model}/latest",
                "text": text
            },
            timeout=30
        )

        response.raise_for_status()

        return response.json()["embedding"]

    def embed_documents(
        self,
        texts: list[str]
    ) -> list[list[float]]:
        return [
            self._embed(text, "text-search-doc")
            for text in texts
        ]

    def embed_query(self, text: str) -> list[float]:
        return self._embed(text, "text-search-query")