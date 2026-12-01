# Design review and v1.5 refresh

Scope: the eight WooCommerce editions in `theme/`. Written 30 November 2026. Everything here was checked on static fixtures that mirror the theme's real markup, not on a live WordPress and WooCommerce store, so each "verified" below says what it was verified against.

## 1. What was already good

- Colour contrast. Every edition and every preset (Ocean, Forest, Plum, Terracotta, Retail Blue) was recomputed with WCAG 2.x. Body text, link text, button text, header text and the highlight pairings all pass AA; the original palettes pass AAA. Lowest ratio found: 6.7 (action colour against its page background). No colour changes were needed.
- No third-party requests, no web fonts (system stack, with Georgia for editorial editions), no icon fonts in the theme, deferred JS, native `<details>`/`<dialog>` instead of script widgets. This is why the theme is a good performance baseline.
- Modern CSS already in use: custom properties, `color-mix()`, `:has()`, `dvh`, safe-area insets, logical properties, `prefers-reduced-motion`.

## 2. What was weak compared with the Indian marketplaces

Peers reviewed: Flipkart, Amazon.in, Meesho, Myntra-style listings, AJIO, Croma (public pages and official help pages only, as in `INDIA-COMMERCE-PARITY.md`). Peer hex codes quoted on the web disagree with each other (for example Flipkart blue appears as `#2874F0` on one site and `#1F74BA` on another), so treat peer colours as directional, not authoritative. We did not copy any peer's colours, logo or layout.

1. Product cards were small: about 192 x 96 px with a wide, short photo. Marketplaces lead with a large square or 4:5 photo, then price, then a discount tag.
2. No discount, sold-out or featured tag on cards, and no struck-through MRP hierarchy.
3. Save / Compare / Quick look sat in a three-button row under every card, which makes mobile cards tall. Peers put one heart on the photo.
4. Columns were fixed-width and left-aligned, leaving a gap at the right edge on wide screens.
5. No way to run a campaign: no sale banner, no countdown, no festival look, no offer pop-up, no free-delivery progress.

## 3. What changed (branch `design-overhaul`, version 1.5.0)

Shared layer (`assets/modern.css`, appended block):
- Image-first cards: square photo box (`aspect-ratio`, so no layout shift), two-line title clamp, bold price with the MRP struck through after it, discount / sold-out / featured badges, one heart on the photo. On mouse devices Compare and Quick look appear on hover and on keyboard focus. On touch devices they are hidden on the listing card (they remain on the product page).
- New **Showcase** card size (fluid columns that share the row: 2 per row on phones, 3 at 480-640 px and on tablets, 4-6 on desktop). Compact, Standard and Roomy keep their documented maximum widths and photo heights. Fresh theme activations start on Showcase; sites that already exist keep Standard until the merchant changes it.
- Eight edition characters through shared tokens (radius, border, shadow, hover, kicker and title fonts, badge shape): Blockparty has hard offset shadows, Exchange sharp 1 px frames, Gather soft rounded cards, Atlas hairline serif, and so on.
- Product page: sticky summary on desktop (only when the window is tall enough), thumbnail grid, pill-style policy links, full-width add-to-cart; checkout becomes two columns with a sticky order summary from 981 px.
- Semantic colours (sale red, in-stock green, star amber) are written as `hsl()` on purpose: the build rewrites chromatic hex values for the colour presets, and a sale tag must not turn blue in "Ocean".

PHP: sale / sold-out / featured badges (`solidmint_card_badges`, discount rounded **down** so an ad never overstates it), eager and `fetchpriority=high` on the first home spotlight, image attributes preserved (core's own markup was being stripped of `srcset`, `sizes`, `decoding` and `fetchpriority` by `wp_kses_post`), head clean-up (emoji script and styles, generator, RSD).

New campaign system (`inc/campaigns.php`, `assets/campaigns.css`, `assets/campaigns.js`): see section 6. Loaded only while something is switched on.

Sample catalogue (`content/samples`): 28 original, procedurally drawn SAMPLE products with WebP images (about 6 KB each) and a staging-only CSV. See its README.

QA tools (`qa/static-fixtures.py`, `qa/static-viewports.cjs`): described in section 5.

## 4. Independent validation

Claude Sonnet 5.5 did the work. Claude Opus 5.5 reviewed it separately with no shared context beyond a written brief (Fable was not used, as requested). Verdict was "ship after fixes". Findings and outcome:

| Finding | Outcome |
| --- | --- |
| Per-edition card styles never applied (specificity tie with the shared token block) | Fixed with `:where()`; test now fails unless card radius differs across editions |
| `font:` shorthand dropped because a token was `inherit` (price, title and category rendered at 16 px / 400) | Fixed; test asserts computed weights and sizes |
| `wp_kses_post` stripped `fetchpriority`, `decoding`, `srcset`, `sizes` | Fixed; core's markup is echoed directly |
| New default would change existing sites on update | Fixed; default stays Standard, Showcase applies on fresh activation |
| Overlay buttons and container query affected Compact/Standard/Roomy | Scoped to Showcase |
| Image-less cards had badge and heart over the text | Fixed |
| Home page cards missed the new card rules | Fixed |
| Clipped focus outlines, out-of-stock button style lost on specificity, `content-visibility` caused scrollbar jumps on long shelves, sticky summary in landscape phones, rounding up discounts, physical `inset` for RTL, `backdrop-filter` cost, `optimizeLegibility` | Fixed or removed |

Not verifiable without a live store, and therefore still open: what WordPress actually prints for image `srcset`/lazy-loading on real products, variable, grouped and external products, the real `storefront.js` interactions, the Customizer controls, colour presets on the new blocks, RTL, plugin interference, real-user Core Web Vitals and real screen-reader output. Run `qa/` against Docker on your laptop (the sandbox this work ran in had no Docker socket) before release.

## 5. How device coverage was tested

`python3 qa/static-fixtures.py` writes 33 static pages (8 editions x home, product page and campaign page, plus 9 festival looks) that use the real theme CSS, real sample images and the real campaign script. `node qa/static-viewports.cjs` renders each at 12 sizes (320, 360, 390, 412, 600, 768, 820, 844x390 landscape, 1024, 1280, 1440, 1920) and fails on horizontal overflow, broken images, script errors, wrong computed card typography, missing banner/garland, a countdown that does not tick, or edition card styles that are not distinct. Needs `playwright` (see `qa/package.json`). Results are summarised in the final report of this task.

## 6. Campaign and festival capability (Appearance > Customize > Solidmint campaigns)

- **Festival look**: Diwali, Holi, Navratri / Durga Puja, Eid, Raksha Bandhan, Christmas / New Year, Republic or Independence Day, Fire sale, End of season sale. Adds a thin garland over the header, a matching announcement bar and footer glow, and re-tints the highlight colour. Optional start and end time. Pure CSS, no images, about 2.5 KB gzipped, loaded only while active. All nine combinations were checked for contrast (lowest 5.7:1 for white text).
- **Three banners** with headline, text, button, link, style (sale, festival, information), start and end time, an optional wide image and an optional phone image. One banner is full width; several become a swipeable CSS scroll-snap rail with a peek of the next banner (no JavaScript). The first banner's image loads eagerly with high priority; the others lazy-load.
- **Countdown** when an end time is set; hides the banner when it reaches zero (the server stops printing it as well, so caches matter: clear the page cache after changing campaigns).
- **Offer pop-up** (native `<dialog>`, once per browser session, never on cart or checkout) with a copy-the-coupon button. The coupon itself must exist in WooCommerce.
- **Cart free-delivery progress bar.** The threshold is a display aid: it must match a real free-shipping rule in WooCommerce.
- The tricolour pattern in "Republic or Independence Day" is a decorative stripe. Have the owner confirm that use is appropriate under the Flag Code before using it commercially; the Ashoka Chakra is deliberately not used.

## 7. Recommendations: done and still open

Done in this branch: fluid Showcase cards with real-data rating chip and low-stock cue (no data, no chip), image `sizes` so phones fetch small files, swipeable home shelves and a single-row department bar on phones (CSS only), a floating "Chat with us" button that appears when a WhatsApp link is set in Customize, campaigns and festival looks (section 6), and a courier-neutral delivery extension point (section 8).

Still open, each needs a live store, real data, a backend or an account first:
1. Merge the five always-loaded CSS files into one file at build time (about 11.9 KB gzipped together, one request instead of five) and inline critical CSS. Needs an enqueue change that must be tested on WordPress.
2. AVIF/WebP square product photos once real photography exists (the biggest remaining LCP and bandwidth win).
3. Sticky filter and sort sheet on phones, variant swatches on cards, back-in-stock notification, account-synced wishlist (Save, Compare and History still use browser storage).
4. Offer, EMI and UPI chips and GST invoice download (need real payment and tax configuration), product video and 360 view, customer photo reviews and Q and A, bundles and gift wrapping, Hindi language, voice search, web app manifest and a dark scheme.

Business rules to keep: no cash on delivery (existing project policy), original imagery only, and honest copy. Countdowns, "x% off" tags and "Only n left" must reflect real prices, end times and stock.

## 8. Delivery partners (Shiprocket, Delhivery, Ekart)

Shoppers are never told which courier ships their order, so the theme shows one promise ("Delivers in 2-5 days. Free delivery.") and never a carrier name. A courier plugin feeds the `solidmint_delivery_quotes` filter with days and charge per option; the theme shows the fastest-to-slowest range and the lowest charge. The theme itself holds no credentials and makes no courier calls.

What public sources say (checked 30 November 2026, confirm with each provider before building): Shiprocket's WooCommerce plugin advertises a product-page pincode check and courier options with estimated delivery date, and routes to several couriers including Delhivery; it needs WooCommerce REST API enabled and weight and dimensions on every product. Delhivery documents a pincode serviceability API in its client developer portal, available to account holders. Ekart API access is requested from Ekart support as a merchant ID and key, and a third-party note says Ekart is moving from its older API to a newer "Elite" platform, so check which one your account gets. A multi-carrier aggregator (Shiprocket or a similar service) is usually less work than three direct integrations.

Keep keys in `wp-config.php` constants, call couriers server-side with a short timeout and a cached result, and never let a slow courier block page rendering.
