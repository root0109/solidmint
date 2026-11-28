"""Run official Theme Check without suppressions; save raw and aggregate findings."""
import argparse,hashlib,json,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from theme_refresh import PACK,THEMES,SLUGS
from marketplace_brand import RELEASE_DATE
from shopify_tools import shopify_command
def main(cli=None):
 command=shopify_command(cli)
 out=PACK/'validation/marketplaces/theme-check';out.mkdir(parents=True,exist_ok=True)
 version=subprocess.run([*command,'version'],capture_output=True,text=True,encoding='utf-8',errors='replace',check=True).stdout.strip()
 def check(slug):
  p=subprocess.run([*command,'theme','check','--path',str(THEMES/'source'/slug),'--output','json','--no-color'],capture_output=True,text=True,encoding='utf-8',errors='replace')
  (out/f'{slug}.stdout.json').write_text(p.stdout,encoding='utf-8');(out/f'{slug}.stderr.txt').write_text(p.stderr,encoding='utf-8')
  data=json.loads(p.stdout);result=data.get('result',data)
  source=THEMES/'source'/slug
  digest=hashlib.sha256()
  for file in sorted(source.rglob('*')):
   if file.is_file():digest.update(file.relative_to(source).as_posix().encode()+b'\0'+file.read_bytes()+b'\0')
  return {'slug':slug,'valid':result['valid'],'errors':result['errorCount'],'warnings':result['warningCount'],'info':result['infoCount'],'exit_code':p.returncode,'source_digest_sha256':digest.hexdigest(),'issues':result['issues']}
 with ThreadPoolExecutor(max_workers=3) as pool:results=list(pool.map(check,SLUGS))
 report={'scope':'Eight marketplace-style physical-product themes','date':RELEASE_DATE,'shopify_cli':{'version':version,'command':'shopify theme check --path themes/source/<slug> --output json --no-color','results':results},'checks':['Official Shopify Theme Check without suppression configuration','Exact native ZIP/source parity, JSON schema references and local links via theme_validate.py'],'live_shopify_store_tested':False,'limits':['A Shopify account is not connected. Native store upload, Liquid rendering, cart, tax, payment, refund and contact delivery need store-side verification.','Offline previews show the catalogue and demo bag with no images. The Shopify templates support merchant product media.'],'design_research':'../research/marketplace-storefronts.md'}
 (THEMES/'validation.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
 print(json.dumps([x if x['issues'] else {k:v for k,v in x.items() if k not in {'issues','source_digest_sha256'}} for x in results],indent=2))
 if any(x['exit_code'] or x['errors'] or x['warnings'] or x['info'] or not x['valid'] for x in results):raise SystemExit(1)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--cli',type=Path);main(p.parse_args().cli)
