from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter


BASE_DIR = Path(__file__).resolve().parent.parent
KNOWLEDGE_BASE_DIR = BASE_DIR / "knowledge_base"

CHUNK_SIZE = 200
CHUNK_OVERLAP = 30


def load_documents() -> list[Document]:
    documents = []

    for file in sorted(KNOWLEDGE_BASE_DIR.glob("*.txt")):
        documents.append(
            Document(
                page_content=file.read_text(encoding="utf-8"),
                metadata={"source": file.name}
            )
        )

    return documents


def split_documents(documents: list[Document]) -> list[Document]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=lambda text: len(text.split()),
        separators=["\n\n", "\n", " ", ""],
        add_start_index=True
    )

    chunks = splitter.split_documents(documents)

    for index, chunk in enumerate(chunks):
        chunk.metadata["chunk_id"] = f"chunk_{index:05d}"

    return chunks


def main():
    documents = load_documents()
    chunks = split_documents(documents)

    print(f"Documents: {len(documents)}")
    print(f"Chunks: {len(chunks)}")

    print("\n--- Example chunk ---")
    print(chunks[0].page_content)

    print("\n--- Metadata ---")
    print(chunks[0].metadata)


if __name__ == "__main__":
    main()