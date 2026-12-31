#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
exec python -m uvicorn fleetforecast.api:app --host 127.0.0.1 --port "${1:-8000}"
