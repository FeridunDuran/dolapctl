"""Filter and compare second-hand listings."""
import argparse
import json
import math
import os
import statistics
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ACTOR = "https://api.apify.com/v2/acts/tamgadev~dolap-listing-scraper"


def normalize(value):
    return str(value or "").translate(str.maketrans("Iİı", "iii")).casefold()


def positive_int(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("Must be at least 1")
    return number


def positive_price(value):
    number = float(value)
    if not math.isfinite(number) or number <= 0:
        raise ValueError("Price must be finite and positive")
    return number


def fetch(query):
    token = os.getenv("APIFY_TOKEN")
    if not token:
        raise ValueError("Set APIFY_TOKEN locally to run a live search")
    payload = {"queries": [query], "maxListings": 20, "maxPages": 1}
    request = Request(
        f"{ACTOR}/run-sync-get-dataset-items?timeout=60&maxItems=20",
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
        },
    )
    with urlopen(request, timeout=70) as response:
        return json.load(response)


def search(rows, query, max_price, size, top):
    if not isinstance(rows, list):
        raise ValueError("Expected a JSON array of listings")
    terms = normalize(query).split()
    matches = {}
    for row in rows:
        if not isinstance(row, dict):
            continue
        title = row.get("title")
        url = row.get("url")
        listing_id = row.get("listingId") or row.get("id") or url
        if not isinstance(title, str) or not title.strip() or not listing_id:
            continue
        try:
            price = positive_price(row.get("price"))
        except (ValueError, TypeError, OverflowError):
            continue
        if str(row.get("currency", "TRY")).upper() not in {"TRY", "TL"}:
            continue
        description = normalize(f"{title} {row.get('brand') or ''}")
        if not all(term in description for term in terms):
            continue
        if size and normalize(row.get("size")).strip() != normalize(size).strip():
            continue
        matches.setdefault(str(listing_id), {
            "id": str(listing_id),
            "title": title,
            "price_try": price,
            "size": row.get("size"),
            "url": url,
        })

    median = statistics.median(item["price_try"] for item in matches.values()) if len(matches) >= 3 else None
    results = sorted(matches.values(), key=lambda item: (item["price_try"], item["id"]))
    if max_price is not None:
        results = [item for item in results if item["price_try"] <= max_price]
    results = results[:top]
    for item in results:
        item["below_sample_median_pct"] = (
            round(100 * (1 - item["price_try"] / median), 1) if median else None
        )
    return {"scanned": len(rows), "matched_before_budget": len(matches),
            "sample_median_try": median, "results": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    command = commands.add_parser("search")
    command.add_argument("query")
    source = command.add_mutually_exclusive_group()
    source.add_argument("--input", type=Path, help="Local JSON listing export")
    source.add_argument("--live", action="store_true", help="Run one metered Apify search")
    command.add_argument("--size")
    command.add_argument("--max-price", type=positive_price)
    command.add_argument("--top", type=positive_int, default=5)
    args = parser.parse_args()
    if not args.query.strip():
        parser.error("Search query cannot be empty")
    try:
        if args.live:
            rows = fetch(args.query)
            provider = "apify"
        else:
            path = args.input or Path(__file__).with_name("demo.json")
            rows = json.loads(path.read_text(encoding="utf-8-sig"))
            provider = "file" if args.input else "demo"
        result = search(rows, args.query, args.max_price, args.size, args.top)
        print(json.dumps({"source": provider, **result}, ensure_ascii=True, indent=2))
    except HTTPError as error:
        parser.exit(1, f"Apify HTTP {error.code}\n")
    except (ValueError, URLError, OSError) as error:
        parser.exit(1, f"{error}\n")


if __name__ == "__main__":
    sys.exit(main())
