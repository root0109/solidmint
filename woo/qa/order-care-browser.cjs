// Verify account-to-order submission through the actual WordPress POST endpoint.
const assert = require('node:assert/strict');
const playwright = require(process.env.SOLIDMINT_PLAYWRIGHT || 'playwright');
const origin = 'http://localhost:18080';
const engine = process.env.SOLIDMINT_BROWSER || 'chromium';

(async () => {
  const credentials = JSON.parse(process.env.SOLIDMINT_QA_CUSTOMER);
  const browser = await playwright[engine].launch(engine === 'chromium' && process.env.SOLIDMINT_CHROMIUM
    ? {executablePath: process.env.SOLIDMINT_CHROMIUM} : {});
  const page = await browser.newPage({viewport: {width: 390, height: 840}});
  try {
    await page.goto(`${origin}/my-account/`);
    const login = page.locator('form.woocommerce-form-login');
    await login.locator('#username').fill(credentials.username);
    await login.locator('#password').fill(credentials.password);
    await Promise.all([
      page.waitForNavigation({waitUntil: 'load'}),
      login.getByRole('button', {name: 'Log in'}).click(),
    ]);
    assert.ok(await page.locator('.woocommerce-MyAccount-navigation').count(),
      `Customer login failed. ${await page.locator('.woocommerce-error').allTextContents()}`);
    await page.goto(`${origin}/my-account/orders/`);
    await page.getByRole('link', {name: /Help or request a return for order/i}).first().click();
    const care = page.locator('#solidmint-order-care');
    await care.getByLabel('Request type').selectOption('return');
    await care.getByLabel('Request details').fill('Disposable browser QA: request help with the dummy display base.');
    const action = page.url().split('#')[0];
    const response = page.waitForResponse(result => result.request().method() === 'POST' && result.url() === action);
    const navigation = page.waitForNavigation({waitUntil: 'load'});
    await care.getByRole('button', {name: 'Submit request'}).click();
    const submission = await response;
    assert.equal(submission.status(), 303, 'The form should redirect to the native order view');
    const destination = new URL(submission.headers().location, origin);
    assert.ok(destination.pathname.includes('/my-account/view-order/'), `Unexpected response path ${destination.pathname}`);
    await navigation;
    const notices = await page.locator('.woocommerce-error, .woocommerce-message').allTextContents();
    assert.ok(notices.some(notice => notice.includes('Request saved for store review.')), `Unexpected storefront notices ${notices.join(' ') || '(none)'}`);
    await page.getByText('Request saved for store review.', {exact: false}).first().waitFor();
    await care.getByText('submitted for review', {exact: false}).first().waitFor();
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth <= 2));
    const order = page.url();
    assert.ok(new URL(order).pathname.includes('/my-account/view-order/'));
    const guest = await browser.newPage();
    try {
      await guest.goto(order);
      assert.equal(await guest.locator('#solidmint-order-care').count(), 0);
      const invalid = await guest.request.post(action, {form: {solidmint_order_care: '1'}, maxRedirects: 0});
      assert.equal(invalid.status(), 303);
      assert.equal(new URL(invalid.headers().location, origin).pathname, '/my-account/');
    } finally {
      await guest.close();
    }
    console.log(`${engine}: actual order-care submission, customer receipt, and guest privacy passed`);
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
