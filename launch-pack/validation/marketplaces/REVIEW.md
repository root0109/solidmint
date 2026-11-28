# Marketplace storefront review

The release includes Bazaar, Market, Atlas, Gridline, Exchange, Blockparty, Gather and Switchyard. Each includes a Shopify product template and four configurable homepage collections. Each local homepage links to the same 37 physical-product preview pages and exposes all 12 departments and two devotional subcollections.

- GPT-6.2 Sol assembled and validated the 37 draft product records and image map against the original render manifests. Each slug is unique, unpublished and configured for physical shipping. The style uses original product renderings.
- GPT-6.2 Astra prepared the native Shopify commerce sections and tested product options, price and availability changes, thumbnails, search suggestions, recommendations and form-state preservation using local fixture responses. It independently ran the preview browser checks under Edge.
- GPT-6.1 Terra reviewed the product draft flags, native buying routes and market references. Its review identified the collection-handle setup dependency and editor demonstration links. The owner guide documents collection binding, and editor examples use noninteractive images.

The [Shopify Theme Check output](../../themes/validation.json) records checks of the packaged theme sources. The [browser report](browser-checks.json) covers responsive storefronts, all product preview pages, search, saved products, comparison, image zoom and the preview bag. A Shopify account is needed to verify live inventory, app settings, carts, payment, tax, shipping and refunds.

## Design refresh and commerce mapping

GPT-6.2 Astra implemented the Bazaar aisle street and Exchange register. GPT-6.2 Sol implemented the Market spotlight and Blockparty activity routes. GPT-6.1 Terra implemented Atlas and Switchyard, reviewed the proposed discovery funnel, and independently compared the eight generated Shopify commerce implementations. Its review flagged the Gridline search target and the need to bind department collections. The search target now points to the actual header input, and collection binding is covered in the [setup guide](../../themes/setup.html).

The rebuild verifies each of the eight packages for Shopify search and prediction routes, collection filters, product variant and stock controls, add-to-cart forms, cart updates and removal, the account route and a checkout submit. The preview browser tests also exercise each theme's main discovery control and follow a product into the preview bag. This establishes local behaviour and source support. A test order in Shopify verifies checkout, payment and order processing.

## Media removal

The current release removes the rejected images from the eight theme ZIPs, 37 product previews, storefront previews and generated thumbnails. The catalog CSV remains unpublished. Its media template has blank URL and alt-text fields. GPT-6.2 Astra independently verified that all eight theme builds contain zero bundled image assets and can still display merchant-uploaded Shopify media.
