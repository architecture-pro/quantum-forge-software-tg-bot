import json
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock


LOG_PATH = Path(__file__).resolve().parent / "logs" / "logs.jsonl"
LOG_PATH.parent.mkdir(parents=True, exist_ok=True)

LOCK = Lock()


def log_query(
    question: str,
    answer: str,
    documents: list,
    error: str | None = None
):
    success = (
        error is None
        and bool(answer.strip())
        and "я не знаю" not in answer.lower()
    )

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "question": question,
        "answer": answer,
        "chunks_found": bool(documents),
        "chunks_count": len(documents),
        "answer_length": len(answer),
        "success": success,
        "sources": sorted({
            doc.metadata["source"]
            for doc in documents
        }),
        "error": error
    }

    with LOCK:
        with LOG_PATH.open("a", encoding="utf-8") as file:
            file.write(
                json.dumps(record, ensure_ascii=False) + "\n"
            )