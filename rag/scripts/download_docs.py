import time
from pathlib import Path

import requests
from bs4 import BeautifulSoup


BASE_URL = "https://en.wikipedia.org/wiki/"

HEADERS = {
    "User-Agent": "QuantumForgeRAG/1.0 (Educational project)"
}

OUTPUT_DIR = Path(__file__).resolve().parent.parent / "source_data"

ARTICLES = [
    # Characters
    "Darth_Vader",
    "Luke_Skywalker",
    "Princess_Leia",
    "Obi-Wan_Kenobi",
    "Yoda",
    "Palpatine",
    "Han_Solo",
    "Boba_Fett",
    "Chewbacca",
    "R2-D2",
    "C-3PO",
    "Jabba_the_Hutt",
    "Grand_Moff_Tarkin",

    # Planets
    "Tatooine",
    "Coruscant",
    "Hoth",
    "Alderaan",

    # Technologies
    "Lightsaber",
    "Death_Star",
    "Blaster_(Star_Wars)",
    "Deflector_shield",

    # Organizations
    "Jedi",
    "Sith",
    "Galactic_Empire_(Star_Wars)",
    "Rebel_Alliance",

    # Spaceships
    "Millennium_Falcon",
    "Star_Destroyer",
    "X-wing_fighter",
    "TIE_fighter",

    # Events
    "Clone_Wars",
    "Battle_of_Yavin",
    "Battle_of_Endor",
]


def download_article(article: str) -> str:
    response = requests.get(
        BASE_URL + article,
        headers=HEADERS,
        timeout=30
    )
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")
    content = soup.select_one("#mw-content-text .mw-parser-output")

    if content is None:
        raise RuntimeError("Article content not found")

    for element in content.select("table, sup, style, script, .navbox"):
        element.decompose()

    paragraphs = content.find_all("p")

    text = "\n\n".join(
        paragraph.get_text(" ", strip=True)
        for paragraph in paragraphs
        if paragraph.get_text(strip=True)
    )

    if not text:
        raise RuntimeError("Article is empty")

    return text


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    success_count = 0
    failed_articles = []

    for article in ARTICLES:
        output_file = OUTPUT_DIR / f"{article}.txt"

        if output_file.exists():
            print(f"[SKIP] {article}: already downloaded")
            continue
        try:
            text = download_article(article)

            output_file = OUTPUT_DIR / f"{article}.txt"
            output_file.write_text(text, encoding="utf-8")

            success_count += 1

            print(f"[OK] {article}: {len(text)} characters")

        except (requests.RequestException, RuntimeError) as error:
            failed_articles.append(article)
            print(f"[ERROR] {article}: {error}")

        time.sleep(2)

    print("\n--- Download summary ---")
    print(f"Total: {len(ARTICLES)}")
    print(f"Success: {success_count}")
    print(f"Failed: {len(failed_articles)}")

    if failed_articles:
        print("Failed articles:", ", ".join(failed_articles))


if __name__ == "__main__":
    main()