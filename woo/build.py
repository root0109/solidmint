"""Build eight standalone WordPress installable theme ZIPs."""

import json
from pathlib import Path
import re
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo
from palettes import palette_assets

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / 'theme'
DIST = ROOT / 'dist'
VERSION = '1.4.0'
EDITIONS = {
    'bazaar': 'Georgia, serif',
    'market': 'Georgia, serif',
    'atlas': 'Georgia, serif',
    'gridline': 'system-ui, sans-serif',
    'exchange': 'Georgia, serif',
    'blockparty': 'system-ui, sans-serif',
    'gather': 'Georgia, serif',
    'switchyard': 'system-ui, sans-serif',
}
REQUIRED = {'style.css', 'index.php', 'functions.php', 'header.php', 'footer.php', 'front-page.php',
            'assets/solidmint-mark.svg', 'assets/storefront.js', 'assets/commerce.css', 'assets/chrome.css',
            'assets/home.css', 'assets/modern.css', 'inc/store-pages.php', 'inc/delivery.php', 'inc/palette.php',
            'inc/catalog-filters.php', 'assets/catalog-filters.css', 'inc/order-care.php', 'assets/order-care.css'}
TEXT_FILES = {'.php', '.js', '.css', '.json', '.svg', '.md', '.txt', '.html'}
RETIRED_MARKERS = (b'shopify', b'myshopify.com', b'cdn.shopify.com', b'shopify-section', b'.liquid')


def edition_palette(slug, font):
    css = (SOURCE / 'designs' / f'{slug}.css').read_text(encoding='utf-8')
    palette = []
    for token in ('bg', 'ink', 'action', 'header', 'highlight'):
        match = re.search(rf'--shop-{token}:\s*(#[0-9a-fA-F]{{6}});', css)
        if not match:
            raise ValueError(f'{slug} is missing the --shop-{token} design color')
        palette.append(match[1])
    return (*palette, font)


def theme_styles(slug, palette):
    name = slug.capitalize()
    header = f'''/*
Theme Name: Solidmint {name}
Description: The Solidmint {name} storefront for WordPress and WooCommerce.
Version: {VERSION}
Requires at least: 7.0
Requires PHP: 8.1
Author: Zaprit Technologies
Text Domain: solidmint
*/
'''
    colors = dict(zip(('bg', 'ink', 'action', 'header', 'highlight', 'title'), palette))
    tokens = '\n'.join(f'  --shop-{name}: {value};' for name, value in colors.items())
    return (header + (SOURCE / 'style.css').read_text(encoding='utf-8') +
            f'\nbody.solidmint-edition-{slug} {{\n{tokens}\n}}\n').encode('utf-8')


def theme_global_styles(palette):
    colors = [dict(slug=slug, name=slug.title(), color=color) for slug, color in zip(
        ('canvas', 'ink', 'action', 'header', 'highlight'), palette[:5])]
    colors.append({'slug': 'paper', 'name': 'Paper', 'color': '#ffffff'})
    data = {
        'version': 3,
        '$schema': 'https://schemas.wp.org/wp/7.0/theme.json',
        'settings': {
            'appearanceTools': True,
            'color': {'palette': colors},
            'layout': {'contentSize': '760px', 'wideSize': '1320px'},
        },
        'styles': {
            'typography': {'fontSize': '1rem', 'lineHeight': '1.55'},
            'elements': {
                'button': {'border': {'radius': '0.2rem'}, 'color': {
                    'background': 'var:preset|color|action', 'text': 'var:preset|color|paper',
                }},
            },
        },
    }
    return (json.dumps(data, indent=2) + '\n').encode('utf-8')


def store_page_templates():
    document = (ROOT / 'content' / 'DRAFT-PAGES.md').read_text(encoding='utf-8')
    prior_hashes = json.loads((ROOT / 'content' / 'store-pages-v1.2.1.sha256.json').read_text(encoding='utf-8'))
    pages = [dict(title=title, slug=slug, content=body.strip()) for title, slug, body in re.findall(
        r'^## ([^\n]+)\n\nPage slug `([a-z0-9-]+)`\n\n```html\n(.*?)\n```', document, re.S | re.M)]
    expected = {'about', 'contact', 'help', 'track-order', 'grievance', 'custom-orders', 'product-care', 'site-map',
                'privacy-policy', 'refund-returns', 'terms', 'shipping', 'faq', 'collections', 'payments', 'cancellations'}
    if len(pages) != len(expected) or {page['slug'] for page in pages} != expected or not all(page['content'] for page in pages):
        raise ValueError('Expected one complete draft for each Solidmint store page')
    if set(prior_hashes) != expected - {'payments', 'cancellations'} or not all(re.fullmatch('[a-f0-9]{64}', digest) for digest in prior_hashes.values()):
        raise ValueError('Expected a checksum for each previous starter page')
    for page in pages:
        if page['slug'] in prior_hashes:
            page['prior_sha256'] = prior_hashes[page['slug']]
    return (json.dumps(pages, ensure_ascii=False) + '\n').encode('utf-8')


def build_edition(slug, palette):
    entries = {file.relative_to(SOURCE).as_posix(): file.read_bytes()
               for file in SOURCE.rglob('*')
               if file.is_file() and 'designs' not in file.relative_to(SOURCE).parts}
    for ext in ('php', 'css'):
        design = f'designs/{slug}.{ext}'
        entries[design] = (SOURCE / design).read_bytes()
    missing = REQUIRED - entries.keys()
    if missing:
        raise ValueError(f'Missing theme sources: {sorted(missing)}')
    entries['style.css'] = theme_styles(slug, palette)
    entries['theme.json'] = theme_global_styles(palette)
    swatches = palette_assets(entries, palette, slug)
    entries['assets/palettes.json'] = (json.dumps(swatches, indent=2) + '\n').encode('utf-8')
    entries['assets/store-pages.json'] = store_page_templates()
    entries['edition.php'] = (
        "<?php\ndefined( 'ABSPATH' ) || exit;\n" +
        f"define( 'SOLIDMINT_DESIGN', '{slug}' );\n"
    ).encode('utf-8')
    folder = f'solidmint-{slug}'
    target = DIST / f'{folder}.zip'
    staging = DIST / f'{folder}.building.zip'
    with ZipFile(staging, 'w') as archive:
        for name, content in sorted(entries.items()):
            if Path(name).suffix.lower() in TEXT_FILES and any(marker in content.lower() for marker in RETIRED_MARKERS):
                raise ValueError(f'Legacy theme text in {name}')
            member = ZipInfo(f'{folder}/{name}', (2026, 11, 28, 0, 0, 0))
            member.compress_type = ZIP_DEFLATED
            member.external_attr = 0o100644 << 16
            archive.writestr(member, content)
    with ZipFile(staging) as archive:
        if archive.testzip() or any(archive.read(f'{folder}/{name}') != content for name, content in entries.items()):
            raise ValueError(f'Archive verification failed for {folder}')
    staging.replace(target)
    print(f'{target.name}: {len(entries)} installable theme files')


if __name__ == '__main__':
    DIST.mkdir(exist_ok=True)
    for slug, font in EDITIONS.items():
        build_edition(slug, edition_palette(slug, font))
