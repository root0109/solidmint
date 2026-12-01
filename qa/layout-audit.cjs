// Visual-layout audit across all editions, pages and widths. Run: node layout-audit.cjs [edition ...]
// For each edition it installs the built ZIP (./activate.sh), then measures every shopper page at phone, tablet and
// desktop widths and writes layout-audit-report.json. Needs Docker running, `python3 ../build.py` done, samples seeded.
const { chromium } = require(process.env.SOLIDMINT_PLAYWRIGHT || 'playwright');
const { execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const base = 'http://localhost:18080';
const all = ['bazaar', 'market', 'atlas', 'gridline', 'exchange', 'blockparty', 'gather', 'switchyard'];
const editions = process.argv.length > 2 ? process.argv.slice(2) : all;
const widths = [390, 768, 1280];
const routes = ['/', '/shop/', '/?s=lamp&post_type=product', '/product/sample-brass-tone-diya-stand/', '/cart/', '/checkout/', '/my-account/', '/my-account/?solidmint_return=' + encodeURIComponent(base + '/')];

// Runs inside the page. Returns a list of {type, detail}.
function measure() {
  const issues = [];
  const add = (type, el, detail) => { if (issues.length < 60) issues.push({ type, el: (el.tagName + '.' + String(el.className).slice(0, 40)).toLowerCase(), detail }); };
  const box = e => e.getBoundingClientRect();
  const visible = e => { const r = box(e); const c = getComputedStyle(e); return r.width > 1 && r.height > 1 && c.visibility !== 'hidden' && c.display !== 'none'; };
  const doc = document.documentElement;
  if (doc.scrollWidth > innerWidth + 1) add('overflow-x', doc, `page ${doc.scrollWidth}px wide in ${innerWidth}px`);
  // 1. Left edge of main content against the header container.
  const head = document.querySelector('.site-header .shop-width');
  const main = document.querySelector('main');
  if (head && main && !main.querySelector('.finder-front, .shop-home')) {
    const d = Math.round(box(main).left - box(head).left);
    if (Math.abs(d) > 1) add('edge-mismatch', main, `main starts ${d}px from the header edge`);
  }
  // 2. Boxes sharing a row with different heights.
  for (const parent of document.querySelectorAll('main *, footer *')) {
    if (!visible(parent) || parent.closest('li.product, table, .woocommerce-tabs, nav, ul.products, .shop-feature')) continue;
    const kids = [...parent.children].filter(k => visible(k) && ['block', 'flex', 'grid', 'list-item'].includes(getComputedStyle(k).display));
    if (kids.length < 2 || kids.length > 6) continue;
    const boxed = kids.filter(k => { const c = getComputedStyle(k); return parseFloat(c.borderTopWidth) > 0 || (c.backgroundColor !== 'rgba(0, 0, 0, 0)' && c.backgroundColor !== getComputedStyle(parent).backgroundColor); });
    if (boxed.length < 2) continue;
    const row = boxed.filter(k => Math.abs(box(k).top - box(boxed[0]).top) < 3);
    if (row.length < 2) continue;
    const hs = row.map(k => Math.round(box(k).height));
    if (Math.max(...hs) - Math.min(...hs) > 3) add('unequal-heights', parent, `side-by-side boxes are ${hs.join(' vs ')}px tall`);
    const bs = row.map(k => Math.round(box(k).bottom));
    if (Math.max(...bs) - Math.min(...bs) > 3 && Math.max(...hs) - Math.min(...hs) <= 3) add('misaligned-boxes', parent, `side-by-side boxes sit ${Math.max(...bs) - Math.min(...bs)}px apart`);
  }
  // 3. Icon beside text not centred on the same line.
  for (const e of document.querySelectorAll('a, button, label, span, div')) {
    if (!visible(e) || e.children.length < 1 || e.children.length > 4) continue;
    const c = getComputedStyle(e);
    if (!/flex/.test(c.display) || (c.flexDirection || '').startsWith('column')) continue;
    const media = [...e.children].find(k => /^(IMG|SVG)$/i.test(k.tagName) && visible(k));
    const text = [...e.children].find(k => k !== media && visible(k) && k.textContent.trim() && !k.closest('.screen-reader-text'));
    if (!media || !text || /badge|count/.test(String(e.className))) continue;
    const range = document.createRange(); range.selectNodeContents(text);
    const tr = range.getBoundingClientRect(); if (!tr.height) continue;
    const dy = Math.round((tr.top + tr.height / 2) - (box(media).top + box(media).height / 2));
    if (Math.abs(dy) > 2) add('icon-text-offset', e, `text centre is ${dy}px off the icon centre`);
  }
  // 4. Clipped text.
  for (const e of document.querySelectorAll('main *, .site-header *, footer *')) {
    if (!visible(e) || e.closest('.screen-reader-text, .skip-link') || !e.textContent.trim()) continue;
    const c = getComputedStyle(e);
    if (e.children.length === 0 && /hidden|clip/.test(c.overflowX + c.overflowY) && c.textOverflow !== 'ellipsis' && (e.scrollWidth > e.clientWidth + 2 || e.scrollHeight > e.clientHeight + 3)) add('clipped-text', e, `"${e.textContent.trim().slice(0, 30)}" is cut off`);
    if (e.children.length === 0 && /^\S{3,}$/.test(e.textContent.trim())) {
      const range = document.createRange(); range.selectNodeContents(e);
      const lines = new Set([...range.getClientRects()].filter(r => r.width > 1).map(r => Math.round(r.top / 4)));
      if (lines.size > 1) add('mid-word-break', e, `"${e.textContent.trim().slice(0, 30)}" wraps inside a word`);
    }
  }
  // 5. Tiny text and small touch targets (phone only).
  for (const e of document.querySelectorAll('main *, .site-header *, footer *')) {
    if (!visible(e) || !e.textContent.trim() || e.children.length || e.closest('.screen-reader-text')) continue;
    if (parseFloat(getComputedStyle(e).fontSize) < 11) add('tiny-text', e, `${getComputedStyle(e).fontSize} "${e.textContent.trim().slice(0, 24)}"`);
  }
  if (innerWidth <= 480) {
    for (const e of document.querySelectorAll('main a, main button, .site-header a, .site-header button, main input, main select')) {
      if (!visible(e) || e.closest('.screen-reader-text, p, li > a:only-child') || (/^(checkbox|radio)$/.test(e.type) && e.closest('label'))) continue;
      const r = box(e);
      if (e.tagName !== 'A' && (r.height < 36 || r.width < 36)) add('small-target', e, `${Math.round(r.width)}x${Math.round(r.height)}px`);
    }
  }
  // 6. Images that did not load.
  for (const img of document.images) if (visible(img) && img.complete && img.naturalWidth === 0) add('broken-image', img, img.currentSrc.slice(-50));
  return issues;
}

(async () => {
  const browser = await chromium.launch({ executablePath: process.env.SOLIDMINT_CHROMIUM || undefined, headless: true });
  const report = { started: new Date().toISOString(), editions: {}, footers: {} };
  const footers = report.footers;
  for (const edition of editions) {
    const theme = 'solidmint-' + edition;
    console.log(`\n== ${theme}`);
    execFileSync('./activate.sh', [theme], { cwd: __dirname, stdio: 'ignore' });
    const rows = [];
    for (const width of widths) {
      const context = await browser.newContext({ viewport: { width, height: 900 }, hasTouch: width < 768, isMobile: width < 768 });
      const page = await context.newPage();
      const errors = [];
      page.on('pageerror', e => errors.push(String(e)));
      page.on('response', r => { if (r.status() >= 400 && !/favicon/.test(r.url())) errors.push(`${r.status()} ${r.url().replace(base, '')}`); });
      // A stocked cart makes /cart/ and /checkout/ meaningful.
      await page.goto(base + '/product/sample-brass-tone-diya-stand/', { waitUntil: 'domcontentloaded' });
      const id = await page.evaluate(() => document.querySelector('form.cart [name="add-to-cart"]')?.value);
      if (id) await page.goto(base + '/?add-to-cart=' + id, { waitUntil: 'domcontentloaded' });
      for (const route of routes) {
        errors.length = 0;
        try {
          await page.goto(base + route, { waitUntil: 'load', timeout: 30000 });
          await page.waitForTimeout(400);
          const issues = await page.evaluate(measure);
          rows.push({ width, route, issues, errors: [...errors] });
        } catch (e) { rows.push({ width, route, issues: [{ type: 'load-failed', el: '', detail: String(e).slice(0, 120) }], errors: [] }); }
      }
      await context.close();
    }
    // Footer fingerprint at desktop width, to confirm every edition renders the same footer.
    const fpContext = await browser.newContext({ viewport: { width: 1280, height: 900 } });
    const fpPage = await fpContext.newPage();
    await fpPage.goto(base + '/', { waitUntil: 'load' });
    footers[edition] = await fpPage.evaluate(() => {
      const pick = (sel, props) => { const e = document.querySelector(sel); if (!e) return null; const c = getComputedStyle(e); return props.map(p => c[p]).join(' | '); };
      return {
        footer: pick('.site-footer', ['backgroundColor', 'color', 'fontFamily', 'borderTopWidth', 'borderTopColor']),
        shell: (() => { const r = document.querySelector('.site-footer .footer-shell').getBoundingClientRect(); return Math.round(r.left) + '..' + Math.round(r.right); })(),
        heading: pick('.footer-navigation h2', ['fontFamily', 'fontSize', 'fontWeight', 'color']),
        link: pick('.footer-navigation a', ['fontSize', 'color', 'lineHeight', 'paddingTop']),
        small: pick('.footer-bottom small', ['fontSize', 'fontFamily']),
        columns: pick('.footer-navigation', ['gridTemplateColumns']),
      };
    });
    await fpContext.close();
    report.editions[edition] = rows;
    const counts = {};
    for (const r of rows) for (const i of r.issues) counts[i.type] = (counts[i.type] || 0) + 1;
    console.log(Object.entries(counts).map(([k, v]) => `${k}:${v}`).join('  ') || 'no issues');
  }
  const names = Object.keys(footers);
  const keys = names.length ? Object.keys(footers[names[0]]) : [];
  const differing = keys.filter(k => new Set(names.map(n => footers[n][k])).size > 1);
  console.log(differing.length ? '\nFooter differs between editions in: ' + differing.join(', ') : '\nFooters match across all editions.');
  await browser.close();
  fs.writeFileSync(path.join(__dirname, 'layout-audit-report.json'), JSON.stringify(report, null, 1));
  console.log('\nReport written to qa/layout-audit-report.json');
})();
