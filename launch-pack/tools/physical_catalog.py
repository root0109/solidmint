"""Build the physical-product preview and the separately importable Shopify drafts."""

import argparse
import csv
from html import escape
from pathlib import Path
import re
from textwrap import shorten

from marketplace_designs import COLLECTION_HANDLES, SHELVES
from retail_data import DEPARTMENTS, FAMILIES, PACK, classify, read


CATALOG = PACK / 'catalog'
EXPECTED_PRODUCT_COUNT = 37
IMPORT_COLUMNS = (
    'Title', 'URL handle', 'Description', 'SEO title', 'SEO description', 'Vendor', 'Type', 'Tags', 'Collection',
    'Published on online store', 'Status', 'SKU', 'Option1 name', 'Option1 value',
    'Inventory tracker', 'Inventory quantity', 'Continue selling when out of stock',
    'Fulfillment service', 'Requires shipping', 'Charge tax',
)
IMAGE_MAP_COLUMNS = (
    'SKU', 'URL handle', 'Image position',
    'Product image URL', 'Image alt text',
)


def dimension_line(values, labels):
    return ' × '.join(f'{value:.1f}'.removesuffix('.0') for value in values) + f' mm ({labels})'


def interior_product(source, product, recipe, copy):
    _, family, profile_id = source['id'].split('-')
    template = copy['interior_families'][family]
    type_name = template['type']
    profile = copy['interior_profiles'][profile_id][template.get('profile', 'body')]
    title = f"{product['silhouette']} {product['texture']} {type_name.title()}"
    labels = {
        'WAL': 'width × height × thickness',
        'DSK': 'width × depth × height, largest holder',
    }.get(family, 'width × depth × height')
    return {
        'title': title,
        'type': type_name.capitalize(),
        'summary': template['summary'].format(profile=profile),
        'details': [detail.format(opening_mm=recipe['opening_mm']) for detail in template['details']],
        'dimensions': dimension_line(source['dimensions_mm'], labels),
    }


def individual_product(source, copy, devotional_dimensions, games):
    identifier = source['id']
    product = copy['individual_products'][identifier].copy()
    if 'game' in product:
        family = product.pop('game')
        square = games['assembly']['square_pitch_mm']
        board_width = square * 8
        king = next(mesh for mesh in games['meshes'] if mesh['family'] == family and mesh['part'] == 'king')
        king_height = king['dimensions_mm'][2]
        product['dimensions'] = f'{board_width:g} × {board_width:g} mm board'
        product['details'] = [
            '32 chess pieces in two contrasting sides, with six distinct piece shapes per side.',
            f'A four-section board with {square:g} mm squares. The king is {king_height:g} mm tall.',
        ]
    elif source['category'] == 'modern-devotional':
        product['dimensions'] = dimension_line(
            devotional_dimensions[source['stl_files'][0]], 'width × depth × height',
        )
    elif source['dimensions_mm']:
        labels = 'width × depth × height' if source['category'] == 'toys-games' else 'width × height × thickness'
        product['dimensions'] = dimension_line(source['dimensions_mm'], labels)
    return product


def rows():
    """Return physical-product fields for the local previews, without live store data."""
    copy = read(CATALOG / 'physical-product-copy.json')
    interiors = {row['id']: row for row in read(CATALOG / 'products.json')}
    recipes = {row['id']: row for row in read(CATALOG / 'recipes.json')}
    devotional = read(PACK / 'production-original/devotional/model-manifest.json')
    devotional_dimensions = {row['stl']: row['serialized_checks']['dimensions_mm'] for row in devotional['designs']}
    games = read(PACK / 'production-original/games/games-manifest.json')
    assets = {row['product_id']: row for row in read(PACK / 'production-original/original-assets.json')['assets']}
    detail_sizes = {row['id']: row['serialized_checks']['dimensions_mm']
                    for row in read(PACK / 'production-original/detail-edition/manifest.json')['designs']}
    sources = []
    for sku in copy['individual_products']:
        category, group, _ = classify(sku)
        sources.append({'id': sku, 'category': category, 'group': group,
                        'dimensions_mm': detail_sizes.get(sku), 'stl_files': assets.get(sku, {}).get('stl_files', [])})
    for family in FAMILIES:
        group = 'space' if family in ('FF-DSK', 'FF-SCL') else 'interior'
        for suffix in ('0141', '0321', '0521', '0831'):
            sku = f'{family}-{suffix}'
            model = interiors[sku]
            sources.append({'id': sku, 'category': 'interiors', 'group': group,
                            'dimensions_mm': [model['width_mm'], model['depth_mm'], model['height_mm']]})

    catalog = []
    for source in sources:
        identifier = source['id']
        if identifier in interiors:
            product = interior_product(source, interiors[identifier], recipes[identifier], copy)
        else:
            product = individual_product(source, copy, devotional_dimensions, games)
        title = product['title']
        catalog.append({
            'id': identifier,
            'handle': re.sub('[^a-z0-9]+', '-', title.lower()).strip('-'),
            'title': title,
            'category': source['category'],
            'group': source['group'],
            'type': product['type'],
            'dimensions': product['dimensions'],
            'summary': product['summary'],
            'details': product['details'],
        })

    for key in ('id', 'handle'):
        if len(catalog) != EXPECTED_PRODUCT_COUNT or len({row[key] for row in catalog}) != EXPECTED_PRODUCT_COUNT:
            raise ValueError(f'Physical catalog must have {EXPECTED_PRODUCT_COUNT} unique {key} values')
    return catalog


def shopify_row(product):
    details = ''.join(f'<li>{escape(detail)}</li>' for detail in product['details'])
    description = (
        f"<p>{escape(product['summary'])}</p>"
        f"<p>Design dimensions {escape(product['dimensions'])}.</p><ul>{details}</ul>"
    )
    tags = [product['category'], 'physical-preview', 'original-design',
            f"ff-dept-{product['category']}", f"ff-shelf-{product['group']}"]
    if product['category'].endswith('-devotional'):
        tags.append('ff-dept-devotional')
    return {
        'Title': product['title'],
        'URL handle': product['handle'],
        'Description': description,
        'SEO title': f"{shorten(product['title'], width=58, placeholder='…')} | Solidmint",
        'SEO description': shorten(f"{product['title']}. {product['summary']}", width=158, placeholder='…'),
        'Vendor': 'Solidmint',
        'Type': product['type'],
        'Tags': ', '.join(tags),
        'Collection': DEPARTMENTS[product['category']],
        'Published on online store': 'false',
        'Status': 'draft',
        'SKU': product['id'],
        'Option1 name': 'Title',
        'Option1 value': 'Default Title',
        'Inventory tracker': 'shopify',
        'Inventory quantity': '0',
        'Continue selling when out of stock': 'deny',
        'Fulfillment service': 'manual',
        'Requires shipping': 'true',
        'Charge tax': 'true',
    }


def image_map_rows(product):
    for position in (1, 2):
        yield {
            'SKU': product['id'],
            'URL handle': product['handle'],
            'Image position': position,
        }


def write_csv(path, columns, entries):
    with path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=columns, lineterminator='\n')
        writer.writeheader()
        writer.writerows(entries)


def collection_map():
    for key, (title, _) in SHELVES.items():
        yield {'Purpose': 'Homepage shelf', 'Collection title': title, 'URL handle': COLLECTION_HANDLES[key],
               'Condition': 'Product tag is equal to', 'Product tag': f'ff-shelf-{key}'}
    for key, title in DEPARTMENTS.items():
        yield {'Purpose': 'Department destination', 'Collection title': title, 'URL handle': key,
               'Condition': 'Product tag is equal to', 'Product tag': f'ff-dept-{key}'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output-dir', type=Path, default=CATALOG)
    args = parser.parse_args()
    catalog = rows()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(args.output_dir / 'shopify-physical-product-drafts.csv', IMPORT_COLUMNS, map(shopify_row, catalog))
    write_csv(args.output_dir / 'shopify-collection-map.csv',
              ('Purpose', 'Collection title', 'URL handle', 'Condition', 'Product tag'), collection_map())
    write_csv(args.output_dir / 'physical-product-image-map.csv', IMAGE_MAP_COLUMNS,
              (row for product in catalog for row in image_map_rows(product)))


if __name__ == '__main__':
    main()
