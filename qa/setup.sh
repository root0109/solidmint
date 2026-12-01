#!/usr/bin/env bash
# macOS/Linux equivalent of setup.ps1: start the disposable QA store and seed it.
set -euo pipefail
cd "$(dirname "$0")"
docker info >/dev/null 2>&1 || { echo 'Docker is not running. Start Docker Desktop and retry.' >&2; exit 1; }
docker compose up -d db wordpress
echo 'Waiting for the database and WordPress to answer...'
for _ in $(seq 1 60); do
  curl -fs -o /dev/null http://localhost:18080/wp-login.php 2>/dev/null || curl -s -o /dev/null -w '%{http_code}' http://localhost:18080/ | grep -qE '^(200|302|301)$' && break
  sleep 2
done
docker compose run --rm cli core install --url=http://localhost:18080 --title='Solidmint QA' \
  --admin_user=qaadmin --admin_password=local-test-only --admin_email=qa@example.test --skip-email \
  || docker compose run --rm cli core is-installed
# If WordPress was already installed through the browser, its URL may differ; the seed requires this exact one.
docker compose run --rm cli option update home http://localhost:18080
docker compose run --rm cli option update siteurl http://localhost:18080
# Download WooCommerce on the host (it trusts your corporate proxy certificate; the container may not),
# then install from the local file.
if ! docker compose run --rm cli plugin is-installed woocommerce; then
  [[ -s woocommerce.zip ]] || curl -fL -o woocommerce.zip https://downloads.wordpress.org/plugin/woocommerce.latest-stable.zip
  docker compose run --rm cli plugin install /qa/woocommerce.zip
fi
docker compose run --rm cli plugin activate woocommerce
docker compose run --rm cli eval-file /qa/seed.php
docker compose run --rm cli eval-file /qa/seed-samples.php
docker compose run --rm cli core version
docker compose run --rm cli plugin get woocommerce --field=version
echo 'Ready: http://localhost:18080/  (login: qaadmin / local-test-only)'
