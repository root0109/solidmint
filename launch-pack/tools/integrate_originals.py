"""Link only independently authored procedural assets to the broad store plan."""
from pathlib import Path
import json,csv,html,hashlib,re
ROOT=Path(__file__).resolve().parents[1];CAT=ROOT/'catalog';ORIG=ROOT/'production-original'
def load(p):return json.loads(p.read_text(encoding='utf-8'))
def save(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
def csvwrite(p,rows,headers):
 with p.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=headers,lineterminator='\n');w.writeheader();w.writerows(rows)
items=load(CAT/'broad-assortment.json');byid={x['id']:x for x in items};assets=[]
dept_notes={d['id']:d['release_notes'] for d in load(CAT/'departments.json')}
seed=CAT/'shopify-broad-unpriced-drafts.csv'
with seed.open(encoding='utf-8-sig',newline='') as f:
 reader=csv.DictReader(f);sh=reader.fieldnames;rows=list(reader)
if 'Price' in sh:raise ValueError('This unpriced seed must not include a price column')
if len(rows)!=len(items) or len({r['SKU'] for r in rows})!=len(rows) or {r['SKU'] for r in rows}!=set(byid):
 raise ValueError('Seed SKU set must exactly match unique catalog IDs before updating any output')
rows_by_sku={r['SKU']:r for r in rows}
def attach(pid,name,files,image,manifest,source,notes,family,dimensions=None):
 p=byid[pid]
 for f in files+[image,manifest,source]:
  resolved=(ROOT/f).resolve()
  if not resolved.is_file():raise FileNotFoundError(f)
  if ORIG.resolve() not in resolved.parents:raise ValueError('Asset must resolve inside the original-production folder')
 p.update(title=name,handle=re.sub(r'[^a-z0-9]+','-',name.lower()).strip('-'),
  scope='Original procedural CAD created for this workspace. Unprinted sample candidate; not a finished retail product.',
  status='ORIGINAL_CAD_EXPORTED_SAMPLE_AND_CLEARANCE_PENDING',
  licence_status='ORIGINAL_SOURCE_RECORDED_PRIOR_ART_AND_RIGHTS_REVIEW_PENDING',
  stl_status='ORIGINAL_PROCEDURAL_STL_AVAILABLE_NOT_PRINT_TESTED',stl_files=files,
  image=image,image_status='EXACT_ORIGINAL_MESH_CAD_NOT_PRODUCT_PHOTO',provenance=manifest,
  editable_source=source,original_design_family=family,specialist_note=dept_notes[p['department_id']]+' '+notes)
 p['release_gates']=list(dict.fromkeys(p['release_gates']+['original-source-history-and-prior-art-review','no-shared-mesh-or-image-copy','independent-art-quality-review']))
 if dimensions:
  p['width_mm'],p['depth_mm'],p['height_mm']=dimensions;p['dimensions_basis']='Nominal CAD envelope; physical sample and tolerances unmeasured'
 assets.append(dict(product_id=pid,design_family=family,title=name,stl_files=files,preview=image,manifest=manifest,editable_source=source,
  originality='Authored here using mathematical construction; no external geometry or product-image tracing. Common ideas and local hashes do not establish global legal novelty.',
  sample_approved=False,physical_photo=False))

dev=load(ORIG/'devotional/model-manifest.json')
for pid,d in zip(['FF-DEV-001','FF-DEV-002','FF-DEV-003','FF-DEV-005'],dev['designs']):
 attach(pid,d['name']+' — Ganesha-inspired CAD study',[d['stl']],d['preview'],'production-original/devotional/model-manifest.json',d['source'],d['disclosure'],
 'ORIGINAL-GANESHA-STUDY-FAMILY',d['serialized_checks']['dimensions_mm'])
games=load(ORIG/'games/games-catalog.json')
for pid,g in zip(['FF-GAM-001','FF-GAM-002','FF-GAM-003','FF-GAM-004'],games):
 paths=sorted((ORIG/'games'/g['stl_directory']).glob('*.stl'))+[ORIG/'games'/g['shared_bridge']]
 attach(pid,g['title']+' — original CAD prototype',[p.relative_to(ROOT).as_posix() for p in paths],
  'production-original/games/'+g['image'],'production-original/games/games-manifest.json','production-original/games/build_games.py',
  'Complete concept is a 32-piece set with four 208mm quadrants forming a 416mm board, 64 tile inserts and four bridge copies. Read the bill of quantities and test mating parts before full printing.',
  'ORIGINAL-CHESS-'+g['handle'],[416,416,None])
for pid,folder,title,family in [
 ('FF-ARC-001','scale-displays','Courtyard Campus — original imaginary architecture study','ORIGINAL-COURTYARD-CAMPUS'),
 ('FF-COL-007','inert-props','Explorer Totem — original static robot study','ORIGINAL-EXPLORER-TOTEM')]:
 m=load(ORIG/folder/'model-manifest.json')
 paths=['production-original/'+folder+'/'+x['path'] for x in m['components']]
 attach(pid,title,paths,'production-original/'+folder+'/'+m['preview'],'production-original/'+folder+'/model-manifest.json',
  'production-original/scale-displays/generate.py',m['limits']+' '+m['assembly'],family)

for p in items:
 if p['department_id']=='devotional':p['devotional_line']='Modern Devotional — original CAD study' if p['stl_files'] else 'Traditional Devotional — original sculpt commission brief'
save(CAT/'broad-assortment.json',items);save(CAT/'launch-candidates.json',[p for p in items if p['pilot_candidate']])
headers=['id','department','title','production_route','buyer','status','price_inr','price_basis','licence_status','stl_status','image_status','specialist_note']
csvwrite(CAT/'broad-product-briefs.csv',[{k:p[k] for k in headers} for p in items],headers)
rows=[]
for p in items:
 row=rows_by_sku[p['id']]
 row.update({'Status':'draft','Published on online store':'false','Inventory quantity':'0','Inventory tracker':'shopify','Continue selling when out of stock':'deny'})
 row['Title']=p['title'];row['URL handle']=p['handle']
 row['Tags']=p['department_id']+', original-design-required, unpriced-draft'+(', original-cad-prototype' if p['stl_files'] else '')
 if p['department_id']=='devotional':row['Tags']+=', '+('modern-devotional' if p['stl_files'] else 'traditional-devotional')
 row['Description']=f'<p>{html.escape(p["title"])}.</p><p>Original design programme. Material, dimensions, included components, finish, price and production schedule require a finished sample and approval before sale.</p><p>{html.escape(p["specialist_note"])}</p>'
 rows.append(row)
csvwrite(seed,rows,sh)
summary=load(CAT/'broad-summary.json');summary.update(original_cad_candidates=len(assets),original_design_families=len({a['design_family'] for a in assets}),
 original_nonhome_stl_files=len(list(ORIG.rglob('*.stl'))),briefs_without_original_mesh=sum(not p['stl_files'] for p in items),
 originality_policy='Store STL files must be independently authored for this brand or exclusively commissioned. Shared, CC0 and nonexclusive merchant models are reference-only outside this release. Original renders or actual photography only; no copied product photos.',
 explanation='240 concepts across 12 departments; 10 currently link original procedural CAD, representing 7 families including four Ganesha study variations. All remain unprinted and unapproved. Local source provenance does not prove global legal exclusivity.')
save(CAT/'broad-summary.json',summary)
save(ORIG/'original-assets.json',dict(date='2026-11-23',policy=summary['originality_policy'],design_families=summary['original_design_families'],catalog_candidates=len(assets),
 stl_files=summary['original_nonhome_stl_files'],assets=assets,limits='Procedural source was created here; physical quality, Indian-market premium positioning, legal novelty and sale readiness remain unverified. Sources and images are original authoring outputs, not a legal exclusivity certificate.'))
print(json.dumps({k:summary[k] for k in ['original_cad_candidates','original_design_families','original_nonhome_stl_files','briefs_without_original_mesh']}))
