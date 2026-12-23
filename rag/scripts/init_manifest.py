import hashlib
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
KNOWLEDGE_BASE_DIR = BASE_DIR / "knowledge_base"
MANIFEST_PATH = BASE_DIR / "index_manifest.json"


def calculate_hash(file: Path) -> str:
    return hashlib.sha256(file.read_bytes()).hexdigest()


def scan_documents() -> dict[str, str]:
    return {
        file.name: calculate_hash(file)
        for file in sorted(KNOWLEDGE_BASE_DIR.glob("*.txt"))
    }


def main():
    if MANIFEST_PATH.exists():
        raise FileExistsError("Manifest already exists")

    manifest = scan_documents()

    MANIFEST_PATH.write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    print(f"Documents: {len(manifest)}")
    print(f"Manifest created: {MANIFEST_PATH}")


if __name__ == "__main__":
    main()