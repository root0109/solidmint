"""Original stylised devotional CAD, authored here from mathematical primitives.

No downloaded mesh, scan, photograph, silhouette or external sculpt is loaded.
These are artist/prototype studies; iconography, market fit and fabrication remain
unapproved. Source originality does not establish worldwide design exclusivity.
"""
from pathlib import Path
import sys,json,math,hashlib,struct,importlib.util
HERE=Path(__file__).resolve().parent;PACK=HERE.parents[1];WORK=PACK.parent
sys.path.insert(0,str(WORK/'.runtime/python'))
import numpy as np
import manifold3d as md
M=md.Manifold
spec=importlib.util.spec_from_file_location('own_mesh_tools',PACK/'production/generate.py')
helper=importlib.util.module_from_spec(spec);spec.loader.exec_module(helper)

def ellipsoid(c,r,rotation=(0,0,0),quality=48):
 return M.sphere(1,quality).scale(r).rotate(rotation).translate(c)
def cylinder(c,height,r0,r1=None):
 return M.cylinder(height,r0,r0 if r1 is None else r1,64).translate(c)
def join(parts):return M.batch_boolean(parts,md.OpType.Add)
def stroke(points,radii):
 parts=[]
 for c,r in zip(points,radii):parts.append(ellipsoid(c,(r,r,r),quality=32))
 for a,b,ra,rb in zip(points,points[1:],radii,radii[1:]):
  dv=np.subtract(b,a);length=float(np.linalg.norm(dv));theta=math.degrees(math.acos(float(dv[2])/length));phi=math.degrees(math.atan2(float(dv[1]),float(dv[0])))
  parts.append(M.cylinder(length,ra,rb,32).rotate((0,theta,phi)).translate(a))
 return join(parts)
def curve(control,n=20):
 p=np.asarray(control,float);t=np.linspace(0,1,n)
 return [(1-x)**3*p[0]+3*(1-x)**2*x*p[1]+3*(1-x)*x*x*p[2]+x**3*p[3] for x in t]

def build(style):
 # A deliberately rounded, contemporary art language rather than a scan replica.
 parts=[];cuts=[];ear=style['ear'];curl=style['curl'];crown=style['crown']
 parts.extend([cylinder((0,0,0),8,56),cylinder((0,0,8),6,54,51),ellipsoid((0,-1,22),(46,35,12))])
 for k in range(14):
  a=2*math.pi*k/14
  parts.append(ellipsoid((42*math.cos(a),30*math.sin(a),12),(8,17,6),(0,0,math.degrees(a)-90),32))
 # Crossed legs and feet connect to the base through the folded seated form.
 parts.extend([ellipsoid((-19,6,32),(31,24,15),(0,10,-16)),ellipsoid((19,6,32),(31,24,15),(0,-10,16)),
  ellipsoid((-25,25,32),(18,10,9),(0,-5,-13)),ellipsoid((25,25,32),(18,10,9),(0,5,13)),
  ellipsoid((0,0,78),(34,27,43)),ellipsoid((0,-2,108),(28,21,27)),
  ellipsoid((0,5,143),(24,22,30)),ellipsoid((0,8,158),(24,22,21))])
 # Broad ears have their own authored proportions and recessed inner cups.
 for sign in [-1,1]:
  parts.append(ellipsoid((sign*(34+ear),4,151),(18+ear,8,27),(0,sign*9,sign*8)))
  cuts.append(ellipsoid((sign*(36+ear),11,152),(12+ear,5,20),(0,sign*9,sign*8)))
 # Four supported arms; lower right palm faces the viewer in a blessing study.
 parts.append(stroke([(-26,0,108),(-42,10,91),(-33,30,80)],[9,8,7]))
 parts.append(ellipsoid((-30,31,82),(9,8,7)))
 parts.append(stroke([(26,0,109),(44,10,100),(46,25,115)],[9,8,7]))
 parts.append(ellipsoid((46,26,122),(8,5,11)))
 for j in range(4):
  x=40+j*4;h=10-abs(j-1.5)
  parts.append(stroke([(x,26,125),(x,26,125+h)],[2.5,2.1]))
 parts.append(stroke([(40,25,120),(35,27,126)],[2.8,2.2]))
 parts.append(stroke([(-25,-5,108),(-49,-5,125),(-49,5,145)],[8,7,6]))
 parts.append(ellipsoid((-49,6,149),(7,6,7)))
 parts.append(stroke([(25,-5,108),(49,-5,128),(50,6,149)],[8,7,6]))
 parts.append(ellipsoid((50,7,153),(7,6,7)))
 # An original small lotus in the upper left; all petals meet its core/stem.
 parts.append(stroke([(-49,6,149),(-49,7,160)],[3.5,3.5]))
 parts.append(ellipsoid((-49,7,161),(6,6,5)))
 for k in range(6):
  a=k*math.pi/3
  parts.append(ellipsoid((-49+4.5*math.cos(a),7+4.5*math.sin(a),164),(3.4,3.4,6.7),quality=32))
 # Abstract sweet offering on lower palm; symbolic artistic depiction only.
 parts.append(cylinder((-30,31,87),9,7,1.4))
 # Tapered swept trunk, with an authored asymmetrical curl.
 points=curve([(0,25+style.get('attach',0),145),(0,49,138),(-5,47,109),(curl,36,101)],18)
 points+=curve([(curl,36,101),(curl+12,32,98),(curl+18,41,103),(curl+13,45,112)],12)[1:]
 parts.append(stroke(points,np.linspace(10,4,len(points))))
 # Tusks originate inside the head, so no disconnected decorative solids.
 parts.append(stroke([(-12,25,135),(-18,33,129),(-20,37,132)],[4,3,1.4]))
 parts.append(stroke([(12,25,135),(18,33,131)],[4,2]))
 # Layered original crown; change silhouette rather than only finish or scale.
 parts.extend([cylinder((0,6,174),5,24,23),cylinder((0,6,179),6,23,19),
   cylinder((0,6,185),crown,19,4),ellipsoid((0,6,185+crown),(5,5,5),quality=32)])
 if style['arch']:
  # A restrained continuous halo arch, supported from the base behind the figure.
  p=[]
  for a in np.linspace(-math.pi/2,math.pi/2,40):p.append((66*math.sin(a),-18,110+95*math.cos(a)))
  parts.append(stroke(p,[4.5]*len(p)))
  parts.append(stroke([(-66,-18,16),(-66,-18,110)],[5,4.5]))
  parts.append(stroke([(66,-18,16),(66,-18,110)],[5,4.5]))
  parts.append(ellipsoid((-58,-16,15),(13,11,6)));parts.append(ellipsoid((58,-16,15),(13,11,6)))
 # Necklace beads are partially embedded into the independently defined torso.
 for a in np.linspace(0,math.pi,17):
  x=23*math.cos(a);z=104-19*math.sin(a);q=max(.03,1-(x/34)**2-((z-78)/43)**2);y=27*math.sqrt(q)
  parts.append(ellipsoid((x,y,z),(2.7,2.7,2.7),quality=24))
 # Peaceful closed eyes and a subtle belly dimple, cut from the union.
 for sign in [-1,1]:cuts.append(ellipsoid((sign*10,28,154),(5.2,3,1.3),(0,0,-sign*7),32))
 cuts.append(ellipsoid((0,27.2,75),(2.7,2.7,2.7),quality=24))
 parts.append(ellipsoid((0,28,164),(2,1.6,4),quality=24))
 result=join(parts)-join(cuts)
 if str(result.status())!='Error.NoError':raise RuntimeError(str(result.status()))
 return result.set_tolerance(.01).simplify(.08)

STYLES=[dict(id='FF-OG-DEV-001',name='Padma blessing study',ear=0,curl=4,crown=21,arch=False),
 dict(id='FF-OG-DEV-002',name='Torana lotus study',ear=1.8,curl=-6,crown=17,arch=True),
 dict(id='FF-OG-DEV-003',name='Lehar crown study',ear=2.35,curl=10.2,crown=27.4,attach=.85,arch=False),
 dict(id='FF-OG-DEV-004',name='Sahaj seated study',ear=-2,curl=-11,crown=13,arch=False)]

def main():
 out=[];(HERE/'stl').mkdir(exist_ok=True);(HERE/'previews').mkdir(exist_ok=True)
 for s in STYLES:
  obj=build(s);mesh=obj.to_mesh();v=np.asarray(mesh.vert_properties)[:,:3];f=np.asarray(mesh.tri_verts)
  # Target envelope 230mm tall, translated to base Z=0. Actual bytes are decoded below.
  v=v-v.min(axis=0);v=v*(230/np.ptp(v[:,2]));f,check=helper.validate(v,f)
  if not check['passed']:raise AssertionError(check)
  path=HERE/'stl'/(s['id']+'.stl');sha=helper.save_stl(path,v,f)
  raw=path.read_bytes();n=struct.unpack_from('<I',raw,80)[0];dtype=np.dtype([('normal','<f4',(3,)),('vertices','<f4',(3,3)),('attr','<u2')]);saved=np.frombuffer(raw,dtype=dtype,offset=84,count=n)['vertices'];uv,ix=np.unique(saved.reshape(-1,3),axis=0,return_inverse=True);sf=ix.reshape(-1,3);_,serialized=helper.validate(uv,sf)
  if not serialized['passed'] or abs(np.ptp(uv[:,2])-230)>.001:raise AssertionError(serialized)
  image=HERE/'previews'/(s['id']+'.png');helper.render([(uv,sf)],image)
  out.append(dict(id=s['id'],name=s['name'],stl=str(path.relative_to(PACK)).replace('\\','/'),preview=str(image.relative_to(PACK)).replace('\\','/'),
   source='production-original/devotional/generate.py',source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),sha256=sha,
   design_origin='Original mathematical CSG authored for this project; no external geometry, scan, image tracing or downloaded sculpt imported.',
   disclosure='Stylised contemporary Ganesha-inspired art prototype. Iconography requires an appropriate expert review; no ritual suitability, exclusivity clearance or physical quality approval.',
   components=len(obj.decompose()),parameters=s,serialized_checks=serialized,print_tested=False,approved_for_sale=False))
  print(json.dumps(dict(id=s['id'],faces=n,components=len(obj.decompose()),dimensions=serialized['dimensions_mm'])),flush=True)
 (HERE/'model-manifest.json').write_text(json.dumps(dict(created='2026-11-23',kind='ORIGINAL_PROCEDURAL_DESIGN_STUDIES',designs=out,
  limits='Source authored here and not based on shared geometry. Local source/geometry uniqueness is not a worldwide prior-art, copyright or design-registration clearance. Print supports, fit, finish, cost, stability and iconography untested.'),indent=2),encoding='utf-8')
if __name__=='__main__':main()
