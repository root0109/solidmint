// Check populated WooCommerce Cart and Checkout blocks at mobile and desktop.
const { chromium } = require(process.env.SOLIDMINT_PLAYWRIGHT || 'playwright');
const base = 'http://localhost:18080';
(async () => {
  const browser = await chromium.launch({ executablePath: process.env.SOLIDMINT_CHROMIUM || undefined });
  try {
    for (const width of [390, 1440]) {
      const context = await browser.newContext({ viewport: { width, height: 900 } });
      const page = await context.newPage(); const errors = []; page.on('pageerror', e => errors.push(String(e)));
      await page.goto(base + '/product/qa-decorative-object/'); await page.locator('.single_add_to_cart_button').click(); await page.waitForLoadState('domcontentloaded');
      await page.goto(base + '/cart/'); await page.locator('.wc-block-cart').waitFor({ timeout: 30000 });
      await page.getByText('QA Decorative Object', { exact: false }).first().waitFor({ timeout: 30000 });
      await page.goto(base + '/checkout/'); await page.locator('[data-block-name="woocommerce/checkout"]').waitFor({ timeout: 30000 });
      await page.getByText('QA Decorative Object', { exact: false }).first().waitFor({ state: 'attached', timeout: 30000 });
      await page.getByText('Test prepaid transfer', { exact: true }).first().waitFor({ timeout: 30000 });
      if (await page.getByText('Cash on delivery', { exact: true }).count()) throw Error('COD is visible in block checkout');
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth);
      if (overflow > 2 || errors.length) throw Error(JSON.stringify({width, overflow, errors}));
      console.log(`PASS blocks: populated cart and prepaid checkout, width ${width}`);
      await context.close();
    }
  } finally { await browser.close(); }
})().catch(e => { console.error(e); process.exitCode = 1; });
