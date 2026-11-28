"""Apply the owner's original-only product policy to regenerated owner pages."""
from pathlib import Path
import json,re,html,csv,hashlib

def apply_overlay(root):
 root=Path(root);asset=json.loads((root/'production-original/original-assets.json').read_text(encoding='utf-8'))
 data=json.loads((root/'catalog/broad-assortment.json').read_text(encoding='utf-8'))
 n=len(asset['assets']);families=asset['design_families'];meshes=asset['stl_files']
 path=root/'index.html';s=path.read_text(encoding='utf-8')
 s=re.sub(r'(<section id="catalog" class="section"><h2>Broad product and commission catalog</h2>)<p>.*?</p>',
  r'\1'+f'<p>These 240 concepts span twelve departments. {n} currently link original CAD prototypes from {families} families; {240-n} need original design work or an exclusive sculpt commission. Colours, sizes and shared geometry are not extra researched products. Every product still requires sample, cost, quality and release approval. Shared scans, downloaded sculpts and standard merchant libraries are excluded from the store.</p>',s,count=1,flags=re.S)
 new_files=f'''<section id="files" class="section"><h2>Original design and manufacturing files</h2><p>All current production geometry was authored in this workspace from mathematical construction. No downloaded mesh, museum scan, product-photo tracing or ordinary merchant library is linked as store stock. Shared files were moved outside this package into the separate reference-only workspace folder.</p><div class="grid two"><div class="card"><h3>Original product prototypes</h3><p>{families} families / {n} catalog candidates / {meshes} STL files: one Ganesha-inspired study family with four silhouette variations, four coordinated chess collections, an imaginary courtyard campus and a static explorer robot. CAD previews show the exported geometry. They are unprinted studies, not proof of premium sculpt quality, correct ritual use, certification or demand.</p><div class="links"><a href="production-original/original-assets.json">Original asset register</a><a href="operations/original-asset-register.csv">File fingerprints and source records</a><a href="production-original/devotional/model-manifest.json">Devotional source and checks</a><a href="production-original/games/README.md">Chess assembly guide</a></div></div><div class="card"><h3>Original home appendix and commissioned work</h3><p>The earlier 960 original component STLs form a home manufacturing appendix with 720 size configurations and matching CAD previews. It is one department using shared profile families. For fine devotional and collector art, the commissioning brief sets original concept, editable source, review, rights assignment and physical sample requirements.</p><div class="links"><a href="production/docs.html">Home CAD notes</a><a href="production/mesh-validation.json">Home mesh register</a><a href="operations/exclusive-design-commissioning.html">Exclusive-design commissioning brief</a><a href="operations/exclusive-design-commissioning.json">Structured brief and official sources</a></div></div></div><p class="notice">Original source and file fingerprints document what was created here. They do not certify worldwide legal novelty or prevent independently similar designs. Obtain the agreed written rights from commissioned artists and complete relevant clearance before making an exclusivity claim.</p></section>'''
 s=re.sub(r'<section id="files" class="section">.*?</section>',new_files,s,count=1,flags=re.S)
 cards=''.join('<article class="card"><a href="'+html.escape(a['preview'],quote=True)+'"><img src="'+html.escape(a['preview'],quote=True)+'" alt="Original mesh CAD preview of '+html.escape(a['title'],quote=True)+'; unprinted study" style="width:100%;height:auto" loading="lazy"></a><h3>'+html.escape(a['title'])+'</h3><p class="small">'+html.escape(a['product_id'])+' · Unprinted original CAD study</p><a href="#catalog" data-original-id="'+a['product_id']+'">Review original files and requirements</a></article>' for a in asset['assets'])
 gallery=f'<section id="original-prototypes" class="section"><h2>Original CAD prototypes to review</h2><p>{families} families, {n} candidates. These are exact mesh renders with proposed appearance, not manufactured product photos. The four devotional forms are related variations of one rounded study family, requiring artistic and iconographic refinement. No retail price or stock is approved.</p><div class="grid">{cards}</div></section>'
 s=s.replace('<section id="research" class="section">',gallery+'<section id="research" class="section">',1)
 s=s.replace('all require sourcing and samples','all require sampling and release approval')
 s=s.replace('a Ganesha candidate now includes an acquired source mesh','a Ganesha candidate now includes original procedural source')
 s=s.replace('no paid design membership has been bought','no nonexclusive model library is part of the production plan')
 s=s.replace('original/licensed','original')
 s=s.replace('Exact paid designs or written commercial permissions for devotional, collector and other selected premium products.','Original CAD refinement or signed exclusive commissions for devotional, collector and other selected premium products.')
 s=s.replace('48 sampling candidates</a>','48 sampling candidates</a><a href="operations/exclusive-design-commissioning.html">Original-design commissioning</a>',1)
 s=s.replace('7 families, 10 candidates.','7 families, 10 candidates. Traditional Devotional and Modern Devotional are separate collection lines.')
 extra="<script>document.querySelectorAll('[data-original-id]').forEach(a=>a.onclick=()=>openBrief(a.dataset.originalId));</script>"
 s=s.replace('</body>',extra+'</body>');path.write_text(s,encoding='utf-8')
 # Replace author-facing old sourcing guidance rather than suggesting shared files.
 path=root/'operations/handbook.html';s=path.read_text(encoding='utf-8')
 s=re.sub(r'<div class="step"><h3>Secure exact design rights and files</h3>.*?</div>',
  '<div class="step"><h3>Create original designs and secure commissioned rights</h3><p>Every sellable mesh must be authored specifically for this brand or created under the agreed exclusive commission. Do not use a shared scan, CC0 model, nonexclusive merchant file, trace, resize or remesh as an exclusive store design. Preserve editable source, sketches, file history and review evidence. For hired artists, agree the actual ownership, rights, territory, term, production partners and image permissions in a signed instrument.</p><p><a href="exclusive-design-commissioning.html">Use the four artist-ready briefs and rights schedule</a>, including distinct Traditional and Modern Devotional directions. File fingerprints support version custody; they do not prove worldwide novelty. Public product and model research is a benchmark only.</p></div>',s,count=1,flags=re.S)
 s=s.replace('a licensed Ganesha','an original Ganesha').replace('an original/licensed Ganesha','an original Ganesha')
 s=s.replace('Secure exact design rights and files','Create original designs and commissioned rights')
 s=s.replace('one actual source model','one original source model')
 s=s.replace('licensed design fees','original design and exclusive commissioning fees').replace('current licensed file','current approved original file').replace('design-licence expiry','commission rights and source custody')
 s=s.replace('No margin claim is made','No margin claim is made')
 s=s.replace('<h2>Daily operating rhythm</h2>','<h2>Originality and image rules</h2><p>Use original CAD renders or original commissioned photography of the real sample. No copied product photos, traced commercial designs, imported base meshes or rebranded public files. General cultural motifs may inform independently developed work. The current procedural studies need art review and market tests; global legal exclusivity is not established by the source code or a hash.</p><h2>Daily operating rhythm</h2>')
 path.write_text(s,encoding='utf-8')
 # Record source authorship method honestly; no imaginary signed human assignment.
 target=root/'operations/original-asset-register.csv'
 if not target.exists():
  rows=[]
  for a in asset['assets']:
   for f in a['stl_files']:
    p=root/f;rows.append([a['product_id'],a['design_family'],f,hashlib.sha256(p.read_bytes()).hexdigest(),a['editable_source'],'Procedural code authored in workspace with AI assistance','PENDING','PENDING','PENDING'])
  with target.open('w',encoding='utf-8-sig',newline='') as f:
   w=csv.writer(f,lineterminator='\n');w.writerow(['Product ID','Design family','Geometry path','SHA256','Editable source','Creation method','Art quality review','Prior-art and rights review','Owner release']);w.writerows(rows)
 # Current scope supplements historic government/source checklists.
 p=root/'research/launch-requirements.json';x=json.loads(p.read_text(encoding='utf-8'))
 x['brand_originality_requirement']={'effective':'2026-11-23','action':'Only original brand-authored or exclusively commissioned product geometry and original images. Shared scans, CC0 and nonexclusive merchant libraries are reference-only. Keep source history, actual rights agreements, clearance and sample evidence.','brief':'../operations/exclusive-design-commissioning.html'}
 p.write_text(json.dumps(x,ensure_ascii=False,indent=2),encoding='utf-8')
 print(f'Original-only owner pages: {families} families, {n} candidates, {meshes} mesh files.')
