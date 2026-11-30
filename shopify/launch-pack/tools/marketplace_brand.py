"""Solidmint identity and shared storefront icons."""

NAME = "Solidmint"
COMPANY = "Zaprit Technologies"
DOMAIN = "solidmint.in"
RELEASE = "2.4.1"
RELEASE_DATE = "2026-11-28"
MARK = "solidmint-mark.svg"

ICONS = {
    "search": '<circle cx="10.75" cy="10.75" r="6.25"/><path d="m15.5 15.5 4.75 4.75"/>',
    "saved": '<path d="M6 5a1 1 0 0 1 1-1h10a1 1 0 0 1 1 1v15l-6-4-6 4z"/>',
    "compare": '<path d="M5 8h14M5 16h14m-4-12 4 4-4 4m-6 0-4 4 4 4"/>',
    "bag": '<path d="M5 8h14l1 12H4L5 8zm4 1V7a3 3 0 0 1 6 0v2"/>',
    "account": '<circle cx="12" cy="8" r="3.25"/><path d="M5 20v-1a5 5 0 0 1 5-5h4a5 5 0 0 1 5 5v1"/>',
}

SVG = '<svg class="shop-icon" width="20" height="20" viewBox="0 0 24 24" aria-hidden="true" focusable="false" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{}</svg>'


def icon(name):
    return SVG.format(ICONS[name])


def liquid_icons():
    cases = ''.join(f"{{% when '{name}' %}}{paths}\n" for name, paths in ICONS.items())
    return SVG.format('{% case name %}\n' + cases + '{% endcase %}') + '\n'


def theme_zip(slug):
    return f"solidmint-{slug}.zip"
