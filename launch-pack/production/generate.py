"""Regenerate original parametric meshes and mesh-derived previews from catalog recipes.
Requires Python 3, numpy, Pillow. Outputs are print candidates; slice and print-test.
"""
from pathlib import Path
import json,math,struct,hashlib,csv,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'production'; IMAGES=ROOT/'catalog'/'images'; N=96; Z=24

def build_revolution(diameter,height,profile,texture,category,wall=2.4,base=3.2,scale=1):
    n=N; m=Z; verts=[]; faces=[]
    profile=np.array(profile,dtype=float); zkeys=np.linspace(0,1,len(profile)); theta=np.arange(n)*2*np.pi/n
    freq=texture.get('frequency',12); amp=texture.get('amplitude',0); kind=texture.get('kind','smooth'); twist=texture.get('twist',0); denom=max(profile)+abs(amp)
    def radii(z):
        r=diameter/2*np.interp(z,zkeys,profile)/denom
        if kind!='smooth':
            if 'spiral' in kind: wave=np.cos(freq*theta+z*twist*2*np.pi)
            elif 'scallop' in kind: wave=np.cos(freq*theta)**3
            elif 'facet' in kind: wave=2*np.abs(2*((freq*theta/(2*np.pi))%1)-1)-1
            else: wave=np.cos(freq*theta)
            r=r+(diameter/2)*amp/denom*wave
        return np.maximum(r,wall+26 if category=='decorative-shades' else wall+2)
    def ring(z,r):
        start=len(verts)
        for j in range(n): verts.append((float(r[j]*math.cos(theta[j])),float(r[j]*math.sin(theta[j])),float(z)))
        return start
    def join(a,b,reverse=False):
        for j in range(n):
            k=(j+1)%n
            if not reverse: faces.extend(((a+j,a+k,b+k),(a+j,b+k,b+j)))
            else: faces.extend(((a+j,b+k,a+k),(a+j,b+j,b+k)))
    def cap(a,z,top):
        c=len(verts); verts.append((0,0,float(z)))
        for j in range(n):
            k=(j+1)%n; faces.append((c,a+j,a+k) if top else (c,a+k,a+j))
    outer=[]
    for i in range(m+1):
        f=i/m; outer.append(ring(height*f,radii(f)))
        if i:join(outer[-2],outer[-1])
    if category=='tabletop-sculptures':
        cap(outer[0],0,False);cap(outer[-1],height,True)
    else:
        shade=category=='decorative-shades'; inner=[]
        for i in range(m+1):
            z=(height*i/m if shade else base+(height-base)*i/m); f=z/height
            rr=(25.0+(np.maximum(radii(f)-wall,25.0)-25.0)*min(1.0,z/max(base,1e-6))) if shade else np.maximum(radii(f)-wall,1.0)
            inner.append(ring(z,rr))
            if i:join(inner[-2],inner[-1],True)
        join(outer[-1],inner[-1]);
        if shade: join(inner[0],outer[0])
        else: cap(outer[0],0,False);cap(inner[0],base,True)
    return np.asarray(verts),np.asarray(faces,dtype=np.int32)

def build_tile(width,height,depth,texture,profile):
    # Closed height field: square/rectangular panel with sealed planar back.
    n=48; v=[]; f=[]; typ=texture.get('kind','ribs'); freq=max(2,texture.get('frequency',6)/4); amp=max(1.0,depth-3.2)
    for side in (0,1):
        for j in range(n+1):
            y=(j/n-.5)*height
            for i in range(n+1):
                x=(i/n-.5)*width; u=x/width; w=y/height
                if 'scallop' in typ: q=(math.cos(freq*math.atan2(w,u)+3*math.hypot(u,w)) + 1)/2
                elif 'faceted' in typ: q=(math.cos(freq*math.pi*math.sqrt(u*u+(w+.45)**2))+1)/2
                elif 'spiral' in typ:q=(math.cos(freq*math.pi*(u+.12*math.sin(w*math.pi*2))+w*texture.get('twist',0)*math.pi*2)+1)/2
                else:q=(math.cos(freq*math.pi*(u+.12*math.sin(w*math.pi*2)))+1)/2
                q*=0.65+0.35*np.interp(w+.5,np.linspace(0,1,len(profile)),profile)
                z=(3.2+amp*q) if side else 0
                v.append((x,y,z))
    k=(n+1)**2
    for j in range(n):
        for i in range(n):
            a=j*(n+1)+i;b=a+1;c=a+n+1;d=c+1
            f.extend(((a,d,b),(a,c,d),(a+k,b+k,d+k),(a+k,d+k,c+k)))
    boundary=list(range(n))+[j*(n+1)+n for j in range(n)]+[n*(n+1)+i for i in range(n,0,-1)]+[j*(n+1) for j in range(n,0,-1)]
    for a,b in zip(boundary,boundary[1:]+boundary[:1]):f.extend(((a,b,b+k),(a,b+k,a+k)))
    return np.array(v),np.array(f,dtype=np.int32)

def validate(v,f):
    p=v[f]; cross=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0]); areas=np.linalg.norm(cross,axis=1)/2
    volume=np.einsum('ij,ij->',p[:,0],np.cross(p[:,1],p[:,2]))/6
    if volume<0: f=f[:,[0,2,1]];volume=-volume
    directed=np.concatenate((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]])); ed=np.sort(directed,axis=1); _,inverse,counts=np.unique(ed,axis=0,return_inverse=True,return_counts=True); signs=np.where(directed[:,0]<directed[:,1],1,-1); sums=np.bincount(inverse,weights=signs); orient_errors=int(np.count_nonzero(sums))
    dims=np.ptp(v,axis=0); err=int(np.count_nonzero(counts!=2)); degen=int(np.count_nonzero(areas<1e-8))
    return f,dict(dimensions_mm=[round(float(x),3) for x in dims],volume_mm3=round(float(volume),2),mass_g_at_1_24=round(float(volume)*1.24/1000,2),faces=len(f),nonmanifold_edges=err,inconsistent_oriented_edges=orient_errors,degenerate_faces=degen,positive_signed_volume=bool(volume>0),within_245mm=bool(max(dims)<=245.001),self_intersection_checked=False,passed=bool(not err and not orient_errors and not degen and volume>0 and max(dims)<=245.001))

def save_stl(path,v,f):
    path.parent.mkdir(parents=True,exist_ok=True); tri=v[f].astype('<f4'); normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); length=np.linalg.norm(normal,axis=1);normal/=np.maximum(length[:,None],1e-30)
    rec=np.empty(len(f),dtype=np.dtype([('n','<f4',(3,)),('p','<f4',(3,3)),('attr','<u2')]));rec['n']=normal;rec['p']=tri;rec['attr']=0
    with path.open('wb') as fp:fp.write(b'Original parametric geometry; candidate only'.ljust(80,b'\0'));fp.write(struct.pack('<I',len(f)));fp.write(rec.tobytes())
    return hashlib.sha256(path.read_bytes()).hexdigest()

def render(parts,path):
    # Orthographic projection of actual triangles; no invented surface texture.
    im=Image.new('RGB',(640,640),(244,245,243)); shadow=Image.new('RGBA',(640,640)); sd=ImageDraw.Draw(shadow);sd.ellipse((130,480,510,550),fill=(0,0,0,38));shadow=shadow.filter(ImageFilter.GaussianBlur(20));im=Image.alpha_composite(im.convert('RGBA'),shadow);draw=ImageDraw.Draw(im)
    allv=[]; offset=0
    for v,f in parts:
        vv=v.copy();vv[:,0]+=offset; allv.append(vv);offset+=np.ptp(v[:,0])*1.15
    merged=np.concatenate(allv); center=(merged.max(axis=0)+merged.min(axis=0))/2
    # camera from front-right above. depth determines painter ordering.
    right=np.array([.707,-.707,0]); up=np.array([-.38,-.38,.843]); toward=-np.cross(right,up)
    projected=[]
    for v in allv:
        t=v-center; projected.append(np.column_stack((t@right,t@up,t@toward)))
    pp=np.concatenate(projected); extent=max(np.ptp(pp[:,0]),np.ptp(pp[:,1]),1); factor=390/extent
    polys=[]; light=np.array([.35,.5,.79]); light/=np.linalg.norm(light)
    for (v,f),pr in zip(parts,projected):
        tri=v[f]; normal=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);normal/=np.maximum(np.linalg.norm(normal,axis=1)[:,None],1e-10)
        visible=np.where(normal@toward>0)[0]
        for i in visible:
            pts=pr[f[i]]; intensity=max(0,float(normal[i]@light)); color=int(69+88*intensity); coords=[(320+factor*x,310-factor*y) for x,y in pts[:,:2]]
            polys.append((float(np.mean(pts[:,2])),coords,(color,color+4,color+3,255)))
    for _,points,c in sorted(polys,key=lambda x:x[0]):draw.polygon(points,fill=c)
    try:font=ImageFont.truetype('arial.ttf',18)
    except OSError:font=ImageFont.load_default()
    draw.text((22,606),'CAD preview • sample pending',font=font,fill=(49,59,55,255));path.parent.mkdir(parents=True,exist_ok=True);im.convert('RGB').save(path,optimize=False)

def main():
    recipes=json.loads((ROOT/'catalog'/'recipes.json').read_text(encoding='utf8')); results=[]
    for index,r in enumerate(recipes):
        parts=[]; cat=r['category']; tex=dict(kind=r['texture'],frequency=r['frequency'],amplitude=r['amplitude'],twist=r['twist'])
        scales=[1,.85,.70] if r['kind']=='desk-set' else [1]
        for j,scale in enumerate(scales,1):
            width=r['width_mm']*scale; height=r['height_mm']*scale
            if r['kind']=='relief': v,f=build_tile(width,width,r['depth_mm'],tex,r['radiusProfile']); expected=[width,width,r['depth_mm']]
            else: v,f=build_revolution(width,height,r['radiusProfile'],tex,cat,r['wall_mm'],r['base_mm']);expected=[width,width,height]
            f,check=validate(v,f); check['within_recipe_envelope']=bool(all(d<=e+0.01 for d,e in zip(check['dimensions_mm'],expected)));check['passed'] &= check['within_recipe_envelope']
            name=r['id']+(f'-{j}' if len(scales)>1 else '')+'.stl';path=OUT/'stl'/cat/name
            sha=save_stl(path,v,f); parts.append((v,f));results.append(dict(id=r['id'],component=j,category=cat,path=str(path.relative_to(ROOT)).replace('\\','/'),sha256=sha,recipe_envelope_mm=expected,**check))
        render(parts,IMAGES/(r['id']+'.png'))
        if (index+1)%30==0:print(f'{index+1}/{len(recipes)} products',flush=True)
    bad=[x for x in results if not x['passed']];summary=dict(products=len(recipes),components=len(results),passed=len(results)-len(bad),failed=len(bad),self_intersection_checked=False,print_tested=False,material_density_g_cm3=1.24,volume_note='Mass is a fully solid mesh volume estimate, not slicer material usage; actual wall count, infill, supports, waste and filament density change usage.',checks='Indexed manifold edge incidence and direction, degeneracy, positive signed volume, bounding box versus recipe and 245 mm per component. STL floats are serialized in binary; self-intersection, watertight physical prints, thickness and fabrication fit not tested.',files=results)
    (OUT/'mesh-validation.json').write_text(json.dumps(summary,indent=2),encoding='utf8')
    with (OUT/'mesh-validation.csv').open('w',encoding='utf-8-sig',newline='') as fp:
        writer=csv.DictWriter(fp,fieldnames=list(results[0]));writer.writeheader();writer.writerows(results)
    print(json.dumps({k:v for k,v in summary.items() if k!='files'}),flush=True)
    if bad:sys.exit(1)
if __name__=='__main__':main()


