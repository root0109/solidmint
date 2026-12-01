// Exercise the refreshed shopping controls on a populated, disposable WooCommerce store.
const assert = require('node:assert/strict');
const playwright = require(process.env.SOLIDMINT_PLAYWRIGHT || 'playwright');
const engine = process.env.SOLIDMINT_BROWSER || 'chromium';
const origin = 'http://localhost:18080';

async function buyerCards(page) {
  await page.goto(origin);
  const card = page.locator('.shop-shelf li.product').first();
  const product = await card.locator('[data-store-item]').getAttribute('data-title');
  const quick = card.getByRole('link', {name: 'Quick look'});
  const destination = await quick.getAttribute('href');
  await quick.click();
  const dialog = page.getByRole('dialog');
  await dialog.getByRole('heading', {name: product}).waitFor();
  assert.equal(await dialog.getByRole('link', {name: 'View product'}).getAttribute('href'), destination);
  await dialog.getByRole('button', {name: 'Close'}).click();
  assert.ok(await quick.evaluate(element => document.activeElement === element));

  const save = card.getByRole('button', {name: 'Save', exact: true});
  await save.click();
  assert.equal(await save.getAttribute('aria-pressed'), 'true');
  await page.locator('header [data-store-panel="saved"]').first().click();
  await dialog.getByRole('link', {name: product}).waitFor();
  await dialog.getByRole('button', {name: 'Close'}).click();

  const compare = card.getByRole('button', {name: 'Compare', exact: true});
  await compare.click();
  assert.equal(await compare.getAttribute('aria-pressed'), 'true');
  await page.locator('header [data-store-panel="compare"]').first().click();
  await dialog.getByRole('columnheader').getByRole('link', {name: product, exact: true}).waitFor();
  await dialog.getByRole('button', {name: 'Close'}).click();

  const cartCard = page.locator('.shop-shelf li.product:has(.ajax_add_to_cart)').first();
  const cartProduct = await cartCard.locator('[data-store-item]').getAttribute('data-title');
  const added = page.waitForResponse(response => response.url().includes('wc-ajax=add_to_cart'));
  await cartCard.locator('.ajax_add_to_cart').click();
  assert.ok((await added).ok(), 'WooCommerce should add the product from the card');
  await page.goto(origin + '/cart/');
  await page.locator('main').getByText(cartProduct, {exact: true}).first().waitFor();
}

async function checkDelivery(page) {
  const form = page.locator('[data-delivery-check]');
  await form.waitFor();
  const endpoint = new URL(await form.getAttribute('data-delivery-check'), origin);
  const invalid = new URL(endpoint);
  invalid.searchParams.set('pin', '000000');
  invalid.searchParams.set('state', 'UP');
  const response = await page.request.get(invalid.href);
  assert.equal(response.status(), 400, 'Invalid PIN should fail server validation');

  await form.getByLabel('State or territory').selectOption('UP');
  await form.getByLabel('PIN code').fill('226001');
  await form.getByRole('button', {name: 'Check', exact: true}).click();
  await form.locator('[role="status"][data-available="true"]').waitFor();
  assert.match(await form.getByRole('status').textContent(), /configured.*checkout/i);
}

async function mobilePurchase(page) {
  const sticky = page.locator('[data-mobile-buy]');
  await page.goto(`${origin}/product/dummy-devotional-study/`);
  const productTitle = await page.locator('[data-current-item]').getAttribute('data-title');
  await checkDelivery(page);
  const policy = page.locator('footer').getByRole('link', {name: 'Returns and refunds'}).first();
  const policyUrl = await policy.getAttribute('href');
  assert.equal((await page.request.get(policyUrl)).status(), 200);
  await policy.scrollIntoViewIfNeeded();
  await sticky.getByRole('button', {name: 'Add to cart'}).waitFor();
  assert.ok(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth <= 1));
  await Promise.all([
    page.waitForNavigation({waitUntil: 'domcontentloaded'}),
    sticky.getByRole('button', {name: 'Add to cart'}).click(),
  ]);
  await page.goto(`${origin}/cart/`);
  await page.locator('main').getByText(productTitle, {exact: true}).first().waitFor();

  await page.goto(`${origin}/product/qa-colour-choice/`);
  await page.locator('footer').scrollIntoViewIfNeeded();
  await sticky.getByRole('button', {name: 'Choose options'}).click();
  const colour = page.locator('form.cart select[name="attribute_colour"]');
  await colour.waitFor();
  assert.ok(await colour.evaluate(field => document.activeElement === field));
  assert.equal(await colour.inputValue(), '', 'Sticky variable purchase should preserve native option choice');
}

(async () => {
  const browser = await playwright[engine].launch(engine === 'chromium' && process.env.SOLIDMINT_CHROMIUM
    ? {executablePath: process.env.SOLIDMINT_CHROMIUM} : {});
  const page = await browser.newPage({viewport: {width: 320, height: 760}, hasTouch: true});
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  try {
    await buyerCards(page);
    await mobilePurchase(page);
    assert.deepEqual(errors, []);
    console.log(`${engine}: native refund link, quick look, save, compare, card add-to-cart, PIN validation and both sticky purchase actions passed`);
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
