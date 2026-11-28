"""Original tapered chess display piece. Use --render after checking the STL."""
import argparse
import hashlib
import importlib.util
import json
import struct
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
PACK = HERE.parents[1]
CODE = 'FF-DE-GAM-001'
PROFILE = np.array([
    (0, 19.0), (1.5, 19.8), (3, 19.8), (4.4, 17.7), (6.1, 17.7),
    (7.6, 16.6), (10, 16.6), (13, 14.8), (16, 13.1), (20, 11.2),
    (27, 9.5), (37, 8.6), (43, 9.1), (47, 10.3), (50.5, 13.0),
    (53, 14.1), (55, 13.3), (57, 10.1), (59.5, 10.1), (61, 11.0),
    (63, 12.6), (67, 13.8), (71, 14.1), (74.0, 13.1), (76, 10.0),
    (77.6, 6.1), (79, 4.6), (80, 3.7), (81.5, 3.1), (82, 2.0),
])

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def chamfer_band(z, low, high, taper=2):
    return np.clip(np.minimum((z-low)/taper,(high-z)/taper),0,1)

def geometry():
    """The exterior is a single positive radius for every angle and elevation."""
    z = np.unique(np.round(np.r_[np.linspace(0,82,411),PROFILE[:,0]], 5))
    theta = 2*np.pi*np.arange(216)/216
    angle, elevation = np.meshgrid(theta,z)
    radius = np.interp(elevation, PROFILE[:,0], PROFILE[:,1])
    radius += .9*chamfer_band(elevation,7,13) * (.5 + .5*np.cos(24*angle))**3
    radius += .85*chamfer_band(elevation,16,46) * (.5 + .5*np.cos(18*angle-.25*elevation))**2
    radius += .65*chamfer_band(elevation,20,43) * (.5 + .5*np.cos(18*angle+.25*elevation))**5
    radius += 1.25*chamfer_band(elevation,60,77,4) * (.5 + .5*np.cos(9*angle))**4
    for height in (5.1, 14.1, 47.5, 53.6, 58.8):
        radius += .48*np.maximum(0,1-np.abs(elevation-height)/.62)
    vertices = np.column_stack(((radius*np.cos(angle)).ravel(),(radius*np.sin(angle)).ravel(),elevation.ravel()))
    rings, sides = radius.shape
    a = np.arange((rings-1)*sides).reshape(rings-1,sides)
    b = np.roll(a,-1,axis=1)
    bottom = np.arange(sides)
    top = bottom+(rings-1)*sides
    first = len(vertices)
    vertices = np.vstack((vertices, [0,0,0],[0,0,82]))
    faces = np.vstack((
        np.column_stack((a.ravel(),b.ravel(),(a+sides).ravel())),
        np.column_stack((b.ravel(),(b+sides).ravel(),(a+sides).ravel())),
        np.column_stack((np.full(sides,first),np.roll(bottom,-1),bottom)),
        np.column_stack((np.full(sides,first+1),top,np.roll(top,-1)))
    ))
    return vertices, faces

def export():
    helper = PACK/'production/generate.py'
    spec = importlib.util.spec_from_file_location('mesh_helper', helper)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    vertices, faces = geometry()
    faces, check = module.validate(vertices, faces)
    if not check['passed']:
        raise RuntimeError(check)
    stl = HERE/'stl'/f'{CODE}.stl'
    module.save_stl(stl, vertices, faces)
    actual = stl_triangles(stl)
    welded, indices = np.unique(actual.reshape(-1,3),axis=0,return_inverse=True)
    _, serialized = module.validate(welded,indices.reshape(-1,3))
    if not serialized['passed']:
        raise RuntimeError(serialized)
    file = HERE/'manifest.json'
    document = json.loads(file.read_text(encoding='utf-8'))
    data = {
        'id':CODE, 'name':'Jaali Crown chess king', 'source':'crown.py',
        'source_sha256':digest(Path(__file__)), 'stl':f'stl/{CODE}.stl',
        'stl_sha256':digest(stl), 'preview':f'previews/{CODE}.png',
        'serialized_checks':serialized,
        'construction':'One solid with a flat base, continuous crossed flutes, bead turns and nine crown ribs.',
        'print_tested':False, 'approved_for_sale':False
    }
    document['designs'] = [item for item in document['designs'] if item['id'] != CODE] + [data]
    file.write_text(json.dumps(document,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(data, ensure_ascii=False))

def stl_triangles(path):
    raw = path.read_bytes()
    count = struct.unpack_from('<I',raw,80)[0]
    format = np.dtype([('normal','<f4',(3,)),('vertices','<f4',(3,3)),('attribute','<u2')])
    if len(raw) != 84+50*count:
        raise ValueError(path)
    return np.frombuffer(raw,dtype=format,offset=84,count=count)['vertices'].astype(float)

def render():
    # Rasterize the saved STL with front-face culling. The body is opaque.
    triangles = stl_triangles(HERE/'stl'/f'{CODE}.stl')
    direction = np.array([.45,1,.28])
    direction /= np.linalg.norm(direction)
    right = np.cross((0,0,1),direction)
    right /= np.linalg.norm(right)
    up = np.cross(direction,right)
    normal = np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0])
    normal /= np.linalg.norm(normal,axis=1)[:,None]
    visible = normal @ direction > 0
    triangles, normal = triangles[visible], normal[visible]
    projected = np.stack((triangles@right, -(triangles@up)),axis=-1)
    low, high = projected.min(axis=(0,1)), projected.max(axis=(0,1))
    scale = 1760/(high-low).max()
    projected = np.rint((projected-(low+high)/2)*scale + [1040,1110]).astype(int)
    light = np.array([-.3,.45,.84])
    shade = np.clip(.22 + .72*np.maximum(0,normal@light) + .08*np.maximum(0,normal@direction),0,1)
    colors = np.clip(np.array([67,39,25])+shade[:,None]*[166,129,82],0,255).astype(int)
    canvas = Image.new('RGB',(2080,2280),'#f0e7d5')
    shadow = Image.new('L',canvas.size)
    ImageDraw.Draw(shadow).ellipse((565,1900,1510,2070),fill=125)
    canvas.paste('#634c39',(0,0),shadow.filter(ImageFilter.GaussianBlur(49)))
    paint = ImageDraw.Draw(canvas)
    for i in np.argsort((triangles@direction).mean(axis=1)):
        paint.polygon([tuple(point) for point in projected[i]],fill=tuple(colors[i]))
    canvas.resize((1040,1140),Image.Resampling.LANCZOS).save(HERE/'previews'/f'{CODE}.png')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--render',action='store_true')
    options = parser.parse_args()
    if options.render:
        render()
    else:
        export()
