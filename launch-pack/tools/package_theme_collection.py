"""Create a small upload bundle containing all eight native theme ZIPs."""
import hashlib,json
from zipfile import ZipFile,ZIP_DEFLATED
from marketplace_brand import COMPANY, DOMAIN, NAME, RELEASE, RELEASE_DATE, theme_zip
from marketplace_site import read_content, render_copy_kit
from release_evidence import require_current_evidence
from theme_refresh import PACK,THEMES,SLUGS
from theme_zip_format import write_member

def main():
 require_current_evidence(PACK)
 dest=PACK.parent/'SOLIDMINT-eight-shopify-themes.zip'
 temp=dest.with_suffix('.building.zip')
 readme=f'''{NAME.upper()} | EIGHT SHOPIFY THEMES FOR PHYSICAL PRODUCTS
Release {RELEASE} ({RELEASE_DATE}). Operator {COMPANY}. Planned address {DOMAIN}.

EXTRACT THIS COLLECTION, THEN UPLOAD ONE OF THE EIGHT NESTED THEME ZIP FILES.
The collection ZIP itself is not a Shopify theme.

Bazaar, Market and Atlas are the retained looks with upgraded shopping features.
Gridline, Exchange, Blockparty, Gather and Switchyard are the new designs.
Each theme has four Shopify product shelves and an adjustable department menu.

1. In your Shopify admin, open Online Store > Themes and add/import a theme ZIP.
2. Pick one extracted solidmint-[name].zip and keep it as a draft.
3. Open site-content/publish.html to add the eight Shopify Pages and four policies.
   Replace the bracketed details and publish the approved content. The footer
   automatically links the published pages when you use the supplied handles.
4. Import the draft products from the full package. Test footer links, variants,
   cart, payment, shipping, tax, contact and the Google setup in the launch guide.
5. Publish only after those store-side checks.

Product pages use Shopify media, prices, options, inventory and specifications.
Each theme includes the Solidmint mark, favicon and storefront icons. Theme settings
> Brand lets you use a custom logo or favicon. The brand folder contains the logo
and icon files for Shopify's checkout and accounts editor.
The complete launch package adds a 37-item physical product draft import, a blank
product media template, local storefront previews and owner documentation.
Add your approved photos, prices and stock to the draft products in Shopify.
'''
 members={'READ-ME-FIRST.txt':readme.encode()}
 for slug in SLUGS:
  path=THEMES/theme_zip(slug)
  with ZipFile(path) as z:assert z.testzip() is None
  members[path.name]=path.read_bytes()
 for name in ('solidmint-mark.svg','solidmint-logo.svg','solidmint-logo.png','solidmint-icon.png'):
  members['brand/'+name]=(THEMES/'brand'/name).read_bytes()
 for name in ('guide.css','content.json','launch.md'):
  members['site-content/'+name]=(THEMES/'site-content'/name).read_bytes()
 members['site-content/publish.html']=render_copy_kit(read_content(THEMES),include_previews=False).encode()
 manifest={'date':RELEASE_DATE,'brand':NAME,'operator':COMPANY,'planned_domain':DOMAIN,'version':RELEASE,'kind':'Eight separately uploadable Shopify themes for finished physical products','files':[{'path':name,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()} for name,data in members.items()]}
 members['manifest.json']=json.dumps(manifest,indent=2).encode()
 with ZipFile(temp,'w',ZIP_DEFLATED,compresslevel=5) as z:
  for name,data in members.items():write_member(z,name,data)
 with ZipFile(temp) as z:
  assert set(z.namelist())==set(members) and z.testzip() is None
  for name,data in members.items():assert z.read(name)==data
 require_current_evidence(PACK)
 temp.replace(dest)
 result={'archive':str(dest),'bytes':dest.stat().st_size,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'members':len(members),'validation':'Full CRC and exact source readback','upload_instructions':'Extract, then upload one nested native theme ZIP.'}
 (PACK.parent/'theme-collection-verification.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
 print(json.dumps(result))
if __name__=='__main__':main()
