from __future__ import annotations

import argparse
import csv
import json
import re
from collections import defaultdict
from datetime import datetime
from pathlib import Path


OUTPUT_FIELDS = [
    "product_id",
    "product_name",
    "comment_id",
    "content",
    "rating",
    "created_at",
    "sku",
    "brand",
    "category",
    "source",
]


def normalize_text(value: str | None) -> str:
    return re.sub(r"\s+", " ", (value or "").strip())


def slugify_fallback(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", value.strip().lower()).strip("-")
    return slug[:64] or "unknown-product"


def normalize_date(value: str | None) -> str:
    raw = normalize_text(value)
    if not raw:
        return ""

    for pattern in ("%B %d, %Y", "%b %d, %Y", "%Y-%m-%d", "%Y-%m-%dT%H:%M:%S"):
        try:
            return datetime.strptime(raw, pattern).date().isoformat()
        except ValueError:
            continue

    return raw


def build_content(review_title: str | None, description: str | None) -> str:
    title = normalize_text(review_title)
    body = normalize_text(description)
    if title and body and title.lower() not in body.lower():
        return f"{title}. {body}"
    return body or title


def load_rows(max_rows: int | None) -> list[dict]:
    try:
        from huggingface_hub import hf_hub_download
    except ImportError as exc:  # pragma: no cover
        raise SystemExit(
            "Missing dependency: huggingface_hub. Install it with `pip install huggingface_hub`."
        ) from exc

    json_path = hf_hub_download(
        repo_id="crawlfeeds/walmart-reviews-dataset",
        repo_type="dataset",
        filename="walmart_reviews_data_in_json_format.json",
    )

    with Path(json_path).open("r", encoding="utf-8") as file:
        rows = json.load(file)

    if max_rows is not None:
        return rows[:max_rows]
    return rows


def iter_filtered_rows(rows: list[dict], min_reviews_per_product: int):
    grouped: dict[str, list[dict]] = defaultdict(list)

    for row in rows:
        product_name = normalize_text(row.get("name"))
        sku = normalize_text(row.get("sku"))
        product_key = sku or slugify_fallback(product_name)
        content = build_content(row.get("review_title"), row.get("description"))

        if not product_name or not content:
            continue

        grouped[product_key].append(
            {
                "product_id": product_key,
                "product_name": product_name,
                "content": content,
                "rating": row.get("rating"),
                "created_at": normalize_date(row.get("reviewed_at")),
                "sku": sku,
                "brand": "",
                "category": "",
                "source": "walmart_hf",
            }
        )

    kept_products = {key: rows for key, rows in grouped.items() if len(rows) >= min_reviews_per_product}
    return kept_products


def write_output(products: dict[str, list[dict]], output_path: Path) -> int:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    written = 0

    with output_path.open("w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=OUTPUT_FIELDS)
        writer.writeheader()

        for product_id, rows in sorted(products.items()):
            for idx, row in enumerate(rows, start=1):
                writer.writerow(
                    {
                        **row,
                        "comment_id": f"{product_id}-review-{idx:04d}",
                    }
                )
                written += 1

    return written


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Convert crawlfeeds/walmart-reviews-dataset into the import format used by this project."
    )
    parser.add_argument(
        "--output",
        default="data/walmart_reviews_import.csv",
        help="Output CSV path. Default: data/walmart_reviews_import.csv",
    )
    parser.add_argument(
        "--min-reviews-per-product",
        type=int,
        default=8,
        help="Keep only products with at least this many reviews. Default: 8",
    )
    parser.add_argument(
        "--max-rows",
        type=int,
        default=None,
        help="Optional cap on rows loaded from the raw JSON file.",
    )
    args = parser.parse_args()

    rows = load_rows(max_rows=args.max_rows)
    products = iter_filtered_rows(
        rows=rows,
        min_reviews_per_product=args.min_reviews_per_product,
    )

    if not products:
        raise SystemExit(
            "No products matched the filter. Try lowering --min-reviews-per-product or increasing --max-rows."
        )

    output_path = Path(args.output)
    total_reviews = write_output(products, output_path)
    print(
        f"Converted {total_reviews} reviews across {len(products)} products to {output_path.as_posix()}."
    )


if __name__ == "__main__":
    main()
