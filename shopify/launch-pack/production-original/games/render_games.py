"""Render orthographic CAD sheets from the actual, exported binary STL geometry."""

from functools import lru_cache
import math
from pathlib import Path

from PIL import Image, ImageColor, ImageDraw, ImageFont

from build_games import ROOT, FAMILIES, PIECES, PANEL, PITCH, cross, read_stl, subtract


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def unit(v):
    length = math.hypot(*v)
    return tuple(x / length for x in v)


@lru_cache(maxsize=36)
def face_data(path):
    return [(face, unit(cross(subtract(face[1], face[0]), subtract(face[2], face[0])))) for face in read_stl(path)]


def camera_axes(camera):
    forwards = unit(camera)
    right = unit(cross((0, 0, 1), forwards))
    up = cross(forwards, right)
    return right, up, forwards


def render_scene(draw, objects, box, camera):
    right, up, forwards = camera_axes(camera)
    light = unit((-0.28, -0.53, .82))
    faces = []
    for path, shift, colour in objects:
        paint = ImageColor.getrgb(colour)
        layer = {'board-panel': 0, 'board-tile': 1}.get(path.stem, 2)
        for face, normal in face_data(path):
            if dot(normal, forwards) <= 0:
                continue
            points = [tuple(point[i] + shift[i] for i in range(3)) for point in face]
            positions = [(dot(p, right), -dot(p, up)) for p in points]
            depth = sum(dot(p, forwards) for p in points) / 3
            shade = .39 + max(0, dot(light, normal)) * .56 + max(0, dot(forwards, normal)) * .10
            colour_depth = tuple(min(255, round(channel * shade)) for channel in paint)
            faces.append(((layer, depth), positions, colour_depth))
    left = min(x for _, points, _ in faces for x, _ in points)
    right = max(x for _, points, _ in faces for x, _ in points)
    top = min(y for _, points, _ in faces for _, y in points)
    bottom = max(y for _, points, _ in faces for _, y in points)
    width, height = box[2] - box[0], box[3] - box[1]
    scale = min(width / (right - left), height / (bottom - top))
    ox = box[0] + width / 2 - (right + left) / 2 * scale
    oy = box[1] + height / 2 - (bottom + top) / 2 * scale
    for _, points, colour in sorted(faces, key=lambda f: f[0]):
        draw.polygon([(round(x * scale + ox), round(y * scale + oy)) for x, y in points], fill=colour)


def font(name, size):
    for root in (Path('C:/Windows/Fonts'), Path('/usr/share/fonts/truetype/dejavu')):
        supplied = root / name
        if supplied.is_file():
            return ImageFont.truetype(str(supplied), size)
    return ImageFont.load_default(size=size)


def scene_for_board(path, key, family):
    _, hero, ivory = family['palette']
    dark_tile = {'baoli-court': '#8e4a39', 'jali-court': '#39736d', 'monsoon-line': '#435e88', 'celestial-survey': '#73613e'}[key]
    top = {'step': 10.6, 'lattice': 10.0, 'ripple': 11.0, 'star': 10.2}[family['board']]
    files = []
    for x in (0, PANEL):
        for y in (0, PANEL):
            files.append((path / 'board-panel.stl', (x, y, 0), '#9b896d'))
    for j in range(8):
        for i in range(8):
            files.append((path / 'board-tile.stl', ((i + .5) * PITCH, (j + .5) * PITCH, top - 2.85),
                          ivory if (i + j) % 2 else dark_tile))
    for row, face, colour in ((0, 1, ivory), (7, -1, hero)):
        for i, role in enumerate(('rook', 'knight', 'bishop', 'queen', 'king', 'bishop', 'knight', 'rook')):
            for j, label in ((row, role), (row + face, 'pawn')):
                files.append((path / f'{label}.stl', ((i + .5) * PITCH, (j + .5) * PITCH, top + 1.6), colour))
    return files


def build_previews():
    out = ROOT / 'previews'
    out.mkdir(parents=True, exist_ok=True)
    for key, family in FAMILIES.items():
        path = ROOT / 'stl' / key
        ink, hero, ivory = family['palette']
        image = Image.new('RGB', (2160, 1580), '#f5f1e9')
        draw = ImageDraw.Draw(image)
        draw.rectangle((0, 0, 2160, 204), fill=ink)
        draw.text((68, 43), family['name'], fill='#fffaee', font=font('georgia.ttf', 64))
        draw.text((73, 132), 'FORM & FIELD  /  ORIGINAL CHESS CAD', fill='#f1ddc1', font=font('arialbd.ttf', 30))
        draw.text((70, 242), family['motif'], fill=ink, font=font('arial.ttf', 38))
        draw.rounded_rectangle((69, 304, 2091, 1053), radius=26, fill='#e8e1d7')
        render_scene(draw, scene_for_board(path, key, family), (92, 334, 2068, 1000), (.66, -1, 1.02))
        draw.text((95, 1003), 'Assembled CAD view · 416 × 416 mm · four quadrants', fill=ink, font=font('arial.ttf', 30))
        for i, role in enumerate(PIECES):
            x = 69 + i * 339
            draw.rounded_rectangle((x, 1091, x + 315, 1447), radius=25, fill='#e8e1d7')
            colour = hero if i % 2 == 0 else '#58616b'
            render_scene(draw, [(path / f'{role}.stl', (0, 0, 0), colour)],
                         (x + 36, 1120, x + 281, 1372), (.20, -1, .32))
            draw.text((x + 157, 1403), role.title(), anchor='mm', fill=ink, font=font('arialbd.ttf', 30))
        draw.text((72, 1503), 'Render from exported meshes  ·  Unprinted design study  ·  Colours are proposals',
                  fill=ink, font=font('arial.ttf', 31))
        image.resize((1440, 1053), Image.Resampling.LANCZOS).save(out / f'{key}.png', optimize=True)
        print(f'{family["name"]}: rendered mesh-based CAD preview')


if __name__ == '__main__':
    build_previews()
