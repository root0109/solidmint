"""Generate static HTML pages that mirror the theme's real markup, so the shared CSS can be checked on any machine
without WordPress: python3 qa/static-fixtures.py. Output goes to .runtime/fx (git-ignored).
These pages prove layout, overflow, contrast and tap targets. They do not replace the live-store QA scripts."""
import csv, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import build  # noqa: E402

THEME = (ROOT / 'theme').as_uri()
IMG = (ROOT / 'content' / 'samples' / 'images').as_uri()
OUT = ROOT / '.runtime' / 'fx'
OUT.mkdir(parents=True, exist_ok=True)
rows = list(csv.DictReader(open(ROOT / 'content' / 'samples' / 'products-sample.csv', encoding='utf-8')))
ICON = '<svg class="shop-icon" width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><path d="M12 21s-8-5-8-11a4.5 4.5 0 0 1 8-2.8A4.5 4.5 0 0 1 20 10c0 6-8 11-8 11z" fill="none" stroke="currentColor" stroke-width="2"/></svg>'


def card(r, text_only=False):
    sku, sale, price, out = r['SKU'], r['Sale price'], int(r['Regular price']), r['In stock?'] == '0'
    cls = 'product shop-tile instock' + (' outofstock' if out else '') + (' sale' if sale else '') + (' shop-tile-text' if text_only else '')
    badge = ('soldout', 'Out of stock') if out else (('sale', f'{int((1 - int(sale) / price) * 100)}% off') if sale else (('featured', 'Featured') if r['Is featured?'] == '1' else None))
    b = f'<span class="shop-badges"><span class="shop-badge shop-badge-{badge[0]}">{badge[1]}</span></span>' if badge else ''
    p = f'<span class="price"><del>₹{price:,}</del><ins>₹{int(sale):,}</ins></span>' if sale else f'<span class="price">₹{price:,}</span>'
    extra = '<p class="shop-rating"><span class="shop-rating-chip">4.3</span><span>(1,204)</span></p><p class="shop-stock-cue">Only 3 left</p>' if int(sku[-2:]) % 2 else ''
    media = '' if text_only else f'<a class="shop-tile-media" href="#" aria-label="View {r["Name"]}"><img src="{IMG}/{sku}.webp" alt="" width="800" height="800" loading="lazy"></a>'
    return f'''<li class="{cls}">{media}{b}<div class="shop-tile-copy"><p class="shop-card-category">{r['Categories'].split(', ')[-1]}</p><h2 class="woocommerce-loop-product__title shop-card-title"><a href="#">{r['Name']}</a></h2>{extra}{p}<div class="shop-card-cta"><a class="button" href="#">{'Read more' if out else 'Add to cart'}</a></div><div class="shop-buyer-actions shop-card-tools"><div data-store-enhanced><button type="button" data-item-toggle="saved" aria-pressed="false" title="Save">{ICON}<span class="screen-reader-text">Save</span></button><button type="button" data-item-toggle="compare" aria-pressed="false" title="Compare">{ICON}<span class="screen-reader-text">Compare</span></button></div><a href="#" data-quick-product title="Quick look">{ICON}<span class="screen-reader-text">Quick look</span></a></div><p class="shop-list-status" data-store-status role="status"></p></div></li>'''


HEADER = f'''<header class="site-header"><div class="shop-announcement"><div class="shop-width"><span>Free shipping on prepaid orders over ₹1,999 (sample banner)</span></div></div><div class="shop-width header-main"><div class="site-brand"><a class="solidmint-wordmark" href="#"><img src="{THEME}/assets/solidmint-mark.svg" alt="" width="28" height="28"><span>Solidmint</span></a></div><form class="shop-search" role="search"><input type="search" placeholder="Search products" aria-label="Search"><button type="submit" aria-label="Search">{ICON}</button></form><nav class="store-tools" aria-label="Shopping tools"><button class="shop-tool" type="button">{ICON}<span class="shop-tool-label">Saved</span></button><a class="shop-tool" href="#">{ICON}<span class="shop-tool-label">Sign in</span></a><div class="store-cart"><a class="shop-tool store-cart-link" href="#">{ICON}<span class="shop-tool-label">Cart</span></a></div></nav></div><nav class="store-navigation" aria-label="Shop navigation"><div class="shop-width nav-row"><a href="#">Departments</a><a href="#">Shop all</a><a href="#">Devotional and heritage</a><a href="#">Games and collectibles</a><a href="#">For the home</a><a href="#">For the desk and shelf</a></div></nav></header>'''
FOOTER = '<footer class="site-footer"><div class="shop-width footer-shell"><div class="footer-main"><div class="footer-brand"><span class="solidmint-wordmark">Solidmint</span><p>Operated by Zaprit Technologies, Lucknow.</p></div><nav class="footer-navigation">' + ''.join(f'<div class="footer-column"><h2>Column {i}</h2><ul><li><a href="#">Link one</a></li><li><a href="#">Link two</a></li></ul></div>' for i in range(4)) + '</nav></div><div class="footer-bottom"><small>© Solidmint</small><ul class="footer-payments"><li>UPI</li><li>Cards</li></ul></div></div></footer>'
SHELVES = [('Devotional and heritage', rows[0:6]), ('Games and collectibles', rows[6:12]), ('For the home', rows[12:20]), ('For the desk and shelf', rows[20:28])]
CAMPAIGN = '''<section class="shop-campaign-rail has-multiple" aria-label="Offers" tabindex="0">
<div class="shop-campaign-slide is-sale" role="group" aria-roledescription="slide"><div class="shop-width shop-campaign-inner"><div class="shop-campaign-copy"><h2>Fire sale: up to 40% off desk and shelf</h2><p class="shop-campaign-text">Sample campaign copy that is long enough to wrap on a phone.</p><p class="shop-countdown" data-countdown="2099-01-01T00:00:00+00:00"><span>Ends in</span> <time data-countdown-text>1 Jan</time></p><a class="shop-action shop-campaign-cta" href="#">Shop the sale</a></div></div></div>
<div class="shop-campaign-slide is-festival" role="group" aria-roledescription="slide"><div class="shop-width shop-campaign-inner"><div class="shop-campaign-copy"><h2>Festival gifting is here</h2><p class="shop-campaign-text">Hand-picked gifts for the season.</p><a class="shop-action shop-campaign-cta" href="#">Explore gifts</a></div></div></div></section>'''
OFFER = '<dialog class="shop-offer" data-offer aria-labelledby="OfferTitle"><button type="button" class="shop-offer-close" data-offer-close aria-label="Close offer">×</button><h2 id="OfferTitle">Welcome offer</h2><p>Sample pop-up text.</p><p class="shop-offer-code"><code data-offer-code>SAMPLE10</code><button type="button" data-offer-copy data-copied="Copied">Copy code</button></p><a class="shop-action" href="#">Start shopping</a></dialog>'


def page(slug, route, palette, festival=''):
    bg, ink, act, hdr, hi, title = palette
    home = route in ('home', 'campaign')
    css = ['style.css'] + (['assets/home.css', f'designs/{slug}.css'] if home else []) + ['assets/commerce.css', 'assets/chrome.css', 'assets/modern.css'] + (['assets/campaigns.css'] if route == 'campaign' else [])
    links = ''.join(f'<link rel="stylesheet" href="{THEME}/{c}">' for c in css)
    tokens = f'body.solidmint-edition-{slug}{{--shop-bg:{bg};--shop-ink:{ink};--shop-action:{act};--shop-header:{hdr};--shop-highlight:{hi};--shop-title:{title}}}'
    if home:
        shelves = ''.join(f'<section class="shop-shelf"><div class="shop-shelf-head"><div><h2>{n}</h2><p>Sample shelf copy that is long enough to wrap on a narrow phone.</p></div><a href="#">View all</a></div><div class="shop-grid woocommerce"><ul class="products columns-4">{"".join(card(r) for r in rs)}{card(rs[0], True) if n.startswith("Devo") else ""}</ul></div></section>' for n, rs in SHELVES)
        main = f'<main id="primary" class="shop-theme-{slug}"><div class="shop-home shop-width"><div id="Browse"><form class="shop-toolbar"><label>Department<select><option>All</option></select></label><button type="submit">Apply</button><output>28 products</output></form>{shelves}</div></div></main>'
    else:
        r = rows[1]
        main = f'<main id="primary" class="shop-content shop-commerce shop-width"><div class="woocommerce"><div class="product"><div class="shop-product-layout"><div class="woocommerce-product-gallery"><figure class="woocommerce-product-gallery__wrapper"><div class="woocommerce-product-gallery__image"><a href="#"><img src="{IMG}/{r["SKU"]}.webp" alt="" width="800" height="800"></a></div></figure></div><div class="summary entry-summary"><p class="shop-product-eyebrow">Devotional and heritage</p><h1 class="product_title">{r["Name"]} with a deliberately long title to test wrapping</h1><p class="price"><del>₹2,299</del> <ins>₹1,899</ins></p><p class="stock in-stock">In stock</p><form class="cart"><div class="quantity"><input type="number" class="qty" value="1"></div><button class="single_add_to_cart_button button" type="submit">Add to cart</button></form><nav class="shop-product-policies"><a href="#">Shipping</a><a href="#">Returns</a><a href="#">Payments</a></nav></div></div><section class="related"><h2>Related products</h2><ul class="products columns-4">{"".join(card(x) for x in rows[2:6])}</ul></section></div></div></main>'
    cls = f'woocommerce solidmint-edition-{slug} solidmint-palette-original solidmint-cards-showcase solidmint-card-image-contain' + (f' solidmint-festival solidmint-festival-{festival}' if festival else '')
    extra = (OFFER if route == 'campaign' else '')
    script = f'<script src="{THEME}/assets/campaigns.js" defer></script>' if route == 'campaign' else ''
    return f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">{links}<style>{tokens}</style></head><body class="{cls}">{HEADER}{CAMPAIGN if route == "campaign" else ""}{main}{FOOTER}{extra}<a class="shop-help-button" href="#"><svg width="20" height="20" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4h16v12H8l-4 4z" fill="none" stroke="currentColor" stroke-width="2"/></svg><span>Chat with us</span></a>{script}</body></html>'


FESTIVALS = ['diwali', 'holi', 'navratri', 'eid', 'rakhi', 'christmas', 'national-day', 'fire-sale', 'end-of-season']
count = 0
for index, (slug, font) in enumerate(build.EDITIONS.items()):
    palette = build.edition_palette(slug, font)
    for route in ('home', 'pdp'):
        (OUT / f'{slug}-{route}.html').write_text(page(slug, route, palette), encoding='utf-8'); count += 1
    (OUT / f'{slug}-campaign.html').write_text(page(slug, 'campaign', palette, FESTIVALS[index % len(FESTIVALS)]), encoding='utf-8'); count += 1
for festival in FESTIVALS:
    slug, font = 'gridline', build.EDITIONS['gridline']
    (OUT / f'festival-{festival}.html').write_text(page(slug, 'campaign', build.edition_palette(slug, font), festival), encoding='utf-8'); count += 1
print(f'{count} pages written to {OUT}')
