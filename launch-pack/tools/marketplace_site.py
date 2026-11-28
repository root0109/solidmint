"""Render the editable Shopify site-copy kit and its linked local previews."""

import json
import re
from html import escape

from marketplace_brand import COMPANY, MARK, NAME

PAGE_GROUPS = (
    ("Customer care", ("help", "contact", "track-order", "product-care")),
    ("Company", ("about", "custom-orders", "grievance", "site-map")),
)


def read_content(themes):
    return json.loads((themes / "site-content/content.json").read_text(encoding="utf-8"))


def link_columns(content, slug, *, include_site_map=True, current=None):
    pages = {entry["handle"]: entry["title"] for entry in content["pages"]}
    groups = [("Shop", [("All products", f"../preview/{slug}.html#Browse"), ("Browse collections", "../catalog.html")])]
    groups.extend((title, [(pages[key], f"../site-content/{key}.html") for key in keys if include_site_map or key != "site-map"])
                  for title, keys in PAGE_GROUPS)
    groups.append(("Store policies", [(entry["title"], f'../site-content/{entry["handle"]}.html') for entry in content["policies"]]))
    columns = []
    for title, links in groups:
        items = []
        for label, href in links:
            selected = ' aria-current="page"' if href == f"../site-content/{current}.html" else ""
            attributes = ''
            if href.startswith('../site-content/'):
                href += f'?theme={slug}'
                attributes = ' data-shop-site-link'
            elif href.endswith('#Browse'):
                attributes = ' data-shop-home-link="#Browse"'
            items.append(f'<li><a href="{escape(href)}"{attributes}{selected}>{escape(label)}</a></li>')
        columns.append(f'<div class="footer-link-column"><h2>{escape(title)}</h2><ul>{"".join(items)}</ul></div>')
    return "".join(columns)


def preview_footer(content, slug, *, current=None):
    return f'''<footer class="site-footer" data-site-footer><div class="shop-width footer-shell">
<div class="footer-main"><div class="footer-identity">
<a class="shop-wordmark" href="../preview/{slug}.html" data-shop-home-link><span>{NAME}</span></a>
<p>Operated by {COMPANY}</p><p>Dispatch from Lucknow, India</p></div>
<nav class="footer-navigation" aria-label="Footer">{link_columns(content, slug, current=current)}</nav></div>
<div class="footer-bottom"><small>&copy; 2026 {COMPANY}</small></div></div></footer>'''


def rewrite_local_links(body):
    return re.sub(r'''href=(['"])/(?:pages|policies)/([a-z0-9-]+)\1''', r'href="\2.html" data-shop-site-link', body)


def render_preview_copy(folder, content, entry):
    handle = entry["handle"]
    title = escape(entry["title"])
    note = "Storefront preview. Publish the reviewed content in Shopify to make this page live."
    if "admin_label" in entry or "[" in entry["body"]:
        note = "Draft. The store owner must complete the bracketed details before publishing."
    extra = ""
    if handle == "site-map":
        extra = f'<nav class="footer-navigation" aria-label="Store directory">{link_columns(content, "bazaar", include_site_map=False)}</nav>'
    if handle == "contact":
        extra = '''<form class="contact-form" aria-label="Contact form preview"><fieldset disabled>
<legend>Contact form preview</legend><label for="PreviewEmail">Email</label><input id="PreviewEmail" type="email">
<label for="PreviewMessage">Message</label><textarea id="PreviewMessage" rows="4"></textarea><button type="submit">Send enquiry</button></fieldset></form>'''
    page = f'''<!doctype html><html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><meta name="description" content="{escape(entry['summary'])}">
<title>{title} · {NAME}</title><link rel="icon" type="image/svg+xml" href="../brand/{MARK}">
<link rel="stylesheet" href="../source/bazaar/assets/base.css"><link rel="stylesheet" href="../source/bazaar/assets/marketplace.css"><link rel="stylesheet" href="../product-themes.css"></head>
<body class="shop-theme-bazaar" data-shop-demo data-shop-detail><main class="site-page-content page-space site-directory" id="MainContent">
<a href="../preview/bazaar.html" data-shop-home-link>Shop Solidmint</a><h1>{title}</h1><p class="preview-copy-note">{note}</p>
<div class="richtext">{rewrite_local_links(entry['body'])}</div>{extra}</main>
{preview_footer(content, 'bazaar', current=handle)}<script src="../source/bazaar/assets/marketplace.js" defer></script></body></html>'''
    (folder / f"{handle}.html").write_text(page, encoding="utf-8")


def editor_cards(entries, *, policies=False, include_previews=True):
    cards = []
    for entry in entries:
        title, handle = escape(entry["title"]), escape(entry["handle"])
        if policies:
            admin = f'Paste into <strong>Settings → Policies → {escape(entry["admin_label"])}</strong>.'
        else:
            suffix = escape(entry.get("template", "default page"))
            admin = f'Use handle <code>{handle}</code> and theme template <code>{suffix}</code>.'
        preview = f' <a href="{handle}.html">Preview</a>' if include_previews else ''
        cards.append(f'''<details class="copy-entry" id="copy-{handle}"><summary>{title}</summary>
<p>{admin}{preview}</p>
<label for="body-{handle}">HTML body</label><textarea id="body-{handle}" rows="7" readonly spellcheck="false">{escape(entry['body'])}</textarea>
<button type="button" data-select="body-{handle}">Select HTML</button>
{'' if policies else f'<p><strong>SEO description</strong> {escape(entry["summary"])}</p>'}</details>''')
    return "".join(cards)


def render_copy_kit(content, *, include_previews=True):
    return f'''<!doctype html><html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>Shopify page and policy kit · {NAME}</title><link rel="stylesheet" href="guide.css">
<style>.copy-entry{{padding:.8rem 0;border-bottom:1px solid #a6b3a0}}.copy-entry textarea{{width:100%;margin:.35rem 0;padding:.6rem;font:inherit}}.copy-entry summary{{font-weight:700;cursor:pointer}}.copy-entry label{{display:block}}</style></head>
<body><main class="wrap reading"><h1>Solidmint page and policy kit</h1>
<p>For the store owner at {COMPANY}. Keep the storefront private while preparing and reviewing the copy. Replace every bracketed field with your actual operating details.</p>
<h2 id="pages">Store pages</h2><p>In Shopify admin open <strong>Online Store → Pages → Add page</strong>. Use each card’s title. Select <strong>Show HTML</strong> in the content editor and paste the HTML body. Set the URL handle and description in the search engine listing section. Use the default page template if the named template is unavailable. Keep pages hidden until you’ve reviewed the content.</p>
{editor_cards(content['pages'], include_previews=include_previews)}
<h2 id="policies">Store policies</h2><p>Publish the reviewed policies in Shopify’s native <strong>Settings → Policies</strong>. Paste the source into the policy editor’s HTML view. Check the rendered text and checkout links after saving.</p>
{editor_cards(content['policies'], policies=True, include_previews=include_previews)}
<p>Use Shopify’s customer privacy settings to configure consent by market and any required data-sharing opt-out. Match the legal copy and return rules to your actual store configuration.</p>
<p><a href="https://help.shopify.com/en/manual/online-store/add-edit-pages">Shopify Pages</a> · <a href="https://help.shopify.com/en/manual/checkout-settings/refund-privacy-tos">Shopify Policies</a></p>
</main><script>document.addEventListener('click', function(event) {{ const button = event.target.closest('[data-select]'); if (!button) return; const field = document.getElementById(button.dataset.select); field.focus(); field.select(); }});</script></body></html>'''


def render_site_content(themes, content):
    folder = themes / "site-content"
    for entry in content["pages"] + content["policies"]:
        render_preview_copy(folder, content, entry)
    (folder / "publish.html").write_text(render_copy_kit(content), encoding="utf-8")
