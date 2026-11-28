// Exercise the native section update code against local Shopify-shaped responses.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {launchBrowser} = require('./qa_browser.cjs');

const pack = path.resolve(__dirname, '..');
const source = path.join(pack, 'themes/source');
const manifest = JSON.parse(fs.readFileSync(path.join(pack, 'themes/manifest.json'), 'utf8'));
const themeScript = fs.readFileSync(path.join(source, 'bazaar/assets/theme.js'), 'utf8');
const origin = 'https://formfield-fixture.test';

function nativeProduct(variant, sellingPlan) {
  const hasPlans = variant !== '3';
  const planAmount = variant === '2' ? 2700 : 2400;
  const select = hasPlans ? `<select name="selling_plan">
    <option value="" data-plan-amount="₹900">One-time</option>
    <option value="42" data-plan-amount="₹${planAmount}" data-plan-reference="₹3000"
      data-plan-due="₹800" data-plan-delivery="₹800" ${sellingPlan === '42' ? 'selected' : ''}>Preorder</option>
  </select>` : '';
  return `<div data-product-section="ProductSection" data-product-url="/products/sample" data-variant-id="${variant}">
    <div class="product-gallery"></div>
    <div class="product-price"><span data-plan-compare hidden><span data-plan-compare-value></span></span>
      <span data-plan-price>₹900</span><p data-plan-due hidden>Due <span data-plan-due-value></span></p>
      <p data-plan-delivery hidden><span data-plan-delivery-value></span></p><p data-plan-unit hidden></p>
    </div>
    <div class="variant-selects"><label for="Option">Colour</label><select id="Option" data-variant-option>
      ${['1','2','3','4'].map(value => `<option value="${value}" ${value === variant ? 'selected' : ''}>${value}</option>`).join('')}
    </select><div data-swatch-controls hidden>
      <button type="button" data-option-swatch="2" data-swatch-target="Option">Colour swatch 2</button>
    </div></div>
    <form class="buy-form">
      <gift-card-recipient><input aria-label="Recipient" name="properties[Recipient email]"></gift-card-recipient>
      ${select}
      ${hasPlans ? '<p data-plan-terms="42" hidden>Subsequent order ₹1000</p>' : ''}
      <input type="number" name="quantity" min="1" value="1">
      <button class="buy-button">Add</button><div data-one-time-widget>Wallet</div>
    </form>
    <p data-variant-error hidden>Unable to update variant</p>
    <div class="variant-facts"></div>
  </div>`;
}

(async () => {
  for (const {slug} of manifest.themes) {
    assert.equal(fs.readFileSync(path.join(source, slug, 'assets/theme.js'), 'utf8'), themeScript, slug);
  }
  const browser = await launchBrowser();
  const variants = [];
  try {
    const page = await browser.newPage({viewport: {width: 390, height: 850}});
    const errors = [];
    page.on('pageerror', error => errors.push(String(error)));
    let releaseVariant;
    const pendingVariant = new Promise(resolve => { releaseVariant = resolve; });
    await page.route(origin + '/**', async route => {
      const url = new URL(route.request().url());
      if (url.pathname === '/theme.js') return route.fulfill({contentType: 'application/javascript', body: themeScript});
      const variant = url.searchParams.get('option_values') || '1';
      const plan = url.searchParams.get('selling_plan');
      if (url.searchParams.has('section_id')) variants.push({variant, plan});
      if (variant === '2' && plan === null) await pendingVariant;
      if (variant === '4') return route.fulfill({status: 500, body: 'Temporary fixture error'});
      await route.fulfill({
        contentType: 'text/html; charset=utf-8', body: '<!doctype html><meta charset="utf-8">' + nativeProduct(variant, plan)
          + (url.searchParams.has('section_id') ? '' : '<script src="/theme.js" defer></script>'),
      });
    });
    await page.goto(origin + '/products/sample');
    const root = page.locator('[data-product-section]');
    const price = root.locator('[data-plan-price]');
    const plan = root.locator('[name="selling_plan"]');
    const wallet = root.locator('[data-one-time-widget]');
    assert.equal(await price.innerText(), '₹900');
    assert.ok(await wallet.isVisible());
    await root.getByRole('button', {name:'Colour swatch 2'}).click();
    try {
      assert.equal(await root.getAttribute('data-variant-id'), '1');
      assert.equal(await root.getAttribute('aria-busy'), 'true');
      assert.ok(await root.locator('.buy-button').isDisabled());
      assert.ok(await wallet.isHidden());
      assert.ok(await wallet.evaluate(node => node.inert));
    } finally {
      releaseVariant();
    }
    await page.waitForFunction(() => document.querySelector('[data-product-section]').dataset.variantId === '2');
    assert.ok(await wallet.isVisible());
    assert.ok(await wallet.evaluate(node => !node.inert));
    assert.equal(await root.getByRole('button', {name:'Colour swatch 2'}).getAttribute('aria-pressed'), 'true');
    await plan.selectOption('42');
    assert.equal(await price.innerText(), '₹2700');
    assert.equal(await root.locator('[data-plan-due-value]').innerText(), '₹800');
    assert.equal(await root.locator('[data-plan-compare-value]').innerText(), '₹3000');
    assert.ok(await wallet.isHidden());
    assert.ok(await root.locator('[data-plan-terms="42"]').isVisible());
    await root.locator('[name="quantity"]').fill('3');
    await root.getByRole('textbox', {name: 'Recipient'}).fill('recipient@example.invalid');
    await root.locator('#Option').selectOption('1');
    await page.waitForFunction(() => document.querySelector('[data-product-section]').dataset.variantId === '1');
    assert.equal(await plan.inputValue(), '42');
    assert.equal(await price.innerText(), '₹2400');
    assert.equal(await root.getByRole('button', {name:'Colour swatch 2'}).getAttribute('aria-pressed'), 'false');
    assert.equal(await root.locator('[name="quantity"]').inputValue(), '3');
    assert.equal(await root.getByRole('textbox', {name: 'Recipient'}).inputValue(), 'recipient@example.invalid');
    assert.equal(new URL(page.url()).searchParams.get('selling_plan'), '42');
    await root.locator('#Option').selectOption('3');
    await page.waitForFunction(() => document.querySelector('[data-product-section]').dataset.variantId === '3');
    assert.ok(await wallet.isVisible());
    assert.equal(new URL(page.url()).searchParams.get('selling_plan'), null);
    await root.locator('#Option').selectOption('4');
    await root.locator('[data-variant-error]').waitFor({state: 'visible'});
    assert.equal(await root.locator('#Option').inputValue(), '3');
    assert.ok(await root.locator('.buy-button').isEnabled());
    assert.ok(await wallet.isVisible());
    assert.deepEqual(variants, [{variant:'2',plan:null}, {variant:'1',plan:'42'}, {variant:'3',plan:'42'}, {variant:'4',plan:null}]);
    assert.deepEqual(errors, []);
    const result = {themesWithIdenticalNativeScript: manifest.themes.length, tests: [
      'one-time and selling-plan prices', 'amounts due and comparison prices', 'plan terms and wallet visibility',
      'match merchant swatch selection to the native variant',
      'block standard and accelerated purchase while the selected variant is pending',
      'carry an eligible plan across a variant change', 'preserve quantity and recipient fields',
      'clear an ineligible plan', 'recover after a failed section request',
    ], connectedStore: false};
    fs.writeFileSync(path.join(pack, 'validation/marketplaces/native-purchase-checks.json'), JSON.stringify(result, null, 2));
    console.log(JSON.stringify(result));
  } finally {
    await browser.close();
  }
})().catch(error => {
  console.error(error);
  process.exitCode = 1;
});
