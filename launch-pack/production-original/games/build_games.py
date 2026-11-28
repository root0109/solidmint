"""Build and verify four original Form & Field chess design systems (millimetres)."""

import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import struct


ROOT = Path(__file__).resolve().parent
STL_RECORD = struct.Struct('<12fH')
PITCH = 52.0
PANEL = 4 * PITCH
PIECES = ('king', 'queen', 'bishop', 'knight', 'rook', 'pawn')

# Families specify the foot and body separately. Each piece role has its own head
# construction and proportions. All forms are built here from original sections.
FAMILIES = {
    'baoli-court': {
        'name': 'Baoli Court', 'motif': 'Stratified octagonal terraces and squared crown lines',
        'heights': (96, 88, 78, 72, 62, 53), 'diameters': (41, 39, 36, 37, 37, 31),
        'sides': 8, 'flutes': 0, 'amplitude': 0, 'twist': 0, 'follows': .84,
        'foot': [(0, .95), (.023, 1), (.057, 1), (.062, .86), (.114, .86), (.119, .72), (.167, .72), (.171, .59)],
        'shaft': [(.26, .45), (.30, .45), (.32, .36), (.52, .36), (.54, .48), (.58, .48)],
        'head': 'terrace', 'board': 'step', 'palette': ('#181f27', '#d67a54', '#ebdfc5'),
    },
    'jali-court': {
        'name': 'Jali Court', 'motif': 'Twisted radial ribs, lattice-inspired rhythm and arched silhouettes',
        'heights': (98, 90, 80, 73, 64, 55), 'diameters': (40, 38, 35, 37, 36, 31),
        'sides': 0, 'flutes': 10, 'amplitude': .11, 'twist': 1.25, 'follows': 1.06,
        'foot': [(0, .91), (.02, .98), (.044, 1), (.075, .96), (.106, .80), (.143, .74), (.178, .62)],
        'shaft': [(.24, .47), (.31, .39), (.39, .34), (.48, .38), (.54, .46), (.58, .51)],
        'head': 'rib', 'board': 'lattice', 'palette': ('#212a30', '#4c8c7f', '#eaddba'),
    },
    'monsoon-line': {
        'name': 'Monsoon Line', 'motif': 'Asymmetric flowing shoulders and rounded silhouettes',
        'heights': (95, 86, 76, 74, 60, 52), 'diameters': (41, 39, 35, 37, 36, 31),
        'sides': 0, 'flutes': 3, 'amplitude': .045, 'twist': 1.1, 'follows': 1.07,
        'foot': [(0, .91), (.026, .99), (.057, 1), (.098, .93), (.137, .79), (.19, .60)],
        'shaft': [(.25, .44), (.31, .36), (.43, .31), (.50, .35), (.55, .42), (.58, .49)],
        'head': 'flow', 'board': 'ripple', 'palette': ('#1b2734', '#648bb9', '#eaded2'),
    },
    'celestial-survey': {
        'name': 'Celestial Survey', 'motif': 'Alternating faceted collars, observatory angles and star borders',
        'heights': (101, 90, 79, 75, 64, 55), 'diameters': (41, 38, 36, 37, 37, 31),
        'sides': 6, 'flutes': 0, 'amplitude': 0, 'twist': 1.02, 'follows': .91,
        'foot': [(0, .90), (.038, 1), (.084, .96), (.097, .87), (.106, .88), (.175, .61)],
        'shaft': [(.24, .44), (.30, .50), (.36, .39), (.47, .37), (.53, .51), (.58, .50)],
        'head': 'angle', 'board': 'star', 'palette': ('#282341', '#bda25d', '#f0e4d7'),
    },
}

OFFER_TEXT = {
    'baoli-court': 'Architectural chess set with a stepped octagonal language and a terraced tile border.',
    'jali-court': 'Architectural chess set with twisting radial ribs and a geometric tile border.',
    'monsoon-line': 'Sculptural chess set with leaning shoulders, smooth elliptical pieces and a rippled tile border.',
    'celestial-survey': 'Faceted chess set with angular shoulders, radial crowns and a star-pattern tile border.',
}

# Tuples: height fraction, radial scale. The knight adds a leaning oval silhouette;
# the king, queen and rook vary crown heights around the perimeter.
HEADS = {
    'king': [(.61, .60), (.659, .57), (.7, .39), (.747, .43), (.792, .46), (.825, .49), (.858, .56), (.896, .49), (.925, .36), (.975, .37)],
    'queen': [(.604, .45), (.66, .38), (.72, .40), (.773, .54), (.82, .63), (.856, .57), (.890, .60), (.929, .62), (.972, .60)],
    'bishop': [(.613, .48), (.678, .47), (.733, .55), (.786, .58), (.849, .52), (.90, .35), (.947, .22), (.988, .11), (1, .06)],
    'knight': [(.612, .51), (.665, .54), (.716, .56), (.765, .61), (.815, .59), (.858, .54), (.909, .44), (.958, .34), (.994, .14), (1, .08)],
    'rook': [(.618, .60), (.704, .60), (.790, .61), (.827, .73), (.867, .73), (.897, .62), (.924, .62), (.967, .61)],
    'pawn': [(.626, .45), (.68, .41), (.721, .44), (.759, .56), (.815, .63), (.876, .62), (.929, .53), (.974, .34), (1, .10)],
}


def add_ring(mesh, outer, inner):
    for i in range(len(outer)):
        j = (i + 1) % len(outer)
        mesh.extend(((outer[i], outer[j], inner[j]), (outer[i], inner[j], inner[i])))


def cap(mesh, ring, centre, reverse=False):
    for i in range(len(ring)):
        face = (ring[i], ring[(i + 1) % len(ring)], centre)
        mesh.append(face[::-1] if reverse else face)


def polygon_radius(theta, sides):
    if not sides:
        return 1
    half_sector = math.pi / sides
    angle = (theta + half_sector) % (2 * half_sector) - half_sector
    return math.cos(half_sector) / math.cos(angle)


def crown_modulation(role, theta, layers, count):
    if role not in {'king', 'queen', 'rook'} or layers < count - 3:
        return 0
    teeth = {'king': 4, 'queen': 7, 'rook': 5}[role]
    amplitude = {'king': .025, 'queen': .028, 'rook': .033}[role]
    shape = (1 + math.cos(theta * teeth)) / 2
    return amplitude * shape ** (1 if role == 'queen' else .37) * ((layers - count + 4) / 3)


def piece_mesh(role, family):
    role_index = PIECES.index(role)
    height = family['heights'][role_index]
    radius = family['diameters'][role_index] / 2
    profile = family['foot'] + family['shaft'] + HEADS[role]
    segments = 96
    radii = []
    for number, (t, r) in enumerate(profile):
        ring = []
        for i in range(segments):
            theta = 2 * math.pi * i / segments
            twist = family['twist'] * t * max(0, (t - .1))
            faceted = polygon_radius(theta - twist, family['sides'])
            collar = .62 + .38 * math.sin(math.pi * t) ** 2 if .22 < t < .66 else 1
            flute = 1 - family['amplitude'] * (.5 + .5 * math.cos(family['flutes'] * (theta - twist))) * collar
            radius_at_angle = radius * r * faceted * flute
            span_y = 1
            shift_x = 0
            above_foot = max(0, (t - .18) / .82)
            if family['head'] == 'flow':
                span_y = 1 - .25 * above_foot * above_foot
                shift_x = .14 * radius * above_foot * math.sin(t * math.pi * 1.35)
            elif family['head'] == 'angle' and t > .15:
                shift_x = radius * .11 * math.sin(t * math.pi * 2) * above_foot
            if role == 'knight':
                progress = max(0, (t - .57) / .43)
                span_y *= 1 - .52 * progress
                shift_x += radius * family['follows'] * (.49 * math.sin(math.pi * progress) + .31 * progress)
                radius_at_angle *= 1 + .28 * progress * max(0, math.cos(theta)) ** 3
            angled = .014 * max(0, (t - .72) / .28) * math.sin(theta + .35) if role == 'bishop' else 0
            crest = crown_modulation(role, theta, number, len(profile))
            ring.append((radius_at_angle * math.cos(theta) + shift_x,
                         radius_at_angle * math.sin(theta) * span_y,
                         height * (t + crest + angled)))
        radii.append(ring)
    mesh = []
    for lower, upper in zip(radii, radii[1:]):
        add_ring(mesh, lower, upper)
    top = tuple(sum(v[i] for v in radii[-1]) / segments for i in range(3))
    cap(mesh, radii[-1], top)
    # Optional adhesive-backed captive ballast may be trialled in this shallow, open
    # underside recess. No loose ballast hardware or insert is part of the design.
    outer = radii[0]
    entrance = [(radius * .48 * math.cos(2 * math.pi * i / segments),
                 radius * .48 * math.sin(2 * math.pi * i / segments), 0) for i in range(segments)]
    depth = [(x * .91, y * .91, 2.4) for x, y, _ in entrance]
    for outside, inside in ((outer, entrance), (entrance, depth)):
        add_ring(mesh, inside, outside)
    cap(mesh, depth, (0, 0, 2.4), reverse=True)
    return mesh


def rectangle(cx, cy, width, depth, z):
    return [(cx - width / 2, cy - depth / 2, z), (cx + width / 2, cy - depth / 2, z),
            (cx + width / 2, cy + depth / 2, z), (cx - width / 2, cy + depth / 2, z)]


def flat_surface(mesh, ring, downward=False):
    if downward:
        ring = ring[::-1]
    mesh.extend(((ring[0], ring[1], ring[2]), (ring[0], ring[2], ring[3])))


def board_panel(board):
    top_z = {'step': 10.6, 'lattice': 10.0, 'ripple': 11.0, 'star': 10.2}[board]
    mesh = []
    for i in range(4):
        for j in range(4):
            cx, cy = (i + .5) * PITCH, (j + .5) * PITCH
            top = rectangle(cx, cy, PITCH, PITCH, top_z)
            top_well = rectangle(cx, cy, 49.2, 49.2, top_z)
            top_floor = rectangle(cx, cy, 48.3, 48.3, top_z - 2.85)
            add_ring(mesh, top, top_well)
            add_ring(mesh, top_well, top_floor)
            flat_surface(mesh, top_floor)
            bottom = rectangle(cx, cy, PITCH, PITCH, 0)
            if i in (0, 3) and j in (0, 3):
                foot_shoulder = rectangle(cx, cy, 28, 28, 0)
                foot_pad = rectangle(cx, cy, 23, 23, -3.2)
                add_ring(mesh, foot_shoulder, bottom)
                add_ring(mesh, foot_pad, foot_shoulder)
                flat_surface(mesh, foot_pad, downward=True)
            elif (i, j) in {(0, 1), (3, 1), (1, 0), (1, 3)}:
                dock_x = {0: 12, 3: PANEL - 12}.get(i, cx) if j == 1 else cx
                dock_y = {0: 12, 3: PANEL - 12}.get(j, cy) if i == 1 else cy
                dock_open = rectangle(dock_x, dock_y, 10.8, 10.8, 0)
                dock_floor = rectangle(dock_x, dock_y, 10.6, 10.6, 3.05)
                add_ring(mesh, dock_open, bottom)
                add_ring(mesh, dock_floor, dock_open)
                flat_surface(mesh, dock_floor, downward=True)
            else:
                flat_surface(mesh, bottom, downward=True)
            for side, on_edge in enumerate([j == 0, i == 3, j == 3, i == 0]):
                if on_edge:
                    next_side = (side + 1) % 4
                    mesh.extend(((bottom[side], bottom[next_side], top[next_side]),
                                 (bottom[side], top[next_side], top[side])))
    return mesh


def square_ring(half, z, relief=None):
    ring = []
    for i in range(64):
        angle = 2 * math.pi * (i / 64 + 1 / 8)
        ux, uy = math.cos(angle), math.sin(angle)
        factor = half / max(abs(ux), abs(uy))
        ring.append((factor * ux, factor * uy, z + (relief(angle) if relief else 0)))
    return ring


def board_tile(board):
    shape = {
        'step': [(24.7, 4.45, 0, 0), (23.7, 4.45, 0, 0), (23.0, 4.16, 0, 0), (22.1, 4.45, 0, 0)],
        'lattice': [(24.7, 4.45, 0, 0), (23.3, 4.45, .22, 16), (22.2, 4.45, -.20, 16)],
        'ripple': [(24.7, 4.45, 0, 0), (23.8, 4.45, .15, 4), (22.5, 4.29, .23, 4), (21.4, 4.45, .10, 4)],
        'star': [(24.7, 4.45, 0, 0), (23.6, 4.45, .20, 8), (22.4, 4.28, -.24, 8), (21.6, 4.45, .14, 8)],
    }[board]
    profile = [(23.58, 0, 0, 0), (23.62, 2.95, 0, 0), (25.15, 3.60, 0, 0), (25.15, 3.95, 0, 0)] + shape + [(20, 4.45, 0, 0)]
    rings = [square_ring(half, z, lambda a, amp=amp, freq=freq: amp * math.cos(a * freq))
             for half, z, amp, freq in profile]
    mesh = []
    for lower, upper in zip(rings, rings[1:]):
        add_ring(mesh, lower, upper)
    cap(mesh, rings[0], (0, 0, 0), reverse=True)
    cap(mesh, rings[-1], (0, 0, 4.45))
    return mesh


def splice_bridge():
    # Two locating studs enter opposing quadrant docks from below. The bar has a
    # larger bearing face than the studs and sits above the foot plane.
    mesh = []
    segments = [(-17.8, -6.2), (-6.2, 6.2), (6.2, 17.8)]
    for k, (left, right) in enumerate(segments):
        cx = (left + right) / 2
        size = right - left
        bottom = rectangle(cx, 0, size, 11.6, 0)
        top = rectangle(cx, 0, size, 11.6, 2.55)
        flat_surface(mesh, bottom, downward=True)
        if k != 1:
            shoulder = rectangle(cx, 0, 10.25, 10.25, 2.55)
            tips = rectangle(cx, 0, 10.08, 10.08, 5.32)
            add_ring(mesh, top, shoulder)
            add_ring(mesh, shoulder, tips)
            flat_surface(mesh, tips)
        else:
            flat_surface(mesh, top)
        for side in (0, 1, 2, 3):
            if (side == 1 and k != 2) or (side == 3 and k != 0):
                continue
            nxt = (side + 1) % 4
            mesh.extend(((bottom[side], bottom[nxt], top[nxt]), (bottom[side], top[nxt], top[side])))
    return mesh


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def subtract(a, b):
    return tuple(a[i] - b[i] for i in range(3))


def export_stl(path, mesh):
    header = f'FORM & FIELD ORIGINAL CAD {path.stem} (mm)'.encode('ascii')
    with path.open('wb') as file:
        file.write(header.ljust(80, b'\0') + struct.pack('<I', len(mesh)))
        for a, b, c in mesh:
            normal = cross(subtract(b, a), subtract(c, a))
            norm = math.hypot(*normal)
            file.write(STL_RECORD.pack(*(v / norm for v in normal), *a, *b, *c, 0))


def read_stl(path):
    data = path.read_bytes()
    count = struct.unpack_from('<I', data, 80)[0]
    if len(data) != 84 + count * STL_RECORD.size:
        raise ValueError(f'Truncated STL: {path}')
    return [tuple(tuple(row[k:k + 3]) for k in (3, 6, 9)) for row in STL_RECORD.iter_unpack(data[84:])]


def verify_stl(path):
    mesh = read_stl(path)
    edges, directions = Counter(), Counter()
    volume_terms = []
    vertices = set()
    for a, b, c in mesh:
        if not all(math.isfinite(v) for point in (a, b, c) for v in point):
            raise ValueError(f'Nonfinite coordinate: {path}')
        if math.hypot(*cross(subtract(b, a), subtract(c, a))) <= 1e-8:
            raise ValueError(f'Degenerate triangle: {path}')
        for left, right in ((a, b), (b, c), (c, a)):
            key = tuple(sorted((left, right)))
            edges[key] += 1
            directions[key] += 1 if left < right else -1
        vertices.update((a, b, c))
        volume_terms.append(sum(a[i] * cross(b, c)[i] for i in range(3)) / 6)
    nonmanifold = sum(n != 2 for n in edges.values())
    same_direction = sum(bool(n) for n in directions.values())
    volume = math.fsum(volume_terms)
    if nonmanifold or same_direction or volume <= 0:
        raise ValueError(f'{path}: {nonmanifold} unpaired edges, {same_direction} direction defects, {volume=} mm³')
    neighbours = {vertex: set() for vertex in vertices}
    for a, b in edges:
        neighbours[a].add(b)
        neighbours[b].add(a)
    frontier = [next(iter(vertices))]
    visited = set(frontier)
    while frontier:
        for v in neighbours[frontier.pop()] - visited:
            frontier.append(v)
            visited.add(v)
    if visited != vertices:
        raise ValueError(f'Disconnected surfaces: {path}')
    ratios = [[v[i] for v in vertices] for i in range(3)]
    bounds = [max(axis) - min(axis) for axis in ratios]
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    geom = hashlib.sha256(b''.join(struct.pack('<3f', *v) for v in sorted(vertices))).hexdigest()
    return {'path': path.relative_to(ROOT).as_posix(), 'triangles': len(mesh), 'vertices': len(vertices),
            'dimensions_mm': [round(v, 5) for v in bounds], 'volume_mm3': round(volume, 4),
            'components': 1, 'unpaired_edges': nonmanifold, 'direction_defects': same_direction,
            'sha256': digest, 'vertex_fingerprint': geom}


def build():
    records = []
    for key, family in FAMILIES.items():
        output = ROOT / 'stl' / key
        output.mkdir(parents=True, exist_ok=True)
        parts = {role: piece_mesh(role, family) for role in PIECES}
        parts.update({'board-panel': board_panel(family['board']), 'board-tile': board_tile(family['board'])})
        for name, mesh in parts.items():
            path = output / f'{name}.stl'
            export_stl(path, mesh)
            record = verify_stl(path)
            record.update({'family': key, 'part': name})
            if name in PIECES:
                radial_extent = max(math.hypot(v[0], v[1]) for face in read_stl(path) for v in face)
                if radial_extent > PITCH / 2 - .5:
                    raise ValueError(f'Rotated piece extends past its square clearance: {path}')
                record['minimum_rotated_edge_clearance_mm'] = round(PITCH / 2 - radial_extent, 5)
            records.append(record)
    path = ROOT / 'stl' / 'shared-quadrant-bridge.stl'
    export_stl(path, splice_bridge())
    records.append(verify_stl(path) | {'family': 'shared', 'part': 'quadrant-bridge'})
    if len({part['vertex_fingerprint'] for part in records}) != len(records):
        raise ValueError('A geometry is unexpectedly duplicated')
    manifest = {
        'provenance': 'Original independent procedural designs created for the Form & Field working brand. Uses no downloaded models, traces, logos or branded visual assets. Standard chess movement and 8 × 8 grid are conventional. Local hashes do not establish global uniqueness or legal clearance.',
        'units': 'mm', 'stage': 'Unprinted CAD prototypes. Print fit, durability, price, classification and any certification are pending.',
        'families': {key: {'name': family['name'], 'design': family['motif'], 'cad_preview': f'previews/{key}.png'}
                     for key, family in FAMILIES.items()},
        'distinct_collections': 4, 'piece_role_designs': 24, 'geometry_files': len(records),
        'assembly': {'square_pitch_mm': PITCH, 'panels': 4, 'tiles': 64, 'bridges': 4,
                     'example_finish_split': '32 tiles per contrasting colour and six distinct role models per side; physical piece quantities follow standard chess',
                     'note': 'Each quadrant is 208 × 208 mm. Repeat four panels in the same rotation. Insert four bridges from below while assembling the seams. Print and evaluate two adjacent panels and one tile/bridge before a full board.'},
        'checks': 'All exported binary coordinates scanned. Finite, nondegenerate triangles, directed edge pairing, one connected component, positive signed volume, measured extents and unique local vertex fingerprints checked. No self-intersection, slicing or physical certification test.',
        'meshes': records,
    }
    (ROOT / 'games-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    offers = [
        {'id': f'FF-CHS-{index:03}', 'handle': key, 'title': f'{family["name"]} Chess Set',
         'department_id': 'toys-games', 'description': OFFER_TEXT[key],
         'format': '32-piece coordinated chess set and modular 416 × 416 mm board',
         'stl_directory': f'stl/{key}', 'shared_bridge': 'stl/shared-quadrant-bridge.stl',
         'image': f'previews/{key}.png', 'image_type': 'Exact assembled CAD render, original geometry, not photographed or manufactured',
         'price_inr': None, 'material_grade': None, 'stock': 0, 'published': False,
         'status': 'ORIGINAL_CAD_EXPORTED_AWAITING_SAMPLE_AND_RELEASE_REVIEW',
         'release_requirements': ['Verify exact classification and applicable toy requirements',
                                  'Complete slicer trial and fit, balance, wear and transit tests',
                                  'Confirm lead time, costs, finishes and actual photographs',
                                  'Own-brand design clearance and signed release approval']}
        for index, (key, family) in enumerate(FAMILIES.items(), start=1)
    ]
    (ROOT / 'games-catalog.json').write_text(json.dumps(offers, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Built and checked {len(records)} mesh files.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    build()
