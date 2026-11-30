"""Build a small, optional set of tone overrides for each Solidmint edition."""

from colorsys import hls_to_rgb, rgb_to_hls
import re

PROFILES = {
    'ocean': (212, 192),
    'forest': (147, 82),
    'plum': (285, 324),
    'terracotta': (17, 38),
    'retail-blue': (216, 48),
}
RETAIL_BLUE = ('#f3f7ff', '#10254a', '#1b58bf', '#205fc5', '#ffe033')
COLOR_TOKENS = re.compile(
    r'''/\*.*?\*/|url\([^)]*\)|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*'|'''
    r'(?P<color>#(?:[\da-f]{8}|[\da-f]{6}|[\da-f]{4}|[\da-f]{3}))(?![\w-])(?=[^{}]*[;}])',
    re.IGNORECASE | re.DOTALL,
)


def full_hex(color):
    digits = color.lower().removeprefix('#')
    return ''.join(c * 2 for c in digits) if len(digits) in (3, 4) else digits


def rgb(color):
    digits = full_hex(color)
    return tuple(int(digits[i:i + 2], 16) / 255 for i in (0, 2, 4))


def luminance(values):
    linear = ((v / 12.92) if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in values)
    return sum(component * weight for component, weight in zip(linear, (.2126, .7152, .0722)))


def recolor(color, palette, profile):
    """Preserve lightness contrast while re-tinting the edition's coloured surfaces."""
    values = rgb(color)
    hue, _, saturation = rgb_to_hls(*values)
    if max(values) - min(values) < .018:
        return '#' + full_hex(color)

    main, accent = PROFILES[profile]
    anchors = [(rgb_to_hls(*rgb(palette[index]))[0], target) for index, target in (
        (2, main), (3, main), (4, accent),
    )]

    def distance(anchor):
        return abs((hue - anchor[0] + .5) % 1 - .5)

    anchor, target = min(anchors, key=distance)
    offset = ((hue - anchor + .5) % 1 - .5) * 360
    next_hue = ((target + max(-19, min(19, offset / 2))) % 360) / 360
    target_luminance = luminance(values)
    saturation = min(saturation, .52 if target_luminance >= .4 else .68)
    low, high = 0.0, 1.0
    for _ in range(22):
        middle = (low + high) / 2
        if luminance(hls_to_rgb(next_hue, middle, saturation)) < target_luminance:
            low = middle
        else:
            high = middle
    output = hls_to_rgb(next_hue, (low + high) / 2, saturation)
    return '#' + ''.join(f'{round(channel * 255):02x}' for channel in output) + full_hex(color)[6:]


def substitute_colors(source, colors, required_keys):
    """Replace chromatic declaration values with original-value fallbacks."""
    def replace(match):
        color = match['color']
        if not color:
            return match[0]
        key = full_hex(color)
        if key not in required_keys and max(rgb(color)) - min(rgb(color)) < .018:
            return color
        colors[key] = color
        return f'var(--solidmint-tone-{key},{color})'

    return COLOR_TOKENS.sub(replace, source)


def palette_assets(entries, edition_palette, edition):
    colors = {}
    required_keys = {full_hex(color) for color in edition_palette[:5]} if edition == 'gridline' else set()
    for path in sorted(entries):
        if path.endswith('.css'):
            entries[path] = substitute_colors(entries[path].decode('utf-8'), colors, required_keys).encode('utf-8')

    swatches = {}
    for profile in PROFILES:
        if profile == 'retail-blue' and edition != 'gridline':
            continue
        base_overrides = dict(zip(map(full_hex, edition_palette[:5]), RETAIL_BLUE)) if profile == 'retail-blue' else {}
        resolved = {key: base_overrides[key] if key in base_overrides else recolor(value, edition_palette, profile)
                    for key, value in colors.items()}
        rules = ''.join(f'--solidmint-tone-{key}:{resolved[key]};' for key in sorted(resolved))
        entries[f'assets/palettes/{profile}.css'] = f':root{{{rules}}}\n'.encode('utf-8')
        swatches[profile] = [resolved.get(full_hex(color), color) for color in edition_palette[:5]]
    return swatches
