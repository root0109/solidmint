#!/usr/bin/env bash
# macOS/Linux equivalent of activate.ps1: ./activate.sh solidmint-bazaar
set -euo pipefail
cd "$(dirname "$0")"
theme="${1:-}"
[[ "$theme" =~ ^solidmint-[a-z]+$ ]] || { echo 'Usage: ./activate.sh solidmint-<edition>  (e.g. solidmint-bazaar)' >&2; exit 1; }
[[ -f "../dist/$theme.zip" ]] || { echo "Missing ../dist/$theme.zip - run: python3 build.py (from the repo root)" >&2; exit 1; }
docker compose run --rm cli theme install "/dist/$theme.zip" --force --activate
docker compose run --rm cli eval 'set_theme_mod("nav_menu_locations", ["primary" => (int) get_option("solidmint_qa_menu")]);'
docker compose run --rm cli eval-file /qa/seed-samples.php
docker compose run --rm cli eval-file /qa/seed-footer.php
docker compose run --rm cli eval-file /qa/seed-catalog.php
docker compose run --rm cli theme list --status=active
