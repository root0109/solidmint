param([Parameter(Mandatory=$true)][ValidatePattern('^solidmint-[a-z]+$')][string]$Theme)
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
if (-not (Test-Path "../dist/$Theme.zip")) { throw "Missing ../dist/$Theme.zip" }
docker compose run --rm cli theme install "/dist/$Theme.zip" --force --activate
if ($LASTEXITCODE -ne 0) { throw "Theme installation failed: $Theme" }
docker compose run --rm cli eval 'set_theme_mod("nav_menu_locations", ["primary" => (int) get_option("solidmint_qa_menu")]);'
if ($LASTEXITCODE -ne 0) { throw 'Could not assign QA menu.' }
docker compose run --rm cli theme list --status=active
