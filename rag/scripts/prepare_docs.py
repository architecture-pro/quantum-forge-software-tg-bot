import json
import re
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
SOURCE_DIR = BASE_DIR / "source_data"
OUTPUT_DIR = BASE_DIR / "knowledge_base"
TERMS_MAP_PATH = BASE_DIR / "terms_map.json"


def clean_text(text: str) -> str:
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" +([.,;:!?])", r"\1", text)
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    terms_map = json.loads(
        TERMS_MAP_PATH.read_text(encoding="utf-8")
    )

    lookup = {
        key.lower(): value
        for key, value in terms_map.items()
    }

    terms = sorted(lookup, key=len, reverse=True)

    pattern = re.compile(
        r"\b(?:" + "|".join(map(re.escape, terms)) + r")\b",
        re.IGNORECASE
    )

    def replace_terms(text: str) -> str:
        return pattern.sub(
            lambda match: lookup[match.group().lower()],
            text
        )

    count = 0

    for file in sorted(SOURCE_DIR.glob("*.txt")):
        text = file.read_text(encoding="utf-8")
        text = clean_text(text)
        text = replace_terms(text)

        title = file.stem.replace("_", " ")
        title = replace_terms(title)
        filename = title.replace(" ", "_") + ".txt"

        output_file = OUTPUT_DIR / filename
        if output_file.exists():
            if output_file.read_text(encoding="utf-8") == text:
                continue

        output_file.write_text(text, encoding="utf-8")

        count += 1
        print(f"[OK] {file.name} -> {filename}")

    print(f"\nPrepared documents: {count}")


if __name__ == "__main__":
    main()