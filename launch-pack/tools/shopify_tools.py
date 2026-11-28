"""Resolve the locked Shopify CLI without platform-specific shell wrappers."""

from pathlib import Path

TOOLS = Path(__file__).resolve().parent


def shopify_command(override: Path | None = None) -> list[str]:
    entry = override or TOOLS / 'node_modules' / '@shopify' / 'cli' / 'bin' / 'run.js'
    entry = entry.resolve()
    if not entry.is_file():
        raise FileNotFoundError(f'{entry} is missing. Run npm ci in {TOOLS}.')
    if entry.suffix in {'.js', '.mjs', '.cjs'}:
        return ['node', str(entry)]
    return [str(entry)]
