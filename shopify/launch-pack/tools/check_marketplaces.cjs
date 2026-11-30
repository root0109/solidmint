// Browser QA for the generated storefronts. No live orders or checkout are submitted.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const { pathToFileURL } = require('node:url');
const {launchBrowser} = require('./qa_browser.cjs');
const root = path.resolve(__dirname, '..');
const output = path.join(root, 'validation/marketplaces');
const manifest = JSON.parse(fs.readFileSync(path.join(root, 'themes/manifest.json'), 'utf8'));
const siteContent = JSON.parse(fs.readFileSync(path.join(root, 'themes/site-content/content.json'), 'utf8'));
const fromThemes = relative => pathToFileURL(path.join(root, 'themes', relative)).href;
const widths = [320, 390, 768, 1020, 1440];

async function checkBrand(page) {
  const home = page.locator('.shop-head').getByRole('link', {name: 'Solidmint', exact: true});
  assert.ok(await home.isVisible());
  assert.ok(await home.locator('img.solidmint-mark').evaluate(image => image.complete && image.naturalWidth === 32));
  assert.match(await page.locator('link[rel="icon"]').getAttribute('href'), /solidmint-mark\.svg$/);
  assert.equal(await page.locator('img:not(.solidmint-mark)').count(), 0);
  for (const name of ['Saved', 'Compare', /^Bag \d+$/, 'Search']) {
    const tool = page.locator('.shop-head').getByRole('button', {name, exact: true});
    assert.ok(await tool.isVisible());
    assert.ok(await tool.locator('svg[aria-hidden="true"]').isVisible());
  }
}

async function checkFooter(page) {
  const footer = page.getByRole('contentinfo');
  assert.match(await footer.innerText(), /Operated by Zaprit Technologies/);
  assert.deepEqual(await footer.getByRole('heading').allTextContents(), ['Shop', 'Customer care', 'Company', 'Store policies']);
  for (const entry of [...siteContent.pages, ...siteContent.policies]) {
    const link = footer.getByRole('link', {name: entry.title, exact: true});
    assert.ok(await link.isVisible(), entry.title);
    const destination = new URL(await link.getAttribute('href'), page.url());
    assert.ok(destination.pathname.endsWith('/site-content/' + entry.handle + '.html'), entry.title);
  }
}

async function checkFooterContext(page, slug) {
  await page.getByRole('contentinfo').getByRole('link', {name:'Contact Us'}).click();
  assert.equal(new URL(page.url()).searchParams.get('theme'), slug);
  await page.getByRole('contentinfo').getByRole('link', {name:'About Solidmint'}).click();
  assert.equal(new URL(page.url()).searchParams.get('theme'), slug);
  await page.getByRole('link', {name:'Shop Solidmint', exact:true}).click();
  assert.ok(new URL(page.url()).pathname.endsWith('/preview/' + slug + '.html'));
}

async function checkOptionalNavigation(page) {
  const shopAll = page.locator('.shop-nav a[data-shop-home-link="#Browse"]');
  assert.ok(await shopAll.isVisible());
  // Match a native header before a delivery policy adds the final link.
  const visibleWithoutOptionalLink = await shopAll.evaluate(link => {
    const optional = link.parentElement.querySelector('a[href="../catalog.html"]');
    const parent = optional.parentElement;
    optional.remove();
    const visible = link.getClientRects().length > 0;
    parent.append(optional);
    return visible;
  });
  assert.ok(visibleWithoutOptionalLink, 'Shop all remains visible without the optional navigation link');
}

async function exercise(page, slug) {
  const menu = page.locator('.shop-departments');
  await menu.locator('summary').click();
  await menu.getByRole('link', {name: 'Traditional Devotional', exact: true}).click();
  assert.equal(await page.locator('[data-preview-count]').innerText(), '1 product');
  await page.locator('[data-preview-filter]').selectOption('*');
  await page.locator('[data-preview-query]').fill('chess');
  assert.equal(await page.locator('[data-preview-count]').innerText(), '5 products');
  await page.locator('[data-preview-query]').fill('not-on-the-shelf');
  assert.equal(await page.locator('[data-preview-count]').innerText(), '0 products');
  assert.ok(await page.locator('[data-preview-empty]').isVisible());
  await page.locator('[data-preview-query]').fill('');
  await page.locator('[data-preview-sort]').selectOption('descending');
  const visible = await page.locator('[data-preview-shelf]:visible').first().locator('[data-preview-card] h3').allTextContents();
  assert.deepEqual(visible, [...visible].sort((a,b) => b.localeCompare(a, 'en-IN')));
  const chess = page.locator('[data-preview-card][data-shop-id="FF-GAM-001"]');
  await chess.getByRole('link', {name: 'Quick look', exact: true}).click();
  assert.match(await page.locator('[data-shop-dialog-title]').innerText(), /chess/i);
  assert.ok(await page.locator('[data-shop-dialog]').getByRole('link', {name: 'View product'}).isVisible());
  assert.equal(await page.locator('[data-shop-dialog] img').count(), 0);
  await page.locator('[data-shop-dialog-close]').click();
  await chess.getByRole('button', {name: 'Save', exact: true}).click();
  await chess.getByRole('button', {name: 'Compare', exact: true}).click();
  await page.locator('[data-shop-open="saved"]').click();
  assert.equal(await page.locator('[data-shop-dialog-list] li').count(), 1);
  await page.locator('[data-shop-dialog-close]').click();
  await page.locator('[data-shop-open="compare"]').click();
  assert.equal(await page.locator('[data-shop-dialog-list] li').count(), 1);
  await page.locator('[data-shop-dialog-close]').click();
  await chess.getByRole('link', {name: 'View product', exact: true}).click();
  assert.equal(new URL(page.url()).searchParams.get('theme'), slug);
  assert.ok(await page.locator('.shop-detail-frame h1').isVisible());
  assert.equal(await page.locator('[data-shop-recent]').getAttribute('data-shop-id'), 'FF-GAM-001');
  assert.equal(await page.locator('[data-shop-toggle="saved"]').first().getAttribute('aria-pressed'), 'true');
  await checkBrand(page);
  await page.locator('[name="quantity"]').fill('2');
  await page.getByRole('button', {name: 'Add to preview bag', exact: true}).click();
  assert.equal(await page.locator('[data-shop-bag-count]').innerText(), '2');
  await page.locator('[data-shop-dialog-list] input').fill('3');
  await page.locator('[data-shop-dialog-list] input').press('Tab');
  assert.equal(await page.locator('[data-shop-bag-count]').innerText(), '3');
  await page.getByRole('button', {name: /^Remove /}).click();
  assert.equal(await page.locator('[data-shop-bag-count]').innerText(), '0');
  await page.locator('[data-shop-dialog-close]').click();
  await page.locator('[data-shop-open="recent"]').click();
  assert.equal(await page.locator('[data-shop-dialog-list] li').count(), 1);
  await page.locator('[data-shop-dialog-list]').getByRole('button', {name:/^Remove /}).click();
  assert.match(await page.locator('[data-shop-dialog-list]').innerText(), /No recently viewed products/);
  await page.reload();
  await page.locator('[data-shop-open="recent"]').click();
  assert.equal(await page.locator('[data-shop-dialog-list] li').count(), 1, 'revisiting a product tracks it once');
  await page.getByRole('button', {name:'Clear browsing history', exact:true}).click();
  assert.match(await page.locator('[data-shop-dialog-list]').innerText(), /No recently viewed products/);
  await page.locator('[data-shop-dialog-close]').click();
  await page.locator('[data-shop-open="saved"]').click();
  assert.equal(await page.locator('[data-shop-dialog-list] li').count(), 1, 'clearing history leaves saved products intact');
}

async function testDiscovery(page, slug) {
  const feature = page.locator('[data-storefront-experience]');
  assert.equal(await feature.count(), 1);
  if (slug === 'market') {
    const radios = feature.getByRole('radio');
    assert.equal(await radios.count(), 3);
    await radios.first().focus();
    await radios.first().press('ArrowRight');
    assert.ok(await radios.nth(1).isChecked());
    assert.equal(await feature.locator('.market-panel:visible .shop-feature').count(), 1);
    assert.equal(await feature.locator('.market-panel:visible').evaluate(el => [...el.parentElement.children].indexOf(el)), 1);
  } else if (slug === 'gridline') {
    await feature.locator('[data-shop-focus-search]').click();
    assert.ok(await page.locator('#ShopSearch').evaluate(input => input === document.activeElement));
  } else if (slug === 'gather' || slug === 'exchange') {
    const option = feature.locator('details').last();
    await option.locator('summary').click();
    assert.equal(await option.getAttribute('open'), '');
  } else if (slug === 'atlas' || slug === 'switchyard') {
    assert.equal(await feature.locator('[data-shop-department]').count(), 14);
    await feature.locator('[data-shop-department="traditional-devotional"]').click();
    assert.equal(await page.locator('[data-preview-count]').innerText(), '1 product');
    await page.locator('[data-preview-filter]').selectOption('*');
  } else {
    await feature.locator('[data-shop-shelf-jump][href="#Shelf-play"]').click();
    assert.equal(new URL(page.url()).hash, '#Shelf-play');
  }
}

(async () => {
  fs.mkdirSync(output, {recursive:true});
  const browser = await launchBrowser();
  const checks = [];
  try {
    for (const {slug, preview} of manifest.themes) {
      for (const width of widths) {
        const page = await browser.newPage({viewport:{width,height:960}, reducedMotion:'reduce'});
        const failures = [];
        page.on('pageerror', error => failures.push(String(error)));
        page.on('requestfailed', request => failures.push(request.url()));
        await page.goto(fromThemes(preview), {waitUntil:'load'});
        assert.equal(await page.locator('[data-preview-card]').count(), 37, slug);
        assert.equal(await page.locator('[data-preview-card]:visible').count(), 37, slug);
        assert.equal(await page.locator('.shop-departments a').count(), 14, slug);
        await checkBrand(page);
        await checkFooter(page);
        await checkOptionalNavigation(page);
        const overflows = await page.evaluate(() => document.documentElement.scrollWidth > innerWidth);
        assert.equal(overflows, false, slug + ' at ' + width + 'px');
        const design = await page.locator('[data-storefront-experience]').getAttribute('data-storefront-experience');
        if (width === 390) {
          await checkFooterContext(page, slug);
          await testDiscovery(page, slug);
          await exercise(page, slug);
        }
        assert.deepEqual(failures, [], slug);
        checks.push({theme:slug,design,width,products:37,departments:14,interactions:width === 390});
        await page.close();
      }
    }
    const details = fs.readdirSync(path.join(root, 'themes/products')).filter(name => name.endsWith('.html'));
    assert.equal(details.length, 37);
    const detailPage = await browser.newPage({viewport:{width:320,height:750}});
    for (const file of details) {
      await detailPage.goto(fromThemes('products/' + file), {waitUntil:'load'});
      assert.ok(await detailPage.locator('.shop-buy h1').isVisible(), file);
      const productCopy = await detailPage.locator('.shop-buy').innerText();
      assert.doesNotMatch(productCopy, /\b(cad|stl|design study|digital download)\b/i, file);
      await checkBrand(detailPage);
      await checkFooter(detailPage);
      assert.equal(await detailPage.evaluate(() => document.documentElement.scrollWidth), 320, file);
    }
    await detailPage.close();
    const staticPage = await browser.newPage({viewport:{width:320,height:720}, javaScriptEnabled:false});
    for (const {preview} of manifest.themes) {
      await staticPage.goto(fromThemes(preview));
      await checkFooter(staticPage);
    }
    for (const entry of [...siteContent.pages, ...siteContent.policies]) {
      const link = staticPage.getByRole('contentinfo').getByRole('link', {name:entry.title, exact:true});
      await link.click();
      assert.equal(await staticPage.getByRole('heading', {level:1}).innerText(), entry.title);
      assert.equal(await staticPage.locator('head meta[name="robots"]').getAttribute('content'), 'noindex');
      assert.equal(await staticPage.evaluate(() => document.documentElement.scrollWidth), 320, entry.handle);
    }
    await staticPage.close();
    const copyPage = await browser.newPage();
    await copyPage.goto(fromThemes('site-content/publish.html'));
    const refund = copyPage.locator('#copy-refund-policy');
    await refund.locator('summary').click();
    await refund.getByRole('button', {name:'Select HTML'}).click();
    assert.ok(await refund.locator('textarea').evaluate(field => field.selectionStart === 0 && field.selectionEnd === field.value.length));
    await copyPage.close();
    assert.equal(new Set(checks.map(check => check.design)).size, manifest.themes.length);
    const result = {homepages:checks, productPages:details.length, brandChecks:checks.length + details.length,
      optionalNavigationChecks:checks.length, footerChecks:checks.length + details.length + manifest.themes.length,
      sitePagesOpened:siteContent.pages.length + siteContent.policies.length, footerContextChecks:manifest.themes.length,
      browsingHistoryChecks:manifest.themes.length,
      copyKitChecked:true, shopifyRuntime:false};
    fs.writeFileSync(path.join(output,'browser-checks.json'), JSON.stringify(result,null,2));
    console.log(JSON.stringify({homepageChecks:checks.length, productPages:details.length}));
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });
