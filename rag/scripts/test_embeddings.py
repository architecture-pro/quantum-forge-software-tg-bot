import os
from pathlib import Path

import numpy as np
import requests
from dotenv import load_dotenv


ROOT_DIR = Path(__file__).resolve().parents[2]

load_dotenv(ROOT_DIR / ".env")

FOLDER_ID = os.environ["YANDEX_FOLDER_ID"]
API_KEY = os.environ["YANDEX_API_KEY"]

URL = "https://llm.api.cloud.yandex.net/foundationModels/v1/textEmbedding"


def get_embedding(
    text: str,
    model: str = "text-search-doc"
) -> np.ndarray:
    response = requests.post(
        URL,
        headers={
            "Authorization": f"Api-Key {API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "modelUri": f"emb://{FOLDER_ID}/{model}/latest",
            "text": text
        },
        timeout=30
    )

    response.raise_for_status()

    return np.array(response.json()["embedding"])


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    return float(
        np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))
    )


def main():
    query = "Who is the father of Lorian Starveil?"

    documents = [
        "Xarn Velgor is the father of Lorian Starveil.",
        "Lorian Starveil is a member of the Luminari Order.",
        "The weather in Helsinki is cold today."
    ]

    query_vector = get_embedding(query, "text-search-query")

    results = []

    for document in documents:
        document_vector = get_embedding(document)

        score = cosine_similarity(
            query_vector,
            document_vector
        )

        results.append((score, document))

    results.sort(key=lambda item: item[0], reverse=True)

    print("Query:", query)
    print("\nSearch results:")

    for score, document in results:
        print(f"{score:.4f} | {document}")


if __name__ == "__main__":
    main()