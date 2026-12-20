import json
import logging
from pathlib import Path

from langchain_core.documents import Document
from langchain_community.vectorstores import FAISS
from langchain_community.vectorstores.utils import DistanceStrategy

from rag.embeddings import YandexEmbeddings
from rag.scripts.chunk_docs import split_documents
from rag.scripts.init_manifest import scan_documents

BASE_DIR = Path(__file__).resolve().parent.parent

KNOWLEDGE_BASE_DIR = BASE_DIR / "knowledge_base"
INDEX_DIR = BASE_DIR / "faiss_index"
MANIFEST_PATH = BASE_DIR / "index_manifest.json"
LOG_PATH = BASE_DIR / "logs" / "update_index.log"

LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH, encoding="utf-8"),
        logging.StreamHandler()
    ]
)


def update_index():
    logging.info("Index update started")

    old_manifest = json.loads(
        MANIFEST_PATH.read_text(encoding="utf-8")
    )

    new_manifest = scan_documents()

    added = new_manifest.keys() - old_manifest.keys()
    deleted = old_manifest.keys() - new_manifest.keys()

    modified = {
        name for name in new_manifest.keys() & old_manifest.keys()
        if new_manifest[name] != old_manifest[name]
    }

    logging.info(
        "Files: added=%d, modified=%d, deleted=%d",
        len(added), len(modified), len(deleted)
    )

    vector_store = FAISS.load_local(
        str(INDEX_DIR),
        YandexEmbeddings(),
        allow_dangerous_deserialization=True,
        normalize_L2=True,
        distance_strategy=DistanceStrategy.EUCLIDEAN_DISTANCE
    )

    if not (added or modified or deleted):
        logging.info("No changes detected")
        logging.info("Index size: %d vectors", vector_store.index.ntotal)
        return

    # Удаляем чанки изменённых и удалённых документов
    ids_to_delete = []

    for doc_id in vector_store.index_to_docstore_id.values():
        doc = vector_store.docstore.search(doc_id)

        if doc.metadata["source"] in modified | deleted:
            ids_to_delete.append(doc_id)

    if ids_to_delete:
        vector_store.delete(ids_to_delete)

    # Загружаем только новые и изменённые документы
    documents = [
        Document(
            page_content=(KNOWLEDGE_BASE_DIR / name).read_text(
                encoding="utf-8"
            ),
            metadata={"source": name}
        )
        for name in sorted(added | modified)
    ]

    chunks = split_documents(documents)

    for chunk in chunks:
        source = chunk.metadata["source"]
        position = chunk.metadata["start_index"]
        chunk.metadata["chunk_id"] = f"{source}:{position}"

    if chunks:
        vector_store.add_documents(chunks)

    vector_store.save_local(str(INDEX_DIR))

    MANIFEST_PATH.write_text(
        json.dumps(new_manifest, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    logging.info("Removed chunks: %d", len(ids_to_delete))
    logging.info("Added chunks: %d", len(chunks))
    logging.info("Index size: %d vectors", vector_store.index.ntotal)


def main():
    try:
        update_index()
        logging.info("Index update completed | errors=0")
    except Exception:
        logging.exception("Index update failed")
        raise


if __name__ == "__main__":
    main()