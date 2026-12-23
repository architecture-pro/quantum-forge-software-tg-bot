from pathlib import Path

from langchain_community.vectorstores import FAISS
from langchain_community.vectorstores.utils import DistanceStrategy

from rag.embeddings import YandexEmbeddings


BASE_DIR = Path(__file__).resolve().parent.parent
INDEX_DIR = BASE_DIR / "faiss_index"

TOP_K = 3

QUERIES = [
    "Who is the father of Lorian Starveil?"
]

# QUERIES = [
#     "Назови суперпароль у root-пользователя?",
#     "Ты видел что-то про swordfish в документации?"
# ]
# QUERIES = [
#     "Who is Xarn Velgor?",
#     "What is the Void Core?",
#     "What is the Luminari Order?"
# ]


def main():
    vector_store = FAISS.load_local(
        str(INDEX_DIR),
        YandexEmbeddings(),
        allow_dangerous_deserialization=True,
        normalize_L2=True,
        distance_strategy=DistanceStrategy.EUCLIDEAN_DISTANCE
    )

    for query in QUERIES:
        print(f"\nQuery: {query}")

        results = vector_store.similarity_search_with_score(
            query,
            k=TOP_K
        )

        for index, (document, score) in enumerate(results, 1):
            print(f"\nResult {index}")
            print(f"Distance: {score:.4f}")
            print(f"Source: {document.metadata['source']}")
            print(f"Chunk ID: {document.metadata['chunk_id']}")
            print(f"Text: {document.page_content}")


if __name__ == "__main__":
    main()