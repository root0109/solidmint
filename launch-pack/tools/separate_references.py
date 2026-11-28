"""One-time reversible separation of nonexclusive files from brand deliverables."""
from pathlib import Path
import shutil
PACK=Path(__file__).resolve().parents[1];WORK=PACK.parent.resolve();REF=WORK/'reference-only'
def within(p):
 q=p.resolve()
 if q!=WORK and WORK not in q.parents:raise RuntimeError('Target outside workspace')
 return q
REF.mkdir(exist_ok=True)
def move(src,dst):
 within(src);within(dst)
 if src.exists():
  if dst.exists():raise RuntimeError('Refusing to overwrite '+str(dst))
  dst.parent.mkdir(parents=True,exist_ok=True);shutil.move(str(src),str(dst))
move(PACK/'stl-sourcing',REF/'stl-sourcing')
move(PACK/'catalog/images/ganesha-museum-cad.png',REF/'catalog/images/ganesha-museum-cad.png')
move(PACK/'tools/sync_museum_provenance.py',REF/'tools/sync_museum_provenance.py')
for p in (PACK/'validation').glob('ganesha*'):
 move(p,REF/'validation'/p.name)
for name in ['package-release-review.json','expanded-catalog-review.json']:
 move(PACK/'validation'/name,REF/'validation'/name)
old=WORK/'FORM-FIELD-launch-package.zip';legacy=REF/'legacy-package-before-original-only-rule.zip'
if old.exists() and not legacy.exists():move(old,legacy)
(REF/'REFERENCE-ONLY.txt').write_text('REFERENCE ONLY. These shared/CC0/merchant files and the historic package are not original brand assets. They are excluded from the current Shopify catalog and original-only release. Do not sell or present them as exclusive to this brand. The legacy package is superseded and may contain historical drafts.\n',encoding='utf-8')
print('Nonexclusive geometry separated into '+str(REF))
