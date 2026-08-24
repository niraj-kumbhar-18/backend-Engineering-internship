import json
import requests
from pathlib import Path
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import time
from datetime import datetime, timezone
from pydantic import BaseModel, HttpUrl
from typing import Optional


URL = "https://books.toscrape.com/"

BASE_DIR = Path(__file__).resolve().parent.parent
CACHE_FILE = BASE_DIR / "cache" / "catalogue-page-1.html"

USER_AGENT = (
    "FlyRankInternship-Niraj/1.0 "
    "(+https://github.com/niraj-kumbhar-18/backend-Engineering-Internship)"
)


class BookRecord(BaseModel):
    title: str
    product_url: HttpUrl
    price_text: str
    price_gbp: float
    availability_text: str
    rating_text: Optional[str]
    description: Optional[str]
    source_page: HttpUrl
    fetched_at: str


run_stats = {
    "pages_fetched": 0,
    "cache_hits": 0,
    "failed_pages": 0,
}


def fetch_catalogue_page():
    if CACHE_FILE.exists():
        html = CACHE_FILE.read_text(encoding="utf-8")
        run_stats["cache_hits"] += 1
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

    run_stats["pages_fetched"] += 1

    print(f"FETCH: {len(html)} bytes")

    return html


def fetch_detail_page(book_url, cache_file):
    if cache_file.exists():
        html = cache_file.read_text(encoding="utf-8")
        run_stats["cache_hits"] += 1
        print(f"CACHE HIT detail: {len(html)} bytes")
        return html

    headers = {
        "User-Agent": USER_AGENT
    }

    for attempt in range(2):
        try:
            response = requests.get(
                book_url,
                headers=headers,
                timeout=10
            )

            if response.status_code == 403:
                raise RuntimeError(
                    f"Fetch failed: HTTP 403 - {book_url}"
                )

            if response.status_code == 404:
                raise RuntimeError(
                    f"Fetch failed: HTTP 404 - {book_url}"
                )

            if response.status_code >= 500:
                if attempt == 0:
                    print(
                        f"SERVER ERROR {response.status_code}, "
                        f"retrying: {book_url}"
                    )
                    time.sleep(1)
                    continue

                raise RuntimeError(
                    f"Fetch failed after retry: "
                    f"HTTP {response.status_code} - {book_url}"
                )

            response.raise_for_status()

            html = response.content.decode("utf-8")

            cache_file.parent.mkdir(parents=True, exist_ok=True)
            cache_file.write_text(html, encoding="utf-8")

            run_stats["pages_fetched"] += 1

            print(f"FETCH detail: {len(html)} bytes")

            return html

        except requests.exceptions.Timeout:
            if attempt == 0:
                print(f"TIMEOUT, retrying: {book_url}")
                time.sleep(1)
                continue

            raise RuntimeError(
                f"Fetch failed after retry: timeout - {book_url}"
            )


def discover_books():
    current_url = URL
    all_book_urls = []
    catalogue_pages = 0

    while catalogue_pages < 3:
        catalogue_pages += 1

        if catalogue_pages == 1:
            html = fetch_catalogue_page()
        else:
            cache_file = (
                BASE_DIR
                / "cache"
                / f"catalogue-page-{catalogue_pages}.html"
            )

            if cache_file.exists():
                html = cache_file.read_text(encoding="utf-8")
                run_stats["cache_hits"] += 1
                print(
                    f"CACHE HIT page={catalogue_pages}: "
                    f"{len(html)} bytes"
                )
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

                run_stats["pages_fetched"] += 1

                print(
                    f"FETCH page={catalogue_pages}: "
                    f"{len(html)} bytes"
                )

        soup = BeautifulSoup(html, "html.parser")

        books = soup.select("article.product_pod")

        for book in books:
            link = book.select_one("h3 a")

            if link:
                book_url = urljoin(
                    current_url,
                    link["href"]
                )

                all_book_urls.append({
                    "product_url": book_url,
                    "source_page": current_url
                })

        if catalogue_pages == 3:
            break

        next_link = soup.select_one("li.next a")

        if not next_link:
            break

        current_url = urljoin(
            current_url,
            next_link["href"]
        )

    unique_books = {}

    for book in all_book_urls:
        unique_books[book["product_url"]] = book

    unique_books = list(unique_books.values())

    print(f"catalogue_pages={catalogue_pages}")
    print(f"discovered={len(all_book_urls)}")
    print(f"unique_urls={len(unique_books)}")

    return unique_books


def extract_book_details(book_records):
    records = []
    errors = []
    detail_pages = 0

    for index, book in enumerate(book_records, start=1):

        book_url = book["product_url"]
        source_page = book["source_page"]

        cache_file = (
            BASE_DIR
            / "cache"
            / f"detail-{index}.html"
        )

        try:
            html = fetch_detail_page(
                book_url,
                cache_file
            )

            detail_pages += 1

            soup = BeautifulSoup(
                html,
                "html.parser"
            )

            product = soup.select_one(
                "div.product_main"
            )

            if product is None:
                raise RuntimeError(
                    f"Product area not found: {book_url}"
                )

            title = product.select_one("h1")
            price = product.select_one(
                "p.price_color"
            )
            availability = product.select_one(
                "p.instock"
            )
            rating = product.select_one(
                "p.star-rating"
            )
            description = soup.select_one(
                "#product_description + p"
            )

            rating_text = None

            if rating:
                rating_classes = rating.get(
                    "class",
                    []
                )

                rating_text = next(
                    (
                        item
                        for item in rating_classes
                        if item != "star-rating"
                    ),
                    None
                )

            description_text = None

            if description:
                description_text = description.get_text(
                    strip=True
                )

            price_text = (
                price.get_text(strip=True)
                if price
                else None
            )

            price_gbp = None

            if price_text:
                price_gbp = float(
                    price_text
                    .replace("£", "")
                    .strip()
                )

            record = {
                "title": (
                    title.get_text(strip=True)
                    if title
                    else None
                ),
                "product_url": book_url,
                "price_text": price_text,
                "price_gbp": price_gbp,
                "availability_text": (
                    availability.get_text(
                        " ",
                        strip=True
                    )
                    if availability
                    else None
                ),
                "rating_text": rating_text,
                "description": description_text,
                "source_page": source_page,
                "fetched_at": (
                    datetime.now(
                        timezone.utc
                    ).isoformat()
                )
            }

            try:
                validated_record = BookRecord(
                    **record
                )

                records.append(
                    validated_record.model_dump(
                        mode="json"
                    )
                )

            except Exception as error:
                errors.append({
                    "product_url": book_url,
                    "reason": str(error)
                })

        except Exception as error:
            run_stats["failed_pages"] += 1

            errors.append({
                "product_url": book_url,
                "reason": str(error)
            })

            print(
                f"FAILED page: {book_url}"
            )

            continue

    output_dir = BASE_DIR / "output"
    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    books_file = output_dir / "books.json"

    with books_file.open(
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            records,
            file,
            indent=2,
            ensure_ascii=False
        )

    errors_file = output_dir / "errors.json"

    with errors_file.open(
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            errors,
            file,
            indent=2,
            ensure_ascii=False
        )

    print(f"detail_pages={detail_pages}")
    print(f"valid_records={len(records)}")
    print(f"invalid_records={len(errors)}")
    print(
        f"failed_pages={run_stats['failed_pages']}"
    )

    if records:
        print(records[0])

    return records


if __name__ == "__main__":

    start_time = datetime.now(timezone.utc)

    book_records = discover_books()

    records = extract_book_details(
        book_records
    )

    end_time = datetime.now(timezone.utc)

    duration = (
        end_time - start_time
    ).total_seconds()

    run_report = {
    "start_time": start_time.isoformat(),
    "duration_seconds": round(
        duration,
        3
    ),
    "pages_fetched": run_stats[
        "pages_fetched"
    ],
    "cache_hits": run_stats[
        "cache_hits"
    ],
    "valid_records": len(records),
    "invalid_records": run_stats[
        "failed_pages"
    ],
    "failed_pages": run_stats[
        "failed_pages"
    ]
}

    output_dir = BASE_DIR / "output"
    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    report_file = (
        output_dir
        / "run-report.json"
    )

    with report_file.open(
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            run_report,
            file,
            indent=2
        )

    print("\nRUN REPORT")
    print(
        json.dumps(
            run_report,
            indent=2
        )
    )