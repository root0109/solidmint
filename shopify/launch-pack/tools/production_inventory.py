"""Check that the local files required for the full owner package are available."""

import json
from pathlib import Path


def verify_production_inventory(pack: Path) -> None:
    def manifest(path):
        return json.loads((pack / path).read_text(encoding='utf-8'))

    original = 'production-original'
    paths = [row['path'] for row in manifest('production/mesh-validation.json')['files']]
    paths.extend(row['stl'] for row in manifest(f'{original}/devotional/model-manifest.json')['designs'])
    paths.extend(f"{original}/games/{row['path']}" for row in manifest(f'{original}/games/games-manifest.json')['meshes'])
    for category in ('scale-displays', 'inert-props'):
        folder = f'{original}/{category}'
        paths.extend(f"{folder}/{row['path']}" for row in manifest(f'{folder}/model-manifest.json')['components'])
    paths.extend(f"{original}/detail-edition/{row['stl']}" for row in manifest(f'{original}/detail-edition/manifest.json')['designs'])
    paths.append('outputs/lucknow-launch/launch-operations.xlsx')
    missing = [name for name in paths if not (pack / name).is_file()]
    if missing:
        example = ', '.join(missing[:3])
        raise RuntimeError(f'The full launch package needs {len(missing)} local production files, including {example}. '
                           'Restore the local files, or use tools/theme_build.py --verify-only for storefront checks.')
