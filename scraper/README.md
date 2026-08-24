# Polite Scraper

A small, polite Python scraper that collects book data from [Books to Scrape](https://books.toscrape.com/), validates and normalizes the records with Pydantic, handles individual page failures, and produces reproducible JSON output.

## Target Classification

### Target site

Books to Scrape
https://books.toscrape.com/

### Why this site?

Books to Scrape is a demo website created for practicing web scraping. It is a suitable sandbox for learning scraping, parsing, validation, caching, and failure handling.

### Scope

This scraper collects books from the first 3 catalogue pages.

### Data collected

For each book, the scraper collects:

* Title
* Product URL
* Raw price text
* Normalized price in GBP
* Availability
* Rating
* Description
* Source page
* Fetch timestamp

### Robots.txt

Requested URL:

https://books.toscrape.com/robots.txt

Result: **404 Not Found — no robots file found.**

A missing `robots.txt` file is not treated as permission to scrape.

## Lane

**Lane:** Python web scraping / data collection

The scraper uses:

* Python
* `requests` for HTTP requests
* `BeautifulSoup` for HTML parsing
* Pydantic for schema validation
* Local HTML caching
* JSON output

## Installation

Create and activate a virtual environment:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

## Run

From the repository root, run:

```powershell
python scraper/src/main.py
```

The scraper writes its results to:

```text
scraper/output/books.json
scraper/output/errors.json
scraper/output/run-report.json
```

## Record Schema

Each valid book record follows this Pydantic schema:

| Field               | Type           | Required |
| ------------------- | -------------- | -------- |
| `title`             | string         | Yes      |
| `product_url`       | URL            | Yes      |
| `price_text`        | string         | Yes      |
| `price_gbp`         | number         | Yes      |
| `availability_text` | string         | Yes      |
| `rating_text`       | string or null | Yes      |
| `description`       | string or null | Yes      |
| `source_page`       | URL            | Yes      |
| `fetched_at`        | string         | Yes      |

`price_text` preserves the original scraped value, while `price_gbp` contains the normalized numeric value used for sorting and comparison.

The absolute `product_url` is used as the canonical identity of a book, so duplicate URLs are counted only once.

Every record is validated with Pydantic before it is written to `books.json`. Records that fail validation are written to `errors.json` with the reason for failure.

## Politeness Rules

The scraper follows these rules:

* **User-Agent:** identifies the scraper instead of pretending to be a browser.
* **Delay:** waits between requests to avoid sending requests too quickly.
* **Timeout:** HTTP requests use a 10-second timeout.
* **Retry:** timeouts and server errors (`5xx`) are retried once.
* **No retry:** `403` and `404` responses are not retried.
* **Cache:** catalogue and detail pages are cached locally to avoid unnecessary repeated requests.
* **Scope:** only the first 3 catalogue pages are processed.

Cached HTML files are excluded from Git with `cache/` in `.gitignore`.

## Output

A successful run produces exactly **60 unique valid book records** for the current 3-page scope.

The output is idempotent: running the scraper again does not append duplicate records to `books.json`.

## Run Report

A real run produced the following report:

```json
{
  "start_time": "2026-08-24T10:02:29.433384+00:00",
  "duration_seconds": 3.27,
  "pages_fetched": 0,
  "cache_hits": 63,
  "valid_records": 60,
  "invalid_records": 1,
  "failed_pages": 1
}
```

The failed page shown in this report was an intentional local test using a fake book URL. The failure was isolated and did not prevent the 60 valid records from being produced.

## Why No Browser?

This assignment does not need a browser because the required data is already present in the HTML returned by the server, so using a browser would only add unnecessary cost and complexity.

## Limitation

The scraper currently processes only the first 3 catalogue pages. It is also dependent on the current HTML structure of Books to Scrape; changes to the site's markup could require updates to the selectors.

## Ethics

Use an official API when one exists. Never bypass logins, paywalls, access controls, or blocks. Collect only the data that is necessary for the intended purpose and keep request rates reasonable.

## Responsible Use

This project is intended for learning and demonstration purposes. I will not reuse the scraper on another website without first checking that site's rules, terms, and access policies.
