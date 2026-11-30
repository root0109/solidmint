$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
docker compose up -d db wordpress
if ($LASTEXITCODE -ne 0) { throw 'Could not start Docker Compose. Start Docker Desktop and retry.' }
docker compose run --rm cli core install --url=http://localhost:18080 --title='Solidmint QA' --admin_user=qaadmin --admin_password=local-test-only --admin_email=qa@example.test --skip-email
if ($LASTEXITCODE -ne 0) {
    docker compose run --rm cli core is-installed
    if ($LASTEXITCODE -ne 0) { throw 'WordPress installation failed.' }
}
docker compose run --rm cli plugin is-installed woocommerce
if ($LASTEXITCODE -eq 0) { docker compose run --rm cli plugin activate woocommerce }
else { docker compose run --rm cli plugin install woocommerce --activate }
if ($LASTEXITCODE -ne 0) { throw 'WooCommerce installation failed.' }
docker compose run --rm cli eval-file /qa/seed.php
if ($LASTEXITCODE -ne 0) { throw 'Fixture setup failed.' }
docker compose run --rm cli core version
docker compose run --rm cli plugin get woocommerce --field=version
Write-Host 'Ready: http://localhost:18080/ (local test credentials: qaadmin / local-test-only)'
