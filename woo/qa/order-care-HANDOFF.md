# Order-linked customer care

The shared theme module `inc/order-care.php` adds **Help / return** to native My Account → Orders actions and a form after native View order details. Keep `require_once __DIR__ . '/inc/order-care.php';` after the store-pages module in `functions.php`. Its stylesheet loads only on native account pages and uses the active edition palette. No endpoint, account page, order template or rewrite rule is replaced.

Authenticated customers may submit only for orders whose numeric Woo customer ID equals their account ID. Guest orders require the store's existing contact workflow; matching billing email, order key or administrator role does not grant access. A request is either an **order enquiry** or **return request**. Staff assess eligibility under the merchant's published policy. The module does not approve returns, issue refunds, cancel/change orders, reserve stock, schedule pickups, upload files or send emails. Native Woo refund and payment workflows remain separate.

Each form posts to its native View order URL and has a WordPress nonce bound to its order and random request UUID. Requests validate ownership before persistence, allow only the two defined types, reject non-scalar fields, strip HTML, require nonempty text, and enforce 2,000 characters (conservative byte limit without mbstring). Successful POST uses a 303 redirect to native View order, with no message or token in the URL. Invalid and foreign IDs receive the same denial text. Unauthenticated POST redirects to My Account without revealing order details.

The authoritative private order metadata key is `_solidmint_care_requests`, an append-only array of `id` (UUID), `customer_id`, `type` (`enquiry`/`return`), `message` (plain text) and `created` (UTC Unix timestamp). All order access uses Woo order APIs for HPOS and legacy storage. Staff can read every receipt in **WooCommerce → Orders → order → Solidmint customer requests** and normally also in a private order note containing the UUID. If a note insert fails, the authoritative metadata remains visible in that staff panel. No mail-delivery claim is made. Staff must monitor this queue, communicate through the approved support channel, record their outcome in order notes, and carry out any approved refund separately.

Request UUID replays return the existing receipt. Identical type/message on the same order within ten minutes is also deduplicated; distinct new requests are limited to one per minute per order. An atomic WordPress option lock serializes saves for an order, with conditional ownership-aware removal and two-minute stale-lock recovery. Only option locks use SQL; no direct order-table queries are used. The five most recent receipt references are visible to the owning customer; staff see the full history. Customer text should be included in the merchant's support-data retention/privacy process alongside order records and notes. Deactivating the theme hides the interface but retains the saved data for a future Solidmint activation. No third-party plugin or service fee is introduced.

## Reusable QA

Run only against the disposable loopback store, after building and installing an updated edition.

```powershell
docker compose -f woo/qa/compose.yaml run --rm cli eval-file /qa/order-care.php
```

The transaction rolls back disposable users/orders/notes/metadata. It checks owner/foreign/guest access, invalid nonce and changed UUID, unsupported type, array payload, blank/long text, saved metadata, private traceable note, replay/content deduplication, per-order rate limit, lock ownership/stale recovery, plain-text sanitization and unchanged status/payment/refund. It prints the actual HPOS mode; repeat with each storage mode on disposable staging to establish both modes. This is a regression test, not an email or courier test.

For browser acceptance, use a disposable logged-in customer with an owned order, then repeat at 390, 768 and 1440 px in all eight editions:

1. My Account → Orders retains native View/Pay/Cancel actions where applicable and includes Help / return. The action opens native View order and scrolls to the form.
2. Tab through labels, request type, details and submit; confirm visible focus, no clipped fields or horizontal overflow, and readable notices/receipt references. Test keyboard-only and 200% zoom.
3. Submit an enquiry and a return request at least one minute apart. Each redirects, shows a clear saved-for-review notice/reference and a receipt. No return approval/refund/email/pickup is promised. Confirm private staff notes and unchanged Woo status/total/refunded amount.
4. Refresh after success, resend the same POST, and send the same text from another open tab: one receipt/private note. Different text within a minute shows rate guidance.
5. In a second customer session, direct navigation to the first customer's View order must follow Woo's denial; no form/receipt is rendered. Tampered hidden order ID with that customer's nonce must fail. Guest POST must reveal no order information.
6. Confirm the policy link appears only when the selected or aliased policy is genuinely published/public; eligibility follows the merchant-reviewed policy rather than theme defaults. Test both shortcode and block cart/checkout store configurations; account routing stays native.

No live-store actions, emails or actual refunds are needed for these checks. Record tested versions, storage mode, active edition and observed outcomes honestly in the release evidence.
