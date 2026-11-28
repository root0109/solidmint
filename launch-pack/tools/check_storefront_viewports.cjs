// Exercise every delivered customer-facing HTML preview in each available browser engine.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {launchBrowser} = require('./qa_browser.cjs');

const pack = path.resolve(__dirname, '..');
const themes = path.join(pack, 'themes');
const manifest = JSON.parse(fs.readFileSync(path.join(themes, 'manifest.json'), 'utf8'));
const copy = JSON.parse(fs.readFileSync(path.join(themes, 'site-content/content.json'), 'utf8'));
const sizes = [[320,568], [390,844], [430,932], [667,375], [768,1024], [820,1180], [1024,768], [1180,820], [1440,900]];
const products = fs.readdirSync(path.join(themes, 'products')).filter(name => name.endsWith('.html'));
const cases = manifest.themes.flatMap(({slug, preview}) => [
  {slug, file:preview, kind:'home'},
  ...products.map(name => ({slug, file:'products/' + name, kind:'product'})),
  ...[...copy.pages, ...copy.policies].map(({handle}) => ({slug, file:`site-content/${handle}.html`, kind:'information'})),
]);
cases.push({file:'catalog.html', kind:'directory'});

async function inspect(page, entry) {
  const url = pathToFileURL(path.join(themes, entry.file));
  if (entry.slug && entry.kind !== 'home') url.searchParams.set('theme', entry.slug);
  const errors = [];
  const onError = error => errors.push(error.message);
  page.on('pageerror', onError);
  try {
    await page.goto(url.href, {waitUntil:'load', timeout:20000});
    const anomalies = [];
    for (const [width, height] of sizes) {
      await page.setViewportSize({width, height});
      const layout = await page.evaluate(({kind, slug}) => {
        const doc = document.documentElement;
        const notFitted = [...document.querySelectorAll('header.shop-head, main, [data-site-footer], .shop-head-core, .shop-buy h1')]
          .filter(el => el.getBoundingClientRect().right > doc.clientWidth + 1)
          .map(el => el.className || el.tagName);
        const primary = [...document.querySelectorAll('main h1')].filter(el => el.getClientRects().length);
        const imageFailure = [...document.images].filter(img => img.complete && !img.naturalWidth).map(img => img.getAttribute('src'));
        const expectedClass = !slug || document.body.classList.contains('shop-theme-' + slug);
        if (kind === 'home') {
          const menu = document.querySelector('.shop-departments');
          menu.open = true;
          const rect = menu.querySelector('ul').getBoundingClientRect();
          if (rect.left < -1 || rect.right > doc.clientWidth + 1) notFitted.push('departments menu');
          menu.open = false;
        }
        return {pageWidth:doc.scrollWidth, clientWidth:doc.clientWidth, notFitted, headings:primary.length, imageFailure, expectedClass};
      }, entry);
      if (layout.pageWidth > width + 1 || layout.notFitted.length || layout.headings !== 1 || layout.imageFailure.length || !layout.expectedClass) {
        anomalies.push({width, height, ...layout});
      }
    }
    return {...entry, viewportChecks:sizes.length, anomalies, errors};
  } catch (error) {
    return {...entry, viewportChecks:0, errors:[...errors, String(error)], anomalies:[]};
  } finally {
    page.off('pageerror', onError);
  }
}

async function run(engine) {
  assert.ok(['chromium', 'webkit', 'firefox'].includes(engine), `Unknown browser engine ${engine}`);
  const browser = await launchBrowser(engine);
  const results = [];
  const queue = cases.slice();
  try {
    await Promise.all(Array.from({length:3}, async () => {
      const context = await browser.newContext({hasTouch:true, reducedMotion:'reduce'});
      const page = await context.newPage();
      let entry;
      while ((entry = queue.shift())) {
        results.push(await inspect(page, entry));
        if (results.length % 100 === 0) console.log(`${engine}: ${results.length}/${cases.length} preview pages checked`);
      }
      await context.close();
    }));
  } finally {
    await browser.close();
  }
  results.sort((a, b) => (a.slug || '').localeCompare(b.slug || '') || a.file.localeCompare(b.file));
  const failures = results.filter(result => result.errors.length || result.anomalies.length);
  const report = {engine, mode:'offline storefront previews', hostedShopify:false,
    viewportSizes:sizes, pages:results.length, viewportChecks:results.reduce((sum, result) => sum + result.viewportChecks, 0), results};
  fs.writeFileSync(path.join(pack, 'validation/marketplaces', `storefront-viewports-${engine}.json`), JSON.stringify(report, null, 2));
  console.log(JSON.stringify({engine, pages:report.pages, viewportChecks:report.viewportChecks, failures:failures.length,
    firstFailures:failures.slice(0, 8)}, null, 2));
  if (failures.length) process.exitCode = 1;
}

run(process.argv[2] || 'chromium').catch(error => { console.error(error); process.exitCode = 1; });
