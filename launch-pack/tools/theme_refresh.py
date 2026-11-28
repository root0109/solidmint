"""Build the current eight Shopify themes and their local storefront previews."""

import argparse
from html import escape
from pathlib import Path
from shutil import copyfile

from marketplace_brand import DOMAIN, MARK, NAME, RELEASE, theme_zip
from marketplace_designs import DESIGNS
from marketplace_site import read_content, render_site_content

TOOLS = Path(__file__).resolve().parent
PACK = TOOLS.parent
THEMES = PACK / "themes"
SLUGS = tuple(DESIGNS)


def dump(path, data):
    import json
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def gallery():
    cards = []
    manifest = []
    for slug, spec in DESIGNS.items():
        title = escape(spec["name"])
        description = escape(spec["description"])
        preview = f"preview/{slug}.html"
        upload = theme_zip(slug)
        visual = f'<iframe src="{preview}" title="{title} storefront snapshot" loading="lazy" tabindex="-1" inert></iframe>'
        cards.append(f"""<article class="theme-card gallery-{slug}"><a class="mini" href="{preview}" aria-label="Preview {title}">{visual}</a>
<div class="theme-card-body"><h2>{title}</h2><p>{description}</p>
<div class="actions"><a class="primary" href="{preview}">Open storefront</a>
<a href="{upload}">Shopify ZIP</a><a href="setup.html">Setup guide</a></div></div></article>""")
        manifest.append({"theme": spec["name"], "slug": slug, "description": spec["description"],
                         "preview": preview, "zip": upload, "source": f"source/{slug}", "docs": "setup.html"})
    page = f"""<!doctype html><html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Storefronts · {NAME}</title><link rel="icon" type="image/svg+xml" href="brand/{MARK}"><link rel="stylesheet" href="gallery.css"></head>
<body><main><header><a href="../index.html">Launch centre</a><h1>Choose your storefront</h1>
<p class="intro">Compare eight ways to shop the same catalogue. Each theme uses Shopify search, product pages, cart and checkout.</p>
<div class="toplinks"><a href="catalog.html">All departments</a><a href="setup.html">Shopify setup</a><a href="site-content/site-map.html">Store pages</a></div>
</header><section class="themes" aria-label="Storefront previews">{''.join(cards)}</section></main></body></html>"""
    (THEMES / "index.html").write_text(page, encoding="utf-8")
    dump(THEMES / "manifest.json", {"store_name": NAME, "planned_domain": DOMAIN, "theme_version": RELEASE, "themes": manifest, "live_store_tested": False})


def main(argv=None):
    cli = argparse.ArgumentParser()
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--gallery-only", action="store_true")
    mode.add_argument("--previews-only", action="store_true", help="Refresh HTML using up-to-date built theme assets")
    args = cli.parse_args(argv)
    if not args.gallery_only:
        from marketplace_preview import render_previews
        from physical_catalog import rows
        table = rows()
        if args.previews_only:
            for slug in DESIGNS:
                for filename in ("marketplace.css", "marketplace.js"):
                    generated = THEMES / "source" / slug / "assets" / filename
                    if not generated.is_file() or generated.read_bytes() != (TOOLS / filename).read_bytes():
                        cli.error("Preview assets are missing or stale. Regenerate the themes with theme_refresh.py first.")
        else:
            from marketplace_native import build_native
            for slug in DESIGNS:
                build_native(slug, table)
        (THEMES / "brand").mkdir(exist_ok=True)
        copyfile(TOOLS / "shop-commerce" / "assets" / MARK, THEMES / "brand" / MARK)
        content = read_content(THEMES)
        copyfile(THEMES / "guide.css", THEMES / "site-content/guide.css")
        render_previews(THEMES, table, content)
        render_site_content(THEMES, content)
    gallery()
    print("Updated eight marketplace storefronts.")


if __name__ == "__main__":
    main()
