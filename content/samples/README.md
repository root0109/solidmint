# Solidmint staging samples (not for production)

28 original, procedurally generated SAMPLE products across the four shelves: Devotional and heritage, Games and collectibles, For the home, and For the desk and shelf.
The images are abstract shapes drawn for this project (about 6 to 14 KB each, 800 x 800 WebP, four views per product: main, close-up, side view and in scale), each carrying a visible SAMPLE tag. They copy no third-party work and show no deity.
They exist so the eight themes can be compared with realistic card content: sale and out-of-stock badges, long names, low and high prices.

## Load on staging
1. Upload `images/*.webp` to `wp-content/uploads/solidmint-sample/` (Hostinger file manager or SFTP).
2. Replace the placeholder with your staging address and import with the native importer:
   `sed 's#{SITE_URL}#https://staging.example#g' products-sample.csv > products-sample.staging.csv`
3. **Products > Import**, choose the file, map `Images`, `Sale price` and `Is featured?` (auto-mapped) and run.
4. Compare the themes, then delete everything tagged `sample-data` (Products > filter by tag > select all > Trash) and remove the upload folder.

Never import this file on the production store. It publishes in-stock items with prices, so it is deliberately separate from `../products-draft.csv`, whose entries stay draft and out of stock.
