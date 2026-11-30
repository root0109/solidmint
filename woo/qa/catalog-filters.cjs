// Read-only checks on the active edition with the standard and parity fixtures.
const assert = require('node:assert/strict');
const { chromium } = require(process.env.SOLIDMINT_PLAYWRIGHT || 'playwright');
const origin = 'http://localhost:18080';

const facets = page => page.locator('main details.shop-facets');
const cards = page => page.locator('main ul.products [data-store-item]');

async function openFilters(page) {
  const filter = facets(page);
  assert.equal(await filter.count(), 1);
  if ((await filter.getAttribute('open')) === null) {
    const summary = filter.locator('summary');
    await summary.focus();
    await summary.press('Enter');
  }
  await filter.getByRole('button', { name: 'Apply filters' }).waitFor();
  return filter;
}

async function applyFilters(page) {
  const navigation = page.waitForNavigation({ waitUntil: 'domcontentloaded' });
  await facets(page).getByRole('button', { name: 'Apply filters' }).click();
  assert.equal((await navigation).status(), 200);
  assert.equal(await facets(page).count(), 1);
  return new URL(page.url());
}

async function checkArchive(page, shop) {
  assert.equal((await page.goto(shop.href)).status(), 200);
  const orderedShop = new URL(page.url());
  orderedShop.searchParams.set('orderby', 'price');
  assert.equal((await page.goto(orderedShop.href)).status(), 200);
  const shopFilters = await openFilters(page);
  const outOfStock = shopFilters.getByLabel('Availability').locator('option[value="outofstock"]');
  if (await outOfStock.count()) {
    await shopFilters.getByLabel('Availability').selectOption('outofstock');
    const refinedShop = await applyFilters(page);
    assert.equal(refinedShop.searchParams.get('post_type'), orderedShop.searchParams.get('post_type'));
    assert.equal(refinedShop.searchParams.get('filter_stock_status'), 'outofstock');
    assert.ok((await cards(page).evaluateAll(items => items.map(item => item.dataset.availability))).every(value => value === 'Out of stock'));
    await shopFilters.getByRole('link', { name: 'Clear filters' }).click();
  }
  const category = page.getByRole('navigation', { name: 'Product categories' }).getByRole('link', { name: 'Games & collectibles' });
  const categoryUrl = new URL(await category.getAttribute('href'), origin);
  assert.equal(categoryUrl.searchParams.get('orderby'), 'price');
  await category.click();

  const filter = await openFilters(page);
  await filter.getByLabel('Availability').selectOption('instock');
  await filter.getByLabel('Minimum', { exact: true }).fill('4000');
  const refined = await applyFilters(page);
  assert.equal(refined.pathname, categoryUrl.pathname);
  assert.equal(refined.searchParams.get('product_cat'), categoryUrl.searchParams.get('product_cat'));
  assert.equal(refined.searchParams.get('orderby'), 'price');
  assert.deepEqual(await cards(page).evaluateAll(items => items.map(item => item.dataset.title)), [
    'DUMMY Totem Collector Study', 'DUMMY Court Chess Display',
  ]);
  assert.ok((await cards(page).evaluateAll(items => items.map(item => item.dataset.availability))).every(value => value === 'In stock'));

  await filter.getByLabel('Minimum', { exact: true }).fill('');
  await filter.getByLabel('Maximum', { exact: true }).fill('25');
  await applyFilters(page);
  assert.equal(await cards(page).count(), 0);
  await filter.getByRole('link', { name: 'Clear filters' }).click();
  assert.deepEqual(await cards(page).evaluateAll(items => items.map(item => item.dataset.title)), [
    'DUMMY Puzzle Display Study', 'DUMMY Totem Collector Study', 'DUMMY Court Chess Display',
  ]);
  const reset = new URL(page.url());
  assert.equal(reset.searchParams.get('orderby'), 'price');
  assert.ok(!reset.searchParams.has('max_price'));
}

async function checkSearch(page) {
  const search = new URL('/?s=DUMMY&post_type=product&orderby=price-desc', origin);
  assert.equal((await page.goto(search.href)).status(), 200);
  const filter = await openFilters(page);
  await filter.getByLabel('Maximum', { exact: true }).fill('2000');
  const refined = await applyFilters(page);
  assert.equal(refined.searchParams.get('s'), 'DUMMY');
  assert.equal(refined.searchParams.get('post_type'), 'product');
  assert.equal(refined.searchParams.get('orderby'), 'price-desc');
  assert.deepEqual(await cards(page).evaluateAll(items => items.map(item => item.dataset.title)), ['DUMMY Desktop Organiser Study']);
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 1));

  await filter.getByRole('link', { name: 'Clear filters' }).click();
  assert.equal(new URL(page.url()).searchParams.get('s'), 'DUMMY');

  // Global product attributes may be added to the fixture by the test operator.
  const attribute = filter.locator('.shop-facet-group a').first();
  const testedAttribute = (await attribute.count()) > 0;
  if (testedAttribute) {
    await openFilters(page);
    const target = new URL(await attribute.getAttribute('href'), origin);
    const attributeKey = [...target.searchParams.keys()].find(key => key.startsWith('filter_'));
    assert.ok(attributeKey);
    await attribute.click();
    assert.equal(new URL(page.url()).searchParams.get(attributeKey), target.searchParams.get(attributeKey));
    assert.ok(await cards(page).count() > 0);
    await filter.locator('.shop-facet-group a.is-selected').first().click();
    assert.ok(!new URL(page.url()).searchParams.has(attributeKey));
  }

  const malformed = new URL(search);
  malformed.searchParams.set('max_price[]', '25');
  malformed.searchParams.set('rating_filter[]', '4');
  assert.equal((await page.goto(malformed.href)).status(), 200);
  assert.ok(await cards(page).count() > 0);
  await page.goto(new URL('/?s=solidmint-no-product-qa&post_type=product', origin).href);
  assert.equal(await facets(page).count(), 1);
  assert.equal(await cards(page).count(), 0);

  const rated = new URL(search);
  rated.searchParams.set('rating_filter', '4,5');
  assert.equal((await page.goto(rated.href)).status(), 200);
  assert.equal(await filter.getByLabel('Customer rating').inputValue(), '4,5');
  if (process.env.SOLIDMINT_QA_FACET_FIXTURES) {
    assert.deepEqual(await cards(page).evaluateAll(items => items.map(item => item.dataset.title)), ['DUMMY Court Chess Display']);
  }
  await filter.getByRole('link', { name: 'Clear filters' }).click();
  assert.ok(!new URL(page.url()).searchParams.has('rating_filter'));
  if (process.env.SOLIDMINT_QA_FACET_FIXTURES) {
    const variation = new URL('/?s=QA+Colour+Choice&post_type=product&min_price=1500&max_price=1900', origin);
    assert.equal((await page.goto(variation.href)).status(), 200);
    assert.deepEqual(await cards(page).evaluateAll(items => items.map(item => item.dataset.title)), ['QA Colour Choice']);
  }
  return testedAttribute;
}

(async () => {
  const browser = await chromium.launch({ executablePath: process.env.SOLIDMINT_CHROMIUM || undefined });
  try {
    const page = await browser.newPage({ javaScriptEnabled: false, viewport: { width: 320, height: 760 } });
    await page.goto(origin);
    const shop = new URL(await page.locator('header').getByRole('link', { name: 'Shop all', exact: true }).getAttribute('href'), origin);
    await checkArchive(page, shop);
    const testedAttribute = await checkSearch(page);
    console.log(`Catalog facets passed without JavaScript at 320px (${shop.search ? 'plain' : 'pretty'} permalinks). Global attribute tested: ${testedAttribute}.`);
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
