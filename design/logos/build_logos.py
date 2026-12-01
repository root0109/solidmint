#!/usr/bin/env python3
"""Original Solidmint logo concepts. The art hints at layered, sliced, built-up forms but never says or shows
how the pieces are made. Writes SVG lockups, marks and gallery.html into this folder.
Run: python3 design/logos/build_logos.py"""
import pathlib, html, math
OUT = pathlib.Path(__file__).parent
MINT, MINT_L, INK, SAFFRON, VIOLET = '#14a37f', '#7fe0c0', '#1d1a3a', '#ffcb3d', '#5b3df5'
FONT = "'Avenir Next','Segoe UI','Helvetica Neue',Arial,system-ui,sans-serif"

def lines(name, step=10, h=2.6, start=6):
    """Horizontal gaps across a mark: the layer lines of a form built up in slices."""
    gaps = ''.join(f'<rect x="0" y="{start + k * step}" width="100" height="{h}" fill="#000"/>' for k in range(10))
    return f'<defs><mask id="m-{name}"><rect width="100" height="100" fill="#fff"/>{gaps}</mask></defs>'

def hexagon(cx, cy, r):
    return ' '.join(f'{cx + r * math.cos(math.radians(30 + 60 * k)):.1f},{cy + r * math.sin(math.radians(30 + 60 * k)):.1f}' for k in range(6))

S_PATH = 'M72 27C60 12 28 14 28 33c0 20 44 13 44 34 0 19-33 22-46 6'
honey = ''.join(f'<polygon points="{hexagon(cx, cy, 13.5)}" fill="none" stroke="{MINT_L}" stroke-width="3" stroke-linejoin="round"/>' for cx, cy in [(50,50),(25.8,50),(74.2,50),(37.9,29),(62.1,29),(37.9,71),(62.1,71)])
bars = lambda rows, h=14, gap=4.5: ''.join(f'<rect x="{x}" y="{8 + i * (h + gap)}" width="{w}" height="{h}" rx="{h / 2}" fill="{c}"/>' for i, (x, w, c) in enumerate(rows))

# name, mark (100x100), wordmark parts, weight, tracking, editions
C = [
 ('layered-gem', lines('layered-gem') + f'<g mask="url(#m-layered-gem)"><polygon points="50,5 11,27 11,73 50,95" fill="{MINT}"/><polygon points="50,5 89,27 89,73 50,95" fill="{MINT_L}"/></g>',
  [('solid', None), ('mint', MINT)], 700, -1, 'Gridline, Atlas'),
 ('slice-s', f'<rect x="4" y="4" width="92" height="92" rx="22" fill="{INK}"/>' + lines('slice-s', 14, 2, 12) + f'<g mask="url(#m-slice-s)"><path d="M26 22h50v16H40v6h36v34H26V62h36v-6H26z" fill="{MINT_L}"/></g>',
  [('solid', None), ('mint', MINT)], 800, -1.5, 'Blockparty, Gridline'),
 ('stack-cube', lines('stack-cube', 8, 2.2, 10) + f'<g mask="url(#m-stack-cube)"><polygon points="50,6 90,28 50,50 10,28" fill="{MINT_L}"/><polygon points="10,28 50,50 50,94 10,72" fill="{MINT}"/><polygon points="90,28 50,50 50,94 90,72" fill="{INK}"/></g>',
  [('solid', None), ('mint', MINT)], 700, -.5, 'Gather, Market'),
 ('contour', f'<rect x="4" y="4" width="92" height="92" rx="26" fill="{INK}"/><rect x="16" y="16" width="68" height="68" rx="18" fill="none" stroke="{MINT}" stroke-width="3.5"/><rect x="27" y="27" width="46" height="46" rx="12" fill="none" stroke="{MINT_L}" stroke-width="3.5"/><rect x="38" y="38" width="24" height="24" rx="7" fill="{SAFFRON}"/>',
  [('Solidmint', None)], 700, 0, 'Market, Bazaar'),
 ('infill', f'<rect x="4" y="4" width="92" height="92" rx="24" fill="{INK}"/>{honey}',
  [('solid', None), ('mint', MINT)], 800, -1, 'Switchyard, Exchange'),
 ('toolpath', f'<path d="{S_PATH}" fill="none" stroke="{INK}" stroke-width="20" stroke-linecap="round"/><path d="{S_PATH}" fill="none" stroke="{MINT_L}" stroke-width="6" stroke-linecap="round"/><circle cx="26" cy="73" r="4" fill="{SAFFRON}"/>',
  [('solidmint', None)], 500, -.5, 'Atlas, Exchange'),
 ('vase', lines('vase', 9, 2.3, 9) + f'<path mask="url(#m-vase)" d="M38 6h24c-2 18 20 28 20 52 0 22-14 36-32 36S18 80 18 58C18 34 40 24 38 6Z" fill="{MINT}"/>',
  [('solid', None), ('mint', MINT)], 600, -.5, 'Gather, Bazaar'),
 ('arch-layers', lines('arch-layers', 9, 2.4, 9) + f'<path mask="url(#m-arch-layers)" d="M14 94V48a36 36 0 0 1 72 0v46z" fill="{INK}"/><path d="M32 94V52a18 18 0 0 1 36 0v42z" fill="{MINT}"/><circle cx="50" cy="6" r="4.5" fill="{SAFFRON}"/>',
  [('solid', None), ('mint', MINT)], 700, 0, 'Bazaar, Market'),
 ('terrace', bars([(41,18,SAFFRON),(29,42,MINT_L),(17,66,MINT),(5,90,INK)], 16, 6),
  [('solid', None), ('mint', MINT)], 800, -1, 'Gridline, Blockparty'),
 ('wave', f'<path d="M8 26C26 8 38 44 56 26S82 14 92 26" fill="none" stroke="{MINT_L}" stroke-width="11" stroke-linecap="round"/><path d="M8 52C26 34 38 70 56 52S82 40 92 52" fill="none" stroke="{MINT}" stroke-width="11" stroke-linecap="round"/><path d="M8 78C26 60 38 96 56 78S82 66 92 78" fill="none" stroke="{INK}" stroke-width="11" stroke-linecap="round"/>',
  [('solidmint', None)], 500, -.5, 'Atlas, Gather'),
 ('sliced-orb', ''.join(f'<clipPath id="o{k}"><rect x="0" y="{6 + k * 15.5}" width="100" height="{13.5 - k * 1.1:.1f}"/></clipPath><circle cx="50" cy="50" r="44" fill="{[MINT_L, MINT_L, MINT, MINT, INK, INK][k]}" clip-path="url(#o{k})"/>' for k in range(6)),
  [('Solid', None), ('mint', MINT)], 800, -1, 'Blockparty, Exchange'),
 ('stacked-s', bars([(20,60,MINT_L),(20,24,MINT),(20,60,MINT),(56,24,INK),(20,60,INK)], 14, 4.5),
  [('solid', None), ('mint', MINT)], 700, -1, 'Switchyard, Market'),
]

def lockup(mark, parts, weight, track, ink=INK):
    tspans = ''.join(f'<tspan fill="{c or ink}">{t}</tspan>' for t, c in parts)
    body = mark.replace(INK, ink)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 520 140" role="img" aria-label="Solidmint">'
            f'<g transform="translate(20 20)">{body}</g>'
            f'<text x="138" y="88" font-family="{FONT}" font-size="58" font-weight="{weight}" letter-spacing="{track}">{tspans}</text></svg>')

def markonly(mark, ink=INK):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" role="img" aria-label="Solidmint">{mark.replace(INK, ink)}</svg>'

cards = []
for i, (name, mark, parts, weight, track, editions) in enumerate(C, 1):
    n = f'{i:02d}-{name}'
    (OUT / f'{n}-lockup.svg').write_text(lockup(mark, parts, weight, track))
    (OUT / f'{n}-lockup-dark.svg').write_text(lockup(mark, parts, weight, track, ink='#ffffff'))
    (OUT / f'{n}-mark.svg').write_text(markonly(mark))
    cards.append(f'''<article><h2>{i:02d} · {html.escape(name.replace("-", " ").title())}</h2>
<div class="row"><div class="light">{lockup(mark, parts, weight, track)}</div><div class="dark">{lockup(mark, parts, weight, track, ink="#ffffff")}</div></div>
<div class="small"><div class="light">{markonly(mark)}</div><div class="light tiny">{markonly(mark)}</div><div class="dark">{markonly(mark, "#ffffff")}</div><p>Suggested for: <b>{html.escape(editions)}</b></p></div></article>''')
(OUT / 'gallery.html').write_text(f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Solidmint logo concepts v2</title>
<style>body{{margin:0;padding:2rem;font:16px {FONT};background:#f4f4f8;color:{INK}}}h1{{margin:0 0 .3rem}}p.lede{{margin:0 0 2rem;color:#555;max-width:60rem}}
main{{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,34rem),1fr));gap:1.25rem}}article{{background:#fff;border:1px solid #e3e3ec;border-radius:1.2rem;padding:1.1rem}}
h2{{margin:0 0 .7rem;font-size:1rem}}.row{{display:grid;grid-template-columns:1fr 1fr;gap:.6rem}}.light,.dark{{border-radius:.8rem;display:grid;place-items:center;padding:.8rem}}
.light{{background:#fff;border:1px solid #e3e3ec}}.dark{{background:{INK}}}.row svg{{width:100%;height:auto}}.small{{display:flex;align-items:center;gap:.6rem;margin-top:.6rem;flex-wrap:wrap}}
.small svg{{width:64px;height:64px}}.small .tiny svg{{width:24px;height:24px}}.small .light,.small .dark{{padding:.5rem}}.small p{{margin:0 0 0 auto;font-size:.85rem;color:#555}}
@media(max-width:560px){{.row{{grid-template-columns:1fr}}}}</style></head><body><h1>Solidmint logo concepts, round 2</h1><p class="lede">Twelve original directions drawn from layered, sliced and built-up forms. The art hints at a crafted, made-in-layers object without ever saying how it is made. Each shows the lockup on light and dark, plus the mark at app size and favicon size.</p><main>{"".join(cards)}</main></body></html>''')
print(len(C), 'concepts written to', OUT)
