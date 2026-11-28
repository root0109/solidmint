"""Shared department and source data for the physical product catalogue."""

import json
from pathlib import Path

PACK = Path(__file__).resolve().parents[1]


def read(path):
    return json.loads(path.read_text(encoding='utf-8'))


DEPARTMENTS = {row['id']: row['name'] for row in read(PACK / 'catalog/departments.json')}
DEPARTMENTS.update({'traditional-devotional': 'Traditional Devotional', 'modern-devotional': 'Modern Devotional'})

FAMILIES = {
    'FF-VES': 'Sculptural vessel',
    'FF-POT': 'Indoor cachepot',
    'FF-SHA': 'Shade shell',
    'FF-WAL': 'Relief panel',
    'FF-SCL': 'Sculptural totem',
    'FF-DSK': 'Desk collection',
}


def classify(identifier):
    if '-GAM-' in identifier:
        return 'toys-games', 'play', 'Tabletop'
    if '-COL-' in identifier:
        return 'collector-figures', 'play', 'Collectible'
    if '-ARCH-' in identifier or '-ARC-' in identifier:
        return 'architecture', 'sacred', 'Architecture'
    if identifier.startswith('FF-DE-DEV-'):
        return 'traditional-devotional', 'sacred', 'Shrine relief'
    return 'modern-devotional', 'sacred', 'Modern devotional'
