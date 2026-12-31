#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build
javac --release 17 -d build src/retailops/*.java
exec java -Xmx1g -cp build retailops.Server data/online_retail.csv.gz "${1:-8080}"
