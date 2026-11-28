"""A broad India assortment plan. Design briefs are not acquired printable stock.

No size/finish multiplication is counted as independent research or independent design.
Native Shopify seed rows stay unpublished and zero-stock; prices remain unset.
"""
from pathlib import Path
import csv,json,html,re
ROOT=Path(__file__).resolve().parents[1];CAT=ROOT/'catalog';CAT.mkdir(exist_ok=True)
DEPTS=[
('devotional','DEV','Devotional idols & shrine art','Fine-detail resin master or outsourced finished resin; FDM for validated large segmented forms',
 'Devotees, housewarming buyers, family shrines and institutions',
 'Sacred iconography review; commercial sculpt rights; finishing; stable base; transit test. No immersion, ritual suitability, metal or stone claim without supporting evidence.',[
 'Seated Ganesha on an original lotus pedestal','Dancing Ganesha statement sculpture','Standing Ganesha with sculpted arch','Four-armed Ganesha family shrine centrepiece','Bala Ganesha blessing study','Musician Ganesha original sculpt ensemble','Ganesha with an architectural torana backdrop','Ganesha narrative relief triptych',
 'Meditative Shiva with original mountain base','Shiva and Nandi devotional composition','Nataraja sculptural display','Ardhanarishvara commissioned study','Krishna playing flute with original landscape base','Radha Krishna devotional pair','Bal Krishna family shrine composition','Lakshmi seated on lotus','Saraswati veena composition','Ram Darbar commissioned ensemble','Hanuman devotional collector sculpture','Durga Mahishasuramardini sculpted tableau']),
('collector-figures','COL','Collector figures & dioramas','Outsourced fine-detail resin or licensed resin print; FDM bases and scenery',
 'Adult collectors, art-object buyers and original character collectors',
 'Original or explicitly licensed character IP; sculpt reproduction rights; paint master; joint and transit checks. A merchant STL licence alone does not grant franchise rights.',[
 'Original elephant guardian collector statue','Original celestial dancer art figure','Original tiger guardian character','Original cosmic explorer statue','Original deep-sea explorer diorama','Original clockwork automaton collector figure','Original forest guardian figure','Original sandstone-inspired golem sculpture','Original monsoon dragon display','Original mountain dragon display','Original peacock spirit character','Original lion sentinel sculpture','Original robotic botanist figure','Original miniature Indian street-scene diorama','Original artisan workshop miniature','Original railway-platform scene','Original space habitat diorama','Original palace courtyard scene','Original fantasy library diorama','Original wildlife conservation tableau']),
('toys-games','GAM','Premium toys, games & puzzles','FDM assemblies with validated tolerances; resin only if appropriate and tested',
 'Board-game buyers, hobbyists and intended-age users after product classification',
 'Determine intended use and age. Applicable toy BIS licence/testing, small-parts/chemical/mechanical checks, instructions and labels before sale. An adult label does not override actual intended play.',[
 'Original architectural chess pieces with coordinated board','Original Indian wildlife chess set','Original abstract geometry chess set','Original celestial chess set','Original palace-inspired chess set','Original tactile strategy game pieces','Classic pachisi sculptural board and pieces','Classic nine-mens-morris sculptural set','Original abstract checkers set','Original interlocking sculpture puzzle','Original sequential-disassembly puzzle box','Original modular labyrinth puzzle','Original articulated dragon display toy','Original articulated elephant play sculpture','Original articulated snake play sculpture','Original mechanical marble-run kit','Original hand-cranked automaton kit','Original modular city-building play kit','Original tactile geometry puzzle collection','Original cooperative balancing game']),
('cosplay-props','PRO','Cosplay & nonfunctional props','Segmented FDM shell, assembled, filled, sanded and painted',
 'Cosplayers, stage productions, photographers and adult display collectors',
 'Original or licensed visual design; exterior-only solid inert props. No firing, pressure, projectile, conversion or firearm components. Costume helmet is not protective equipment. Verify venue and carrier acceptance.',[
 'Original science-fiction costume helmet','Original space explorer costume helmet','Original fantasy ceremonial crown','Original stage shoulder armour display','Original dragon-scale costume bracers','Original fantasy staff display prop','Original sci-fi scanner prop','Original robot companion costume shell','Original oversized stage key prop','Original ceremonial shield prop','Original fantasy hammer display prop','Original dramatic mask wall-and-stage piece','Original alien communication device prop','Original space pilot chest costume plate','Original inert cartoon space blaster display','Original inert foam-free comic blaster display','Original nonfunctional retro ray-device prop','Original inert oversized stage blaster sculpture','Original cyberpunk visor costume shell','Original fantasy portal display frame']),
('architecture','ARC','Architectural & heritage models','Segmented FDM, acrylic base and outsourced detailing by brief',
 'Architects, developers, home owners, institutions and exhibitions',
 'Client-authorised CAD and image rights; approved scale/detail; confidentiality; transport crate; installation and acceptance scope. No generic STL can represent an unknown customer property.',[
 'Bespoke villa presentation model','Bespoke apartment tower sales model','Bespoke residential township model','Bespoke commercial office campus model','Bespoke industrial campus model','Bespoke school campus model','Bespoke hospital campus display model','Bespoke resort masterplan model','Bespoke landscape and garden model','Bespoke interior cutaway model','Bespoke heritage home keepsake','Bespoke courtyard house model','Bespoke temple architecture display model','Bespoke stepwell architecture model','Bespoke palace facade study','Bespoke metro-station display model','Bespoke railway-station architecture model','Bespoke exhibition pavilion model','Bespoke urban block planning model','Bespoke topographic site planning model']),
('portraits','POR','Portraits, wedding & family commissions','Consent-based sculpt; outsourced fine-detail resin and hand finishing',
 'Wedding buyers, families, pet owners and corporate recognition buyers',
 'Consent from subject or authorised person; photo rights; privacy/retention; paid sculpt proof; revision limits; realistic likeness tolerance. No identical photo-to-sculpt guarantee.',[
 'Custom Indian wedding couple portrait sculpture','Custom anniversary couple portrait','Custom family group portrait','Custom grandparents portrait sculpture','Custom parent-and-child portrait','Custom traditional bridal portrait','Custom groom portrait sculpture','Custom graduation portrait sculpture','Custom retirement portrait sculpture','Custom founder bust with plinth','Custom team recognition portrait','Custom musician portrait sculpture','Custom dancer portrait study','Custom sporting achievement portrait','Custom pet portrait sculpture','Custom pet-and-owner portrait composition','Custom memorial portrait bust','Custom first-home family diorama','Custom profession-themed portrait','Custom wedding venue and couple diorama']),
('business-displays','BIZ','Business displays & branded commissions','FDM mockup/replica with specialist finishing and outsourced signs as needed',
 'Indian brands, agencies, retailers, factories and corporate procurement',
 'Client artwork and model rights; NDA; signed proof; setup fee; unit quantities; mounting/installation and no product-performance representation.',[
 'Custom oversized cosmetic bottle display replica','Custom perfume launch display replica','Custom packaged-food display replica without food contact','Custom beverage brand display replica','Custom machinery desktop replica','Custom factory process display','Custom company milestone sculptural award','Custom employee recognition award series','Custom annual dealer award programme','Custom original founder-desk sculpture','Custom non-illuminated reception identity letters','Custom trade-show product cutaway mockup','Custom retail counter hero display','Custom electronics form mockup','Custom product presentation plinth system','Custom brand mascot physical sculpture','Custom event sponsor sculpture display','Custom sales demonstrator dummy product','Custom packaging concept physical mockup','Custom premium corporate keepsake kit']),
('scale-hobby','HOB','Scale vehicles & hobby displays','FDM/resin mixed nonfunctional display model; specialist motors excluded by default',
 'Railway hobbyists, automotive collectors, model clubs and transport businesses',
 'Model/brand reproduction permissions; scale accuracy; assembly fit; fragile parts and age classification. No safety-critical, flight-critical or road-use vehicle parts.',[
 'Original Indian-inspired locomotive static display model','Custom authorised locomotive replica','Custom passenger coach display model','Custom freight wagon display set','Custom metro coach display model','Custom rail depot diorama','Custom vintage bus display model','Custom city bus display model','Custom truck desktop replica','Custom tractor display model','Custom construction excavator display model','Custom crane display model','Custom cargo ship display model','Custom boat display model','Custom passenger aircraft static display model','Custom generic racing-car display model','Custom automotive showroom concept model','Custom non-load-bearing RC cosmetic body shell','Custom scale garage diorama','Custom railway landscape display module']),
('education-exhibits','EDU','Educational & museum displays','FDM/resin exhibit models; nonclinical demonstration only',
 'Schools, museums, training centres, universities and science exhibitions',
 'Subject expert validation; intended age and applicable toy classification; durability, small-parts, finishes and factual labels. No medical diagnosis or patient-use claim.',[
 'Large solar-system demonstration exhibit','Large lunar terrain display','Earth interior cutaway teaching model','Topographic watershed teaching exhibit','Volcano cutaway teaching exhibit','River erosion landscape exhibit','Indian landforms teaching relief','Historical fort architecture exhibit','Traditional water-harvesting exhibit','Hand-driven planetary gear exhibit','Manual differential gear teaching display','Engine cycle nonfunctional cutaway model','Wind-turbine nonfunctional exhibit','Hydropower process nonfunctional exhibit','Generic plant-cell exhibit model','Generic animal-cell exhibit model','DNA teaching sculpture','Botanical flower anatomy exhibit','Large geometric solids teaching collection','Custom museum tactile exhibit replica']),
('fashion-events','FAS','Fashion, events & statement accessories','FDM components and finishing; skin contact and attachment reviewed',
 'Designers, photographers, wedding stylists, event agencies and stage artists',
 'Original artwork; skin/edge/material checks; attachment and wear tests. No protective, medical, precious-metal or fine-jewellery material claim.',[
 'Original statement festival headpiece','Original sculptural bridal photo headpiece','Original stage costume collar','Original geometric fashion shoulder piece','Original sculptural bag shell prototype','Original runway wearable sculpture','Original ceremonial stage medallion','Original oversized photo-frame prop','Original event table identity sculpture','Original wedding monogram display','Original anniversary monogram sculpture','Original wedding photo installation elements','Original botanical event backdrop module','Original jaali event screen prototype','Original stage centrepiece sculpture','Original luxury gift presentation shell','Original designer window-display wearable','Original fashion exhibition mannequin accent','Original art necklace display sculpture','Original hair ornament presentation collection']),
('interiors','INT','Home, lighting & interior systems','FDM decorative components; electrical hardware by qualified supplier',
 'Home owners, interior designers, hospitality and commercial spaces',
 'Truthful polymer specifications, stability, mounting and pack tests. Heat/electrical integration for lighting; no open flames or unverified fire/acoustic/outdoor claims.',[
 'Original sculptural pendant shade commission','Original large table-lamp decorative shell','Original wall sconce decorative shell','Original coordinated hospitality shade collection','Original three-panel sculptural wall composition','Original modular jaali wall-art installation','Original botanical wall-relief composition','Original architectural arch wall-relief composition','Original large sculptural vessel arrangement','Original coordinated indoor cachepot arrangement','Original console sculpture composition','Original abstract tabletop collector object','Original foyer statement sculpture','Original nonstructural retail interior panel','Original desk accessories sculptural suite','Original hotel-room identity sculpture set','Original sculptural mirror surround','Original large nonstructural display riser composition','Original room nameplate and relief system','Original designer wall-clock decorative shell']),
('professional-mockups','PRF','Professional prototypes & master patterns','FDM or outsourced specialist printing after engineering review',
 'Product teams, agencies, industrial designers, artists and manufacturers',
 'Client-authorised CAD; stated tolerance and use; confidential files; paid proof and acceptance. No structural, medical, safety-critical or functional weapon components.',[
 'Consumer product appearance prototype','Ergonomic handheld appearance mockup','Exhibition equipment appearance mockup','Instrument-panel nonfunctional appearance mockup','Industrial enclosure appearance prototype','Packaging fit-check prototype','Retail fixture appearance prototype','Furniture scale appearance prototype','Sculpture casting master pattern','Cold-process nonfood mould master pattern','Foundry display pattern by reviewed brief','Artwork enlargement segmented master','Automotive styling scale appearance model','Boat styling scale appearance model','Robotics appearance shell prototype','Museum artefact handling replica by permission','Trade-show static mechanism display','Training equipment nonfunctional replica','Bespoke presentation model assembly','Client CAD cleanup and printable display master']),
]
PILOTS={'devotional':[1,2,13,19],'collector-figures':[1,5,9,14],'toys-games':[1,6,13,17],
 'cosplay-props':[1,11,15,18],'architecture':[1,3,13,20],'portraits':[1,3,5,15],
 'business-displays':[1,5,7,11],'scale-hobby':[1,4,12,18],'education-exhibits':[1,10,16,20],
 'fashion-events':[1,5,10,15],'interiors':[1,5,9,15],'professional-mockups':[1,6,9,18]}
SPECIALIST_GATES={
 'devotional':['sacred-iconography-expert-review','fragile-extremities-transit-test','ritual-use-limitations'],
 'collector-figures':['underlying-character-IP-clearance','paint-master-approval','joint-retention-and-fragility'],
 'toys-games':['actual-intended-age-and-toy-classification','applicable-BIS-licence-and-test-evidence','small-parts-chemical-and-mechanical-tests','age-instructions-and-label-review'],
 'cosplay-props':['original-visual-design-rights','solid-inert-no-projectile-no-conversion-check','costume-not-protective-label','carrier-and-venue-acceptance'],
 'architecture':['authorised-client-CAD','approved-scale-and-detail','confidentiality-and-revisions','crate-and-installation-acceptance'],
 'portraits':['subject-and-photo-consent','guardian-authority-and-minor-privacy-review-if-applicable','likeness-proof-and-revision-approval','photo-retention-and-no-publication-without-consent'],
 'business-displays':['client-logo-artwork-and-CAD-rights','approved-proof-quantity-and-scope','no-functional-product-performance-claim','installation-if-included'],
 'scale-hobby':['brand-and-model-reproduction-rights','scale-fit-and-fragility','intended-age-classification','no-safety-critical-vehicle-parts'],
 'education-exhibits':['subject-matter-expert-accuracy','actual-intended-age-and-toy-classification','applicable-BIS-if-toy','no-medical-or-patient-use'],
 'fashion-events':['skin-contact-edge-and-attachment-check','wearability-and-retention','no-protective-or-precious-material-claim'],
 'interiors':['stability-and-surface-protection','mounting-if-applicable','heat-and-electrical-integration-if-lighting','no-unverified-fire-food-outdoor-claims'],
 'professional-mockups':['client-CAD-rights-and-NDA','approved-tolerances-and-use','no-structural-medical-or-weapon-function','proof-and-acceptance-scope'],
}

def write_csv(path,rows,headers):
 with path.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.DictWriter(f,fieldnames=headers,lineterminator='\n');w.writeheader();w.writerows(rows)

def main():
 items=[];depts=[]
 for slug,code,name,route,buyer,gates,titles in DEPTS:
  depts.append(dict(id=slug,name=name,code=code,production_route=route,buyer=buyer,release_notes=gates,briefs=len(titles)))
  for i,title in enumerate(titles,1):
   pid=f'FF-{code}-{i:03d}'
   p=dict(id=pid,title=title,handle=re.sub(r'[^a-z0-9]+','-',title.lower()).strip('-'),department=name,department_id=slug,
    collection=name,production_route=route,buyer=buyer,scope='Distinct product or commission design brief; not an acquired or validated design',
    status='ORIGINAL_DESIGN_AND_SAMPLE_REQUIRED',price_inr=None,price_basis='Quote or test price required after original design, size, finishing and cost review',
    width_mm=None,height_mm=None,packed_weight_g=None,lead_time_days=None,material_grade=None,
    licence_status='ORIGINAL_CAD_OR_EXCLUSIVE_COMMISSION_REQUIRED',stl_status='ORIGINAL_CAD_NOT_YET_AUTHORED',stl_files=[],image=None,image_status='ORIGINAL_SAMPLE_PHOTO_REQUIRED',
    specialist_note=gates,release_gates=['exact-design-and-commercial-rights','intended-use-classification','expert-review-if-applicable','sample-and-slicer-cost','finish-and-tolerance','real-photo','packed-weight-and-shipping','price-tax-and-label','owner-signoff'],
    pilot_candidate=i in PILOTS[slug],pilot_basis='Editorial sampling coverage across subjects, fabrication and risk; not ranked sales or demand evidence',stock=0,published=False)
   p['release_gates']+=SPECIALIST_GATES[slug]
   items.append(p)
 (CAT/'departments.json').write_text(json.dumps(depts,ensure_ascii=False,indent=2),encoding='utf-8')
 (CAT/'broad-assortment.json').write_text(json.dumps(items,ensure_ascii=False,indent=2),encoding='utf-8')
 chosen=[p for p in items if p['pilot_candidate']]
 (CAT/'launch-candidates.json').write_text(json.dumps(chosen,ensure_ascii=False,indent=2),encoding='utf-8')
 headers=['id','department','title','production_route','buyer','status','price_inr','price_basis','licence_status','stl_status','image_status','specialist_note']
 write_csv(CAT/'broad-product-briefs.csv',[{k:p[k] for k in headers} for p in items],headers)
 # This is a seed import for a NEW store, not a live assortment or update import.
 sh=['Title','URL handle','Description','Vendor','Type','Tags','Collection','Published on online store','Status','SKU','Option1 name','Option1 value','Inventory tracker','Inventory quantity','Continue selling when out of stock','Fulfillment service','Requires shipping','Charge tax']
 rows=[]
 for p in items:
  desc=(f'<p>{html.escape(p["title"])}.</p><p>Material, dimensions, inclusions, finish, price and production schedule must be confirmed in the product specification before sale.</p><p>{html.escape(p["specialist_note"])}</p>')
  rows.append(dict(zip(sh,[p['title'],p['handle'],desc,'FORM & FIELD',p['department'],p['department_id']+', sourcing-required, unpriced-draft',p['department'],'false','draft',p['id'],'Title','Default Title','shopify',0,'deny','manual','true','true'])))
 write_csv(CAT/'shopify-broad-unpriced-drafts.csv',rows,sh)
 (CAT/'broad-summary.json').write_text(json.dumps(dict(date='2026-11-23',departments=len(depts),distinct_design_briefs=len(items),pilot_candidates=len(chosen),sale_ready_products=0,
   explanation='240 original-design briefs in 12 departments. Current original CAD is linked by integrate_originals.py. None is a finished sample, verified demand or measured margin. The earlier 720 parametric configurations remain a HOME appendix, not six independent market departments. Shared/downloaded meshes are excluded.',
   import_warning='Optional new-store DRAFT seed import is deliberately unpriced. Shopify defaults missing prices to zero. DO NOT activate these drafts until exact specs, real price, rights, tests and stock are approved. Use the briefs CSV for sourcing first.',
   pilot_selection='Editorial sampling slate for subject/process coverage, not evidence-ranked paid demand. Includes nonfunctional cartoon-blaster display briefs and varied devotional subjects.',
   breadth_expansion='Build original CAD and commission exclusive sculpts. Shared, public-domain or ordinary merchant-licensed models cannot satisfy the owner exclusivity requirement. Do not count size or finish variants as independent design research.'),indent=2),encoding='utf-8')
 print(f'{len(items)} distinct design briefs; {len(depts)} departments; {len(chosen)} sample candidates; 0 approved products')
if __name__=='__main__':main()
