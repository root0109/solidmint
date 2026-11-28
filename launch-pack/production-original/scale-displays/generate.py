"""Original geometric architectural site and robotic explorer concept families.
All dimensions mm; individually closed, independent parts in shared assembly coordinates.
No licensed or acquired model used. No test print or fit test has been done.
"""
from pathlib import Path
import math,json,hashlib,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
HERE=Path(__file__).resolve().parent; ROOT=HERE.parent.parent;sys.path.insert(0,str(ROOT/'production'))
from generate import validate,save_stl
P=math.pi

def box(cx,cy,z0,z1,w,d):
    v=np.array([(cx-w/2,cy-d/2,z0),(cx+w/2,cy-d/2,z0),(cx+w/2,cy+d/2,z0),(cx-w/2,cy+d/2,z0),(cx-w/2,cy-d/2,z1),(cx+w/2,cy-d/2,z1),(cx+w/2,cy+d/2,z1),(cx-w/2,cy+d/2,z1)],float)
    f=np.array([(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)],int);return v,f

def polygon_tower(cx,cy,w,d,rings,n=32,flute=.0):
    v=[];f=[]
    for z,s in rings:
      for i in range(n):
        a=2*P*i/n;c=math.cos(a);si=math.sin(a); den=max(abs(c),abs(si)); rr=1-flute*(.5+.5*math.cos(12*a));v.append((cx+w/2*s*c/den*rr,cy+d/2*s*si/den*rr,z))
    for j in range(len(rings)-1):
      for i in range(n):
        a=j*n+i;b=j*n+(i+1)%n;c=(j+1)*n+i;d0=(j+1)*n+(i+1)%n;f.extend(((a,b,d0),(a,d0,c)))
    bottom=len(v); v.append((cx,cy,rings[0][0])); top=len(v); v.append((cx,cy,rings[-1][0])); base=(len(rings)-1)*n
    for i in range(n):
      j=(i+1)%n; f.extend(((bottom,j,i),(top,base+i,base+j)))
    return np.array(v,float),np.array(f,int)

def cylinder(cx,cy,z0,z1,rx,ry,n=48):
    v=[];f=[]
    for z in [z0,z1]:
      for i in range(n):a=2*P*i/n;v.append((cx+rx*math.cos(a),cy+ry*math.sin(a),z))
    for i in range(n):j=(i+1)%n;f.extend(((i,j,n+j),(i,n+j,n+i)))
    for i in range(1,n-1):f.extend(((0,i+1,i),(n,n+i,n+i+1)))
    return np.array(v,float),np.array(f,int)

def rounded_profile(cx,cy,w,d,zs,n=48):return polygon_tower(cx,cy,w,d,zs,n)

def assembly_preview(parts,path,label):
    im=Image.new('RGBA',(640,640),(246,247,245,255)); layer=Image.new('RGBA',(640,640));dr=ImageDraw.Draw(layer);dr.ellipse((115,480,525,545),fill=(0,0,0,45));layer=layer.filter(ImageFilter.GaussianBlur(20));im=Image.alpha_composite(im,layer);dr=ImageDraw.Draw(im)
    vcat=np.concatenate([v for v,f in parts]);center=(vcat.max(axis=0)+vcat.min(axis=0))/2;right=np.array([.707,-.707,0]);up=np.array([-.38,-.38,.843]);toward=-np.cross(right,up);allp=[np.column_stack(((v-center)@right,(v-center)@up,(v-center)@toward)) for v,f in parts]; ap=np.concatenate(allp);scale=380/max(np.ptp(ap[:,0]),np.ptp(ap[:,1]));light=np.array([.35,.5,.79]);light/=np.linalg.norm(light);polys=[]
    for (v,f),proj in zip(parts,allp):
      t=v[f];norm=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]);norm/=np.maximum(np.linalg.norm(norm,axis=1)[:,None],1e-10)
      for i in np.where(norm@toward>0)[0]:
        pts=proj[f[i]];c=int(82+90*max(0,float(norm[i]@light)));polys.append((float(np.mean(pts[:,2])),[(320+scale*x,300-scale*y) for x,y in pts[:,:2]],(c,c+3,c+2,255)))
    for _,points,color in sorted(polys,key=lambda x:x[0]):dr.polygon(points,fill=color)
    try:font=ImageFont.truetype('arial.ttf',18)
    except OSError:font=ImageFont.load_default()
    dr.text((20,608),'CAD preview • sample pending',font=font,fill=(35,47,40,255));im.convert('RGB').save(path)

def save_family(folder,name,description,items,notes):
    dest=HERE.parent/folder;dest.mkdir(exist_ok=True); records=[];parts=[]
    for label,(v,f) in items:
        f,check=validate(v,f);out=dest/(label+'.stl');sha=save_stl(out,v,f);parts.append((v,f));records.append(dict(component=label,path=out.name,sha256=sha,**check))
    # The preview is deliberately generated from those exact triangles, at their assembly locations.
    preview_parts=[(v*np.array([-1.,-1.,1.]),f) for v,f in parts] if folder=='inert-props' else parts
    assembly_preview(preview_parts,dest/'assembly-cad-preview.png',name)
    info=dict(family=name,created='2026-11-23',description=description,designer='Original procedural geometry created for this workspace',license='Original work; no third-party source model used. No promise of exclusivity or freedom from similar prior works.',assembly='Each STL includes common-coordinate placement. Orient individual parts on a bed, then assemble using a jig/adhesive as appropriate. No keys or locating pins are provided; assembly fit, support, stability and adhesion remain untested.',limits=notes,components=records,preview='assembly-cad-preview.png',preview_type='exact generated triangle CAD preview, not a sample photo',all_component_topology_pass=all(x['passed'] for x in records),physical_print_tested=False,self_intersections_checked=False)
    (dest/'model-manifest.json').write_text(json.dumps(info,indent=2),encoding='utf8');print(name,len(records),'passed',sum(x['passed'] for x in records),flush=True)
    return info

# Designed as an imaginary campus, not a measured copy of an existing property.
arch=[('site-plinth',box(0,0,0,8,210,170)),
 ('west-pavilion',polygon_tower(-63,-37,50,47,[(8,1),(40,1),(42,.91),(63,.91),(65,.80)],32,.035)),
 ('east-pavilion',polygon_tower(63,-37,50,47,[(8,1),(40,1),(42,.91),(63,.91),(65,.80)],32,.035)),
 ('north-west-tower',polygon_tower(-57,38,43,43,[(8,1),(50,1),(53,.87),(78,.87),(81,.75)],32,.025)),
 ('north-east-tower',polygon_tower(57,38,43,43,[(8,1),(50,1),(53,.87),(78,.87),(81,.75)],32,.025)),
 ('west-pavilion-roof',polygon_tower(-63,-37,45,42,[(65,1),(68,1),(80,.53),(83,.20)],32)),
 ('east-pavilion-roof',polygon_tower(63,-37,45,42,[(65,1),(68,1),(80,.53),(83,.20)],32)),
 ('north-west-roof',polygon_tower(-57,38,37,37,[(81,1),(85,1),(100,.52),(104,.16)],32)),
 ('north-east-roof',polygon_tower(57,38,37,37,[(81,1),(85,1),(100,.52),(104,.16)],32)),
 ('courtyard-centrepiece',cylinder(0,5,8,14,20,20))]
# Original robot: static sculpture, not a working mechanism or a toy safety claim.
robot=[('display-plinth',cylinder(0,0,0,8,44,35)),
 ('left-leg',polygon_tower(-13,0,20,22,[(8,1),(42,1),(48,.78)],8)),
 ('right-leg',polygon_tower(13,0,20,22,[(8,1),(42,1),(48,.78)],8)),
 ('torso',polygon_tower(0,0,57,34,[(48,.75),(52,1),(94,1),(102,.77)],8,.0)),
 ('left-arm',polygon_tower(-37,0,17,21,[(47,.8),(50,1),(89,1),(94,.75)],8)),
 ('right-arm',polygon_tower(37,0,17,21,[(47,.8),(50,1),(89,1),(94,.75)],8)),
 ('neck',cylinder(0,0,102,110,11,11)),
 ('head',polygon_tower(0,0,46,35,[(110,.75),(114,1),(142,1),(147,.72)],8)),
 ('left-eye',box(-10,-19,127,133,9,3)),('right-eye',box(10,-19,127,133,9,3)),
 ('chest-inset',box(0,-18.5,65,79,23,3)),('antenna',polygon_tower(0,0,10,10,[(147,.5),(157,.5),(157.1,1),(161,1)],8))]
if __name__=='__main__':
 save_family('scale-displays','Courtyard Campus','Imaginary heritage-inspired conceptual campus with four stepped pavilions, roofs and a central courtyard on a plinth.',arch,'No real location claimed. No fine openings or functional windows; client-specific architecture requires commissioned source geometry. Components use shared assembly coordinates; no registered keys or joining hardware. Check tolerances, inter-part fit and print support.')
 save_family('inert-props','Explorer Totem','Original stylized explorer robot collectible with octagonal body, arms, legs, geometric eyes and antenna on a plinth.',robot,'A nonfunctional static collector sculpture; no electronics or moving parts. Eyes, chest insert and antenna are small parts: assess intended age and applicable toy requirements. Assembly and stability need testing.')
