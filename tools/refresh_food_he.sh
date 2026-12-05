#!/bin/sh
# HTFU עברית (Hebrew fork): rebuild the offline food list (foodcat_he.b64) from fresh exports.
#   1. scan_il.py        Open Food Facts CSV -> Israeli (tag or 729 barcode) + US products with scan counts
#   2. names_parquet.py  Open Food Facts Parquet -> Hebrew and English product names
#   3. fetch_tzameret.py Tzameret (Israel Ministry of Health) generic foods via the data.gov.il datastore API
#   4. build_cat_he.py   pack everything into foodcat_he.b64 (same format and decoder as HTFU 1.10+)
# Then rebuild the page (forkbuild/build_he.py replaces the foodcat110 block).
# Needs python3 with duckdb, pyarrow and fsspec, curl, and ~10 GB free disk for the Parquet file (deleted afterwards).
set -eu
cd "$(dirname "$0")/food_he"
DATE="${1:-$(date +%Y-%m-%d)}"
mkdir -p tzameret
curl -fL -o off-products.csv.gz https://static.openfoodfacts.org/data/en.openfoodfacts.org.products.csv.gz
python3 scan_il.py off-products.csv.gz
curl -fL -o food.parquet https://huggingface.co/datasets/openfoodfacts/product-database/resolve/main/food.parquet
python3 names_parquet.py food.parquet
rm -f food.parquet
python3 fetch_tzameret.py
python3 build_cat_he.py --off-date "$DATE" --us-min-scans 10 --out foodcat_he.b64
echo "done: $(pwd)/foodcat_he.b64"
