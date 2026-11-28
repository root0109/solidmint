"""Read actual original-release geometry; do not trust metadata pass flags."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit,unquote
import os,json,csv,hashlib,struct,subprocess
import numpy as np
ROOT=Path(__file__).resolve().parents[1];checks=[]
def load(p):return json.loads((ROOT/p).read_text(encoding='utf-8'))
def ck(name,ok,detail):
 if not ok:raise AssertionError(name+': '+detail)
 checks.append(dict(check=name,result='passed',detail=detail))
files=[]
for base,dirs,names in os.walk(ROOT,followlinks=False):
 dirs[:]=[x for x in dirs if x not in {'node_modules','__pycache__','.git','.runtime','reference-only'}]
 files += [Path(base)/n for n in names]
for p in files:
 if p.suffix=='.json':json.loads(p.read_text(encoding='utf-8'))
ck('JSON',True,'All emitted JSON parses')
ck('Reference separation',not(ROOT/'stl-sourcing').exists() and not(ROOT/'catalog/images/ganesha-museum-cad.png').exists(),'Shared geometry and museum preview excluded from active package')
b=load('catalog/broad-assortment.json');a=load('production-original/original-assets.json');pilot=load('catalog/launch-candidates.json');linked=[p for p in b if p['stl_files']]
ck('Breadth',len(b)==len({p['id'] for p in b})==len({p['handle'] for p in b})==240 and len({p['department_id'] for p in b})==12,'240 concepts across twelve departments')
ck('Original bindings',len(linked)==10 and a['design_families']==7 and a['stl_files']==59,'10 CAD candidates in 7 families / 59 original non-home meshes; 230 design briefs remain')
ck('Release status',all(p['price_inr'] is None and not p['stock'] and not p['published'] for p in b),'No approved retail prices or live stock')
ck('Pilot identity',len(pilot)==48 and {p['id'] for p in pilot}=={p['id'] for p in b if p['pilot_candidate']},'48 editorial candidates, not paid-demand ranking')
for p in linked:
 for rel in p['stl_files']+[p['image'],p['provenance'],p['editable_source']]:
  dest=(ROOT/rel).resolve();ck('Original asset '+rel,dest.is_file() and (ROOT/'production-original').resolve() in dest.parents,'Resolved inside original-production folder')
with (ROOT/'catalog/shopify-broad-unpriced-drafts.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
ck('Draft seed',len(rows)==240 and {r['SKU'] for r in rows}=={p['id'] for p in b} and all(r['Status']=='draft' and r['Published on online store']=='false' and r['Inventory quantity']=='0' and r['Continue selling when out of stock']=='deny' for r in rows),'Unpriced, draft, unpublished, zero-stock, no overselling; missing price defaults zero and must never be activated as-is')
ev=load('research/market_research.json')['evidence']+load('research/expanded-market.json')['evidence']
ck('Market records',len(ev)==78 and len({x['id'] for x in ev})==78 and all(x['url'].startswith('https://') for x in ev),'78 named asking-price observations, not paid sales, margins or permission to reproduce')
dt=np.dtype([('n','<f4',(3,)),('p','<f4',(3,3)),('a','<u2')]);meshes=[]
for file in sorted(p for p in files if p.suffix.lower()=='.stl'):
 raw=file.read_bytes();n=struct.unpack_from('<I',raw,80)[0]
 if not n or len(raw)!=84+50*n:raise AssertionError('Invalid binary STL '+str(file))
 rec=np.frombuffer(raw,dtype=dt,offset=84,count=n);tri=rec['p'].astype(np.float64)
 if not np.isfinite(tri).all() or not np.isfinite(rec['n']).all():raise AssertionError('Nonfinite geometry '+str(file))
 ar=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)/2
 vol=float(np.einsum('ij,ij->',tri[:,0],np.cross(tri[:,1],tri[:,2]))/6);dims=np.ptp(tri.reshape(-1,3),axis=0)
 if np.any(ar<=1e-12) or vol<=0 or max(dims)>245.001:raise AssertionError('Face, volume or envelope failure '+str(file))
 uv,inv=np.unique(rec['p'].reshape(-1,3),axis=0,return_inverse=True);f=inv.reshape(-1,3);edges=np.concatenate((f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]));_,ei,ct=np.unique(np.sort(edges,axis=1),axis=0,return_inverse=True,return_counts=True);direction=np.bincount(ei,weights=np.where(edges[:,0]<edges[:,1],1,-1))
 if np.any(ct!=2) or np.any(direction):raise AssertionError('Serialized topology failure '+str(file))
 if '/devotional/' in file.as_posix() and abs(dims[2]-230)>.001:raise AssertionError('Incorrect saved devotional height')
 meshes.append(dict(path=file.relative_to(ROOT).as_posix(),sha256=hashlib.sha256(raw).hexdigest(),triangles=n,dimensions_mm=dims.tolist(),signed_volume_mm3=vol,serialized_topology='passed'))
by={x['path']:x for x in meshes};home=[x for x in meshes if x['path'].startswith('production/stl/')];new=[x for x in meshes if x['path'].startswith('production-original/')]
detail=load('production-original/detail-edition/manifest.json')['designs']
ck('Serialized originals',len(home)==960 and len(new)==59+len(detail) and len(meshes)==1019+len(detail),f'All {len(meshes)} STLs passed finite, area, volume, coordinate-welded edge and orientation checks. No physical print or self-intersection test claimed.')
expected=[(x['path'],x['sha256']) for x in load('production/mesh-validation.json')['files']]
expected += [(x['stl'],x['sha256']) for x in load('production-original/devotional/model-manifest.json')['designs']]
expected += [('production-original/games/'+x['path'],x['sha256']) for x in load('production-original/games/games-manifest.json')['meshes']]
for folder in ['scale-displays','inert-props']:expected += [('production-original/'+folder+'/'+x['path'],x['sha256']) for x in load('production-original/'+folder+'/model-manifest.json')['components']]
expected += [('production-original/detail-edition/'+item['stl'],item['stl_sha256']) for item in detail]
ck('Manifest hashes',len(expected)==1019+len(detail) and all(by[p]['sha256']==s for p,s in expected),'Every original mesh hash matches actual bytes')
class Links(HTMLParser):
 def __init__(self):super().__init__();self.links=[];self.ids=[];self.scripts=[];self.inscript=False
 def handle_starttag(self,t,attrs):
  d=dict(attrs)
  if t=='script' and 'src' not in d:self.inscript=True
  if d.get('id'):self.ids.append(d['id'])
  self.links += [d[k] for k in ['href','src'] if d.get(k)]
 def handle_endtag(self,t):
  if t=='script':self.inscript=False
 def handle_data(self,s):
  if self.inscript:self.scripts.append(s)
pages={}
for p in files:
 if p.suffix=='.html':l=Links();l.feed(p.read_text(encoding='utf-8'));pages[p]=l
for p,l in pages.items():
 if len(l.ids)!=len(set(l.ids)):raise AssertionError('Repeated HTML id '+str(p))
 for link in l.links:
  u=urlsplit(link)
  if u.scheme or u.netloc or link.startswith('//'):continue
  dest=(p.parent/unquote(u.path)).resolve() if u.path else p
  if dest.is_dir():dest/='index.html'
  if not dest.exists() or ROOT.resolve() not in dest.resolve().parents:raise AssertionError(f'Missing/out-of-package link {p}: {link}')
  if u.fragment and dest in pages and unquote(u.fragment) not in pages[dest].ids:raise AssertionError('Absent fragment '+link)
ck('HTML links',True,f'{len(pages)} HTML pages have unique IDs and resolved in-package links')
tmp=ROOT/'validation/index-syntax.tmp.js';tmp.write_text('\n'.join(pages[ROOT/'index.html'].scripts),encoding='utf-8');proc=subprocess.run(['node','--check',str(tmp)],capture_output=True,text=True);tmp.unlink();ck('Owner JS',proc.returncode==0,proc.stderr or 'All emitted scripts parsed')
from theme_refresh import SLUGS
t=load('themes/validation.json');ck('Official theme checker',{x['slug'] for x in t['shopify_cli']['results']}==set(SLUGS) and all(x['errors']==x['warnings']==x['info']==0 for x in t['shopify_cli']['results']),'Eight native marketplace themes have zero official Theme Check findings; Shopify runtime is pending')
w=load('outputs/lucknow-launch/workbook-validation.json');ck('Workbook arithmetic',w['scenario_test']=='passed' and w['shipping_fee_test']=='passed','Controlled fee, blank-input, failure and release guards checked; actual production costs absent')
(ROOT/'validation/original-serialized-meshes.json').write_text(json.dumps(dict(meshes=meshes,physical_tests=False,self_intersections_tested=False),indent=2),encoding='utf-8')
report=dict(date='2026-11-25',status='ORIGINAL-ONLY DIGITAL PREPARATION, NOT RELEASED PRODUCTS',checks=checks,market_observations=78,catalog_briefs=240,departments=12,original_core_families=7,linked_original_cad_candidates=10,original_nonhome_stls=59,original_home_component_stls=960,references='Shared scans and nonexclusive files are outside this package in a reference-only workspace folder.',model_reviews=['Astra market research reviewed by Terra and primary agent','Sol themes and original games reviewed by Terra/primary agent','Primary original devotional studies reviewed by Terra','Terra original campus/robot reviewed by primary agent','Primary catalog, workbook and UI reviewed by Astra/Sol','Astra exclusive commission brief reviewed against official sources by primary agent'],limits=['Original source records and local hashes do not prove worldwide legal novelty.','Four modern Ganesha forms are related basic studies; Traditional Devotional needs separate original detailed sculpting and expert review.','No physical samples, slicer costing, specialist approvals, certified toy release, final prices or real product photos.','240 concepts are not hundreds of sale-ready products per department.','Shopify account-side import, Liquid/cart/checkout, tax, payment/refund and contact tests remain pending.'])
from theme_release_record import record_theme_evidence
report['detail_edition']={'models':len(detail),'print_tested':False,'manifest':'production-original/detail-edition/manifest.json'}
report=record_theme_evidence(report)
(ROOT/'validation/final-validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8');print(json.dumps(dict(stls=len(meshes),original_nonhome=len(new),catalog=240,linked=10,html_pages=len(pages),checks=len(checks))))
