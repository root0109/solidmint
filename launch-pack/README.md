# Solidmint

Solidmint is the finished-products storefront operated by Zaprit Technologies. It dispatches from Lucknow across India. The planned Shopify domain is `solidmint.in`.

## Set up the Shopify storefront

1. Open the [theme gallery](themes/index.html). Bazaar, Market and Atlas are the retained concepts with upgraded shopping features. Gridline, Exchange, Blockparty, Gather and Switchyard are the new designs.
2. Upload one individual `solidmint-[name].zip` from `themes/` to **Online Store → Themes → Import theme**. Keep it as a draft during setup. Each theme includes the Solidmint wordmark, favicon and shopping icons. [Upload and launch manual](themes/setup.html)
3. Import [the 37 physical-product drafts](catalog/shopify-physical-product-drafts.csv). Every draft starts unpublished with zero inventory and requires shipping. Shopify treats a missing price as zero on import. Enter selling prices and quantities before activating any listing. For multiple locations use Shopify's inventory tools.
4. Use the [product media template](catalog/physical-product-image-map.csv) when your approved product photos are ready. Add them with alt text in Shopify product media. Shopify product pages use the media you upload.
5. Keep the starter product tags so default shelf and department routes work when the approved products are published. Set optional category destinations and collections in the editor when you expand the range. [Collection setup map](catalog/shopify-collection-map.csv) · [Department directory](themes/catalog.html)
6. Set delivery rates, dispatch dates, taxes, payments, accounts and customer policies in Shopify. Test a draft theme with a multi-option item, out-of-stock item, personalised line item, payment and refund on your store before publishing.
7. Publish the reviewed [eight pages and four policies](themes/site-content/publish.html) to populate the footer. Follow the [site launch guide](themes/site-content/launch.md) to verify Search Console and GA4 after the site goes public.

## Owner workspace

- `catalog/` contains the 37 product drafts, image map and the separate business assortment and research briefs. Use the physical-product CSV above for this storefront.
- `production-original/` and `production/` contain manufacturing files for your team. Keep these folders private when sharing storefront content.
- `operations/` contains launch workflows. [Retailer research](research/marketplace-storefronts.md) documents the reference patterns and which capabilities belong in Shopify or an app.
- [Storefront discovery and launch measurement](research/storefront-discovery.md) explains the eight shopping experiences and how to evaluate them once your store has traffic.
- Shopify-ready [logo PNG](themes/brand/solidmint-logo.png) and [square icon PNG](themes/brand/solidmint-icon.png) are available for checkout and brand settings. Editable [logo SVG](themes/brand/solidmint-logo.svg) and [mark SVG](themes/brand/solidmint-mark.svg) are included.
- [Theme validation guide](THEME-CHECK.md) explains how to install and run Shopify Theme Check and the full local build checks.
- [Roadmap](ROADMAP.md) lists launch blockers, the planned storefront features (with file paths and acceptance checks) and app recommendations.
- [Rebuild instructions](REBUILD.txt) and [Shopify Theme Check report](themes/validation.json) document the technical handoff.
- [Shopify readiness audit](validation/marketplaces/SHOPIFY-READINESS.md) records local checks. [India operations guide](research/shopify-india-operations.md) covers payments, shipping, invoices, apps and back-office integrations.
- [Production storefront and search checklist](research/production-storefront.md) covers device, Search Console and SEO acceptance. [Storefront and admin capability audit](validation/marketplaces/STOREFRONT-AND-ADMIN-AUDIT.md) covers history, accounts, orders and integrations. [Independent audit prompt](validation/marketplaces/INDEPENDENT-AUDIT-PROMPT.md) is ready to give to another agent.
