// Captures every edition's footer (and the page edge above it) at phone and desktop widths into ../.runtime/footers/.
// Run: node footer-compare.cjs [edition ...]   (installs each edition in turn; needs the Docker store)
const { chromium } = require(process.env.SOLIDMINT_PLAYWRIGHT || 'playwright');
const { execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const base = 'http://localhost:18080';
const all = ['bazaar', 'market', 'atlas', 'gridline', 'exchange', 'blockparty', 'gather', 'switchyard'];
const editions = process.argv.length > 2 ? process.argv.slice(2) : all;
const out = path.join(__dirname, '..', '.runtime', 'footers');
fs.mkdirSync(out, { recursive: true });
(async () => {
  const browser = await chromium.launch({ executablePath: process.env.SOLIDMINT_CHROMIUM || undefined, headless: true });
  const facts = {};
  for (const edition of editions) {
    execFileSync('./activate.sh', ['solidmint-' + edition], { cwd: __dirname, stdio: 'ignore' });
    for (const width of [390, 1280]) {
      for (const route of ['/', '/shop/']) {
        const context = await browser.newContext({ viewport: { width, height: 900 } });
        const page = await context.newPage();
        await page.goto(base + route, { waitUntil: 'load' });
        await page.waitForTimeout(500);
        const footer = page.locator('.site-footer');
        await footer.scrollIntoViewIfNeeded();
        const tag = `${edition}-${route === '/' ? 'home' : 'shop'}-${width}`;
        // Footer plus 120px of page above it, so spacing and edges are compared too.
        const box = await footer.boundingBox();
        const y = Math.max(0, box.y - 120);
        await page.screenshot({ path: path.join(out, tag + '.png'), fullPage: true, clip: { x: 0, y: y + await page.evaluate(() => scrollY), width, height: box.height + 120 } });
        facts[tag] = await page.evaluate(() => {
          const f = document.querySelector('.site-footer'); const r = f.getBoundingClientRect(); const cs = getComputedStyle(f);
          const prev = f.previousElementSibling; const pcs = prev && getComputedStyle(prev);
          return { height: Math.round(r.height), bg: cs.backgroundColor, marginTop: cs.marginTop, prev: prev ? prev.tagName + '.' + String(prev.className).slice(0, 30) : null, prevMarginBottom: pcs && pcs.marginBottom, prevPaddingBottom: pcs && pcs.paddingBottom, bodyBg: getComputedStyle(document.body).backgroundColor, text: f.innerText.replace(/\s+/g, ' ').slice(0, 400) };
        });
        await context.close();
      }
    }
    console.log('captured', edition);
  }
  await browser.close();
  fs.writeFileSync(path.join(out, 'facts.json'), JSON.stringify(facts, null, 1));
  console.log('Saved to .runtime/footers');
})();
