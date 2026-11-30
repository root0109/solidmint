# Solidmint WooCommerce release validation

The release uses eight independent WordPress theme ZIPs. Each package includes one design and the shared storefront components. PHP templates use WordPress and WooCommerce routes and commerce APIs. WordPress and WooCommerce own the products, sessions, accounts, cart, checkout, inventory and orders.

## Version 1.4 card sizes and theme refactor

- At a 1280 px desktop viewport, the rendered benchmark included 209–276 px wide tiles and 231–279 px tile heights. Solidmint's card widths are capped at 168, 192 and 208 px by preset at the default text size, and photo frames cap at 84, 96 and 100 px. Live product details can wrap, including long names, sale prices and additional native purchase actions. [Flipkart homepage](https://www.flipkart.com/)
- Moved duplicated homepage feature rules into shared CSS and removed 221 obsolete edition selector branches. The edition-specific stylesheet now loads only on the homepage. Compared with 1.3.0, estimated gzip reductions for the core theme CSS and JavaScript are about 1–3% on the homepage and 11–19% on standard inner pages. WooCommerce assets, optional palette files, media and third-party integrations were outside the byte comparison.
- Separate model reviews verified the shared CSS scope and the native card/filter paths. They identified the need for uncropped thumbnail sources in whole-photo mode, consistent related-product sizing and a two-column transition at narrow widths. The release uses WordPress's uncropped medium image for whole-photo mode.

## Version 1.3 navigation, buyer help and prepaid checkout

- The [footer browser report](../qa/footer-pages-v1.3.0.json) records 128 native page checks and the SHA-256 hash for each of the eight packages. It checks the storefront navigation and published footer destinations at 320, 768 and 1440 px, plus topic jump links and the native order lookup. Delivery guidance remains reachable from product pages and the footer.
- Gridline passed Chromium touch navigation, Escape focus, product suggestions, Saved, Compare and History. Search, menu and cart links worked without JavaScript. A disposable customer signed in from the header, opened My orders and signed out.
- [Gridline's palette report](../qa/palette-v1.3.0.json) records 42 checks across the six colour choices and seven native routes, and a Customizer preview and publication run. The new palette's sampled contrasts were 5.99:1 for white on header blue, 6.57:1 for white on action blue and 11.52:1 for dark ink on yellow. Its selected stylesheet is 527 gzip bytes.
- The actual WordPress setup screen created two new drafts and kept all 14 existing pages with refresh unchecked. With refresh checked, it updated all 14 exact matches of the earlier Solidmint copy. The local page tests checked blank-page recovery, native policy aliases, editor locks and preservation of merchant-written content.
- In classic and block checkout, the WooCommerce COD setting was deliberately enabled on the local store as a control. Both checkout layouts showed the test prepaid transfer and excluded the core COD gateway. The classic checkout created an order on hold. A local simulation confirmed the transfer and WooCommerce recorded an offline refund. The preview's COD setting was reset to disabled. Live provider payments and sender email need merchant staging tests.
- Independent model reviews covered the four-store navigation benchmark, prepaid gateway filtering, accessible names, the Gridline swatch generation and the page migration. See the [parity roadmap](INDIA-COMMERCE-PARITY.md) and [copy checklist](../content/DRAFT-PAGES.md) for remaining work.

## Version 1.2.1 footer page content

- All eight theme ZIPs include the same 14 Solidmint starter pages. The WordPress setup screen fills empty native page bodies and creates missing pages as drafts. It keeps existing copy, media, shortcode forms and blocks. The test verifies alias resolution, editor permissions and locks, preservation of a blank page's original status and URL, and repeatable setup.
- The [browser report](../qa/footer-pages-release.json) records 112 native page checks across the eight packages and verifies the footer at 320, 768 and 1440 px. It also checks the rendered order lookup, collection links, site directory and the actual Returns link used by Shipping.
- The [copy and launch checklist](../content/DRAFT-PAGES.md) identifies the remaining business details, including contact and grievance channels, merchant return and shipping terms, and the live privacy disclosures.

## Version 1.2 colour and commerce release

- The [palette report](../qa/palette-release.json) records the SHA-256 hash for each of the eight packages and 280 browser checks across 5 presets, 7 storefront routes and viewport widths of 320, 768 and 1440 px. The suite verifies native page content, responsive overflow, actual theme colours, WordPress block editor swatches and the preset stylesheet count. Bazaar also passed a real Customizer preview and Publish test with a separate guest session.
- All 200 sampled foreground/background token pairs exceeded 4.5:1. The lowest measured ratio was 6.63:1. A selected preset adds one small stylesheet of 516–791 gzip bytes. The original scheme has no preset stylesheet. These figures describe theme colours and assets. Review store imagery, manually coloured blocks and plugin content on staging.
- The native catalog suite passed at 320 px with JavaScript disabled using both pretty and plain permalinks. The test exercised category, price, availability, a real global attribute, rating, different variation prices, sorting, clearing filters and recovery from an empty result. Separate local request checks verified that pagination retains active filters. Theme filters add `noindex` to filtered catalog URLs.
- Chromium and WebKit passed a signed-in request submission on the native View order page, customer receipt rendering, and guest privacy on GET and POST. An additional 26 regression assertions passed in each WooCommerce order storage mode, including ownership, nonce validation, persistence, duplicate prevention, rate limiting, staff access and unchanged order/payment status.
- Separate model reviews covered the build and colour system, native queries, order privacy and the peer-feature priorities. The [India ecommerce feature audit](INDIA-COMMERCE-PARITY.md) lists the next stages and which require actual merchant or provider setup.

## Version 1.1 visual refresh

- The reference is the archived offline preview for each edition. The WooCommerce comparison uses real WordPress routes, eight disposable dummy products with fixture images, four stocked merchandising shelves and published dummy policy pages. The refreshed themes preserve the edition layouts and merchandise hierarchy with updated palettes, controls, product cards and mobile navigation.
- The side-by-side sweep passed **216 cases** across the eight editions at **390, 768, and 1440 px**, and **249** internal-link requests. It covered archived homepages and native WooCommerce home, shop, category, product, contact, returns, cart and checkout routes. The browsers checked overflow, image decoding and script errors. The dummy data and approved business details remain separate.
- A screenshot review caught generic WordPress blog widgets in the storefront footer. The final ZIPs make extra widgets opt-in. All eight exact final ZIPs then passed **24 footer checks** at **320, 768, and 1440 px**. Each check found four store link groups, no default widget section, and an HTTP 200 native Returns and Refunds policy page.
- The new page setup screen includes 12 native WordPress drafts, including Return and Refund Policy. A native WordPress check verified the standard WooCommerce refund-page slug and repeatable creation of missing drafts. The public footer resolves a published, public policy in each edition.
- Theme assets total **13,001–14,481 bytes of gzip-compressed CSS** and **4,090 bytes of gzip-compressed JavaScript** per edition, summing files individually. Asset tests found no external CSS imports or font CDN fetches in the theme. These figures cover theme assets. WooCommerce scripts, product imagery and hosting affect production load times.
- The delivery feature checks enabled WooCommerce shipping methods by state and PIN. The theme shows a configured-region result and directs shoppers to checkout for final availability and charges. Product cards expose Quick look and native add-to-cart, and the mobile purchase control uses the product's own WooCommerce form.
- At 320 px, Chromium and WebKit exercised Quick look, saving a product, invalid PIN handling, the configured Lucknow delivery result, simple-product Add to bag, and focus on native variation options. A separate native WooCommerce import verified the latest 37 drafts, six departments, and four shelf categories.

## Historical commerce coverage before the prepaid release

- The disposable store runs WordPress 7.1.5, WooCommerce 11.3.1, PHP 8.3 and MariaDB 11.4. Checkout uses local fixture products, INR, Lucknow delivery and an offline payment method.
- The build checks each archive's required theme files, package contents and CRC, and rejects former-platform references in installable text assets. Independent reviewers checked archive parity, navigation, SEO, theme settings and the merchant documentation. Findings addressed during the port include archive canonical handling, sitemap exclusions, product visibility, comparison feedback and mobile navigation.
- All eight final ZIPs were installed and activated on the test store. The Chromium run passed all **440** page and viewport cases at widths of 320, 390, 768, 1024 and 1440 px, plus **104** discovered internal-link requests. The per-edition checks also passed for product search suggestions, archive and product canonicals, transaction-page robots directives, the XML sitemap index, and exclusion of Cart, Checkout and My Account from the page sitemap.
- Bazaar passed a real local guest COD order with a colour variation, a second physical item, a coupon and a Lucknow delivery address. It reached the native order confirmation page.
- Switchyard passed touch navigation, Escape focus restoration, live suggestions, saved products, comparison, recently viewed and basic navigation without JavaScript in Chromium and WebKit. Customer sign-in, My Orders and sign-out passed in both engines.
- A second local guest COD order on Switchyard verified the positive India flat rate, coupon, variation and INR order record. WooCommerce then recorded a full offline refund. Transactional email delivery requires a configured email provider.
- Switchyard also rendered populated native Cart and Checkout blocks with COD available at 390 and 1440 px. The submitted COD orders used the classic checkout. Provider and block-checkout order submission are part of merchant staging acceptance.
- The native WooCommerce importer accepted 37 unpublished physical products in six categories. The check verified blank prices and weights, zero stock, no backorders and correct handling of a category name with a comma. The test transaction was rolled back.

See the [version 1.1 release evidence](../qa/results-summary.json) for the historical package hashes and route reports.

## Merchant acceptance

Run the setup and launch steps in the [Hostinger installation guide](../README.md). The production domain, host configuration, provider credentials, courier integration, business and policy information, product approvals, analytics and live order/refund still need testing with the merchant's actual accounts and products.

The theme includes native product filters and supports an alternate widget or extension through the Store filters area. The theme keeps buyer lists in the browser. Payment gateways, courier serviceability, GST invoices, emails and product-specific personalization depend on the store's selected services and extensions. Verify their compatibility with the chosen block or shortcode checkout and the [India operations requirements](INDIA-OPERATIONS.md).
