#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build
javac --release 17 -d build src/retailops/*.java tests/*.java
java -Xmx1g -cp build retailops.RetailOpsTest
