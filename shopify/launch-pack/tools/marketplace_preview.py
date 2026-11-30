"""Render working offline preview storefronts and individual product pages."""

from html import escape

from marketplace_brand import MARK, NAME, icon
from marketplace_designs import DESIGNS, SHELVES, lead
from marketplace_site import preview_footer
from retail_data import DEPARTMENTS


def write(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value, encoding="utf-8", newline="\n")


def feature_url(item, slug, prefix="../products/"):
    return f'{prefix}{item["handle"]}.html?theme={slug}'


def buyer_data(item, href):
    fields = {
        "id": item["id"], "title": item["title"], "href": href,
        "details": item["dimensions"] or item["type"], "summary": item["summary"],
    }
    return "data-shop-product " + " ".join(
        f'data-shop-{key}="{escape(value)}"' for key, value in fields.items()
    )


BUYER_START = """<div class="shop-buyer-tools">
<button type="button" data-shop-toggle="saved" aria-pressed="false">Save</button>
<button type="button" data-shop-toggle="compare" aria-pressed="false">Compare</button>"""

DIALOG = """<p role="status" class="sr-only" data-shop-status></p>
<dialog class="shop-dialog" data-shop-dialog aria-labelledby="BuyerListTitle">
<div class="shop-dialog-header"><h2 id="BuyerListTitle" data-shop-dialog-title>Saved products</h2>
<button class="shop-action shop-secondary" type="button" data-shop-dialog-close>Close</button></div>
<div data-shop-dialog-list></div></dialog>"""


def base_page(title, slug, content, site_content, *, detail=False):
    assets = f'../source/{slug}/assets'
    filename = '../product-themes.css' if detail else f'{assets}/design.css'
    return f"""<!doctype html>
<html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} · {NAME}</title>
<link rel="icon" type="image/svg+xml" href="../brand/{MARK}">
<link rel="stylesheet" href="{assets}/base.css">
<link rel="stylesheet" href="{assets}/marketplace.css"><link rel="stylesheet" href="{filename}">
</head><body data-shop-demo {'data-shop-detail' if detail else ''} class="{'shop-detail-page' if detail else 'shop-theme-' + slug}">
<a class="skip-link" href="#MainContent">Skip to content</a>{content}
{preview_footer(site_content, slug)}
{DIALOG}<script src="{assets}/marketplace.js" defer></script></body></html>"""


def department_links(slug, homepage=False):
    def link(key, name):
        facet = f' data-shop-department="{key}"' if homepage else ""
        return f'<li><a href="../preview/{slug}.html?category={key}#Browse"{facet}>{escape(name)}</a></li>'
    return "".join(
        link(key, name) for key, name in DEPARTMENTS.items()
    )


def header(slug, shop_home):
    search = (
        '<form class="shop-query" role="search" action="#Browse">'
        '<label class="sr-only" for="ShopSearch">Search products</label>'
        '<input id="ShopSearch" type="search" name="q" data-preview-query placeholder="Search chess, Ganesha, planters and more">'
        f'<button type="submit" aria-label="Search">{icon("search")}</button></form>'
    ) if shop_home else (
        '<form class="shop-query" role="search" action="../preview/bazaar.html" data-shop-detail-search>'
        '<label class="sr-only" for="PreviewQuery">Search products</label>'
        '<input id="PreviewQuery" type="search" name="q" placeholder="Search the shop">'
        f'<button type="submit" aria-label="Search">{icon("search")}</button></form>'
    )
    return f"""<div class="shop-preview"><span>Store preview</span><a href="../index.html">Compare themes</a></div>
<header class="shop-head"><div class="shop-width shop-head-core">
<a class="shop-wordmark" href="../preview/{slug}.html" data-shop-home-link><img class="solidmint-mark" src="../brand/{MARK}" width="32" height="32" alt=""><span>{NAME}</span></a>{search}
<nav class="shop-head-actions" aria-label="Shopping tools">
<button type="button" class="shop-tool" data-shop-open="saved">{icon('saved')}<span class="shop-tool-label">Saved</span></button>
<button type="button" class="shop-tool" data-shop-open="compare">{icon('compare')}<span class="shop-tool-label">Compare</span></button>
<button type="button" class="shop-tool" data-shop-open="cart">{icon('bag')}<span class="shop-tool-label">Bag</span> <span class="shop-bag-count" data-shop-bag-count>0</span></button></nav></div>
<nav class="shop-nav" aria-label="Shop"><div class="shop-width">
<details class="shop-departments"><summary>Departments</summary><ul>{department_links(slug, shop_home)}</ul></details>
<a href="../preview/{slug}.html#Browse" data-shop-home-link="#Browse">Shop all</a>
<button class="shop-nav-button" type="button" data-shop-open="recent">Recently viewed</button>
<a href="../catalog.html">All categories</a></div></nav></header>"""


def preview_card(item, slug, position, search=True):
    href = feature_url(item, slug) if search else f'{item["handle"]}.html'
    attrs = ""
    if search:
        category = item["category"]
        keys = f'{item["title"]} {item["type"]} {item["summary"]} {DEPARTMENTS[category]}'.lower()
        attrs = (f'data-preview-card data-category="{category}" data-rank="{position}" '
                 f'data-name="{escape(item["title"])}" data-search="{escape(keys)}"')
    customize = '' if search else 'data-shop-detail-link'
    return f"""<article class="shop-tile" {attrs} {buyer_data(item, href)}>
  <div class="shop-tile-copy"><p>{escape(item["type"])}</p>
  <h3><a href="{href}" {customize}>{escape(item["title"])}</a></h3>
  <div class="shop-card-cta"><a class="shop-action shop-secondary" href="{href}" {customize}>View product</a></div>
  {BUYER_START}<a href="{href}" data-shop-look {customize}>Quick look</a></div></div>
</article>"""


def preview_home(slug, spec, table, site_content):
    indexed = {item["id"]: item for item in table}
    featured = [indexed[sku] for sku in spec["focus"]]
    features = [
        f'<a class="shop-feature shop-feature-text" href="{feature_url(item, slug)}"><strong>{escape(item["title"])}</strong></a>'
        for item in featured
    ]
    categories = "".join(
        f'<a href="../preview/{slug}.html?category={key}#Browse" data-shop-department="{key}">{escape(name)}</a>'
        for key, name in DEPARTMENTS.items()
    )
    routes = {key: f'<a href="#Shelf-{key}" data-shop-shelf-jump>{escape(title)}</a>' for key, (title, _) in SHELVES.items()}
    hero = lead(
        slug, heading=escape(spec["heading"]), copy=escape(spec["body"]),
        action='<a class="shop-action" href="#Browse" data-shop-shelf-jump>Browse products</a>',
        features=features, categories=categories, shelves=routes, native=False, uid=f"home-{slug}",
        feature_titles=[escape(item["title"]) for item in featured],
        feature_notes=[escape(item["dimensions"] or item["type"]) for item in featured],
    )
    filters = "".join(f'<option value="{key}">{escape(name)}</option>' for key, name in DEPARTMENTS.items())
    toolbar = f"""<div class="shop-toolbar">
<label>Department <select data-preview-filter><option value="*">All departments</option>{filters}</select></label>
<label>Sort <select data-preview-sort><option value="featured">Featured</option><option value="ascending">Name A–Z</option><option value="descending">Name Z–A</option></select></label>
<output data-preview-count aria-live="polite">{len(table)} products</output></div>"""
    shelves = []
    for key in spec["shelves"]:
        title, copy = SHELVES[key]
        cards = "".join(preview_card(item, slug, position) for position, item in enumerate(table) if item["group"] == key)
        shelves.append(f"""<section class="shop-shelf" id="Shelf-{key}" data-preview-shelf>
<div class="shop-shelf-head"><div><h2>{title}</h2><p>{copy}</p></div></div>
<div class="shop-grid">{cards}</div></section>""")
    content = f"""{header(slug, True)}<main id="MainContent" class="shop-home shop-width">{hero}
<div id="Browse" tabindex="-1"><div>{toolbar}
<p class="shop-empty" hidden data-preview-empty>No preview products match. Browse another category or adjust your search.</p>
{''.join(shelves)}</div></div></main>"""
    return base_page(spec["name"], slug, content, site_content)


def preview_detail(item, table, site_content):
    related = [row for row in table if row["group"] == item["group"] and row["id"] != item["id"]][:4]
    parts = "".join(f'<li>{escape(detail)}</li>' for detail in item["details"])
    dimension = f'<p>{escape(item["dimensions"])}</p>' if item["dimensions"] else ""
    title = escape(item["title"])
    content = f"""{header('bazaar', False)}
<main class="shop-detail" id="MainContent">
<nav class="shop-breadcrumb" aria-label="Breadcrumb">
<a href="../preview/bazaar.html" data-shop-home-link>Home</a><span aria-hidden="true">/</span>
<a href="../catalog.html#{item['category']}">{escape(DEPARTMENTS[item['category']])}</a></nav>
<article class="shop-detail-frame" data-shop-recent {buyer_data(item, item['handle'] + '.html')}>
<div class="shop-buy"><p class="shop-item-type">{escape(item["type"])}</p><h1>{title}</h1>
<p>{escape(item["summary"])}</p>
<p class="shop-demo-note">Preview listing. Price and availability will appear in the live shop.</p>
<form data-shop-demo-cart><label>Quantity <input name="quantity" type="number" min="1" max="99" value="1" required></label>
<button class="shop-action" type="submit">Add to preview bag</button></form>
{BUYER_START}<button type="button" data-shop-share>Copy preview link</button></div>
<h2>Product details</h2>{dimension}<ul>{parts}</ul></div></article>
<section class="shop-shelf"><div class="shop-shelf-head"><h2>Explore related products</h2></div>
<div class="shop-grid">{''.join(preview_card(row, 'bazaar', 0, search=False) for row in related)}</div></section>
</main>"""
    return base_page(item["title"], "bazaar", content, site_content, detail=True)


def render_previews(themes, table, site_content):
    for slug, spec in DESIGNS.items():
        write(themes / "preview" / (slug + ".html"), preview_home(slug, spec, table, site_content))
    for item in table:
        write(themes / "products" / (item["handle"] + ".html"), preview_detail(item, table, site_content))
    styles = [f'@import url("source/{slug}/assets/design.css");' for slug in DESIGNS]
    write(themes / "product-themes.css", "\n".join(styles) + "\n")
    entries = []
    for key, name in DEPARTMENTS.items():
        items = [item for item in table if item["category"] == key or key == "devotional" and item["category"].endswith("devotional")]
        link = '<p>Ask about this department when the shop opens.</p>'
        if items:
            link = '<ul>' + "".join(f'<li><a href="products/{item["handle"]}.html">{escape(item["title"])}</a></li>' for item in items) + '</ul>'
        entries.append(f'<section id="{key}"><h2>{escape(name)}</h2>{link}</section>')
    index = "".join(f'<li><a href="#{key}">{escape(name)}</a></li>' for key, name in DEPARTMENTS.items())
    directory = f"""<!doctype html><html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Departments · {NAME}</title><link rel="icon" type="image/svg+xml" href="brand/{MARK}"><link rel="stylesheet" href="guide.css"></head>
<body><main class="wrap"><p><a href="index.html">Theme gallery</a></p><h1>Shop by department</h1><ul>{index}</ul>{''.join(entries)}</main></body></html>"""
    write(themes / "catalog.html", directory)
