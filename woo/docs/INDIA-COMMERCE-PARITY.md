# India ecommerce feature audit and build sequence

Reviewed against the current `woo/theme` source and the public buyer pages below. Solidmint is operated by Zaprit Technologies, with dispatch from Lucknow. The comparison covers the buying journey for devotional and heritage pieces, games, collectibles, home and desk objects, and custom or business orders.

## Evidence and limits

- **Flipkart.** The homepage separates discovery and account/cart utilities, shows category shortcuts and groups help, company and policy links in the footer. The public listing has facets and sorting. The Help Centre separates recent-order issues from general help. Solidmint uses this hierarchy for its category strip and task-based footer. [Homepage](https://www.flipkart.com/) · [Public listing](https://www.flipkart.com/mobiles/pr?sid=tyy%2C4io) · [Help Centre](https://www.flipkart.com/helpcentre)
- **Amazon India.** Its official guides describe prominent search, picking up previously viewed items, and signed-in self-service organised by order, delivery or payment issue. Direct homepage and Help requests returned HTTP 503 during the check. [Shopping guide](https://www.aboutamazon.in/news/retail/9-tips-to-get-started-on-amazon) · [Customer service guide](https://www.aboutamazon.in/news/operations/contact-amazon-india-customer-service)
- **eBay.** Its home navigation puts search, category groups, Watchlist and purchase history in distinct places. The return guide explains what the buyer does first, the next step and how to follow up. Solidmint's longer help pages follow that task structure. [Homepage](https://www.ebay.com/) · [Buyer returns guide](https://www.ebay.com/help/buying/-/returns-items-not-received-refunds-buyers?id=4008)
- **Meesho.** Its public directory and buyer information page expose search, Profile, Cart, category links and help for refunds and order issues. Direct homepage access returned HTTP 403 during the check. [Public directory](https://www.meesho.com/sitemap) · [Buyer information](https://www.meesho.com/adult-support/pl/9o6)
- **Croma:** its [official FAQ](https://www.croma.com/faq) describes a location/PIN entry point, account order tracking, cancellation/return assistance, an address book, UPI/cards and other payments, and GST invoice information. Its [return policy](https://www.croma.com/cancellation-and-return) makes eligibility conditional. This supports a truthful delivery check, supported payment rails and a defined after-sales process; it does not justify copying Croma's service promises.
- **AJIO:** its [official cancellation, return and refund policy](https://www.ajio.com/return-refund-policy) describes selecting an order in My Account, a Return/Exchange request and return identifier, verification and refund progress updates. Its self-care page required JavaScript; no private account or purchase was used. Solidmint needs its own approved eligibility, damage, custom-order and refund rules.

These are verified buyer-facing examples, not an exhaustive inventory of every competitor feature. No accounts, purchases or external messages were made. The priorities below are recommendations from those observations and Solidmint's current source.

## What already exists

The shared eight-theme source currently provides native WooCommerce product and variation pages, INR price rendering, cart/checkout/account paths, core gallery/review hooks, search suggestions, four department shelves with native category links, a department/name-sort home toolbar, and configurable menus. Save, compare, quick look and recent history use browser-local storage; they are not account-synchronised wishlists. Product pages include policy links, a mobile purchase shortcut and a state/PIN lookup against configured Woo shipping zones. The lookup explicitly says availability and charges must be confirmed at checkout; it is not a courier serviceability or promised arrival-date API.

Published public policy pages are discovered by the theme. Returns supports recognised aliases and an explicit merchant page selection. Missing-page setup prepares drafts rather than publishing unapproved policy text. Footer payment labels come from available Woo gateways; social links appear only when configured.

Source ownership: `inc/commerce.php`, `inc/home.php`, `inc/navigation.php`, `inc/store-pages.php`, `inc/delivery.php`, `assets/storefront.js`, shared styles and the eight `designs/` pairs. Existing widget space for store filters is an extension point, not evidence that full facets are implemented. Core Woo capabilities still require the corresponding settings, products and integrations.

## Feature gaps and build order

### 1.3 navigation, footer content and prepaid checkout — implemented

The header groups search and shopping tools above the shopping menu. The menu offers Shop all, a full Departments panel, and shortcuts to populated top-level categories on wide screens. View history is in the shopping tools. Shipping information appears in the footer and the product-page delivery context. Gridline has an additional Retail Blue and Yellow preset with Solidmint branding.

All editions ship the same 16 detail pages, including Payments and Billing and Cancellations and Changes. The copy explains what buyers can do and what evidence to keep. Fill in the verified contact channels, final merchant terms and privacy details before launch. Cash on Delivery is excluded from available WooCommerce checkout methods. A live prepaid gateway and sender setup are merchant staging dependencies.

### Remaining work in delivery order

1. **Launch foundations.** Connect a live prepaid gateway for approved UPI/card methods, verify paid and failed events, test a refund and reconcile settlements. Configure transactional mail, verified support channels and approved policies. Prepare actual product records, tax/invoice data and media. Test these with real staging checkout and sender accounts.
2. **Parcel tracking and estimated dates.** Add a staff-entered tracking number, carrier and dispatch date per parcel. Integrate carrier updates once available. Base dates on stock/preparation lead time, package characteristics and courier serviceability.
3. **Help and returns progression.** Add staff assignment, status changes, customer-visible history and notices. Add guest support with verified guest order ownership and a clear path for payment and delivery disputes. A help request can already be submitted through signed-in order details.
4. **Richer listings and product discovery.** Add curated selectors for ready-to-ship versus made-to-order, listing-level specifications and compatibility, verified purchase reviews, useful search synonyms, and structured custom quotes. Add filters for a data field once the catalog contains trustworthy values for it.
5. **Saved shopping and follow-up.** Add cross-device saved products, consent-based stock alerts, and moderated questions. Validate gift messaging, bundles and coupon presentation against actual fulfilment capacity.

### 1. Native catalogue filters — shipped in 1.2.0

**Gap:** home department/name sorting and a filter widget slot do not provide a consistent native shop/category/search filter experience.

On Shop, department pages and product search, shoppers can filter by availability, minimum and maximum price, rating and global product attributes. Department links, sorting, pagination and the reset path work with native WooCommerce queries. Filters work without JavaScript. Ratings and attribute controls appear when qualifying product data is available. Custom Store filters widgets take precedence when configured.

WooCommerce applies combined filters to the product results. Its attribute counts can still offer choices with no matches at the selected price. The empty state provides a reset link.

### 2. Order-linked help and return requests — intake shipped in 1.2.0

**Gap:** a published Returns page and an order-history link explain policy but do not create a trackable care request.

Customers can use **My account → Orders → Help / return** to submit an enquiry or return request and see a receipt with a reference number. Staff review the request in the WooCommerce order's **Solidmint customer requests** panel. Only the signed-in owner can submit the request or see the customer receipt. The store team handles decisions, refunds, pickups and replies during this phase.

**Remaining work** covers staff resolution states, customer-visible progress and consent-aware notifications. Staff need an approved policy, ownership of the queue and a way to contact customers. Guest order owners can use the published Contact page until a verified guest workflow is available.

### 3. Theme colour settings — shipped in 1.2.0

Use **Appearance → Customize → Solidmint appearance** to preview and publish the edition original, Ocean Blue, Forest Green, Plum or Terracotta. A preset applies across the storefront and supplies matching editor swatches. That panel also controls catalog card size and photo fit. WordPress saves the choices per edition. Explicit block colours, uploaded artwork and third-party controls can still have their own colour settings.

### 4. Reliable payments and transaction communication — P0 launch dependency

**Status:** native checkout displays available prepaid methods and excludes Cash on Delivery. The preview uses a local transfer fixture. A real gateway, payment reconciliation and sender configuration are pending.

**Free-first route:** choose a maintained Woo gateway with no compulsory software licence if it meets the merchant's requirements; payment processing charges may still apply. Configure only the payment methods actually enabled for this business. Test successful, failed, abandoned and duplicate-callback payments, correct totals/statuses and an approved refund. Verify real order, payment, password-reset and refund emails reach external mailboxes. This requires merchant onboarding, credentials and sender setup; the theme cannot complete those prerequisites.

### 5. Actual shipment tracking and delivery estimates — P1 operations dependency

**Status:** current PIN check reports configured shipping-zone methods; account order statuses are native Woo states. Neither establishes carrier acceptance, live tracking or an arrival date.

**Free-first route:** first expose verified carrier name, tracking number/link and dispatch status from a manual merchant workflow; then integrate a courier/aggregator if volume warrants it. Calculate dispatch and delivery ranges from approved production lead times and carrier evidence. Do not present stock or a broad India shipping zone as a guaranteed delivery promise.

**Acceptance:** supported and unsupported locations, pickup-only zones, made-to-order products, split shipments and carrier failures display truthful states; tracking links belong to the actual order and shipment. Full carrier credentials, packaging weights, pickup address, service areas and operations ownership are live prerequisites.

### 6. Product-specific trust information and genuine reviews — P1 content dependency

**Status:** Woo review/gallery/specification capabilities are available; the theme cannot create accurate specifications, return eligibility, approved imagery or real customer reviews.

**Free-first route:** complete material, dimensions, finish/colour, care, included parts, dispatch lead time and applicable product-specific return/warranty information. Use only approved original assets and release-ready product records. Enable moderated Woo reviews with the intended verified-owner setting; show truthful counts and never seed fictitious endorsements. A commission enquiry should collect a brief rather than imply instant availability or a fixed quote.

**Acceptance:** representative devotional, game/collector, home, desk and custom-business records show the right facts and disclosures. Variable prices/availability match selected options; an unavailable or unapproved product is not purchasable. Toy/category approvals and traditional devotional review remain product-release prerequisites.

### 7. Business invoices and reconciliation — P0 where required by the merchant's launch model

**Status:** the theme does not provide a completed Indian invoicing/accounting workflow.

**Free-first route:** configure Woo tax and a suitable maintained invoice workflow using merchant/accountant-approved data. A free PDF extension may help document delivery but does not itself establish tax correctness or any required electronic reporting. Verify the chosen tool reads the actual GSTIN/HSN and order fields used by operations. Follow [the existing India operations guide](INDIA-OPERATIONS.md) rather than duplicating legal guidance here.

**Acceptance:** sample consumer/business orders, discounts, shipping and an approved refund reconcile across order, invoice, credit note and settlement records. Merchant identity, registrations, accounting decisions and real provider tests are prerequisites.

### 8. Later convenience features — P2 after the preceding stages

- **Account-synchronised saved lists:** current saved items already work in the same browser. Add customer-owned persistence only if cross-device demand warrants it; accept guest-to-account merge, logout privacy and deletion tests.
- **Back-in-stock requests:** add consent-based email requests only after reliable stock data, sender delivery and unsubscribe/removal are in place. Never advertise a restock date without production evidence.
- **Product questions and richer care content:** start with moderated product-specific questions or a structured enquiry using a monitored queue. Keep public answers factual and avoid exposing order/customer details.
- **Offers, bundles and gifting:** start with native Woo coupons and accurate cart totals. Add gift-message or bundle controls only with a fulfillment process; do not reproduce marketplace bank/EMI/loyalty claims without the actual provider arrangement.

Marketplace wallets, a mobile app, a loyalty currency, automatic refunds, same-day delivery claims and compulsory OTP login are not prerequisites for this independent premium store. Prioritise the customer's ability to find the right item, understand the offer, pay, receive it and resolve a problem.

## Release gates and status discipline

See [release validation](VALIDATION.md) for the test environments, coverage and merchant staging checks. Rebuild all eight packages after each stage and verify keyboard access, readable colours, responsive layouts, native commerce actions and published policies. Use disposable fixtures for local verification and approved Solidmint products and policies for production.
