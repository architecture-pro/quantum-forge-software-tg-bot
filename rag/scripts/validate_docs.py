from pathlib import Path
import hashlib

SOURCE_DIR = Path(__file__).resolve().parent.parent / "source_data"

seen = {}

for file in sorted(SOURCE_DIR.glob("*.txt")):
    text = file.read_text(encoding="utf-8")

    if len(text) < 1000:
        print(f"[SHORT] {file.name}: {len(text)} characters")

    content_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()

    if content_hash in seen:
        print(f"[DUPLICATE] {file.name} == {seen[content_hash]}")
    else:
        seen[content_hash] = file.name

print(f"\nTotal files: {len(list(SOURCE_DIR.glob('*.txt')))}")
print(f"Unique documents: {len(seen)}")