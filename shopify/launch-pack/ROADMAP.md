# Solidmint storefront roadmap

Status as of 28 November 2026, release 2.4.x. Written so the remaining work can be built by hand without re-auditing.

Scope: the eight Shopify Online Store 2.0 themes (Bazaar, Market, Atlas, Gridline, Exchange, Blockparty, Gather, Switchyard), the catalogue import, store configuration and launch.

---

## 0. How to read this document

Each item has:

- **Why**: the evidence (audit finding or peer usage, out of 9 live Indian/peer Shopify stores).
- **Where**: the generator files to edit. Never edit `launch-pack/themes/source/**` or the theme ZIPs by hand; they are build outputs and are overwritten.
- **Build**: the implementation approach, with the Shopify objects and filters to use.
- **Done when**: acceptance checks.

Priority labels:

- **P0**: blocks launch.
- **P1**: tier-1 parity (used by most peers, native Shopify, build in the theme).
- **P2**: app-driven (install and place, little theme code).
- **P3**: differentiators and polish.

---

## 1. How the themes are built (read before editing)

| What | File(s) |
|---|---|
| One-command build and full verification | `python -B launch-pack/tools/theme_build.py` (add `--verify-only` to check without writing bundles) |
| Theme assembly (copies sources, writes settings schema, header/footer groups, home sections, design.css, ZIPs) | `launch-pack/tools/marketplace_native.py` (`build_native`, `setup_navigation`, `home_contents`, `style`) |
| Shared Liquid sections/snippets/assets copied into every theme | `launch-pack/tools/shop-commerce/` (sections, snippets, templates, `assets/shop-commerce.css`, `assets/theme.js`) |
| Base layout, head, base CSS, inherited sections/snippets | `launch-pack/tools/theme-source/` (`layout/theme.liquid`, `snippets/head.liquid`, `snippets/product-media.liquid`, `sections/project-inquiry.liquid`, `assets/base.css`) |
| Generated in Python (edit the string, not a file) | `tools/marketplace_native.py`: `HEADER` → `sections/site-header.liquid`, `CARD` → `snippets/card.liquid`, `BUYER_TOOLS` → `snippets/buyer-tools.liquid`, `DEPARTMENT_LINKS` → `snippets/shop-department-links.liquid` |
| Locale strings | `tools/shop-commerce/locales/en.default.json` (copied after `theme-source`, so it wins) |
| Shopping CSS/JS (saved, compare, recently viewed, dialogs) | `launch-pack/tools/marketplace.css`, `launch-pack/tools/marketplace.js` |
| Per-theme art direction | `launch-pack/tools/design_refresh/<slug>.css` |
| Theme names, colours, home layouts | `launch-pack/tools/marketplace_designs.py` |
| Brand name, company, release number | `launch-pack/tools/marketplace_brand.py` (`RELEASE`) |
| Product draft copy | `launch-pack/catalog/physical-product-copy.json` → `physical_catalog.py` |
| Page and policy copy | `launch-pack/themes/site-content/content.json` |
| Unit tests (run by the build) | `launch-pack/tools/tests/` (`python -m unittest discover -s tests` from `tools/`) |
| Native Liquid fixture checks (10 viewports, 15 templates) | `launch-pack/tools/check_native_responsive.cjs` |

Rules that keep the build green:

1. Add new sections/snippets to `tools/shop-commerce/` so all eight themes get them. Theme-specific looks go in `design_refresh/<slug>.css`.
2. `marketplace_native.py` deletes any snippet that is not `render`ed anywhere, so a new snippet must be rendered.
3. CSS colours come from tokens. Use `--ink`, `--paper`, `--line`, `--field-line`, `--muted`, `--accent`, `--on-accent` or the `--shop-*` theme tokens. `tests/test_css_tokens.py` fails if you read a token that no theme defines.
4. Every user-visible string should go in `locales/en.default.json` (`{{ 'key' | t }}`). Many existing strings are still hard-coded (see P3-6).
5. Output from settings and customer input must be escaped (`| escape`).
6. Bump `RELEASE` in `marketplace_brand.py` for each release, then run the full build. The build only replaces `SOLIDMINT-eight-shopify-themes.zip` and `SOLIDMINT-launch-package.zip` when every check passes.
7. Browsers for the checks: `npm --prefix launch-pack/tools ci` and `npm --prefix launch-pack/tools run install:browsers`, or set `PLAYWRIGHT_BROWSERS_PATH` to `.runtime/browser-audit`.

---

## 2. Already fixed in this session (for reference)

| Fix | Files |
|---|---|
| 13 undefined CSS tokens caused unreadable buttons (1.2–2.4:1), borderless fields and invisible focus | `tools/theme-source/assets/base.css`, `tools/shop-commerce/assets/shop-commerce.css`, `tools/marketplace_native.py` (`on_colour`), test `tools/tests/test_css_tokens.py` |
| Exchange/Blockparty blog and card grid collapsed (0–19 px text) | `tools/shop-commerce/assets/shop-commerce.css` (stack tiles ≤1199 px), checker `tools/check_native_responsive.cjs` (blog fixture plus "squeezed card" failure) |
| Mega menu (P1-6) | `HEADER` and `setup_navigation()` in `marketplace_native.py`, `.shop-mega*` in `marketplace.css`, panel handlers in `shop-commerce/assets/theme.js`, menu scenarios in `check_native_responsive.cjs` |
| Block-based product page (P1-9) with Text, Collapsible tab and Trust points blocks | `shop-commerce/sections/main-product.liquid`, `templates/product.json`, `assets/theme.js`, `shop-commerce.css` |
| Cart drawer (P1-3) | `cart-drawer.liquid`, `cart-free-shipping.liquid`, `theme-source/layout/theme.liquid`, `HEADER` in `marketplace_native.py`, locale `cart.*` |
| Rich text section (P1-11), dismissible announcement bar (P1-1), automatic New badge (P1-2) | `rich-text.liquid`, `announcement-bar.liquid`, `product-badges.liquid`, `marketplace_native.py` (Product badges settings), `theme_validate.py` |
| Testimonials, image with text and video sections (P1-11) | `shop-commerce/sections/testimonials.liquid`, `image-with-text.liquid`, `video.liquid`, `shop-commerce.css` |
| Newsletter and FAQ sections (P1-11), product size guide (P3-4) | `shop-commerce/sections/newsletter.liquid`, `faq.liquid`, `main-product.liquid`, locale `newsletter.*` |
| Complementary products section (P1-5), WhatsApp footer link (P2-3), JSON-LD logo (P3-10) | `complementary-products.liquid`, `product.json`, `shop-commerce.js`, `site-footer.liquid`, `head.liquid`, `check_storefront_seo.cjs` |
| Cart free-delivery bar (P1-4), cart gift message (P1-10), JSON-LD sameAs from social links (P3-10) | `shop-commerce/sections/main-cart.liquid`, `theme-source/snippets/head.liquid`, `shop-commerce.css`, locale |
| Header departments default to stocked categories (P0-6), unique quick-add IDs (P3-8), noindex on tagged collections (P3-9), footer social links (P1-11) | `marketplace_native.py`, `head.liquid`, card callers, `site-footer.liquid`, `theme_validate.py` |
| Footer payment icons (see P1-7) | `tools/shop-commerce/sections/site-footer.liquid`, `shop-commerce.css`, `locales/en.default.json` |
| Product badges: sale % and `badge:` tags (see P1-2) | `tools/shop-commerce/snippets/product-badges.liquid`, `marketplace_native.py` (`CARD`), `main-product.liquid`, `shop-commerce.css`, `locales/en.default.json` |
| Product image alt-text fallback (see P3-7) | `tools/theme-source/snippets/product-media.liquid`, `tools/shop-commerce/snippets/commerce-gallery.liquid` |
| Announcement bar section (see P1-1) | `tools/shop-commerce/sections/announcement-bar.liquid`, `tools/marketplace_native.py` (header group) |
| Cleanup: duplicate CLIs and QA caches in `.runtime`, empty `references/` (in Recycle Bin) | n/a |

---

## 3. P0: launch blockers (owner and store, mostly not code)

### P0-1 Prices, stock, weights
- **Why**: `catalog/shopify-physical-product-drafts.csv` has no `Variant Price` column, so Shopify imports every product at ₹0. Inventory is 0 and there are no weights.
- **Build**: add the columns `Variant Price`, `Variant Compare At Price` (optional), `Cost per item`, `Variant Grams`, `Variant Weight Unit` (g) to the CSV generator in `tools/physical_catalog.py`, sourced from a new owner-filled pricing sheet (e.g. `catalog/pricing.csv`: SKU, price_inr, cost_inr, grams). Refuse to write the CSV when any price is blank.
- **Done when**: Shopify's import preview shows non-zero prices for all 37, and no product is activated without a stock count.

### P0-2 Product media and alt text
- **Why**: all 74 rows in `catalog/physical-product-image-map.csv` are blank, and there are no real photos.
- **Build**: shoot real finished items (front, angle, detail, scale-in-hand or room shot). Fill the URL and alt columns. Alt text describes the finished object, not the file.
- **Done when**: every product has ≥3 images with alt text, and the 4:5 and 1:1 crops look right on card and product page.

### P0-3 Material and dimensions on every listing
- **Why**: the About and Terms pages tell buyers to "check the listing for material", but 0 of 37 descriptions name a material. The `custom.dimensions` and `custom.material` metafields exist in the theme but are empty.
- **Build**: create the product metafield definitions `custom.material` (single line text), `custom.dimensions` (single line or dimension type), `custom.care`, `custom.includes` and `custom.origin` in Shopify admin. Add them to the CSV generator as metafield columns. Describe polymer truthfully; never imply stone, metal or ceramic. Change "Design dimensions" wording to "Dimensions".
- **Done when**: the product-details block (`snippets/product-details.liquid`) shows material and dimensions on all 37 products.

### P0-4 Pages and policies: 47 placeholders
- **Why**: `themes/site-content/content.json` has bracketed placeholders for contact (7), grievance officer (6, required by the Consumer Protection (E-Commerce) Rules 2020), privacy (11), refund (10), shipping (8) and terms (5). There is no GSTIN and no DPDP Act reference.
- **Build**: owner fills the values. Rebuild so `publish.html` updates. Paste into Shopify Pages and Settings → Policies.
- **Done when**: `grep "\[" content.json` finds no placeholders, and policies appear at checkout.

### P0-5 Legal and business gates (from `research/launch-requirements.json` L01–L12)
- Entity and premises, GST plus HSN codes (with a CA), Legal Metrology packer registration, grievance officer, the 1 Jan 2027 e-commerce amendment, DPDP data map, trademark search for **Solidmint** (the docs still mention "FORM & FIELD"), BIS for toys, EPR.
- **Build**: none in code. Track each in `operations/sku-release-register.csv` before activating a SKU.

### P0-6 Header departments that lead nowhere. DONE (header defaults)
- **Built**: `setup_navigation(folder, table)` in `tools/marketplace_native.py` only adds department blocks for categories the 37 drafts stock (7 of 14). Merchants can add the rest back in the editor. **Still open**: the homepage lead and offline previews still list all 14 (`check_marketplaces.cjs` asserts 14). Change both together when the catalogue grows.

Original note:
- **Why**: 7 of the 14 default departments (cosplay-props, portraits, business-displays, scale-hobby, education-exhibits, fashion-events, professional-mockups) open an empty tag search.
- **Build**: in `tools/marketplace_native.py`, `setup_navigation()`, either drop those blocks from the defaults or set `destination: "/pages/custom-orders"` for them. Better: render the block only when `collections[handle].products_count > 0` or a destination is set (`snippets/shop-department-links.liquid`).
- **Done when**: no default header link returns 0 results.

### P0-7 Test order and live checks (needs the store)
- Upload one theme ZIP as a draft. Run a test-mode order with a multi-option product, discount, gift card and refund. Sign in, open My orders, sign out. Check GA4 events (`page_view`, `view_item`, `add_to_cart`, `begin_checkout`, one `purchase`). Submit `sitemap.xml` in Search Console. Use the checklists in `themes/setup.html`, `themes/site-content/launch.md` and `validation/marketplaces/STOREFRONT-AND-ADMIN-AUDIT.md`.

### P0-8 Import-file hygiene
- `catalog/shopify-draft-products.csv` (720 products with unvalidated planning prices) sits next to the real 37-product CSV. Rename it to `*-PLANNING-DO-NOT-IMPORT.csv` or move it out of `catalog/`. The old generators (`build_catalog.py`, `build_launch.py`) read it, so update their paths if you rename it.

---

## 4. P1: tier-1 parity features (native, build in the theme)

Peer evidence: 9 live Shopify stores (Ellementry, Chumbak, Nicobar, The Decor Kart, Sirohi, Pure Home + Living, Kalakaari Haath, Desi Toys, Brooklinen), checked 28 Nov 2026.

### P1-1 Announcement bar (9/9 peers). DONE in this session
- **Where**: `tools/shop-commerce/sections/announcement-bar.liquid`, placed first in the header group by `setup_navigation()` in `tools/marketplace_native.py`.
- **What it does**: up to 3 messages, each with an optional link. Messages show stacked on desktop and the first one on mobile. Colours follow the theme header tokens. The bar hides when no message has text.
- **Dismiss DONE**: a section setting "Let shoppers dismiss the bar" (default on) shows a 32 px × button. Dismissal is stored in `sessionStorage`, keyed by an md5 of the message text, so a new message shows again. The region label now comes from the `announcement.*` locale. **Still optional**: rotating messages.

### P1-2 Product badges on cards and product page (8/9). DONE (sale and custom tag)
- **Built**: `tools/shop-commerce/snippets/product-badges.liquid`, rendered in `CARD` (`marketplace_native.py`) and under the H1 in `tools/shop-commerce/sections/main-product.liquid`. Styles are at the end of `tools/shop-commerce/assets/shop-commerce.css`. Locale key `product.save_percent`.
  - "Save N%" shows when the product has a single price and `compare_at_price > price`.
  - Any tag `badge:<label>` (case-insensitive) shows as a badge.
- **New badge DONE**: Theme settings → Product badges → days (default 30, 0 turns it off), checked by `theme_validate.py`. **Still open**: a variant-aware sale badge for products whose prices vary.

Original plan:
- **Where**: `tools/marketplace_native.py` (`CARD` string → `snippets/card.liquid`), `tools/shop-commerce/sections/main-product.liquid`, CSS in `tools/marketplace.css`.
- **Build**: a new snippet `snippets/product-badges.liquid`, given `product`:
  - **Sale**: `product.compare_at_price > product.price` → `Save {{ percent }}%`, where percent = `(compare_at - price) * 100 / compare_at | round`.
  - **Sold out**: `product.available == false`.
  - **New**: `product.published_at` within the last N days (setting `badge_new_days`, default 30). Compare `'now' | date: '%s'` with `product.published_at | date: '%s'`.
  - **Custom**: tag prefix `badge:` (e.g. `badge:Bestseller`) → label text. Or a metafield `custom.badge`.
  - Render it on card media (absolutely positioned top-left) and next to the price on the product page. Use text, not colour only. Badge text needs ≥4.5:1 contrast (use `--accent`/`--on-accent`).
- **Done when**: the badge shows for compare-at, sold-out and tagged products in fixtures. Add a fixture case to `check_native_responsive.cjs`.

### P1-3 Cart drawer (7/9). DONE
- **Built**: `tools/shop-commerce/sections/cart-drawer.liquid` (static section in `theme-source/layout/theme.liquid`, settings: on/off and its own free-delivery threshold). It is a native `<dialog>` (focus trap, Esc, focus returns to the trigger).
  - Add-to-bag forms post to `/cart/add.js` with `sections=cart-drawer`.
  - Remove uses `/cart/change.js`.
  - The header bag link (`data-cart-drawer-open` in `HEADER`) opens it.
  - The submit listener sits on `window` and checks `[data-product-section][aria-busy]`, so the pending-variant lock in `theme.js` always wins.
  - Errors (e.g. stock limits) show as `role="alert"` in the form.
  - With no JS, or the drawer off, the native `/cart` flow is unchanged.
  - The free-delivery bar is the shared snippet `cart-free-shipping.liquid`.
- **Still open**: quantity steppers in the drawer (edit on the cart page for now), and a cart upsell inside the drawer.

Original plan:
- **Where**: new `tools/shop-commerce/sections/cart-drawer.liquid` (or a snippet rendered in `layout/theme.liquid`), JS in `tools/shop-commerce/assets/theme.js`.
- **Build**:
  1. Markup: a `<dialog>` or `aside[role=dialog][aria-modal=true]` containing cart lines, quantity, remove, subtotal, the note link and a checkout button (`<form action="{{ routes.cart_url }}" method="post">` with `name="checkout"`).
  2. Intercept product-form submit: `fetch(routes.cart_add_url + '.js', {method:'POST', body: FormData})`. Then re-render the drawer with the Section Rendering API: `fetch(window.location.pathname + '?sections=cart-drawer,site-header')` and swap the HTML. Update the bag count in the header.
  3. Quantity change and remove: `routes.cart_change_url + '.js'` with `{line, quantity}`. Then re-render the sections.
  4. Focus trap, Esc to close, return focus to the trigger. `aria-live="polite"` for "Added to bag".
  5. A theme setting `cart_type: drawer | page` (default drawer). Keep `/cart` working without JS, as the form already posts there.
  6. Don't break the existing pending-variant lock (`theme.js` lines ~78–190): only submit when the variant isn't pending.
- **Docs**: [Cart AJAX API](https://shopify.dev/docs/api/ajax/reference/cart), [Section Rendering API](https://shopify.dev/docs/api/ajax/section-rendering)
- **Done when**: add → drawer opens with the right line. Quantity and remove update the totals. Works at 320 px. No JS → falls back to the cart page.

### P1-4 Free-shipping progress bar (4–6/9). DONE on the cart page
- **Built**: `tools/shop-commerce/sections/main-cart.liquid` section setting **Free delivery threshold** (store currency, 0 hides it). Shows "Add ₹X more for free delivery" or "qualifies", with a `<progress>` bar. Locale keys `cart.free_shipping_*`. **Still open**: show it in the cart drawer once P1-3 exists, and convert the threshold for other market currencies.

Original plan:
- **Where**: inside the cart drawer and `main-cart.liquid`.
- **Build**: a theme setting `free_shipping_threshold` (number, rupees). Liquid:
  `{% assign threshold = settings.free_shipping_threshold | times: 100 %}` (cents), `remaining = threshold | minus: cart.total_price`. Show "Add {{ remaining | money }} for free delivery" or "You've unlocked free delivery". Use a `<progress>` element with a label. Hide when the threshold is 0.
- **Note**: the threshold must match the store's real shipping rate, which is set in Shopify Shipping, not the theme. Document that in `setup.html`.

### P1-5 Cart and product upsell: complementary products (7/9). DONE on the product page
- **Built**: `tools/shop-commerce/sections/complementary-products.liquid` ("Complete the set"), placed between main and related in `shop-commerce/templates/product.json`. It reuses `<shop-recommendations>` with `data-intent="complementary"` (`shop-commerce.js`). Stays empty until pairs are set in Search & Discovery. **Still open**: a cart upsell (needs P1-3).

Original plan:
- **Where**: `tools/shop-commerce/sections/related-products.liquid` (it already uses recommendations), new block in the cart drawer.
- **Build**: on the product page, add a second recommendations call with `intent=complementary`: `{{ routes.product_recommendations_url }}?product_id={{ product.id }}&limit=4&intent=complementary&section_id={{ section.id }}`. Title it "Complete the set". In the cart, use the first line item's product id. Merchants configure the pairs in the **Shopify Search & Discovery** app.
- **Docs**: [Product recommendations](https://shopify.dev/docs/storefronts/themes/product-merchandising/recommendations)
- **Done when**: with pairs configured, the section shows them. With none, the section hides (no empty heading).

### P1-6 Mega menu (7/9). Implemented. Shopify draft verification pending

- The optional **Main menu** setting adds three-level navigation to all eight themes. Desktop uses a full-width dropdown. On phones, groups expand inline alongside Departments. Opening one group closes the others. Escape closes the expanded group and restores focus. Native disclosure and links work without JavaScript.
- The build tests a populated menu in Chromium and WebKit, including long labels, heading-only entries, keyboard navigation at 320 and 1024 px, and touch at 320 px with JavaScript on and off. See [setup instructions](themes/setup.html#catalogue) to configure the menu and verify its collection links in a real Shopify draft.
- Merchants select the menu explicitly. Collection imagery can wait until the destination collections and approved product photography are in place.

### P1-7 Trust badges and payment icons (6/9). DONE (footer icons, and the product Trust points block)
- **Built**: `tools/shop-commerce/sections/site-footer.liquid` renders `shop.enabled_payment_types` with `payment_type_svg_tag` in the footer bottom row, with a visually hidden "Payment methods" label (`footer.payment_methods`). Footer setting **Show payment icons** (default on). CSS at the end of `shop-commerce.css`. Icons only appear once payment methods are enabled in Settings → Payments.
- **Product trust block DONE** via P1-9 (Trust points block).

Original plan:
- **Where**: product page block (needs P1-9) and footer (`site-footer.liquid`).
- **Build**:
  - **Footer**: `{% for type in shop.enabled_payment_types %}{{ type | payment_type_svg_tag: class: 'payment-icon' }}{% endfor %}`.
  - **Product**: a "Trust" block with 3 icon+text items (setting-driven), e.g. "Dispatch from Lucknow", "Secure checkout", "Easy returns". Only state promises the policies actually make.
- **Docs**: [payment_type_svg_tag](https://shopify.dev/docs/api/liquid/filters/payment_type_svg_tag)

### P1-8 Sticky add-to-cart bar on mobile (5/9)
- **Where**: `main-product.liquid` and `theme.js`.
- **Build**: an `IntersectionObserver` on the main buy button. When it is out of view and the viewport is ≤ 750 px, show a fixed bottom bar with the title, price, selected variant and "Add to bag". The button submits the **same** product form (`form="{{ product_form_id }}"`), so the pending-variant lock still applies. Hide it when the buy form is visible or the item is sold out. Add `padding-bottom` to `body` so the footer isn't covered. Respect safe-area (`env(safe-area-inset-bottom)`).
- **Done when**: no overlap with cookie or chat widgets (test with an app embed). The bar is never shown while a variant change is pending.

### P1-9 Block-based product page (needed by P1-7, P2-1, P2-4). DONE
- **Built**: `tools/shop-commerce/sections/main-product.liquid` renders the product column from blocks.
  - Core blocks, limit 1 each, with the original markup unchanged: `title`, `price`, `variant_picker`, `buy_buttons`, `shopping_tools`, `description`, `size_guide` (own page and label settings, with the section settings as default), `details`, `policies`.
  - New blocks: `text`, `collapsible_tab` (rich text or a page), `trust` (3 points, the 3rd blank by default) and `@app`.
  - `shop-commerce/templates/product.json` ships the old order plus Trust points after Buy buttons. Block IDs must be alphanumeric (`theme_validate.py`).
  - With no blocks the section falls back to the old order.
  - `theme.js` skips refresh areas absent from both the old and new markup, so removing Price or Details does not break variant changes.
- **Unlocks**: P1-7 trust (DONE via the Trust points block), and app blocks for reviews (P2-1), pincode check (P2-4) and EMI (P2-7) can be placed anywhere in the column.

Original plan:
- **Why**: `main-product.liquid` only accepts `@app` blocks today, so merchants can't add or reorder trust, delivery, size-guide or text blocks.
- **Build**: convert the right-hand info column to `{% for block in section.blocks %}{% case block.type %}…{% endcase %}{% endfor %}` with block types `title`, `price`, `variant_picker`, `quantity`, `buy_buttons`, `description`, `product_details` (metafields), `collapsible_tab` (heading plus rich text or page), `trust`, `text`, `share`, `@app`. Keep the existing order as the default `blocks`/`block_order` in `templates/product.json`. Keep the current JS hooks (`data-*` attributes) unchanged.
- **Risk**: highest-effort item. Re-run `check_shopify_purchase.cjs` (pending-variant, selling plans, gift card) after the change.

### P1-10 Cart discount code and gift wrap (5/9, 4/9). Gift message DONE
- **Built**: cart section setting **Allow a gift message** (off by default) adds `attributes[Gift message]` (max 200 characters). Accelerated checkout hides until it is saved, like the order note. **Still open**: the discount code field and the gift-wrap product checkbox.

Original plan:
- **Discount**: Shopify supports `discount` on checkout via `/discount/CODE` or the cart `discount` param. Add an input that, on submit, applies `fetch(routes.cart_update_url + '.js', {method:'POST', body: JSON.stringify({discount: code})})` and re-renders. Show the applied codes (`cart.cart_level_discount_applications`). Otherwise leave it to checkout.
- **Gift wrap**: a product "Gift wrap" (price set by the owner, hidden from search with `seo.hidden` metafield = 1). A cart checkbox adds or removes it. Plus a cart attribute `attributes[Gift message]` (textarea). Escape it on output.

### P1-11 Homepage content sections (newsletter, FAQ, testimonials, image-with-text, video). DONE (all sections and footer social links)
- **Why**: the homepage has only 6 section types. Peers use FAQ (5/9), Instagram (9/9 link), newsletter (most, via app or theme).
- **Build** (each a section in `tools/shop-commerce/sections/` with `presets` so it appears in "Add section"):
  - **DONE** (available in "Add section", not placed by default): `newsletter.liquid` and `faq.liquid` (no FAQPage JSON-LD; Google limits FAQ rich results). Also **DONE**: `testimonials.liquid` (renders nothing until a real quote exists), `image-with-text.liquid` (image left or right, stacks ≤750 px), `video.liquid` (uploaded video, or YouTube via youtube-nocookie / Vimeo with dnt=1, lazy 16:9). `rich-text.liquid` **DONE** too (left or centre alignment, optional button).
  - `newsletter.liquid`: `{% form 'customer' %}` with `contact[tags]=newsletter`, email input, success and error states (`form.posted_successfully?`, `form.errors`). Consent text linking the privacy policy.
  - `faq.liquid`: blocks of question plus rich-text answer as `<details>`. Optional FAQPage JSON-LD (only when the answers are visible on the page).
  - `testimonials.liquid`: blocks with quote, name, city and an optional product link. **Use real customer quotes only.**
  - `image-with-text.liquid`, `rich-text.liquid`, `video.liquid` (`video` setting plus `video_tag`, or `external_video_url` with lazy iframe).
- **Also**: footer social links. **DONE**: Theme settings → Social media (Instagram, Facebook, YouTube, Pinterest, X, LinkedIn URLs) render as footer text links (`site-footer.liquid`). The `theme_validate.py` schema check covers the new group. Add `settings_schema.json` "Social" settings (instagram, facebook, youtube, pinterest, x, whatsapp URL) in `build_native()` and render the icons in `site-footer.liquid`.

---

## 5. P2: app-driven (install, then place blocks)

| # | Need | Peer usage | Recommended app(s) | Theme work |
|---|---|---|---|---|
| P2-1 | Reviews and stars | 5/9 (Judge.me in India) | Judge.me | The product page already reads `product.metafields.reviews.rating`. Add the stars to cards (`card.liquid`) from the same metafield. Place the app block via P1-9 |
| P2-2 | One-page checkout with COD | 6 of 8 Indian | GoKwik, Shiprocket Fastrr, Shopflo, Razorpay Magic | App embed and buy-button override. Re-test the pending-variant lock and cart drawer with the app on |
| P2-3 | WhatsApp chat (footer click-to-chat link DONE: Theme settings → Social media → WhatsApp chat link) | 7/9 | Wati, Limechat, Gallabox | App embed. Make sure it doesn't overlap the sticky ATC (P1-8) |
| P2-4 | Pincode / delivery date / COD check | 3–5/9 | Shiprocket, Clickpost, or custom | App block slot on the product page (P1-9). If custom: serviceability API via an app proxy. **Never call a courier API with secrets from the theme** |
| P2-5 | Back-in-stock alerts | some | Klaviyo, Notify Me | App block next to the sold-out button |
| P2-6 | Email capture and popups | most (Klaviyo, Wigzo) | Klaviyo | App embed. Use the P1-11 newsletter section for a no-app option |
| P2-7 | EMI / pay-later message | 2–3/9 | Snapmint, Razorpay Affordability | App block under the price |
| P2-8 | Wishlist that syncs to account | 5/9 (Swym) | Swym | Optional: the theme's Saved list is local-only today. Keep it or replace it |
| P2-9 | Loyalty | 3/9 | Nector | Later |
| P2-10 | Instagram/UGC feed | 3/9 | Instafeed | App block on the homepage |
| P2-11 | Search and filters upgrade | 2/9 (Boost, Wizzy) | Native Search & Discovery first | Configure filters (type, price, availability, material metafield, size) in S&D |

Rule for every app: install on the **draft** theme first, re-run the test order (P0-7), and check mobile at 320/390 px for overlaps.

---

## 6. P3: differentiators and polish

| # | Item | Why | Build |
|---|---|---|---|
| P3-1 | Hindi storefront | 0/9 peers offer it, which is an opening | Add `locales/hi.json`. Move hard-coded strings to locale keys first (P3-6). Enable Hindi in Settings → Languages. Translate products with Translate & Adapt |
| P3-2 | Gift message on the product page | 0/9 peers | Line item property `properties[Gift message]` (textarea, max 200). Follow the existing personalisation fields in `tools/shop-commerce/sections/main-product.liquid` (~line 107) |
| P3-3 | Corporate / bulk gifting landing page | 7/9 peers have one | `templates/page.corporate.json` using `project-inquiry` plus FAQ plus logos sections. Link it in the header and footer |
| P3-4 | Size/scale guide. **DONE**: product section setting "Size and scale guide page", overridable per product with the `custom.size_guide` page-reference metafield. Renders as a collapsible guide | Dimensions matter for idols and decor (6/9) | `collapsible_tab` block (P1-9) sourcing a page or `custom.size_guide` metafield. Add a "scale against hand/A4" image |
| P3-5 | Product video and 3D | Few peers; we already support `model_viewer` | Upload MP4 and GLB as product media. The theme already renders them |
| P3-6 | Translate hard-coded strings | Audit finding | `CARD`, `HEADER`, `BUYER_TOOLS` strings in `marketplace_native.py`; `DIALOG` in `marketplace_preview.py`; `marketplace.js` (lines ~75–111, 145, 273); `shop-commerce/sections/main-article.liquid`, `main-blog.liquid`, `announcement-bar.liquid` (aria-label) → `tools/shop-commerce/locales/en.default.json` |
| P3-7 | Alt-text fallback on the main product image. **DONE** | Audit finding L1 | `tools/theme-source/snippets/product-media.liquid` uses `media.alt`, falling back to `fallback_alt`, which `tools/shop-commerce/snippets/commerce-gallery.liquid` passes as `product.title` |
| P3-8 | Quick-add form ID collision. **DONE** | Audit finding L2 (unverified live) | `card.liquid`: pass `section_id: section.id` into `render 'card'` from each caller and use it, instead of reading `section` inside the snippet |
| P3-9 | Noindex tagged collection URLs. **DONE** | Audit finding L4 | `snippets/head.liquid`: add `current_tags != blank` to the noindex conditions |
| P3-10 | Organisation structured data. **sameAs and logo DONE**; contactPoint still open (needs real support details) | Audit finding L5 | `head.liquid`: add `logo`, `contactPoint` (once support details exist) and a trailing slash on `url` |
| P3-11 | Info-page H1 overlaps the link at 1440 px (previews only) | Audit finding | Preview CSS: raise the H1 line-height or add margin |
| P3-12 | Stale doc | `validation/marketplaces/shopify-package-audit.json` said 2.3.0/77 files | Regenerated by the build. Check after the next release |
| P3-13 | "Saved" list cap of 50 is undocumented, and `read()` can return stale data | Audit finding | `marketplace.js:29-38, 271`. Re-read storage on `storage` events |

---

## 7. Catalogue and assortment (business, affects the storefront)

- **Breadth**: 24 of 37 drafts are home/interior from 4 design families, which is variant-heavy against the project rule. There are 0 products in props, scale/hobby, B2B displays, education and portraits, and 1 Traditional Devotional piece (a relief). Add original designs per department before linking those departments (see P0-6).
- **Originality**: only 10 of 37 SKUs are in `operations/original-asset-register.csv`, and all 62 rows are PENDING art, rights and owner review. The 24 interior SKUs have no originality record.
- **Quality**: the robot collector parts are 48–188 faces, below premium quality. Mesh validation skipped self-intersection checks.
- **Toys**: BIS certification is required before selling the 5 chess/game SKUs.
- **Costing**: `catalog/variant-operations.csv` has blank grams, print hours, material, labour, freight and HSN on all rows, so no margin is proven.

---

## 8. Repository and tooling hygiene

| Item | Action |
|---|---|
| `reference-only/` (202 MB: CC0 Ganesha STL resized for sale, old FORM-FIELD zips) | Move outside the workspace. It is a licensing risk if it re-enters the catalogue |
| Git and CI | Source is tracked. The storefront workflow runs the release checks on Windows and Linux. `.gitignore` excludes ZIPs, STLs and generated theme output |
| `.runtime/browser-audit` (1.27 GB) | Only local copy of Firefox/WebKit. Keep it, or replace it with `npm run install:browsers` |
| `.runtime/cleanup-private-baseline.json` | Unknown owner (another tool). Left in place |
| Legacy generators (`build_catalog.py`, `build_launch.py`, `build_broad_catalog.py`, `integrate_originals.py`, `original_release_overlay.py`, `separate_references.py`, `validate_package.py`) | Not part of `theme_build.py`, but they regenerate catalogue data the build reads. Keep them until the catalogue pipeline is consolidated |
| Shared CSS and JavaScript | Edit `tools/marketplace.css` and `tools/marketplace.js`. Each generated theme receives a copy, previews read the generated files, and validation checks byte parity |
| Recycled in this session | `.runtime/shopify-cli*`, `commerce-theme-check*`, `design-play-check`, `footer-audit*`, `theme-qa`, `marketplace-build`, loose QA screenshots, `references/`, `production/__pycache__` (128.7 MB, restorable from the Recycle Bin) |

---

## 9. Suggested build order

1. P0-1 to P0-4, P0-6, P0-8 (data and content), then P0-7 on a draft store.
2. P1-2 badges, P1-7 footer payment icons, P1-11 social links: small and low-risk.
3. P1-9 block-based product page. It unlocks P1-7 trust, P2-1, P2-4, P2-7 and P3-4.
4. P1-3 cart drawer, then P1-4 free-shipping bar and P1-10 inside it.
5. P1-5 complementary products and P1-8 sticky ATC. Verify the P1-6 mega menu in the draft store alongside P0-7.
6. P2 apps: Judge.me, then the checkout app, WhatsApp and the pincode checker. Re-test the order each time.
7. P1-11 content sections, then P3 items.

## 10. Definition of done for every feature

- `python -B launch-pack/tools/theme_build.py` exits 0: unit tests, Theme Check (0 errors/warnings), CLI package parity, native fixtures (Chromium and WebKit, 10 viewports, no overflow or squeezed cards), preview viewports (Chromium, WebKit, Firefox).
- New strings are in `locales/en.default.json`. Settings and customer input are escaped.
- Keyboard: reachable, visible focus, Esc closes overlays. Touch targets ≥ 24 px, with 44 px preferred.
- Works with JS disabled where a native fallback exists (cart page, forms).
- Tested on a draft theme in the real store before publishing. Record the date, browser and result in `validation/`.
