# Isolated WooCommerce QA

A disposable local store in Docker (official WordPress, WP-CLI, MariaDB images; WooCommerce from WordPress.org). No real credentials or payment details. Port 18080 binds to loopback only.

This QA store is separate from any WordPress you installed yourself. The seed script and every test here expect this compose store at `http://localhost:18080` (admin `qaadmin` / `local-test-only`). To try the theme on your own WordPress instead, see "Your own WordPress" below.

## Quick start (macOS / Linux)

Prerequisites: Docker Desktop running, Python 3, Node 18+.

1. Build the theme ZIPs from the repo root: `python3 build.py` (writes `dist/solidmint-*.zip`).
2. `cd qa`
3. Create and seed the store: `./setup.sh` (first run pulls images, takes a few minutes). When it prints `Ready`, open http://localhost:18080/ and log in at `/wp-admin` with `qaadmin` / `local-test-only`.
4. Activate an edition: `./activate.sh solidmint-bazaar` (any of bazaar, market, atlas, gridline, exchange, blockparty, gather, switchyard). Reload the site to see it.
5. Install the test tooling once: `npm ci && npx playwright install chromium webkit`.
6. Run checks (one edition at a time; activate it first where noted):
   - `node browser.cjs solidmint-bazaar` - routes at five widths for the active theme.
   - `node card-density.cjs gridline` - card sizes (Showcase, Compact, Standard, Roomy); omit the slug to run all eight editions.
   - `node interactions.cjs` - menu, keyboard focus, search suggestions.
   - `node static-viewports.cjs` - needs no Docker; run `python3 static-fixtures.py` first.
7. Stop: `docker compose down` (keeps data). Reset everything: `docker compose down -v`.

If setup reports `SSL certificate ... self-signed certificate in certificate chain`, your network re-signs HTTPS traffic. `setup.sh` avoids this for WooCommerce by downloading it on your Mac (`qa/woocommerce.zip`) and installing from that file; if the Mac download itself fails, download the zip from wordpress.org/plugins/woocommerce in a browser and save it as that file.

Windows users can use `./setup.ps1` and `./activate.ps1 solidmint-bazaar` from PowerShell instead.

## Your own WordPress

Upload `dist/solidmint-<edition>.zip` under Appearance > Themes > Add New > Upload, activate it with WooCommerce installed, then import `content/samples/products-sample.csv` (see `content/samples/README.md`) via WooCommerce > Products > Import. Set the Customizer section "Solidmint campaigns" to try banners and festival looks.

## Notes

The Compose project stores WordPress and its database in Docker named volumes. `docker compose down` stops it without deleting data. From this directory, `docker compose down -v` permanently deletes this disposable store and database; use only when a reset is intended. This test store is not intended for public exposure.

Install the locked browser dependency with `npm ci`, then run `npx playwright install chromium webkit`. Alternatively set `SOLIDMINT_PLAYWRIGHT` to a Playwright module path, and use `PLAYWRIGHT_BROWSERS_PATH` for an existing browser cache or `SOLIDMINT_CHROMIUM` for a compatible Chromium executable.

- `node browser.cjs THEME-NAME` checks the active theme at five widths across 11 routes, follows same-origin links, and verifies search suggestions and SEO output. It writes a JSON report here.
- `node interactions.cjs` checks the mobile menu, keyboard focus, search suggestions, buyer lists and script-free navigation. Set `SOLIDMINT_BROWSER` to `webkit` to repeat it there. To exercise account routes, create a disposable WooCommerce customer and supply its `username` and `password` as JSON in `SOLIDMINT_QA_CUSTOMER`.
- Under `classic` mode, `node checkout.cjs` places a disposable order pending a test prepaid transfer with both fixture products and the `qa10` coupon. `docker compose run --rm cli --user=qaadmin eval-file /qa/verify-order.php` verifies the order, simulates transfer confirmation and records an offline refund.
- `docker compose run --rm cli eval-file /qa/pages.php blocks` switches the assigned pages to WooCommerce's default cart and checkout blocks. Run `node blocks.cjs` to check them on phone and desktop. Use `classic` to restore the shortcode pages.

Run theme activations and page-mode changes between tests so all results refer to the intended edition.

Run `node card-density.cjs` after seeding products and publishing the local page fixtures. It checks three card sizes on homepage shelves, Shop, a product category and product search in all eight installable themes at 320, 768 and 1280 px. Gridline adds 500 and 1440 px checks, a script-free Quick look link, and Customizer preview and publishing when `SOLIDMINT_QA_ADMIN` is set. The test restores active theme settings and writes `card-density-v1.4.0.json`. Pass an edition slug to run only that edition during development.

Add `--mobile-toolbar` to exercise the three settings on the narrow homepage only and record the results separately. This is the focused regression for the last mobile filter adjustment.

For the current footer release, run `docker compose run --rm cli eval-file /qa/verify-store-pages.php` and `node footer-pages.cjs` after the local page fixtures are loaded. The PHP check rolls back its changes. The browser check installs and activates each ZIP, opens the actual footer destinations and restores the original active edition. Its report records each ZIP's hash and verified routes.

## Visual parity fixtures

`docker compose run --rm cli eval-file /qa/parity-fixtures.php` adds eight distinctly named, published DUMMY products with INR prices and geometric QA placeholder PNGs, the four curated category slugs, and the 16 store pages. It assigns the local privacy and terms pages and sets the disposable store to noindex. To load just the starter page copy in the non-indexed preview, run `docker compose run --rm cli eval-file /qa/store-page-fixtures.php`. It accepts blank pages, previous Solidmint starter copy, current preview drafts and old QA filler. Keep its output on the disposable localhost installation.

## Version 1.2 commerce checks

1. With a version 1.2 theme active, run `docker compose run --rm cli eval-file /qa/commerce-wave-fixtures.php` after the visual parity fixtures. This turns off Coming Soon in the disposable store and adds local product finishes, a rating, a second variation price and an order for `qacare`.
2. Set `$env:SOLIDMINT_QA_FACET_FIXTURES='1'` and run `node catalog-filters.cjs` to exercise native catalog filtering with JavaScript disabled. The script finds the active shop URL. It can be repeated with plain permalinks on the disposable store.
3. Run `docker compose run --rm cli eval-file /qa/order-care.php` for the order ownership, validation, locking, persistence and replay checks. The test order changes are rolled back. To exercise the actual signed-in form and a separate guest browser, set `$env:SOLIDMINT_QA_CUSTOMER='{"username":"qacare","password":"local-test-only"}'` and run `node order-care-browser.cjs`. Set `SOLIDMINT_BROWSER` to `webkit` to repeat it there.
4. With pretty permalinks set, run `node palettes.cjs` from this directory or pass a specific edition such as `gridline`. To include the Gridline Customizer preview and publication, set `$env:SOLIDMINT_QA_ADMIN='{"username":"qaadmin","password":"local-test-only"}'`. The suite checks theme palettes on seven routes, writes `palette-v1.3.0.json`, and restores the original active edition. It resets the tested editions to their original palettes, so use the disposable store.

## Layout audit across all editions

`./audit.sh` (from `qa/`) builds the ZIPs, installs each edition in turn, visits the main shopper pages at 390, 768 and 1280 px and writes `layout-audit-report.json`. It reports horizontal overflow, content edges that do not line up with the header, side-by-side boxes of unequal height, icons not centred on their text, clipped or mid-word-broken text, tiny text, small touch targets and broken images. Pass edition names to limit the run, for example `./audit.sh gridline`. It leaves the last edition active.
