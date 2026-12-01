#!/usr/bin/env bash
# One command: build, then audit every edition. Usage: ./audit.sh [edition ...]
set -euo pipefail
cd "$(dirname "$0")"
python3 ../build.py >/dev/null
[[ -d node_modules ]] || npm ci
npx playwright install chromium >/dev/null
node layout-audit.cjs "$@"
