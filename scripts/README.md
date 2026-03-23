# Dataset Conversion Scripts

## Walmart Reviews -> Import CSV

This project can use the Hugging Face dataset `crawlfeeds/walmart-reviews-dataset` as a realistic review source.

Script:

```bash
python scripts/convert_walmart_reviews.py
```

Output:

```text
data/walmart_reviews_import.csv
```

Optional arguments:

```bash
python scripts/convert_walmart_reviews.py --min-reviews-per-product 10 --max-rows 3000
```

Field mapping:

- `product_id` <- `sku` (or a slug fallback if `sku` is empty)
- `product_name` <- `name`
- `comment_id` <- generated as `{product_id}-review-0001`
- `content` <- `review_title + description`
- `rating` <- `rating`
- `created_at` <- `reviewed_at`
- `sku` <- `sku`
- `source` <- `walmart_hf`

Note:

- The script keeps only products with enough reviews for the current analysis workflow.
- The script downloads the raw JSON file directly from Hugging Face instead of using `datasets.load_dataset`, which avoids timestamp parsing issues in this dataset.
- It also converts dates like `May 23, 2017` into ISO format such as `2017-05-23`.
- If you do not have the Hugging Face dependency yet, install it first:

```bash
pip install huggingface_hub
```
