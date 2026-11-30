// Read-only browser smoke of the currently active theme. Activate themes separately.
const { chromium } = require(process.env.SOLIDMINT_PLAYWRIGHT || 'playwright');
const path = require('path');
const fs = require('fs');
const base = 'http://localhost:18080';
const executablePath = process.env.SOLIDMINT_CHROMIUM || undefined;
const routes = ['/', '/shop/', '/product/qa-decorative-object/', '/product/qa-colour-choice/', '/product-category/qa-collection/', '/?s=QA&post_type=product', '/cart/', '/checkout/', '/my-account/', '/contact/', '/qa-missing-page-987/'];
const widths = [320, 390, 768, 1024, 1440];
(async () => {
  const results = { theme: process.argv[2] || 'active', started: new Date().toISOString(), cases: [], failures: [], links: [], sitemap: null };
  const browser = await chromium.launch({ executablePath, headless: true });
  const links = new Set();
  for (const width of widths) {
    const context = await browser.newContext({ viewport: { width, height: 900 } });
    const page = await context.newPage();
    for (const route of routes) {
      const item = { width, route, errors: [] };
      const onError = e => item.errors.push(String(e));
      page.on('pageerror', onError);
      try {
        const response = await page.goto(base + route, { waitUntil: 'domcontentloaded', timeout: 30000 });
        await page.waitForTimeout(250);
        item.status = response.status();
        item.expectedStatus = route.includes('missing-page') ? 404 : 200;
        item.title = await page.title();
        item.canonicals = await page.locator('link[rel="canonical"]').evaluateAll(xs => xs.map(x => x.href));
        item.robots = await page.locator('meta[name="robots"]').evaluateAll(xs => xs.map(x => x.content));
        item.overflow = await page.evaluate(() => Math.max(0, document.documentElement.scrollWidth - innerWidth));
        item.brokenImages = await page.locator('img').evaluateAll(imgs => imgs.filter(i => i.complete && i.currentSrc && i.naturalWidth === 0).map(i => i.currentSrc));
        if (width === 1440 && route === '/') {
          try {
            const form = page.locator('[data-product-suggestions]').first();
            await form.locator('input[type="search"]').fill('QA');
            const suggestion = form.locator('.shop-search-suggestions a').first(); await suggestion.waitFor({ state: 'visible', timeout: 10000 });
            item.suggestion = { text: await suggestion.innerText(), href: await suggestion.getAttribute('href') };
            if (!item.suggestion.href.includes('/product/qa-')) throw Error('Suggestion did not link to a fixture product');
          } catch (e) { item.errors.push('Search suggestion: ' + e); }
        }
        if (width === 1440 && item.status === 200) {
          for (const href of await page.locator('a[href]').evaluateAll(as => as.map(a => a.href))) {
            try { const u = new URL(href); if (u.origin === base && !u.hash && !/wp-admin|wp-login|add-to-cart|logout|remove_item|\?replytocom/.test(u.href)) { u.hash = ''; links.add(u.href); } } catch {}
          }
        }
        if (item.status !== item.expectedStatus || !item.title || item.overflow > 2 || item.brokenImages.length || item.errors.length) results.failures.push(item);
        if (width === 1440 && ['/shop/', '/product/qa-decorative-object/', '/product-category/qa-collection/'].includes(route) && item.canonicals.length !== 1) results.failures.push({ route, issue: 'Expected one canonical', found: item.canonicals });
        if (width === 1440 && ['/cart/', '/checkout/', '/my-account/'].includes(route) && !item.robots.some(x => x.includes('noindex'))) results.failures.push({ route, issue: 'Expected noindex', found: item.robots });
      } catch (e) { item.errors.push(String(e)); results.failures.push(item); }
      page.off('pageerror', onError); results.cases.push(item);
    }
    await context.close();
  }
  const context = await browser.newContext();
  for (const url of links) {
    try { const r = await context.request.get(url, { timeout: 15000 }); results.links.push({ url, status: r.status() }); if (r.status() >= 400) results.failures.push({ url, status: r.status() }); }
    catch (e) { results.failures.push({ url, error: String(e) }); }
  }
  try { const r = await context.request.get(base + '/wp-sitemap.xml'); const body = await r.text(); results.sitemap = { status: r.status(), xml: body.includes('<sitemapindex') || body.includes('<urlset') }; if (r.status() !== 200 || !results.sitemap.xml) results.failures.push({ sitemap: results.sitemap }); const child = await context.request.get(base + '/wp-sitemap-posts-page-1.xml'); const xml = await child.text(); results.sitemap.pageStatus = child.status(); results.sitemap.excluded = !['/cart/', '/checkout/', '/my-account/'].some(x => xml.includes(base + x)); if (child.status() !== 200 || !results.sitemap.excluded) results.failures.push({ sitemap: results.sitemap }); } catch(e) { results.failures.push({ sitemap: String(e) }); }
  await context.close(); await browser.close();
  const file = path.join(__dirname, `browser-${results.theme.replace(/[^a-z0-9-]/gi, '')}.json`); fs.writeFileSync(file, JSON.stringify(results, null, 2));
  console.log(JSON.stringify({ theme: results.theme, cases: results.cases.length, links: results.links.length, failures: results.failures.length, report: file }, null, 2));
  if (results.failures.length) process.exitCode = 1;
})().catch(e => { console.error(e); process.exitCode = 2; });
