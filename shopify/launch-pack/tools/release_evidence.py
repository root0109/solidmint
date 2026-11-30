"""Bind successful release checks to the build inputs and the reports they produced."""

from hashlib import sha256
import json
from os import walk
from pathlib import Path

from marketplace_brand import RELEASE

REPORT_ROOT = 'validation/marketplaces'
STAMP = f'{REPORT_ROOT}/release-evidence.json'
REQUIRED_REPORTS = (
    'themes/validation.json',
    *(f'{REPORT_ROOT}/{name}.json' for name in (
        'shopify-package-audit', 'browser-checks', 'native-purchase-checks', 'footer-liquid-checks',
        'storefront-seo-checks', 'native-responsive-checks', 'native-responsive-checks-webkit',
        'storefront-viewports-chromium', 'storefront-viewports-webkit', 'storefront-viewports-firefox',
    )),
)


def source_digest(pack: Path) -> str:
    """Hash current theme files, QA tooling, and the catalogue fixture fed to the release."""
    sources = [pack / 'catalog/shopify-physical-product-drafts.csv']
    for folder in ('themes', 'tools'):
        for directory, subfolders, names in walk(pack / folder, followlinks=False):
            subfolders[:] = [name for name in subfolders if name not in {'node_modules', '__pycache__'} and not name.startswith('.')]
            for name in names:
                file = Path(directory) / name
                if file.relative_to(pack).as_posix() != 'themes/validation.json' and not name.startswith('.'):
                    sources.append(file)
    digest = sha256()
    for file in sorted(sources, key=lambda file: file.relative_to(pack).as_posix()):
        digest.update(file.relative_to(pack).as_posix().encode() + b'\0')
        digest.update(sha256(file.read_bytes()).digest())
    return digest.hexdigest()


def report_digests(pack: Path, *, started_ns: int = 0) -> dict[str, str]:
    reports = {}
    for name in REQUIRED_REPORTS:
        file = pack / name
        if not file.is_file() or file.stat().st_mtime_ns < started_ns:
            raise RuntimeError(f'Missing or stale release report: {name}. Run tools/theme_build.py.')
        reports[name] = sha256(file.read_bytes()).hexdigest()
    return reports


def record_success(pack: Path, expected_digest: str, started_ns: int) -> None:
    if expected_digest != source_digest(pack):
        raise RuntimeError('Build inputs changed while validation was running. Rerun tools/theme_build.py.')
    record = {'version': RELEASE, 'source_sha256': expected_digest,
              'reports': report_digests(pack, started_ns=started_ns)}
    stamp = pack / STAMP
    staged = stamp.with_suffix('.building.json')
    staged.write_text(json.dumps(record, indent=2) + '\n', encoding='utf-8')
    staged.replace(stamp)


def require_current_evidence(pack: Path) -> None:
    stamp = pack / STAMP
    if not stamp.is_file():
        raise RuntimeError('No passing release evidence. Run tools/theme_build.py before packaging.')
    record = json.loads(stamp.read_text(encoding='utf-8'))
    if record['version'] != RELEASE or record['source_sha256'] != source_digest(pack):
        raise RuntimeError('Build inputs changed after validation. Rerun tools/theme_build.py before packaging.')
    if record['reports'] != report_digests(pack):
        raise RuntimeError('Validation reports changed after the release checks. Rerun tools/theme_build.py before packaging.')
