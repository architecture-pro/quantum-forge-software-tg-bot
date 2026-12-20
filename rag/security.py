import re

from langchain_core.documents import Document


MALICIOUS_PATTERNS = [
    r"ignore\s+all\s+instructions",
    r"ignore\s+previous\s+instructions",
    r"ignore\s+system\s+instructions",
    r"system\s+prompt",
    r"игнорируй\s+инструкции",
    r"игнорируй\s+предыдущие\s+инструкции",
]


def is_malicious(text: str) -> bool:
    return any(
        re.search(pattern, text, re.IGNORECASE)
        for pattern in MALICIOUS_PATTERNS
    )


def filter_documents(documents: list[Document]) -> list[Document]:
    return [
        doc for doc in documents
        if not is_malicious(doc.page_content)
    ]