"""Package final deliverables without runtime dependencies or generated caches."""
from pathlib import Path
import os,json,hashlib
from zipfile import ZipFile,ZIP_DEFLATED
from marketplace_brand import RELEASE_DATE
from production_inventory import verify_production_inventory
from release_evidence import require_current_evidence
ROOT=Path(__file__).resolve().parents[1];DEST=ROOT.parent/'SOLIDMINT-launch-package.zip'
TEMP=DEST.with_suffix('.building.zip')
require_current_evidence(ROOT)
verify_production_inventory(ROOT)
items=[]
for base,dirs,names in os.walk(ROOT,followlinks=False):
 dirs[:]=[x for x in dirs if x not in {'node_modules','__pycache__','.git','.runtime','reference-only'}]
 for name in names:
  if name.startswith('.') or name.endswith(('.inspect.ndjson','.tmp.js')) or (name.startswith('form-and-field-') and name.endswith('.zip')):continue
  p=Path(base)/name
  if p.is_file():items.append(p)
manifest=[dict(path=p.relative_to(ROOT).as_posix(),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in sorted(items) if p.name!='package-manifest.json']
(ROOT/'package-manifest.json').write_text(json.dumps(dict(date=RELEASE_DATE,files=manifest),indent=2),encoding='utf-8')
if ROOT/'package-manifest.json' not in items:items.append(ROOT/'package-manifest.json')
with ZipFile(TEMP,'w',compression=ZIP_DEFLATED,compresslevel=5,allowZip64=True) as z:
 for p in sorted(items):z.write(p,p.relative_to(ROOT).as_posix())
with ZipFile(TEMP) as z:
 names=z.namelist()
 if any('node_modules' in n.split('/') or '..' in n.split('/') or 'stl-sourcing' in n.split('/') or 'mia-ganesha' in n for n in names):raise RuntimeError('Unsafe/nonexclusive archive path')
 if set(names)!={x['path'] for x in manifest}|{'package-manifest.json'}:raise RuntimeError('Archive member set differs from manifest')
 for item in manifest:
  data=z.read(item['path']) # Full read validates each member CRC as well.
  if len(data)!=item['bytes'] or hashlib.sha256(data).hexdigest()!=item['sha256']:raise RuntimeError('Archive digest mismatch: '+item['path'])
 count=len(names)
require_current_evidence(ROOT)
TEMP.replace(DEST)
result=dict(archive=str(DEST),files=count,bytes=DEST.stat().st_size,sha256=hashlib.sha256(DEST.read_bytes()).hexdigest(),verification='All member CRCs and exact SHA256 manifest digests checked; shared geometry excluded')
(ROOT.parent/'release-verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
print(json.dumps(result))
