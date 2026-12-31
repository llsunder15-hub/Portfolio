#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
tmp=$(mktemp); trap 'rm -f "$tmp"' EXIT
curl -fL --retry 2 -o "$tmp" https://archive.ics.uci.edu/static/public/352/data.csv
if [ "$(head -n 1 "$tmp" | tr -d '\r')" != "InvoiceNo,StockCode,Description,Quantity,InvoiceDate,UnitPrice,CustomerID,Country" ]; then echo "Unexpected CSV schema" >&2; exit 1; fi
gzip -c "$tmp" > data/online_retail.csv.gz.new
mv data/online_retail.csv.gz.new data/online_retail.csv.gz
echo "Dataset refreshed. Re-run tests and regenerate metrics."
