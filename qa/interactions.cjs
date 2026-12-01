// Browser interaction checks against the active edition in the disposable QA store.
const assert = require('node:assert/strict');
const playwright = require(process.env.SOLIDMINT_PLAYWRIGHT || 'playwright');
const engine = process.env.SOLIDMINT_BROWSER || 'chromium';
const origin = 'http://localhost:18080';

async function checkActions(browser) {
  const page = await browser.newPage({viewport: {width: 390, height: 844}, hasTouch: true});
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  try {
    await page.goto(origin);
    const menu = page.locator('.store-navigation details').filter({has: page.locator('summary', {hasText: 'Help'})});
    const disclosure = menu.locator('summary');
    await disclosure.tap();
    const contact = menu.getByRole('link', {name: 'Contact us', exact: true});
    await contact.waitFor();
    assert.equal(await contact.getAttribute('href'), `${origin}/contact/`);
    assert.equal(await menu.locator('a[href="#"]').count(), 0);
    await contact.press('Escape');
    assert.ok(await disclosure.evaluate(element => document.activeElement === element));
    await contact.waitFor({state: 'hidden'});

    const search = page.locator('.site-header .shop-search');
    const input = search.getByRole('searchbox');
    await input.fill('QA Decorative Object');
    const suggestion = search.locator('.shop-search-suggestions').getByRole('link', {name: 'QA Decorative Object'});
    await suggestion.waitFor();
    assert.equal(await suggestion.getAttribute('href'), `${origin}/product/qa-decorative-object/`);
    await suggestion.tap();
    await page.waitForURL('**/product/qa-decorative-object/');

    const dialog = page.getByRole('dialog');
    const save = page.getByRole('button', {name: 'Save item'});
    await save.tap();
    assert.equal(await save.getAttribute('aria-pressed'), 'true');
    await page.getByRole('button', {name: 'Saved', exact: true}).tap();
    await dialog.getByRole('link', {name: 'QA Decorative Object'}).waitFor();
    await dialog.getByRole('button', {name: 'Remove QA Decorative Object'}).tap();
    await dialog.getByText('No items in this list yet.').waitFor();
    await dialog.getByRole('button', {name: 'Close'}).tap();
    assert.equal(await save.getAttribute('aria-pressed'), 'false');

    await page.getByRole('button', {name: 'Compare item'}).tap();
    await page.goto(`${origin}/product/qa-colour-choice/`);
    await page.getByRole('button', {name: 'Compare item'}).tap();
    await page.getByRole('button', {name: 'Compare', exact: true}).tap();
    await dialog.getByRole('columnheader', {name: /QA Colour Choice/}).waitFor();
    await dialog.getByRole('columnheader', {name: /QA Decorative Object/}).waitFor();
    await dialog.getByRole('button', {name: 'Close'}).tap();
    await page.getByRole('navigation', {name: 'Shopping tools'}).getByRole('button', {name: /^History of recently viewed/}).tap();
    assert.equal(await dialog.getByRole('link').count(), 2);
    await dialog.getByRole('button', {name: 'Clear list'}).tap();
    await dialog.getByText('No items in this list yet.').waitFor();
    assert.deepEqual(errors, []);
  } finally {
    await page.close();
  }
}

async function checkWithoutScripts(browser) {
  const page = await browser.newPage({javaScriptEnabled: false, viewport: {width: 320, height: 640}, hasTouch: true});
  try {
    await page.goto(origin);
    await page.getByText('Help', {exact: true}).tap();
    await page.locator('.nav-panel').getByRole('link', {name: 'Contact us', exact: true}).waitFor();
    const search = page.locator('.site-header .shop-search');
    await search.getByRole('searchbox').fill('QA Decorative Object');
    await search.getByRole('button', {name: 'Search'}).tap();
    await page.waitForURL('**/*post_type=product*');
    await page.locator('#primary').getByRole('link', {name: /QA Decorative Object/}).first().waitFor();
    await page.locator('.store-tools').getByRole('link', {name: 'Cart', exact: true}).waitFor();
  } finally {
    await page.close();
  }
}

async function checkAccount(browser, credentials) {
  if (!credentials) return;
  const account = JSON.parse(credentials);
  const page = await browser.newPage({viewport: {width: 390, height: 844}});
  try {
    await page.goto(origin);
    await page.getByRole('navigation', {name: 'Shopping tools'}).getByRole('link', {name: 'Sign in', exact: true}).click();
    const login = page.locator('form.woocommerce-form-login');
    await login.locator('#username').fill(account.username);
    await login.locator('#password').fill(account.password);
    await login.getByRole('button', {name: 'Log in'}).click();
    const menu = page.locator('.store-tools details');
    await menu.locator('summary').click();
    await menu.getByRole('link', {name: 'My orders', exact: true}).click();
    await page.waitForURL('**/my-account/orders/**');
    await page.locator('.woocommerce-MyAccount-content').waitFor();
    await menu.locator('summary').click();
    await menu.getByRole('link', {name: 'Sign out', exact: true}).click();
    await login.waitFor();
    console.log(`${engine}: customer sign-in, My orders and sign-out passed`);
  } finally {
    await page.close();
  }
}

(async () => {
  const executablePath = engine === 'chromium' ? process.env.SOLIDMINT_CHROMIUM : undefined;
  const browser = await playwright[engine].launch(executablePath ? {executablePath} : {});
  try {
    await checkActions(browser);
    await checkWithoutScripts(browser);
    await checkAccount(browser, process.env.SOLIDMINT_QA_CUSTOMER);
    console.log(`${engine}: touch menu, Escape focus, Store API search suggestions, save, compare, recently viewed, and script-free menu/search/cart passed`);
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
