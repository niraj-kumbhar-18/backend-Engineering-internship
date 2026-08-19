import requests
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import time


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

def discover_books():
    current_url = URL
    all_book_urls = []
    catalogue_pages = 0

    while catalogue_pages < 3:
        catalogue_pages += 1

        if catalogue_pages == 1:
            html = fetch_catalogue_page()
        else:
            cache_file = BASE_DIR / "cache" / f"catalogue-page-{catalogue_pages}.html"

            if cache_file.exists():
                html = cache_file.read_text(encoding="utf-8")
                print(f"CACHE HIT page={catalogue_pages}: {len(html)} bytes")
            else:
                headers = {
                    "User-Agent": USER_AGENT
                }
                
                time.sleep(0.5)

                response = requests.get(
                    current_url,
                    headers=headers,
                    timeout=10
                )

                if response.status_code != 200:
                    raise RuntimeError(
                        f"Fetch failed: HTTP {response.status_code}"
                    )

                html = response.text

                cache_file.parent.mkdir(parents=True, exist_ok=True)
                cache_file.write_text(html, encoding="utf-8")

                print(f"FETCH page={catalogue_pages}: {len(html)} bytes")


        soup = BeautifulSoup(html, "html.parser")

        books = soup.select("article.product_pod")

        for book in books:
            link = book.select_one("h3 a")

            if link:
                book_url = urljoin(current_url, link["href"])
                all_book_urls.append(book_url)

        if catalogue_pages == 3:
            break

        next_link = soup.select_one("li.next a")

        if not next_link:
            break

        current_url = urljoin(current_url, next_link["href"])

    unique_urls = list(dict.fromkeys(all_book_urls))

    print(f"catalogue_pages={catalogue_pages}")
    print(f"discovered={len(all_book_urls)}")
    print(f"unique_urls={len(unique_urls)}")

    return unique_urls

if __name__ == "__main__":
    discover_books()