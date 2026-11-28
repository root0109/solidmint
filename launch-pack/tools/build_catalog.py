"""Build proposed native Shopify catalog and shared original geometry recipes.

These are design configurations, not stock, sales evidence or print approvals.
Run with standard Python. Image embedding is a separate explicit mapping step.
"""
from pathlib import Path
import csv, json, html, argparse

ROOT = Path(__file__).resolve().parents[1]
CAT = ROOT / 'catalog'
CAT.mkdir(parents=True, exist_ok=True)
DATE = '2026-11-22'
FINISHES = [('Ivory', 'IV'), ('Graphite', 'GR'), ('Terracotta', 'TC')]
# Original sampled radius envelopes, bottom to top. All profiles are positive.
PROFILES = [
 ('Sarai', 'Balanced column', [0.82,0.86,0.89,0.92,0.95,0.98,1.0]),
 ('Kamal', 'Lotus bowl', [0.50,0.64,0.79,0.92,0.99,1.0,0.96]),
 ('Mehr', 'Soft shoulder', [0.66,0.86,1.0,0.98,0.85,0.65,0.56]),
 ('Baoli', 'Stepped silhouette', [0.96,0.96,0.84,0.84,0.71,0.71,0.59]),
 ('Lehar', 'Wave vessel', [0.70,0.91,1.0,0.88,0.72,0.81,0.92]),
 ('Chand', 'Moon form', [0.56,0.84,0.98,1.0,0.93,0.76,0.52]),
 ('Aangan', 'Courtyard flare', [0.56,0.59,0.65,0.74,0.85,0.96,1.0]),
 ('Rekh', 'Waisted column', [0.91,0.86,0.72,0.64,0.73,0.88,1.0]),
 ('Gumbad', 'Dome shoulder', [0.84,0.96,1.0,0.96,0.84,0.63,0.48]),
 ('Taal', 'Rhythmic contour', [0.75,0.96,0.81,1.0,0.81,0.96,0.75]),
]
TEXTURES = [
 ('Reed','fluted',24,0.028,0),
 ('Petal','scalloped',12,0.045,0),
 ('Spiral','spiral',18,0.032,0.65),
 ('Facet','faceted',12,0.018,0),
]
CATEGORIES = [
 dict(slug='sculptural-vessels',code='VES',name='Sculptural vessels',noun='Dry arrangement vessel',
      sizes=[(130,160),(165,200),(200,240)],price=[3490,5490,7990],kind='vessel',
      use='Display dry stems or as a standalone object. Use a separate sealed glass insert for fresh flowers; no insert is included.',
      care='Wipe gently with a soft damp cloth. Keep indoors, away from direct sunlight and heat. Not for food, hot liquids or open flames.'),
 dict(slug='sculptural-cachepots',code='POT',name='Sculptural cachepots',noun='Indoor cachepot',
      sizes=[(140,130),(180,170),(220,210)],price=[3290,4990,7490],kind='cachepot',
      use='An indoor decorative outer pot. A separate nursery pot and waterproof liner are required and are not included. Remove the inner pot for watering.',
      care='Wipe with a soft damp cloth. Do not plant directly into the shell. Protect furniture from moisture; keep away from sun and heat.'),
 dict(slug='decorative-shades',code='SHA',name='Decorative shade shells',noun='Decorative shade shell',
      sizes=[(150,140),(190,180),(230,220)],price=[3990,5990,8990],kind='shade',
      use='Decorative shell only. No lamp holder, bulb, wiring, suspension or electrical fitting is supplied. Nominal bottom opening is 50 mm; verify compatibility and heat clearance with a qualified lighting fabricator before use.',
      care='Lighting integration and heat testing are required before sale. No safe bulb wattage or electrical certification is claimed. Never use incandescent, halogen, candles or other hot light sources.'),
 dict(slug='wall-art',code='WAL',name='Architectural reliefs',noun='Sculptural relief panel',
      sizes=[(160,16),(200,20),(240,24)],price=[3990,5990,8490],kind='relief',
      use='One decorative relief panel. Group several panels to create a larger installation. Mounting hardware, adhesive and installation are not included; substrate-specific mounting must be designed and tested.',
      care='Dust gently. Indoor decorative use only. No structural, fire, acoustic or outdoor performance is claimed.'),
 dict(slug='tabletop-sculptures',code='SCL',name='Tabletop sculptures',noun='Sculptural totem',
      sizes=[(110,160),(145,200),(180,240)],price=[3990,6490,9490],kind='sculpture',
      use='An abstract tabletop object for consoles, shelves and reception spaces. Not a toy, bookend, handle or load-bearing object.',
      care='Place on a level stable surface and dust with a soft cloth. Keep away from children, direct sun and heat. Stability and tip testing are required before release.'),
 dict(slug='desk-collections',code='DSK',name='Executive desk collections',noun='Three-piece desk collection',
      sizes=[(80,90),(100,110),(120,140)],price=[4490,6990,9990],kind='desk-set',
      use='Three graduated open holders for a desk or reception counter. Dimensions refer to the largest component; the two others are 85% and 70% of its dimensions. No stationery or personalisation is included.',
      care='Indoor organisation only. Wipe gently; do not use for food, liquids or hot objects. Branding is a separately scoped custom service.'),
]

def dump_csv(path, rows, headers):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=headers,lineterminator='\n'); w.writeheader();w.writerows(rows)

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--image-map',type=Path)
    args=parser.parse_args();image_map={}
    if args.image_map:
        for r in csv.DictReader(args.image_map.open(encoding='utf-8-sig')):
            image_map[r['product_id']]=r['image_url']
    recipes=[];products=[];variants=[];shortlist=[]
    for c in CATEGORIES:
      for pi,(name,profile_label,profile) in enumerate(PROFILES):
       for ti,(texture,texture_kind,freq,amp,twist) in enumerate(TEXTURES):
        for si,(width,height) in enumerate(c['sizes']):
         size=['Compact','Signature','Statement'][si]
         pid=f"FF-{c['code']}-{pi+1:02d}{ti+1}{si+1}"
         handle=f"{name}-{texture}-{c['slug']}-{size}".lower()
         title=f"{name} {texture} {c['noun']} — {size}"
         selected=(pi in [0,1,4,6] and ti==0 and si==1)
         # 24 pilot candidates, shades held behind lighting integration tests.
         price=c['price'][si]+(200 if ti in [1,2] else 0)
         recipe=dict(id=pid,handle=handle,title=title,category=c['slug'],kind=c['kind'],
             silhouette=name,profileLabel=profile_label,radiusProfile=profile,
             texture=texture_kind,textureName=texture,frequency=freq,amplitude=amp,twist=twist,
             width_mm=width,height_mm=height,depth_mm=(width if c['kind']!='relief' else height),
             wall_mm=2.4 if c['kind'] in ['shade','vessel'] else 3.2,base_mm=3.2,
             opening_mm=50 if c['kind']=='shade' else None,
             components=3 if c['kind']=='desk-set' else 1,
             finish='Graphite',unit='mm',status='DESIGN_CANDIDATE_NOT_PRINT_TESTED')
         recipes.append(recipe)
         dims=f"{width} × {width} × {height} mm" if c['kind']!='relief' else f"{width} × {width} × {height} mm"
         desc=(f"<p>{html.escape(name)} pairs a {html.escape(profile_label.lower())} with {texture.lower()} detailing for contemporary Indian interiors.</p>"
               f"<p>Material specification: matte pigmented polymer (proposed PLA; production grade and colour sample to be confirmed). This is a polymer object, not ceramic or stone. Fine layer lines and minor tone variation may be visible.</p>"
               f"<ul><li>Nominal design envelope: {dims}. Confirm measured dimensions and tolerances before publication.</li>"
               f"<li>Included: {html.escape(c['noun'].lower())}; quantity {'3 components' if c['kind']=='desk-set' else '1'}.</li>"
               f"<li>{html.escape(c['use'])}</li></ul><p>Care: {html.escape(c['care'])}</p>")
         stls=[f"production/stl/{c['slug']}/{pid}{'-'+str(k) if c['kind']=='desk-set' else ''}.stl" for k in range(1,recipe['components']+1)]
         p=dict(id=pid,handle=handle,title=title,category=c['slug'],collection=c['name'],design_family=f"{c['code']}-{pi+1:02d}-{ti+1}",
           silhouette=name,texture=texture,size=size,width_mm=width,depth_mm=width,height_mm=height,
           material='Proposed matte PLA polymer — grade to confirm',pieces=recipe['components'],
           body_html=desc,proposed_price_inr=price,price_status='untested planning price, not market observation',
           stock_status='not manufactured',shopify_status='draft',pilot_candidate=selected,
           image=f"catalog/images/{pid}.png",image_type='exact CAD geometry preview; not manufactured sample photo',
           stl_files=stls,care=c['care'],use=c['use'],print_tested=False,
           commercial_rights='Original procedural geometry; no third-party design used. No exclusivity or IP clearance guarantee.',
           release_gates=['sample-print','slicer-cost','fit-and-stability','real-product-photography','pack-and-ship-test','material-label-and-tax','owner-signoff']+
             (['lighting-compatibility-and-heat-test'] if c['kind']=='shade' else [])+
             (['mounting-test'] if c['kind']=='relief' else []))
         products.append(p)
         if selected:shortlist.append(p)
         for finish,fc in FINISHES:
          variants.append(dict(product_id=pid,sku=f'{pid}-{fc}',handle=handle,finish=finish,
             proposed_price_inr=price,proposed_material='matte PLA polymer',weight_g='',
             packaged_weight_g='',sliced_hours='',landed_material_inr='',labour_minutes='',
             packaging_inr='',freight_inr='',failure_rate='',payment_fee_pct='',platform_fee_pct='',
             ad_cost_inr='',tax_rate='',hsn_code='',inventory=0,status='draft'))
    (CAT/'recipes.json').write_text(json.dumps(recipes,indent=2),encoding='utf-8')
    (CAT/'products.json').write_text(json.dumps(products,ensure_ascii=False,indent=2),encoding='utf-8')
    (CAT/'launch-shortlist.json').write_text(json.dumps(shortlist,ensure_ascii=False,indent=2),encoding='utf-8')
    if not (CAT/'variant-operations.csv').exists():
        dump_csv(CAT/'variant-operations.csv',variants,list(variants[0]))
    image_rows=[dict(product_id=p['id'],local_path=p['image'],image_url='',approval='CAD_PREVIEW_NOT_APPROVED_FOR_LIVE_SALE') for p in products]
    if not (CAT/'image-map-template.csv').exists():
        dump_csv(CAT/'image-map-template.csv',image_rows,list(image_rows[0]))
    headers=['Title','URL handle','Description','Vendor','Type','Tags','Collection','Published on online store','Status','SKU',
      'Option1 name','Option1 value','Price','Inventory tracker','Inventory quantity','Continue selling when out of stock',
      'Fulfillment service','Requires shipping','Charge tax','Product image URL','Image position','Image alt text','SEO title','SEO description']
    rows=[]
    for p in products:
      for i,(finish,fc) in enumerate(FINISHES):
        url=image_map.get(p['id'],'') if i==0 else ''
        if url and not url.startswith('https://'):raise ValueError('Image URLs must use HTTPS')
        row={k:'' for k in headers}
        row.update({'URL handle':p['handle'],'SKU':f"{p['id']}-{fc}",'Option1 name':'Finish','Option1 value':finish,
             'Price':p['proposed_price_inr'],'Inventory tracker':'shopify','Inventory quantity':0,
             'Continue selling when out of stock':'deny','Fulfillment service':'manual','Requires shipping':'true','Charge tax':'true'})
        if i==0:row.update({'Title':p['title'],'Description':p['body_html'],'Vendor':'FORM & FIELD','Type':p['collection'],
             'Tags':f"{p['category']}, design-candidate, polymer, {p['silhouette'].lower()}, {p['texture'].lower()}"+(', pilot-candidate' if p['pilot_candidate'] else ''),
             'Collection':p['collection'],'Published on online store':'false','Status':'draft',
             'Product image URL':url,'Image position':1 if url else '',
             'Image alt text':f"CAD preview of {p['title']}; sample not yet manufactured" if url else '',
             'SEO title':p['title'][:70],'SEO description':f"{p['title']}. Sculptural polymer decor for Indian interiors. Review dimensions, included items and care before ordering."[:160]})
        rows.append(row)
    output=CAT/('shopify-draft-with-images.csv' if args.image_map else 'shopify-draft-products.csv')
    dump_csv(output,rows,headers)
    short_ids={p['id'] for p in shortlist}
    dump_csv(CAT/'shopify-pilot-24-draft.csv',[r for r in rows if r['SKU'].rsplit('-',1)[0] in short_ids],headers)
    summary=dict(created=DATE,currency='INR',fulfilment_origin='Lucknow, Uttar Pradesh, India',working_brand='FORM & FIELD',
      categories=6,procedural_families=240,sized_product_configurations=len(products),finish_variants=len(variants),
      pilot_candidates=len(shortlist),manufactured_samples=0,approved_live_products=0,
      disclosure='40 procedural geometry families per category, each in 3 sizes and 3 proposed finishes; not 720 independently researched market products.',
      native_import_source='https://help.shopify.com/en/manual/products/import-export/using-csv',
      prices='Planning proposals only, inclusive/exclusive tax treatment must be configured after HSN/GST review.',
      image_import='Local CAD previews supplied. Upload approved final images to Shopify Files; use HTTPS URLs in image-map-template.csv and rerun with --image-map. Base CSV intentionally omits image values.',
      weights='Do not ship until packed weights entered; CSV omits unmeasured weights.',
      requirements='All products draft, unpublished, zero inventory, deny overselling. Review taxability/HSN/GST with accountant before activation.')
    (CAT/'catalog-summary.json').write_text(json.dumps(summary,indent=2),encoding='utf-8')
    print(json.dumps(summary))

if __name__=='__main__':main()
