// Verify the actual footer links and their native WordPress page bodies in every installed edition.
const assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');
const {createHash} = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const {chromium} = require(process.env.SOLIDMINT_PLAYWRIGHT || 'playwright');

const origin = 'http://localhost:18080';
const editions = ['bazaar', 'market', 'atlas', 'gridline', 'exchange', 'blockparty', 'gather', 'switchyard'];
const widths = [320, 768, 1440];
const expected = [
  ['Browse collections', /Explore Solidmint by purpose/],
  ['About Solidmint', /Zaprit Technologies operates Solidmint/],
  ['Contact Us', /Help with an existing order/],
  ['Help Centre', /Can I change my address or cancel/],
  ['Track Your Order', /Look up an order/],
  ['Grievance Redressal', /What to include/],
  ['Custom Orders', /What to include in your brief/],
  ['Product Care', /Cleaning and display/],
  ['Site Map', /Use this directory/],
  ['Privacy Policy', /Cookies and browser storage/],
  ['Returns and refunds', /Start a return or report a problem/],
  ['Terms of Service', /Store policies and consumer rights/],
  ['Shipping Policy', /Tracking and address changes/],
  ['Frequently Asked Questions', /How do I choose the right size/],
  ['Payments and Billing', /Solidmint orders are prepaid/],
  ['Cancellations and Changes', /Personalised, bulk and made-to-order purchases/],
];

function docker(args) {
  return execFileSync('docker', args, {encoding: 'utf8', timeout: 60000, stdio: ['ignore', 'pipe', 'pipe']}).trim();
}

async function checkPage(browser, label, url, marker, width, urls) {
  const page = await browser.newPage({viewport: {width, height: 800}});
  try {
    const response = await page.goto(url);
    assert.equal(response.status(), 200, label);
    assert.equal(page.url(), url, `${label} stays on its native permalink`);
    const content = page.locator('main .entry-content');
    const body = await content.innerText();
    assert.match(body, marker, label);
    assert.doesNotMatch(body, /DUMMY LOCAL QA PAGE|\[(?:solidmint_|woocommerce_order_tracking)/i);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 2), `${label} overflows at ${width}px`);
    const fragments = await content.locator('.store-page-index a[href^="#"]').evaluateAll(links => links.map(link => Boolean(document.getElementById(link.hash.slice(1)))));
    assert.ok(fragments.every(Boolean), `${label} has an unresolved topic jump link`);
    if (label === 'Track Your Order') {
      assert.equal(await content.locator('form.track_order').count(), 1);
    } else if (label === 'Site Map') {
      assert.equal(await content.getByRole('navigation', {name: 'Store directory'}).count(), 1);
    } else if (label === 'Browse collections') {
      assert.ok(await content.locator('.shop-collection-directory a').count() >= 4);
    } else if (label === 'Shipping Policy') {
      assert.equal(await content.getByRole('link', {name: 'Returns and Refunds'}).getAttribute('href'), urls.get('Returns and refunds'));
    }
    return {label, url, width, status: response.status()};
  } finally {
    await page.close();
  }
}

(async () => {
  const container = docker(['compose', '-f', path.join(__dirname, 'compose.yaml'), 'run', '--detach', '--no-deps', '--entrypoint', 'sleep', 'cli', '1200']);
  const wp = (...args) => docker(['exec', container, 'wp', '--path=/var/www/html', ...args]);
  const previous = wp('option', 'get', 'stylesheet');
  let browser;
  const results = [];
  try {
    browser = await chromium.launch(process.env.SOLIDMINT_CHROMIUM ? {executablePath: process.env.SOLIDMINT_CHROMIUM} : {});
    for (const [editionIndex, edition] of editions.entries()) {
      const zip = `solidmint-${edition}.zip`;
      wp('theme', 'install', `/dist/${zip}`, '--force', '--activate');
      const home = await browser.newPage();
      const urls = new Map();
      try {
        await home.goto(origin);
        assert.ok(await home.locator(`body.solidmint-edition-${edition}`).count());
        const footer = home.getByRole('navigation', {name: 'Footer', exact: true});
        const navigation = home.getByRole('navigation', {name: 'Shop navigation', exact: true});
        assert.equal(await navigation.getByRole('link', {name: 'Delivery', exact: true}).count(), 0);
        assert.equal(await navigation.locator('[data-store-panel="recent"]').count(), 0);
        assert.equal(await home.getByRole('navigation', {name: 'Shopping tools'}).locator('[data-store-panel="recent"]').count(), 1);
        for (const width of widths) {
          await home.setViewportSize({width, height: 800});
          assert.ok(await navigation.getByText('Departments', {exact: true}).isVisible());
          assert.equal(await navigation.locator('.nav-category-shortcut:visible').count(), width === 1440 ? 4 : 0);
          for (const [label] of expected) {
            const link = footer.getByRole('link', {name: label, exact: true});
            assert.ok(await link.isVisible(), `${label} footer link at ${width}px`);
            const url = new URL(await link.getAttribute('href'), origin);
            assert.equal(url.origin, origin, label);
            urls.set(label, url.href);
          }
          assert.ok(await home.evaluate(() => document.documentElement.scrollWidth <= innerWidth + 2));
        }
      } finally {
        await home.close();
      }
      const pages = [];
      for (let index = 0; index < expected.length; index += 4) {
        const batch = expected.slice(index, index + 4);
        pages.push(...await Promise.all(batch.map(([label, marker], offset) =>
          checkPage(browser, label, urls.get(label), marker, widths[(editionIndex + index + offset) % widths.length], urls))));
      }
      const sha256 = createHash('sha256').update(fs.readFileSync(path.resolve(__dirname, '../dist', zip))).digest('hex');
      results.push({edition, zip, sha256, footerWidths: widths, pages});
      console.log(`${edition}: 16 page bodies verified; navigation and footer links checked at 320, 768 and 1440 px`);
    }
    fs.writeFileSync(path.join(__dirname, 'footer-pages-v1.3.0.json'), JSON.stringify({themes: results}, null, 2) + '\n');
  } finally {
    try {
      await browser?.close();
      wp('theme', 'activate', previous);
    } finally {
      docker(['rm', '--force', container]);
    }
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
