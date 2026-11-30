"""Verify native commerce contracts, ZIPs, and Shopify's local packager."""

import argparse
import hashlib
import json
import re
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from html.parser import HTMLParser
from pathlib import Path, PurePosixPath
from tempfile import TemporaryDirectory
from urllib.parse import unquote, urlsplit
from zipfile import ZipFile

from theme_refresh import SLUGS, PACK, THEMES
from shopify_tools import shopify_command
from marketplace_brand import MARK, NAME, RELEASE, theme_zip
from marketplace_native import TEMPLATES


class PageLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = set()
        self.duplicate_ids = set()
        self.images = []

    def handle_starttag(self, tag, attrs):
        if tag == 'img':
            self.images.append(dict(attrs).get('src'))
        for name, value in attrs:
            if not value:
                continue
            if name in {'href', 'src'}:
                self.links.append(value)
            if name == 'id':
                if value in self.ids:
                    self.duplicate_ids.add(value)
                self.ids.add(value)


def load_json(path):
    return json.loads(path.read_text(encoding='utf-8'))


def verify_section_instances(path, data, schemas):
    sections = data['sections']
    order = data['order']
    assert len(order) == len(set(order)) and set(order) == set(sections), path
    assert all(re.fullmatch('[A-Za-z0-9]+', name) for name in order), path
    for instance in sections.values():
        kind = instance['type']
        assert kind in schemas, f'{path} references a missing section {kind}'
        settings = {setting['id'] for setting in schemas[kind].get('settings', []) if 'id' in setting}
        assert set(instance.get('settings', {})) <= settings, f'{path} references absent settings in {kind}'
        blocks = instance.get('blocks', {})
        block_order = instance.get('block_order', [])
        assert len(block_order) == len(set(block_order)) and set(block_order) == set(blocks), path
        assert all(re.fullmatch('[A-Za-z0-9]+', name) for name in block_order), path
        block_schemas = {block['type']: block for block in schemas[kind].get('blocks', [])}
        for block in blocks.values():
            block_schema = block_schemas[block['type']]
            assert set(block.get('settings', {})) <= {setting['id'] for setting in block_schema.get('settings', [])}, path


def verify_native_commerce(files, slug):
    """Confirm each archive has the Shopify objects and routes required by the buying path."""
    requirements = {
        'layout/theme.liquid': ('content_for_header', 'content_for_layout', "sections 'header-group'", "sections 'footer-group'"),
        'sections/site-header.liquid': ("render 'store-search'", 'routes.cart_url', 'routes.account_url', '<shopify-account', 'customer-account-main-menu'),
        'snippets/store-search.liquid': ('routes.search_url', 'routes.predictive_search_url', 'name="q"'),
        'sections/predictive-search.liquid': ('resources.pages', 'resources.products', 'resources[group]'),
        'sections/main-search.liquid': ('search.results', 'search.filters'),
        'sections/main-collection.liquid': ('collection.products', 'collection.filters', 'request.path',
                                           'collection.current_type', 'collection.current_vendor', 'scope_query: collection_scope'),
        'snippets/commerce-facets.liquid': ('scope_query | url_encode', 'name="q" value="{{ scope_query | escape }}"'),
        'sections/main-product.liquid': ("form 'product'", 'current_variant.id', 'current_variant.available', 'name="quantity"',
                                         'payment_button', 'payment_terms', 'selling_plan_allocations', 'data-plan-amount',
                                         'checkout_charge_amount', 'gift-card-recipient', 'store_availabilities', 'structured_data'),
        'snippets/card.liquid': ("form 'product'", 'item.url', 'chosen.id', 'alt: card_alt'),
        'sections/main-cart.liquid': ('cart.items', 'routes.cart_url', 'name="updates[]"', 'url_to_remove', 'name="checkout"',
                                      'name="note"', 'quantity_rule.increment', 'content_for_additional_checkout_buttons'),
        'sections/site-footer.liquid': ("form 'localization'", 'settings.company_name', "render 'site-link-columns'"),
        'snippets/site-link-columns.liquid': ('shop.policies', 'policy.body', 'policy.url', 'routes.all_products_collection_url',
                                              'routes.collections_url', 'routes.account_url', 'show_site_map'),
        'snippets/site-page-links.liquid': ('pages[handle]', 'linked_page.published_at', 'linked_page.url', 'publish_time <= current_time'),
        'sections/main-page.liquid': ("when 'contact'", "when 'site-map'", "render 'store-contact-form'", "render 'site-link-columns'"),
        'sections/main-contact.liquid': ("render 'store-contact-form'",),
        'snippets/store-contact-form.liquid': ("form 'contact'", 'name="contact[email]"', 'name="contact[body]"'),
        'snippets/head.liquid': ('canonical_url', '"@type": "OnlineStore"', '"@type": "WebSite"', 'name="twitter:card"',
                                 'hide_from_search', 'settings.company_name'),
        'snippets/store-breadcrumbs.liquid': ('"@type": "BreadcrumbList"', 'aria-current="page"', 'request.origin'),
        'sections/marketplace-shelf.liquid': ('ff-shelf-', 'item.tags contains starter_tag'),
        'snippets/shop-department-links.liquid': ('ff-dept-', 'routes.search_url'),
        'templates/gift_card.liquid': ('layout none', 'gift_card.code', 'gift_card.balance', 'content_for_header', 'noindex'),
        'assets/theme.js': ('syncOneTimeWidgets', 'widget.inert', "section.getAttribute('aria-busy')"),
    }
    for name, terms in requirements.items():
        assert name in files, f'{slug} is missing {name}'
        markup = files[name].read_text(encoding='utf-8')
        missing = [term for term in terms if term not in markup]
        assert not missing, f'{slug}/{name} misses commerce references: {missing}'


def verify_theme(slug):
    source = THEMES / 'source' / slug
    files = {path.relative_to(source).as_posix(): path for path in source.rglob('*') if path.is_file()}
    required = {f'templates/{name}.json' for name in TEMPLATES | {'index': 'home-hero'}}
    required |= {'layout/theme.liquid', 'layout/password.liquid', 'config/settings_data.json',
                 'config/settings_schema.json', 'sections/header-group.json', 'sections/footer-group.json',
                 'sections/apps.liquid', 'templates/gift_card.liquid',
                 'assets/base.css', 'assets/design.css', 'assets/theme.js', 'sections/shop-directory.liquid',
                 'locales/en.default.json', f'assets/{MARK}', 'snippets/shop-icon.liquid', 'snippets/store-favicon.liquid'}
    assert required <= files.keys(), f'{slug} missing {required - files.keys()}'
    assert 'templates/robots.txt.liquid' not in files, slug
    verify_native_commerce(files, slug)
    info, brand, social, badges = load_json(files['config/settings_schema.json'])
    assert info['theme_version'] == RELEASE and info['theme_name'].startswith(NAME + ' '), slug
    assert {entry['id']: entry['type'] for entry in brand['settings']} == {
        'brand_name': 'text', 'company_name': 'text', 'use_solidmint_mark': 'checkbox', 'logo': 'image_picker', 'favicon': 'image_picker'
    }, slug
    assert social['name'] == 'Social media' and all(
        entry['type'] == 'url' and entry['id'].startswith('social_') for entry in social['settings']), slug
    assert badges['name'] == 'Product badges' and [(e['id'], e['type']) for e in badges['settings']] == [('badge_new_days', 'number')], slug
    assert files[f'assets/{MARK}'].read_bytes() == (THEMES / 'brand' / MARK).read_bytes(), slug
    for name in ('snippets/head.liquid', 'templates/gift_card.liquid'):
        assert "render 'store-favicon'" in files[name].read_text(encoding='utf-8'), name
    bundled_media = [name for name in files if name.startswith('assets/')
                     and PurePosixPath(name).suffix.lower() in {'.png','.jpg','.jpeg','.webp','.avif','.gif'}]
    assert not bundled_media, f'{slug} still packages preview media: {bundled_media}'
    schemas = {}
    group_data = {}
    locale = load_json(files['locales/en.default.json'])
    for name, path in files.items():
        if path.suffix == '.js':
            result=subprocess.run(['node','--check',str(path)],capture_output=True,text=True)
            assert result.returncode==0, f'{path}: {result.stderr}'
        if path.suffix == '.json':
            data = load_json(path)
            if name.startswith('templates/') or name.startswith('sections/'):
                group_data[path] = data
            continue
        if path.suffix != '.liquid':
            continue
        markup = path.read_text(encoding='utf-8')
        if name.startswith('sections/'):
            schema = re.findall(r'{%\s*schema\s*%}\s*(.*?)\s*{%\s*endschema\s*%}', markup, re.S)
            assert len(schema) == 1, f'{path} needs exactly one schema'
            schemas[path.stem] = json.loads(schema[0])
        for snippet in re.findall(r"{%\s*render\s+'([^']+)'", markup):
            assert f'snippets/{snippet}.liquid' in files, f'{path} references missing snippet {snippet}'
        for asset in re.findall(r"'([^']+)'\s*\|\s*asset_url", markup):
            assert f'assets/{asset}' in files, f'{path} references missing asset {asset}'
        for group in re.findall(r"{%\s*sections\s+'([^']+)'", markup):
            assert f'sections/{group}.json' in files, f'{path} references missing group {group}'
        for key in re.findall(r"'([^']+)'\s*\|\s*t\b", markup):
            value = locale
            for part in key.split('.'):
                assert part in value, f'{path} references missing translation {key}'
                value = value[part]
        if markup.startswith('<!doctype html>'):
            assert '{{ content_for_header }}' in markup and '{{ content_for_layout }}' in markup, path
    for path, data in group_data.items():
        verify_section_instances(path, data, schemas)
        if data.get('layout'):
            assert f'layout/{data["layout"]}.liquid' in files, path
    for section in ('apps', 'main-product', 'main-collection', 'main-cart'):
        assert any(block['type'] == '@app' for block in schemas[section]['blocks']), f'{slug}/{section} lacks app blocks'
        assert '{% render block %}' in files[f'sections/{section}.liquid'].read_text(encoding='utf-8')
    assert schemas['apps'].get('presets'), f'{slug} cannot add a standalone app section'
    index = group_data[files['templates/index.json']]
    assert 1 <= len(index['order']) <= 25, slug
    with ZipFile(THEMES / theme_zip(slug)) as package:
        names = package.namelist()
        assert package.testzip() is None, f'CRC error in {slug} ZIP'
        assert len(names) == len(set(names)) and set(names) == files.keys(), f'{slug} ZIP file set differs from source'
        for name in names:
            parts = PurePosixPath(name).parts
            assert parts[0] in {'assets', 'config', 'layout', 'locales', 'sections', 'snippets', 'templates'} and '..' not in parts, name
            assert package.read(name) == files[name].read_bytes(), f'{name} differs from the source'
    checked={item['slug']:item for item in load_json(THEMES/'validation.json')['shopify_cli']['results']}[slug]
    digest=hashlib.sha256()
    for name,path in sorted(files.items()):digest.update(name.encode()+b'\0'+path.read_bytes()+b'\0')
    assert checked['source_digest_sha256']==digest.hexdigest(), f'{slug}: official checker evidence is stale; rerun theme_check.py'
    assert checked['exit_code']==0 and checked['valid'] and checked['errors']==checked['warnings']==checked['info']==0, slug
    print(f'{slug}: {len(files)} files, source/ZIP parity, architecture and native commerce contracts passed')
    return {'theme': slug, 'files': len(files), 'source_zip_parity': True, 'native_contracts': True, 'theme_check': True}


def verify_previews():
    for name in ('marketplace.css', 'marketplace.js'):
        assert not (THEMES / name).exists(), f'Obsolete preview asset: {name}'
        authoritative = (PACK / 'tools' / name).read_bytes()
        for slug in SLUGS:
            assert (THEMES / 'source' / slug / 'assets' / name).read_bytes() == authoritative, f'{slug} has a stale {name}'
    pages={}
    public_pages = [THEMES / name for name in ('index.html','catalog.html','setup.html')]
    public_pages += sorted((THEMES / 'preview').glob('*.html'))
    public_pages += sorted((THEMES / 'products').glob('*.html'))
    public_pages += sorted((THEMES / 'site-content').glob('*.html'))
    for page in public_pages:
        markup = page.read_text(encoding='utf-8')
        parser = PageLinks()
        parser.feed(markup)
        pages[page.resolve()]=parser
        assert not parser.duplicate_ids, f'{page} has duplicate IDs {parser.duplicate_ids}'
        if page.parent.name in {'preview', 'products'}:
            assert 'preview' in markup.lower(), page
            assert parser.images == [f'../brand/{MARK}'], f'{page} should only use the brand mark'
            assert not re.search(r'\b(?:stl|cad|digital download|design study)\b', markup, re.I), f'{page} uses manufacturing or download terminology'
            assert not any(token in markup for token in ('{%', '{{')), f'{page} has unresolved source'
        for link in parser.links:
            parsed = urlsplit(link)
            if parsed.scheme or parsed.netloc:
                continue
            if parsed.path:
                target = (page.parent / unquote(parsed.path)).resolve()
                assert target.is_relative_to(PACK) and target.is_file(), f'{page} has broken local link {link}'
                if parsed.fragment and target.suffix=='.html':
                    other=PageLinks();other.feed(target.read_text(encoding='utf-8'))
                    assert unquote(parsed.fragment) in other.ids, f'{page} has broken linked fragment {link}'
            elif parsed.fragment:
                assert parsed.fragment in parser.ids, f'{page} has broken anchor {link}'
    manifest = load_json(THEMES / 'manifest.json')
    assert [theme['slug'] for theme in manifest['themes']] == list(SLUGS)
    assert {p.name for p in (THEMES/'source').iterdir() if p.is_dir()}==set(SLUGS),'Unexpected theme source directory'
    assert {p.stem for p in (THEMES/'preview').glob('*.html')}==set(SLUGS),'Unexpected preview set'
    assert len(list((THEMES/'products').glob('*.html'))) == 37, 'Unexpected physical product count'
    assert {p.name for p in THEMES.glob('*.zip')}=={theme_zip(s) for s in SLUGS},'Unexpected native archive set'
    print('Preview and setup references passed')


def verify_cli_package(command, record, temp_root):
    """Compare the delivered archive to a fresh Shopify CLI package, ignoring ZIP timestamps."""
    slug = record['theme']
    stage = temp_root / slug
    shutil.copytree(THEMES / 'source' / slug, stage)
    result = subprocess.run([*command, 'theme', 'package', '--path', str(stage), '--no-color', '--no-input'],
                            cwd=stage, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=90)
    assert result.returncode == 0, f'{slug}: official packaging failed\n{result.stdout}\n{result.stderr}'
    artifacts = list(stage.glob('*.zip'))
    assert len(artifacts) == 1, f'{slug} should emit one Shopify CLI ZIP'
    with ZipFile(artifacts[0]) as official, ZipFile(THEMES / theme_zip(slug)) as release:
        members = [entry.filename for entry in official.infolist() if not entry.is_dir()]
        assert official.testzip() is None
        assert len(members) == len(set(members)) and set(members) == set(release.namelist()), f'{slug}: official archive file set differs'
        assert all(official.read(name) == release.read(name) for name in members), f'{slug}: official archive bytes differ'
    return {**record, 'shopify_cli_package': True, 'shopify_cli_package_file': artifacts[0].name}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cli', type=Path, help='Shopify CLI path for an independent packaging comparison')
    parser.add_argument('--static-only', action='store_true', help='Run local integrity checks without generating release evidence')
    args = parser.parse_args()
    records = [verify_theme(concept) for concept in SLUGS]
    verify_previews()
    if not args.static_only:
        runtime = PACK.parent / '.runtime'
        runtime.mkdir(exist_ok=True)
        command = shopify_command(args.cli)
        with TemporaryDirectory(prefix='shopify-package-audit-', dir=runtime) as tmp:
            with ThreadPoolExecutor(max_workers=3) as pool:
                records = list(pool.map(lambda row: verify_cli_package(command, row, Path(tmp)), records))
        version = subprocess.run([*command, 'version'], capture_output=True, text=True, check=True, timeout=30).stdout.strip()
        report = {'shopify_cli_version': version, 'themes': records, 'store_upload_tested': False,
                  'live_order_tested': False, 'reason': 'No Shopify store is connected.'}
        (PACK / 'validation/marketplaces/shopify-package-audit.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
        print('All eight delivered ZIPs match Shopify CLI packages')
    print('Eight marketplace storefronts validated')


if __name__ == '__main__':
    main()
