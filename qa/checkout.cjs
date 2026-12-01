// Places one local guest order pending the test prepaid transfer.
const { chromium } = require(process.env.SOLIDMINT_PLAYWRIGHT || 'playwright');
const base = 'http://localhost:18080';
(async () => {
  const browser = await chromium.launch({ executablePath: process.env.SOLIDMINT_CHROMIUM || undefined });
  const page = await browser.newPage();
  try {
    await page.goto(base + '/product/qa-colour-choice/');
    await page.selectOption('[name="attribute_colour"]', 'Red');
    await page.waitForFunction(() => Number(document.querySelector('form.cart input.variation_id')?.value) > 0);
    await Promise.all([
      page.waitForNavigation({waitUntil: 'domcontentloaded'}),
      page.locator('.single_add_to_cart_button:not(.disabled)').click(),
    ]);
    await page.goto(base + '/product/qa-decorative-object/');
    await Promise.all([
      page.waitForNavigation({waitUntil: 'domcontentloaded'}),
      page.locator('.single_add_to_cart_button').click(),
    ]);
    await page.goto(base + '/cart/');
    await page.locator('main').getByRole('link', {name: /^QA Colour Choice/}).first().waitFor();
    await page.locator('main').getByRole('link', {name: 'QA Decorative Object', exact: true}).first().waitFor();
    await page.locator('#coupon_code').fill('qa10');
    await page.locator('[name="apply_coupon"]').click();
    await page.waitForTimeout(2000);
    if (!(await page.locator('body').innerText()).toLowerCase().includes('coupon code applied successfully')) throw Error('Coupon did not apply');
    await page.goto(base + '/checkout/');
    await page.getByRole('button', {name: 'Continue to delivery'}).click();
    await page.locator('#billing_first_name').fill('QA'); await page.locator('#billing_last_name').fill('Tester');
    await page.locator('#billing_address_1').fill('1 Test Road'); await page.locator('#billing_city').fill('Lucknow');
    await page.locator('#billing_postcode').fill('226001'); await page.locator('#billing_phone').fill('9999999999');
    await page.locator('#billing_email').fill('qa@example.test');
    if (await page.locator('#billing_country').count()) await page.selectOption('#billing_country', 'IN');
    if (await page.locator('#billing_state').count()) await page.selectOption('#billing_state', 'UP');
    await page.getByRole('button', {name: 'Continue to payment'}).click();
    await page.waitForTimeout(3000);
    await page.locator('#payment_method_bacs').waitFor({state: 'attached'});
    if (!(await page.locator('#payment_method_bacs').isChecked())) await page.locator('#payment_method_bacs').check();
    if (await page.locator('#payment_method_cod').count()) throw Error('COD is visible in classic checkout');
    if (await page.locator('#terms').count()) await page.locator('#terms').check();
    await page.locator('#place_order').click();
    await page.waitForURL('**/order-received/**', { timeout: 30000 });
    const text = await page.locator('body').innerText();
    if (!text.includes('Test prepaid transfer')) throw Error('Order confirmation does not show the prepaid QA method');
    console.log('PASS: guest order received with variation, physical item, coupon and the prepaid QA method');
  } finally { await browser.close(); }
})().catch(e => { console.error(e); process.exitCode = 1; });
