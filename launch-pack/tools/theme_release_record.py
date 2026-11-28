"""Attach current theme evidence to the existing complete business-package audit."""
import json
from pathlib import Path
from release_evidence import STAMP, require_current_evidence
ROOT=Path(__file__).resolve().parents[1]
def record_theme_evidence(report):
 require_current_evidence(ROOT)
 checks=json.loads((ROOT/'themes/validation.json').read_text(encoding='utf-8'))
 report['theme_refresh']={
  'themes':[x['slug'] for x in checks['shopify_cli']['results']],
  'retained_themes':['bazaar','market','atlas'],
  'preview_validation':'validation/marketplaces/browser-checks.json',
  'shopify_package_audit':'validation/marketplaces/shopify-package-audit.json',
  'native_purchase_checks':'validation/marketplaces/native-purchase-checks.json',
  'footer_liquid_checks':'validation/marketplaces/footer-liquid-checks.json',
  'native_responsive_checks':'validation/marketplaces/native-responsive-checks.json',
  'native_webkit_checks':'validation/marketplaces/native-responsive-checks-webkit.json',
  'preview_device_matrix':{engine:f'validation/marketplaces/storefront-viewports-{engine}.json' for engine in ('chromium','webkit','firefox')},
  'storefront_seo_checks':'validation/marketplaces/storefront-seo-checks.json',
  'storefront_admin_audit':'validation/marketplaces/STOREFRONT-AND-ADMIN-AUDIT.md',
  'independent_audit_prompt':'validation/marketplaces/INDEPENDENT-AUDIT-PROMPT.md',
  'store_pages_and_policies':'themes/site-content/publish.html',
  'discovery_guide':'research/storefront-discovery.md',
  'draft_product_import':'catalog/shopify-physical-product-drafts.csv',
  'official_cli_version':checks['shopify_cli']['version'],
  'release_evidence':STAMP,
  'checked_source_digests':{x['slug']:x['source_digest_sha256'] for x in checks['shopify_cli']['results']},
  'store_connected':False
 }
 return report
if __name__=='__main__':
 file=ROOT/'validation/final-validation.json';file.write_text(json.dumps(record_theme_evidence(json.loads(file.read_text(encoding='utf-8'))),indent=2),encoding='utf-8')
