from pathlib import Path
from time import perf_counter

from langchain_community.vectorstores import FAISS
from langchain_community.vectorstores.utils import DistanceStrategy

from rag.embeddings import YandexEmbeddings
from rag.scripts.chunk_docs import load_documents, split_documents


BASE_DIR = Path(__file__).resolve().parent.parent
INDEX_DIR = BASE_DIR / "faiss_index"


def main():
    documents = load_documents()
    chunks = split_documents(documents)

    print(f"Documents: {len(documents)}")
    print(f"Chunks: {len(chunks)}")
    print("Building FAISS index...", flush=True)

    start = perf_counter()

    embeddings = YandexEmbeddings()

    vector_store = FAISS.from_documents(
        documents=chunks,
        embedding=embeddings,
        normalize_L2=True,
        distance_strategy=DistanceStrategy.EUCLIDEAN_DISTANCE
    )

    vector_store.save_local(str(INDEX_DIR))

    elapsed = perf_counter() - start

    print(f"Indexed vectors: {vector_store.index.ntotal}")
    print(f"Vector dimensions: {vector_store.index.d}")
    print(f"Index directory: {INDEX_DIR}")
    print(f"Elapsed time: {elapsed:.2f} seconds")


if __name__ == "__main__":
    main()