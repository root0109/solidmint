# Solidmint storefront workspace

- [WooCommerce project](woo/README.md) has the eight WordPress theme editions, Hostinger installation instructions, India operations guide, and real-store test harness.
- [Shopify archive](shopify/launch-pack/README.md) contains the existing project and its release bundles. Treat `shopify/` as read-only. The archived commands that use `launch-pack/` as a relative path start from inside `shopify/`.

Git and the active GitHub Actions workflows live at the workspace root. The archived storefront workflow has a root copy configured to find `shopify/launch-pack/` in a CI checkout. The WooCommerce workflow builds and lints its theme packages separately. Historical reports inside the archive can show the original absolute paths. Local browser tests can read the installed browser binaries without installing or updating anything in that archive.
