import requests
from pathlib import Path


URL = "https://books.toscrape.com/"

BASE_DIR = Path(__file__).resolve().parent.parent
CACHE_FILE = BASE_DIR / "cache" / "catalogue-page-1.html"

USER_AGENT = "FlyRankInternship-Niraj/1.0 (+https://github.com/niraj-kumbhar-18/backend-Engineering-Internship)"


def fetch_catalogue_page():
    if CACHE_FILE.exists():
        html = CACHE_FILE.read_text(encoding="utf-8")
        print(f"CACHE HIT: {len(html)} bytes")
        return html

    headers = {
        "User-Agent": USER_AGENT
    }

    response = requests.get(
        URL,
        headers=headers,
        timeout=10
    )

    if response.status_code != 200:
        raise RuntimeError(
            f"Fetch failed: HTTP {response.status_code}"
        )

    html = response.text

    CACHE_FILE.parent.mkdir(parents=True, exist_ok=True)
    CACHE_FILE.write_text(html, encoding="utf-8")

    print(f"FETCH: {len(html)} bytes")

    return html


if __name__ == "__main__":
    fetch_catalogue_page()