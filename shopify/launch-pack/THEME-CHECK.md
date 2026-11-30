# Validating the Solidmint themes locally

Shopify **Theme Check** is the official linter for Liquid themes: syntax, missing snippets and translations, invalid schema, deprecated tags, performance and accessibility rules. It ships inside the Shopify CLI. The project installs a pinned copy, so no global install or Shopify login is needed.

Verified 28 November 2026: Shopify CLI **5.1.0** (latest on npm at that date). All eight themes are valid with 0 errors, 0 warnings and 0 info.

---

## 1. Install (once per machine)

Requirements: Node.js 22.12 or newer, npm, and Python 3.10 or newer. Run from the workspace root (the folder that contains `launch-pack/`):

```powershell
npm --prefix launch-pack/tools ci
```

This installs the exact versions in `launch-pack/tools/package-lock.json`:

| Package | Version | Used for |
|---|---|---|
| `@shopify/cli` | 5.1.0 | Theme Check, `theme package` |
| `liquidjs` | 10.30.1 | Local Liquid fixture rendering |
| `playwright-core` | 1.65.1 | Browser layout checks |

The browser checks (only needed for the full build) also need:

```powershell
npm --prefix launch-pack/tools run install:browsers
```

Or reuse the existing local copy:

```powershell
$env:PLAYWRIGHT_BROWSERS_PATH = Join-Path (Get-Location).Path ".runtime/browser-audit"
```

Check the install:

```powershell
npx --prefix launch-pack/tools --no-install shopify version
```

It should print `5.1.0`. Set `$env:SHOPIFY_CLI_NO_ANALYTICS = '1'` to turn off CLI telemetry.

To upgrade later, change the version in `launch-pack/tools/package.json`. Then run `npm --prefix launch-pack/tools install`, commit the new `package-lock.json`, and rerun the full build.

---

## 2. Three ways to validate

The themes are generated. The Liquid you check lives in `launch-pack/themes/source/<theme>/` and is rebuilt from `launch-pack/tools/`. Edit the generator, rebuild, then check. Never fix `themes/source` by hand.

Theme folder names: `bazaar`, `market`, `atlas`, `gridline`, `exchange`, `blockparty`, `gather`, `switchyard`.

### A. Quick check of one theme (seconds)

```powershell
cd launch-pack/tools
npx --no-install shopify theme check --path ../themes/source/bazaar
```

Useful flags:

| Flag | Effect |
|---|---|
| `--output json` | Machine-readable result (`valid`, `errorCount`, `warningCount`, `issues[]`) |
| `--fail-level warning` | Exit non-zero on warnings too. Levels: `crash`, `error`, `suggestion`, `style`, `warning`, `info` |
| `--list` | List every enabled check |
| `--print` | Print the effective configuration |
| `--no-color` | Plain text for logs |

To check a single ZIP before uploading it, extract it to a temporary folder and point `--path` at that folder.

### B. All eight themes, with a saved report (about 1 minute)

```powershell
cd launch-pack/tools
python -B theme_check.py
```

- Runs the official Theme Check on every theme with **no suppressions**.
- Writes the raw output to `launch-pack/validation/marketplaces/theme-check/<theme>.stdout.json` and a summary to `launch-pack/themes/validation.json` (with a source hash per theme).
- Exits 1 if any theme has an error, warning or info finding, or is invalid.

### C. Full release build (recommended before every upload, several minutes)

```powershell
python -B launch-pack/tools/theme_build.py
```

This rebuilds the catalogue and all eight themes, then runs, in order:

1. Python unit tests (including CSS token and contrast tests).
2. Theme Check on all eight themes (step B).
3. Shopify CLI packaging (`shopify theme package`), with a byte-for-byte comparison against our ZIPs.
4. JavaScript purchase-flow tests (variant changes, selling plans, gift cards).
5. Native Liquid fixtures for 15 templates at 10 viewports in Chromium and WebKit: overflow, image loading and squeezed cards.
6. Footer and SEO Liquid fixtures.
7. Offline preview checks: 401 pages × 9 viewports in Chromium, WebKit and Firefox.

It only replaces `SOLIDMINT-eight-shopify-themes.zip` and `SOLIDMINT-launch-package.zip` when every step passes. **Don't edit any file while it runs**: it refuses to package if inputs changed during validation.

| Mode | Command | Writes bundles? |
|---|---|---|
| Full | `python -B launch-pack/tools/theme_build.py` | Yes, if everything passes |
| Check only | `python -B launch-pack/tools/theme_build.py --verify-only` | No |
| Previews only | `python -B launch-pack/tools/theme_build.py --previews-only` | No (refreshes local HTML only) |

---

## 3. Reading results

Text output (A) lists each finding as `file:line`, check name, severity and message, for example:

```
sections/announcement-bar.liquid:12  MissingTemplate  error
  'snippets/foo.liquid' does not exist
```

Severity meaning:

| Severity | Meaning | Policy for this project |
|---|---|---|
| error | Breaks rendering or upload | Must be 0 |
| warning | Likely bug, performance or accessibility problem | Must be 0 |
| suggestion / style / info | Best practice | Must be 0 (the build treats them as failures) |

Common findings and where to fix them:

| Finding | Usual cause | Fix in |
|---|---|---|
| `MissingTemplate` / `MissingSnippet` | A `render` names a snippet that the build removed as unused, or that never existed | `tools/shop-commerce/snippets/` or the strings in `tools/marketplace_native.py` |
| `TranslationKeyExists` | `{{ 'key' \| t }}` with no entry in the locale | `tools/shop-commerce/locales/en.default.json` |
| `ValidSchema` / `ValidSettings` | Bad JSON in `{% schema %}`, unknown setting type, or an empty default for a `url` setting | The section file in `tools/shop-commerce/sections/` |
| `UnusedAssign` / `UndefinedObject` | Leftover variable, or `section` used inside a `render`ed snippet | The snippet; pass values in as parameters |
| `ImgWidthAndHeight` / `ImgLazyLoading` | `<img>` without size or lazy loading | Use `image_url \| image_tag` with `loading: 'lazy'` |
| `RemoteAsset` / `AssetSizeJavaScript` | Third-party or oversized scripts | Use an app embed instead, or split the file |
| `DeprecatedTag` | `include` instead of `render` | Replace with `render` |

Auto-fix (`-a` / `--auto-correct`) rewrites files under `--path`. Because `themes/source` is regenerated, only use it to *see* a fix. Then copy the change into the generator source under `tools/`.

Don't add a `.theme-check.yml` to silence checks. The release policy is zero findings with no suppressions, and the build reports would no longer reflect the official defaults.

---

## 4. Editor integration (optional, live feedback while editing)

Install the **Shopify Liquid** extension in VS Code (publisher: Shopify). It runs the same Theme Check engine as you type: open a folder under `launch-pack/themes/source/<theme>` to see findings. Again, copy fixes back into `tools/`.

---

## 5. What Theme Check does *not* cover

Theme Check reads source files. It does not render pages. The project fills these gaps:

| Gap | Covered by |
|---|---|
| Layout at real screen sizes, overflow, squeezed cards | `tools/check_native_responsive.cjs`, `tools/check_storefront_viewports.cjs` (in the full build) |
| CSS variables a theme reads but never defines | `tools/tests/test_css_tokens.py` |
| ZIP contents match what Shopify would package | `tools/theme_validate.py` (in the full build) |
| Real Shopify rendering, checkout, taxes, apps, accounts | Only a real store: upload a ZIP as an **unpublished** theme and place a test-mode order (see `themes/setup.html`) |

Optional live preview against a store (needs a Shopify login and a development or real store, which this project does not have yet):

```powershell
cd launch-pack/themes/source/bazaar
npx --prefix ../../../tools --no-install shopify theme dev --store your-store.myshopify.com
```

This serves the local theme on Shopify's renderer without publishing. Use it only on a development store or an unpublished theme.

---

## 6. Before every upload: checklist

1. `python -B launch-pack/tools/theme_build.py` exits 0.
2. `launch-pack/themes/validation.json` shows `"errors": 0, "warnings": 0, "info": 0` for every theme.
3. `launch-pack/validation/marketplaces/shopify-package-audit.json` shows `source_zip_parity` and `shopify_cli_package` true for every theme, with the current version.
4. Upload **one** `launch-pack/themes/solidmint-<theme>.zip` to **Online Store → Themes → Add theme → Upload ZIP** and keep it unpublished until the store checks in `themes/setup.html` pass.

Official references: [Theme Check](https://shopify.dev/docs/storefronts/themes/tools/theme-check) · [CLI theme commands](https://shopify.dev/docs/api/shopify-cli/theme) · [Theme Check checks list](https://shopify.dev/docs/storefronts/themes/tools/theme-check/checks)
