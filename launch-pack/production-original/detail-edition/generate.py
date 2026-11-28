"""Two original reliefs; millimetres. No imported visual or geometry inputs."""
from pathlib import Path
import sys, math, json, hashlib, struct, importlib.util
import numpy as np
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent; PACK=HERE.parents[1]
spec=importlib.util.spec_from_file_location('helper',PACK/'production/generate.py'); h=importlib.util.module_from_spec(spec); spec.loader.exec_module(h)
W,H=144.,184.; NX,NY=240,306
x=np.linspace(-W/2,W/2,NX+1); y=np.linspace(0,H,NY+1); X,Y=np.meshgrid(x,y)

def ridge(d,width): return np.clip(1-np.abs(d)/width,0,1)
def seg(x1,y1,x2,y2,width):
 dx,dy=x2-x1,y2-y1;t=np.clip(((X-x1)*dx+(Y-y1)*dy)/(dx*dx+dy*dy),0,1)
 return ridge(np.hypot(X-x1-t*dx,Y-y1-t*dy),width)
def ring(cx,cy,r,width):return ridge(np.hypot(X-cx,Y-cy)-r,width)
def flower(cx,cy,r,n=8):
 dx=X-cx;dy=Y-cy;ang=np.arctan2(dy,dx);dist=np.hypot(dx,dy)
 # Petal crowns and inner seed disc, with each petal connected to the ground.
 return np.maximum(ridge(dist-(r*(.72+.23*np.cos(n*ang))),1.4),ring(cx,cy,r*.25,1.1))
def frame(z):
 # Repeated stepped border mouldings and a bead course.
 edge=np.minimum(W/2-np.abs(X),np.minimum(Y,H-Y))
 z+=1.0*ridge(edge-3,1.4)+.8*ridge(edge-7,1.1)+.65*ridge(edge-12,1.1)
 for yy in np.arange(18,169,7):
  z[:]+=0.8*ring(-65,yy,1.35,.8)+0.8*ring(65,yy,1.35,.8)
 for xx in np.arange(-56,57,7):z[:]+=.8*ring(xx,177,1.35,.8)
 return z

def facade():
 z=frame(np.full_like(X,3.4)); z+=.75*((Y>17)&(Y<27)&(np.abs(X)<60))
 # Three arched bays, with recessed but backed jali diamonds and voussoir-like bands.
 for cx in [-36,0,36]:
  u=X-cx; q=np.maximum(np.abs(u)-14,0); arch=(np.abs(u)<14)&(Y>=38)&(Y<=112+16*np.sqrt(np.maximum(0,1-(u/14)**2)))
  z+=.55*arch
  lattice=np.maximum(ridge(((u+Y*.72+100)%9)-4.5,1.05),ridge(((u-Y*.72+100)%9)-4.5,1.05))
  z+=1.05*lattice*arch
  z+=1.5*(seg(cx-16,35,cx-16,112,1.6)+seg(cx+16,35,cx+16,112,1.6))
  theta=np.linspace(0,np.pi,33)
  for a,b in zip(theta[:-1],theta[1:]):z+=1.3*seg(cx+16*np.cos(a),112+18*np.sin(a),cx+16*np.cos(b),112+18*np.sin(b),1.3)
  for yy in [32,35,39,105,109]:z+=.75*seg(cx-17,yy,cx+17,yy,1.3)
  for yy in np.arange(44,101,8):
   for sx in [-1,1]:z+=.55*ring(cx+sx*17,yy,1.15,.75)
  z+=.65*flower(cx,146,8,8)
 # cornice and string courses
 for yy in [24,28,136,153,158,164]:z+=.9*seg(-58,yy,58,yy,1.3)
 for xx in np.arange(-55,56,5.5):z+=.55*seg(xx,158,xx,163,1.1)
 for xx in np.arange(-52,53,13):z+=.65*flower(xx,172,4,6)
 return z

def torana():
 z=frame(np.full_like(X,3.4))
 # An original lotus medallion, surrounded by a nested pointed shrine arch.
 for r in [18,22,26,30]:z+=.9*ring(0,100,r,1.1)
 z+=1.35*flower(0,100,17,12)+1.1*flower(0,100,10,8)+.8*ring(0,100,3,1.2)
 # Rising double arch from a plinth; no figurative deity is implied.
 for s in [-1,1]:
  for off in [0,6,12]:
   pts=[(s*(49-off*.52),31),(s*(49-off*.52),91),(s*(46-off*.5),116),(s*(36-off*.45),137),(s*(20-off*.3),151),(0,165-off)]
   for a,b in zip(pts[:-1],pts[1:]):z+=1.05*seg(*a,*b,1.35)
  # hanging foliate garland: central vine and paired leaves
  pts=[(s*44,49),(s*39,59),(s*42,70),(s*37,80),(s*40,90),(s*35,100),(s*36,110),(s*30,120),(s*27,130)]
  for a,b in zip(pts[:-1],pts[1:]):z+=.9*seg(*a,*b,1.15)
  for i,(xx,yy) in enumerate(pts[1:-1]):
   z+=.8*seg(xx,yy,xx+s*(5 if i%2==0 else -5),yy+4,1.5)
   z+=.65*flower(xx+s*(5 if i%2==0 else -5),yy+4,2.6,5)
  for yy in [34,39,44,49]:z+=.75*seg(s*24,yy,s*54,yy,1.3)
  z+=1.0*flower(s*51,145,6.3,8)
 for yy in [19,23,27,31]:z+=1.0*seg(-56,yy,56,yy,1.4)
 # A scalloped lotus row under the central medallion.
 for xx in [-24,-12,0,12,24]:z+=1.1*flower(xx,53,6,6)
 for xx in np.arange(-51,52,7):z+=.65*ring(xx,37,1.3,.8)
 return z

def mesh(z):
 # Complete heightfield and planar back; top is graph-valued, so surfaces cannot self-cross.
 n=(NX+1)*(NY+1); top=np.column_stack((X.ravel(),Y.ravel(),z.ravel())); bottom=top.copy();bottom[:,2]=0
 v=np.vstack((bottom,top));j,i=np.indices((NY,NX));a=(j*(NX+1)+i).ravel();b=a+1;c=a+NX+1;d=c+1
 f=np.vstack((np.column_stack((a,d,b)),np.column_stack((a,c,d)),np.column_stack((a+n,b+n,d+n)),np.column_stack((a+n,d+n,c+n))))
 border=np.array(list(range(NX))+[j*(NX+1)+NX for j in range(NY)]+[NY*(NX+1)+i for i in range(NX,0,-1)]+[j*(NX+1) for j in range(NY,0,-1)])
 nxt=np.roll(border,-1); f=np.vstack((f,np.column_stack((border,nxt,nxt+n)),np.column_stack((border,nxt+n,border+n))))
 return v,f

def preview(z,path,name):
 # Orthographic top-view shading directly from the sampled STL heightfield.
 gy,gx=np.gradient(z,H/NY,W/NX);light=np.clip((-.5*gx-.7*gy+1)/np.sqrt(1+gx*gx+gy*gy),0,1)
 arr=np.stack([110+100*light,85+82*light,59+65*light],axis=-1).astype('uint8');im=Image.fromarray(np.flipud(arr)).resize((720,920),Image.Resampling.BICUBIC)
 im.save(path)

def main():
 (HERE/'stl').mkdir(exist_ok=True);(HERE/'previews').mkdir(exist_ok=True); records=[]
 for id,name,func in [('FF-DE-ARCH-001','Lucknow lattice facade relief',facade),('FF-DE-DEV-001','Lotus torana shrine relief',torana)]:
  z=func();v,f=mesh(z);f,check=h.validate(v,f)
  path=HERE/'stl'/(id+'.stl');sha=h.save_stl(path,v,f)
  raw=path.read_bytes();n=struct.unpack_from('<I',raw,80)[0];dt=np.dtype([('normal','<f4',(3,)),('vertices','<f4',(3,3)),('attr','<u2')]);saved=np.frombuffer(raw,dtype=dt,offset=84,count=n)['vertices'];uv,ix=np.unique(saved.reshape(-1,3),axis=0,return_inverse=True);_,actual=h.validate(uv,ix.reshape(-1,3))
  if not actual['passed']:raise RuntimeError(actual)
  preview(z,HERE/'previews'/(id+'.png'),name)
  records.append(dict(id=id,name=name,source='generate.py',source_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),stl='stl/'+id+'.stl',stl_sha256=sha,preview='previews/'+id+'.png',serialized_checks=actual,construction='one connected heightfield solid on 3.4 mm minimum backing',print_tested=False,approved_for_sale=False))
  print(id,json.dumps(actual),flush=True)
 (HERE/'manifest.json').write_text(json.dumps(dict(designs=records,limitations='Original mathematically authored relief studies; no imported meshes, scans or image tracing. Local fingerprints are not global legal uniqueness. No physical print, iconographic, prior-art or commercial approval.'),indent=2),encoding='utf-8')
if __name__=='__main__':main()
