# Solidmint storefront page copy

This is original starter copy for Solidmint, operated by Zaprit Technologies at solidmint.in. In WordPress, open **Appearance → Solidmint store pages** and select **Apply store page setup**. To update a page that still has the exact version 1.2.1 Solidmint text, tick **Refresh unedited Solidmint starter pages, including published pages** first. New pages are drafts. Existing pages keep their status and URL. Pages with custom content can be updated through **Edit page**, using any sections you want from the new copy.

## Review before launch

- **Contact and Grievance Redressal** need the verified business address, customer care channels and hours, and the appointed grievance officer's details and process. Lucknow is the dispatch origin. Confirm the appropriate legal and correspondence addresses separately. Add real contact links and test them.
- **Shipping, Returns and Terms** need serviceable areas and fees, dispatch and delivery estimates, cancellation and change-of-mind rules, any exchange or warranty terms, refund method and processing guidance, and the arrangements for return shipping. Use your approved policy, quoting practice and actual checkout configuration.
- **Payments and Billing** assumes prepaid checkout. Add the verified payment methods and provider help channel, approved invoice process and any provider-specific retry and refund instructions. Check every customer-facing payment method against the actual configuration.
- **Privacy** needs the actual provider and cookie inventory, appropriate privacy contact and rights process, purpose-specific retention and any disclosures or processing locations relevant to the live store. Include analytics and marketing only as actually configured.
- Review the effective dates and jurisdiction-specific requirements with the responsible business or legal reviewer. See the [Department of Consumer Affairs rules](https://consumeraffairs.gov.in/public/upload/files/E%20commerce%20rules_1732703966.pdf), the [2026 ecommerce amendment](https://consumeraffairs.gov.in/public/upload/files/E%20Commerce%20Amendment%20Rules%202026_1789128659.pdf) and the [notified privacy rules](https://egazette.gov.in/WriteReadData/2025/267650.pdf).
- The product support topics were checked against [iZoro's contact page](https://izoro.in/pages/contact), [Zodesk's returns page](https://shop.zodesk.in/policies/refund-policy) and [Figroo's returns page](https://figroo.in/policies/refund-policy). The terms below use Solidmint's known facts and workflows.
- The help and policy structure follows patterns observed in the [Flipkart Help Centre](https://www.flipkart.com/helpcentre), [Amazon India customer-service guide](https://www.aboutamazon.in/news/operations/contact-amazon-india-customer-service), [eBay returns guide](https://www.ebay.com/help/buying/-/returns-items-not-received-refunds-buyers?id=4008) and [Meesho buyer information](https://www.meesho.com/adult-support/pl/9o6).

Page-link shortcodes use the current site's published pages and the assigned WooCommerce routes. If a page is still a draft, the label appears as text. In the block editor, standalone shortcodes such as the order lookup belong in a Shortcode block.

## About Solidmint

Page slug `about`

```html
<p>Solidmint is an Indian store for devotional pieces, home and desk objects, games and collectibles, and display and scale models. Zaprit Technologies operates Solidmint, and orders dispatch from Lucknow, Uttar Pradesh.</p>
<h2>Explore the range</h2>
<p>Browse traditional and modern devotional collections, pieces for the home or workspace, and gifts for players and collectors. Product pages are the place to check the size, finish, intended use and what comes with each item.</p>
<h2>Make it personal</h2>
<p>For a different size or finish, a personalised gift, an architectural display or a larger business order, read [solidmint_page_link page="custom-orders"]Custom Orders[/solidmint_page_link] for what to include in your brief.</p>
<h2>How to compare products</h2>
<p>Start with where the item will be used. For a shelf or a home shrine, check the footprint and height. For a game, check the number and size of pieces and what is included. For a desk or a display, measure clearances and look for fitting and handling details. Review the listing for care instructions and any use restrictions.</p>
<h2>From Lucknow to your address</h2>
<p>Our dispatch origin is Lucknow. Enter your delivery PIN code at checkout to see the options for the items in your cart. A custom project may also have a separate design and preparation schedule, which is covered in the written quote. See [solidmint_page_link page="shipping"]Shipping Policy[/solidmint_page_link] for the steps from checkout to delivery.</p>
<p>[solidmint_page_link page="collections"]Browse the collections[/solidmint_page_link] or [solidmint_page_link page="help"]get help choosing an item[/solidmint_page_link].</p>
```

## Contact Us

Page slug `contact`

```html
<p>Solidmint is operated by Zaprit Technologies. We serve customers in India and dispatch orders from Lucknow, Uttar Pradesh.</p>
<h2>Help with an existing order</h2>
<p>Sign in to [solidmint_page_link page="my-account"]My Account[/solidmint_page_link], open your order and choose <strong>Help / return</strong>. Include the item name, what happened and how we can help. You can find the request reference on the order page after saving it.</p>
<p>If you checked out as a guest, use [solidmint_page_link page="track-order"]Track Your Order[/solidmint_page_link] with your order number and billing email. If your order email lists a customer care address, use that channel for a guest enquiry.</p>
<h2>Product and custom enquiries</h2>
<p>Have the product name or link handy so the team can identify the right item. For personalised, trade and bulk enquiries, see [solidmint_page_link page="custom-orders"]what to include in your brief[/solidmint_page_link].</p>
<h2>Prepare the details for your enquiry</h2>
<ul><li><strong>Order or delivery.</strong> Include the order number, affected item, delivery PIN code and any courier reference that appears in your dispatch notice.</li><li><strong>Payment or refund.</strong> Include the order number, payment date, amount and provider reference if available. See [solidmint_page_link page="payments"]Payments and Billing[/solidmint_page_link] for a payment that was debited without confirmation.</li><li><strong>Product question.</strong> Share the product page, the finish or size you are considering, and where you plan to use it.</li><li><strong>Follow-up.</strong> Use the existing enquiry reference so the team can connect the update to your request.</li></ul>
<p>For a complaint you wish to escalate, see [solidmint_page_link page="grievance"]Grievance Redressal[/solidmint_page_link]. Keep passwords, one-time codes, card details and UPI PINs out of all messages.</p>
```

## Help Centre

Page slug `help`

```html
<p>Start with the issue that best matches your situation. For an existing order, keep the order number nearby. Use [solidmint_page_link page="my-account"]My Account[/solidmint_page_link] to find orders placed while signed in.</p>
<nav class="store-page-index" aria-label="Help topics"><ul><li><a href="#account-and-orders">Orders and account</a></li><li><a href="#payment-help">Payment or billing</a></li><li><a href="#delivery-help">Delivery and tracking</a></li><li><a href="#problem-with-item">Returns and product problems</a></li></ul></nav>
<h2 id="account-and-orders">Orders and account</h2>
<p>Open <strong>Orders</strong> in [solidmint_page_link page="my-account"]My Account[/solidmint_page_link]. If you forgot your password, use the password-reset link on the sign-in screen. If you checked out as a guest, find the order number in the confirmation email and use [solidmint_page_link page="track-order"]Track Your Order[/solidmint_page_link] with the billing email.</p>
<h2>Where is my order?</h2>
<p>Open <strong>Orders</strong> in [solidmint_page_link page="my-account"]My Account[/solidmint_page_link] or use [solidmint_page_link page="track-order"]Track Your Order[/solidmint_page_link]. If your dispatch notice includes a courier link, use it to check the parcel's progress.</p>
<h2>Can I change my address or cancel?</h2>
<p>Send a request as soon as possible. Include the order number and tell us what needs to change. The options depend on whether the item is being prepared, packed or already dispatched. For a custom order, keep your accepted quote handy.</p>
<p>See [solidmint_page_link page="cancellations"]Cancellations and Changes[/solidmint_page_link] for what to send and how to follow up.</p>
<h2 id="payment-help">Payment or billing</h2>
<p>Orders are prepaid. If payment was debited and you cannot find a confirmed order, check your order history and keep the transaction reference before trying again. For duplicate charges, invoice information or a refund reference, follow [solidmint_page_link page="payments"]Payments and Billing[/solidmint_page_link].</p>
<h2 id="delivery-help">Delivery and tracking</h2>
<p>Checkout shows the shipping methods for your address and cart. Use the tracking link supplied in a dispatch message, if available, for updates about a parcel in transit. Check [solidmint_page_link page="shipping"]Shipping Policy[/solidmint_page_link] for address changes, failed delivery and missing parcels.</p>
<h2 id="problem-with-item">What if the item is damaged, wrong or incomplete?</h2>
<p>Use <strong>Help / return</strong> on your order or see [solidmint_page_link page="contact"]Contact Us[/solidmint_page_link]. Tell us which item is affected, describe the problem and keep the item and packaging while awaiting instructions. Photos can help explain the issue when available. See [solidmint_page_link page="refund-returns"]Returns and Refunds[/solidmint_page_link] for what happens next.</p>
<h2>Can I ask about fit, finish or care?</h2>
<p>Check the dimensions and care notes in the product listing. Our [solidmint_page_link page="faq"]Frequently Asked Questions[/solidmint_page_link] and [solidmint_page_link page="product-care"]Product Care[/solidmint_page_link] pages cover common questions before you order.</p>
<h2>Follow up on a request</h2>
<p>The order page shows the reference when a help or return request has been saved. Keep it for follow-up, along with any written instructions. For an unresolved complaint, see [solidmint_page_link page="grievance"]Grievance Redressal[/solidmint_page_link].</p>
```

## Track Your Order

Page slug `track-order`

```html
<p>Use your order number and the billing email entered at checkout. The order number appears in your confirmation email. If you bought through an account, you can also find it under <strong>Orders</strong> in [solidmint_page_link page="my-account"]My Account[/solidmint_page_link].</p>
<h2>Look up an order</h2>
[woocommerce_order_tracking]
<h2>What the status tells you</h2>
<p>The lookup shows the store's order status. If your dispatch notice includes a courier tracking link, follow that link for parcel scans and the courier's latest estimate.</p>
<dl><dt><strong>Processing</strong></dt><dd>The order is in the store's fulfilment process. Check any separate dispatch notice for parcel details.</dd><dt><strong>On hold or pending payment</strong></dt><dd>The order is awaiting confirmation or action. If you believe the payment has gone through, keep its transaction reference and see [solidmint_page_link page="payments"]Payments and Billing[/solidmint_page_link].</dd><dt><strong>Completed</strong></dt><dd>The store has marked the order complete. Use any courier tracking supplied to check the parcel's delivery record.</dd></dl>
<h2>Trouble finding a match</h2>
<p>Enter the billing email exactly as used at checkout. Copy the order number from the confirmation rather than entering an invoice number or a courier reference. If multiple dispatch notices arrive, match each notice to the items it lists and open each tracking link separately.</p>
<p>If an update looks wrong or the parcel shows delivered and you cannot find it, check with anyone who may have accepted it, then follow the support steps on [solidmint_page_link page="contact"]Contact Us[/solidmint_page_link]. Have the order number and any tracking reference ready.</p>
```

## Grievance Redressal

Page slug `grievance`

```html
<p>Zaprit Technologies operates Solidmint. For a routine query about an order, begin with [solidmint_page_link page="help"]the Help Centre[/solidmint_page_link]. Use the grievance process to escalate an unresolved complaint.</p>
<h2>What to include</h2>
<p>Provide your name, a way to contact you, the order number where relevant, a short description, any earlier request reference and the outcome you are seeking. Keep your order confirmation and supporting information available. Share only details relevant to the complaint.</p>
<h2>Following up</h2>
<p>Keep any reference and acknowledgement together so you can identify the same complaint in later correspondence. If you need to escalate further, you can contact the <a href="https://consumerhelpline.gov.in/">National Consumer Helpline</a> or use other remedies available under applicable law.</p>
<h2>Keep a record of the steps taken</h2>
<ol><li>Keep a copy of the product listing or agreed custom specification, order confirmation and any relevant delivery or payment reference.</li><li>Make a short timeline with dates and details of previous enquiries. Include any instructions or responses you have received.</li><li>Describe the resolution you seek and provide a preferred reply channel. Keep any refund, return or replacement evidence until the complaint is resolved.</li></ol>
<p>If your concern is about how personal information is handled, use the privacy enquiry process described in our [solidmint_page_link page="privacy-policy"]Privacy Policy[/solidmint_page_link].</p>
```

## Custom Orders

Page slug `custom-orders`

```html
<p>We consider enquiries for personalised gifts, scale and architectural models, display pieces and bulk quantities. Start with the intended use and the result you want to achieve.</p>
<h2>What to include in your brief</h2>
<ul><li>Desired dimensions, quantity and intended use.</li><li>Preferred colour, finish and any fitting or display requirements.</li><li>Delivery PIN code, target date and budget range.</li><li>Sketches or reference images you have permission to share.</li></ul>
<h2>Before confirming an order</h2>
<p>For an order we can take on, check the written quote for the agreed scope, price, proposed timetable and payment terms. Keep a copy of the agreed dimensions, approved design details and the arrangements for changes or cancellation. Ask about any unclear terms before accepting the quote.</p>
<h2>Design review and changes</h2>
<p>Before approving a design, confirm its scale, quantity, text, orientation and finish. For a fitted piece, include the dimensions of the space or mating part. State which dimensions must be exact and where there is room for variation. If you later change the brief, ask for the revised price and schedule in writing before approving additional work.</p>
<h2>Quantities and delivery planning</h2>
<p>For gifts, displays and business orders, share the number of units and any installation or event date early. Include whether the pieces need to arrive together or can arrive in separate parcels. Review the quoted specification and packaging arrangements before confirming a repeat or bulk order.</p>
<p>See [solidmint_page_link page="contact"]Contact Us[/solidmint_page_link] for support information and [solidmint_page_link page="refund-returns"]Returns and Refunds[/solidmint_page_link] for order remedies.</p>
```

## Product Care

Page slug `product-care`

```html
<p>Start with the instructions on the product listing or supplied with the item. Care depends on the material, finish and intended use.</p>
<h2>Cleaning and display</h2>
<ul><li>Remove dust with a soft, dry cloth or brush. Check the care instructions before using water, detergents or solvents.</li><li>Place display pieces on a stable surface and move them by supporting the base. Keep them away from high heat and prolonged direct sunlight.</li><li>For devotional pieces, leave space around open flames, hot diyas and incense. Check the product's care instructions before exposing the finish to water, oils or other liquids during worship.</li></ul>
<h2>Use and safety</h2>
<p>Follow the listing's age and small-part guidance. Check product suitability before outdoor use, food contact or bearing weight. Keep delicate features and detachable parts away from rough handling.</p>
<h2>Check the piece when you unpack it</h2>
<p>Open the outer packaging on a clear, stable surface. Lift the piece from its base and check for parts listed separately. Avoid pulling on slender or projecting details. If something appears damaged or missing, keep the packing materials and follow [solidmint_page_link page="refund-returns"]Returns and Refunds[/solidmint_page_link].</p>
<h2>Moving and storing a piece</h2>
<p>Protect the finish with a clean, soft layer for transport. Pack detachable pieces separately when the product instructions allow it. Choose a place away from heat and moisture where the item will be supported without pressure on raised details.</p>
<p>For a question about a specific finish or use, have the product name ready and see [solidmint_page_link page="contact"]Contact Us[/solidmint_page_link].</p>
```

## Site Map

Page slug `site-map`

```html
<p>Use this directory to find products, account and order help, information about Solidmint, and store policies.</p>
<h2>Find the right starting point</h2>
<ul><li>[solidmint_page_link page="collections"]Collections[/solidmint_page_link] for the current range and native category listings.</li><li>[solidmint_page_link page="help"]Help Centre[/solidmint_page_link] for checkout, order and return questions.</li><li>[solidmint_page_link page="track-order"]Track Your Order[/solidmint_page_link] for a guest purchase or an order placed through My Account.</li><li>[solidmint_page_link page="privacy-policy"]Privacy Policy[/solidmint_page_link] for how the store uses customer information.</li></ul>
<h2>Store directory</h2>
[solidmint_directory]
```

## Privacy Policy

Page slug `privacy-policy`

```html
<p>Zaprit Technologies operates Solidmint at solidmint.in. This page explains the information involved when you shop, use an account or contact the store.</p>
<h2>Orders and support</h2>
<p>When you place an order, your name, contact details, delivery and billing information, and order details are used to process and deliver the order and handle support, returns and refunds. An enquiry or return request includes the details you submit and is linked to the relevant order when sent from My Account.</p>
<h2>Checkout and delivery providers</h2>
<p>Payment providers process payments for the methods offered at checkout. A delivery provider needs enough recipient and address information to deliver the parcel. Share passwords, one-time codes and payment authorisations only through the relevant trusted sign-in or checkout screen.</p>
<h2>Cookies and browser storage</h2>
<p>The store uses session information for functions such as signing in and keeping items in the cart. Recently viewed products, saved items and comparisons are stored in the browser when storage is available. Use the controls in those lists or clear the site's storage in your browser to remove them.</p>
<h2>Managing your account and device</h2>
<p>Use My Account to manage the details available in your account. Review your address before placing the next order and keep your sign-in details private on shared devices. Browser controls let you remove local saved lists and cookies. Clearing site storage may also sign you out or empty the current cart.</p>
<h2>Records connected to an order</h2>
<p>An order record can include the items purchased, payment status, delivery details and messages connected to a return or enquiry. These records help the store handle fulfilment, payment reconciliation and later support. Keep sensitive payment credentials and any unrelated personal records out of your support messages.</p>
<h2>Privacy enquiries</h2>
<p>Use the contact information on [solidmint_page_link page="contact"]Contact Us[/solidmint_page_link] to ask about your personal information or how to exercise an applicable privacy right. We may ask you to confirm your identity before responding to a request about account or order information.</p>
```

## Return and Refund Policy

Page slug `refund-returns`

```html
<p>Use this page when an item arrives damaged, defective, incorrect, incomplete or materially different from the listing, when a delivery is missing, or when you want to ask about returning a purchase.</p>
<nav class="store-page-index" aria-label="Returns topics"><ul><li><a href="#start-a-return">Start a request</a></li><li><a href="#return-review">Review and next steps</a></li><li><a href="#return-custom">Custom orders and changes of mind</a></li><li><a href="#refund-status">Refunds and follow-up</a></li></ul></nav>
<h2 id="start-a-return">Start a return or report a problem</h2>
<p>If a product is damaged, defective, wrong, incomplete or materially different from the order, sign in to [solidmint_page_link page="my-account"]My Account[/solidmint_page_link], open your order and select <strong>Help / return</strong>. Guest customers can follow the instructions on [solidmint_page_link page="contact"]Contact Us[/solidmint_page_link]. Raise delivery problems through the same channels.</p>
<ol><li>Select the affected order and identify the item by the name or variation shown on the order.</li><li>Describe the issue, when you noticed it and the outcome you are requesting. Mention any missing components, any difference from the stated specifications, or where a parcel was marked delivered.</li><li>Keep the request reference and relevant evidence. Keep pictures available if they help illustrate the problem. The order form accepts text.</li></ol>
<h2 id="return-review">What happens after the request</h2>
<p>Identify the item and describe the issue. Keep the item and packaging while we review the request. If pictures are available, they can help show the problem. Save your request reference and follow any return instructions provided for your order.</p>
<p>The request reference confirms that your message was saved for store review. If returning the item is the next step, follow the confirmed return arrangements for that order. Keep any pickup or drop-off receipt and protect small, loose or projecting components when repacking.</p>
<h2 id="return-custom">Changes of mind, custom orders and cancellations</h2>
<p>Review any eligibility and cancellation terms provided before purchase. For a personalised or made-to-order piece, keep a copy of the agreed quote and specifications. If you want to cancel or change an order, contact us promptly so we can check its status.</p>
<p>For a change of size, colour or delivery address before dispatch, see [solidmint_page_link page="cancellations"]Cancellations and Changes[/solidmint_page_link]. If an item arrived differently from what you agreed, tell the team which specification or condition differs.</p>
<h2 id="refund-status">Refunds and consumer rights</h2>
<p>If a refund applies, keep the confirmation and any payment reference so you can follow up if needed. Your rights and remedies under applicable consumer law remain available, including for problems with a personalised or made-to-order item. For an unresolved complaint, see [solidmint_page_link page="grievance"]Grievance Redressal[/solidmint_page_link].</p>
<p>If the store has sent a refund confirmation and you cannot find the credit, check the payment account used for the order. Keep the refund amount, date and reference together and follow [solidmint_page_link page="payments"]Payments and Billing[/solidmint_page_link].</p>
```

## Terms of Service

Page slug `terms`

```html
<p>These terms cover use of solidmint.in and purchases from Solidmint, operated by Zaprit Technologies.</p>
<h2>Product information</h2>
<p>Review the listing for dimensions, materials, intended use, selected options and any stated warranty. Make sure the selected piece and size suit your intended use before placing the order.</p>
<h2>Orders and payment</h2>
<p>Check the items, quantities, address and full order total before placing an order. The available payment and delivery options are shown during checkout. Keep your order confirmation and payment reference for any later enquiry.</p>
<p>Solidmint accepts prepaid orders. Complete payment using an available method shown at checkout. If a payment attempt fails or shows as pending, check the current order and payment status before trying again. The [solidmint_page_link page="payments"]Payments and Billing[/solidmint_page_link] page explains how to follow up.</p>
<h2>Account and order information</h2>
<p>Use accurate contact and delivery details and update them before submitting the order. Protect access to your account and sign out on shared devices. You can use My Account for orders placed while signed in, or the order number and billing email for the guest order lookup.</p>
<h2>Custom projects</h2>
<p>Review the written quote for scope, specifications, price, schedule and any change or cancellation terms. Provide only drawings, images and other reference material that you are entitled to share for the project.</p>
<h2>Store policies and consumer rights</h2>
<p>See our [solidmint_page_link page="shipping"]Shipping Policy[/solidmint_page_link], [solidmint_page_link page="refund-returns"]Return and Refund Policy[/solidmint_page_link] and [solidmint_page_link page="privacy-policy"]Privacy Policy[/solidmint_page_link]. Purchases are subject to applicable Indian law and your statutory consumer remedies. For a complaint about an order, see [solidmint_page_link page="grievance"]Grievance Redressal[/solidmint_page_link].</p>
```

## Shipping Policy

Page slug `shipping`

```html
<p>Orders dispatch from Lucknow, Uttar Pradesh. Enter the delivery PIN code at checkout to see the available shipping methods and charges for the order.</p>
<h2>Dispatch and delivery</h2>
<p>Dispatch is when a parcel leaves us. Delivery is when it reaches the address you entered. For custom work or items with a preparation time, check the information for that product or the agreed quote before relying on a deadline.</p>
<h2>Check your address and shipping choice</h2>
<ul><li>Enter the recipient's name, street address or building, locality, city, state, six-digit PIN code and reachable phone number.</li><li>Review the shipping method and charge shown for the whole cart. The choice can change if you update the address, quantity or items.</li><li>If checkout cannot show a shipping method, recheck the PIN code and state. For a larger quantity, a tight deadline or a custom project, discuss the delivery requirements in your enquiry before confirming.</li></ul>
<h2>Tracking and address changes</h2>
<p>Check your full address, phone number and PIN code before ordering. If a detail needs to change, contact us promptly. Use [solidmint_page_link page="track-order"]Track Your Order[/solidmint_page_link] to check the order status and follow the parcel if a courier link has been issued.</p>
<p>For an order split across parcels, compare the items against each dispatch notice. A courier update may describe a single parcel. Use the corresponding notice and tracking number when following up.</p>
<h2>Delivery problems</h2>
<p>For a delay, missing parcel, damage or missing contents, have your order number and any courier reference ready. See [solidmint_page_link page="contact"]Contact Us[/solidmint_page_link] for order help and [solidmint_page_link page="refund-returns"]Returns and Refunds[/solidmint_page_link] for the next steps.</p>
<p>If a delivery attempt fails, check the courier's update and verify the recipient and address details on your order. If tracking shows delivery but you cannot find the parcel, check with other people at the address or the building reception where relevant. Then contact us with the status, tracking reference and the steps you have taken.</p>
```

## Frequently Asked Questions

Page slug `faq`

```html
<h2>How do I choose the right size?</h2>
<p>Check the listed dimensions and measure the available space. Allow room around projecting parts and make sure the base will sit securely on the intended surface.</p>
<h2>Can I request a different finish, colour or quantity?</h2>
<p>Check the options on the product page first. For an option that is unavailable there, send a brief using the information on [solidmint_page_link page="custom-orders"]Custom Orders[/solidmint_page_link].</p>
<h2>How much does delivery cost?</h2>
<p>Enter the PIN code at checkout to see the shipping options and charges for your items. Read the [solidmint_page_link page="shipping"]Shipping Policy[/solidmint_page_link] for more on dispatch and tracking.</p>
<h2>How do I pay for an order?</h2>
<p>Pay in advance using an available method at checkout. If a payment is debited and there is no confirmation, keep the payment reference and check [solidmint_page_link page="payments"]Payments and Billing[/solidmint_page_link] before paying again.</p>
<h2>How do I correct an address or an item?</h2>
<p>Use the steps in [solidmint_page_link page="cancellations"]Cancellations and Changes[/solidmint_page_link] as soon as possible. Have the order number and exact correction ready.</p>
<h2>Can I check an order placed as a guest?</h2>
<p>Yes. Use the order number and billing email on [solidmint_page_link page="track-order"]Track Your Order[/solidmint_page_link].</p>
<h2>What if the item has a problem?</h2>
<p>Keep the product and packaging and follow the steps in the [solidmint_page_link page="refund-returns"]Return and Refund Policy[/solidmint_page_link]. For cleaning or handling questions, see [solidmint_page_link page="product-care"]Product Care[/solidmint_page_link].</p>
<h2>What should I check when choosing a gift?</h2>
<p>Check the dimensions, intended use, age guidance where applicable and what is included. If the order is needed for a specific date or includes a personalised detail, confirm the schedule and specification before relying on it.</p>
```

## Collections

Page slug `collections`

```html
<p>Explore Solidmint by purpose, from devotional and heritage pieces to games, collectibles, home objects and desk accessories. The list below shows the collections with products in the store.</p>
[solidmint_collections]
<h2>Shop by use</h2>
<p>Start with devotional and heritage pieces for a home shrine or altar shelf, home objects for a display area, games and collectibles for play or gifting, or desk and shelf objects for a workspace. See each listing for the exact dimensions, finish and intended use.</p>
<h2>Compare sizes and finishes</h2>
<p>Use the Shop filters where options are available. Open the item page to check what is included. For a custom dimension, finish or quantity, review the brief requirements before ordering.</p>
<p>[solidmint_page_link page="shop"]See all products[/solidmint_page_link] to use the store filters, or browse [solidmint_page_link page="custom-orders"]Custom Orders[/solidmint_page_link] if you have a project in mind.</p>
```

## Payments and Billing

Page slug `payments`

```html
<p>Solidmint orders are prepaid. Pay using an available method shown at checkout. Review your items, applicable charges and final total before authorising payment.</p>
<nav class="store-page-index" aria-label="Payment topics"><ul><li><a href="#payment-attempt">Pending or failed payment</a></li><li><a href="#billing-details">Billing details and invoices</a></li><li><a href="#payment-refunds">Refunds and safe payments</a></li></ul></nav>
<h2 id="payment-attempt">If payment is pending, failed or debited twice</h2>
<ol><li>Confirm you are checking the same checkout email and the same order. Look in My Account and in the inbox used at checkout.</li><li>Check your bank or payment provider for the current transaction state. Note the date, amount and reference. If there are two debits, keep both references.</li><li>If you have a debit but cannot confirm the order, follow [solidmint_page_link page="contact"]Contact Us[/solidmint_page_link] with the information above. Check the result before placing another order or paying again.</li></ol>
<h2 id="billing-details">Billing details and invoices</h2>
<p>Check the billing name and address before placing the order. If you need business invoice details, ask what information is needed before purchase. For an existing billing enquiry, include the order number and the specific information you would like the team to review. Keep your confirmation and any invoice or credit note issued for your records.</p>
<h2 id="payment-refunds">Refunds and safe payments</h2>
<p>See [solidmint_page_link page="refund-returns"]Returns and Refunds[/solidmint_page_link] to report an order problem. If a refund has been authorised, keep the refund confirmation and its reference so the store and payment provider can identify it. Authorise payments only through the checkout or its provider screen. Keep payment passwords, card security codes, one-time codes and UPI PINs out of all support messages.</p>
```

## Cancellations and Changes

Page slug `cancellations`

```html
<p>If you need to cancel a Solidmint order or correct an address, quantity, finish or other detail, send a request as soon as possible. The available options depend on the stage of fulfilment and the terms that apply to your order.</p>
<h2>Before dispatch</h2>
<ol><li>Sign in to [solidmint_page_link page="my-account"]My Account[/solidmint_page_link], open the order and select <strong>Help / return</strong> to submit an order enquiry. For a guest purchase, see [solidmint_page_link page="contact"]Contact Us[/solidmint_page_link].</li><li>Identify the exact item and quantity, say whether the request is for the whole order, and provide the corrected details if it is a change.</li><li>Keep the request reference. Wait for confirmation of the outcome before assuming that the order has been amended or cancelled.</li></ol>
<h2>When the parcel has already been dispatched</h2>
<p>Review any available tracking update and contact us with the order and parcel reference. The options after dispatch depend on the order and courier. To report a wrong, damaged or incomplete item after delivery, follow [solidmint_page_link page="refund-returns"]Returns and Refunds[/solidmint_page_link].</p>
<h2>Personalised, bulk and made-to-order purchases</h2>
<p>Read the agreed quote for its confirmation, change and cancellation terms. Explain what needs to change and whether you have already approved a design or specification. For a revised order, keep a written record of any accepted change to price, scope or delivery schedule.</p>
<h2>Payment and follow-up</h2>
<p>If a cancellation is confirmed and a refund applies, retain the confirmation and any refund reference. See [solidmint_page_link page="payments"]Payments and Billing[/solidmint_page_link] if you see a charge without confirmation or need help tracing a refund.</p>
```
