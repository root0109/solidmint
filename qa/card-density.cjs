// Verify classic WooCommerce cards, storefront settings and responsive bounds in the built themes.
const assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');
const {createHash} = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const {chromium} = require(process.env.SOLIDMINT_PLAYWRIGHT || 'playwright');

const origin = 'http://localhost:18080';
const editions = ['bazaar', 'market', 'atlas', 'gridline', 'exchange', 'blockparty', 'gather', 'switchyard'];
const widths = [320, 768, 1280];
const sizes = {showcase: [600, 600], compact: [168, 84], standard: [192, 96], roomy: [208, 100]};
const routes = ['/', '/shop/', '/product-category/games-and-collectibles/', '/?s=DUMMY&post_type=product'];
const captures = path.resolve(__dirname, '../.runtime/preview/cards');
const mods = ['solidmint_card_size', 'solidmint_card_image_fit', 'solidmint_color_palette'];
const argumentsList = process.argv.slice(2);
const mobileToolbarOnly = argumentsList.includes('--mobile-toolbar');

function docker(args, timeout = 60000) {
  return execFileSync('docker', args, {encoding: 'utf8', timeout, stdio: ['ignore', 'pipe', 'pipe']}).trim();
}

async function measure(browser, edition, size, route, width, fit, palette) {
  const page = await browser.newPage({viewport: {width, height: 800}});
  const errors = [];
  page.on('pageerror', error => errors.push(error.message));
  try {
    const response = await page.goto(origin + route);
    assert.equal(response.status(), 200, route);
    assert.equal(await page.locator(`body.solidmint-edition-${edition}.solidmint-cards-${size}.solidmint-card-image-${fit}.solidmint-palette-${palette}`).count(), 1);
    assert.equal(await page.locator('link#solidmint-edition-css').count(), route === '/' ? 1 : 0, `Homepage stylesheet on ${route}`);
    const report = await page.locator('main li.shop-tile').evaluateAll(cards => cards.map(card => {
      const frame = card.querySelector('.shop-tile-media');
      const image = frame?.querySelector('img');
      const title = card.querySelector('.shop-card-title a');
      const quick = card.querySelector('[data-quick-product]');
      const primary = card.querySelector('.shop-card-cta .button');
      const rectangle = card.getBoundingClientRect();
      return {
        title: title?.textContent.trim(), titleUrl: title?.href, quickUrl: quick?.href,
        action: primary?.textContent.trim(), price: card.querySelector('.price')?.textContent.trim(),
        width: rectangle.width, height: rectangle.height, top: rectangle.top,
        mediaHeight: frame?.getBoundingClientRect().height || 0,
        fit: image ? getComputedStyle(image).objectFit : null,
        imageClass: image?.className || '',
      };
    }));
    assert.ok(report.length >= 2, `No populated Woo product list on ${route}`);
    const [maxWidth, maxMedia] = sizes[size];
    assert.ok(report.every(card => card.width <= maxWidth + .1 && card.mediaHeight <= maxMedia + .1), `Oversized card on ${route} at ${width}px: ${JSON.stringify(report)}`);
    assert.ok(report.every(card => card.title && card.quickUrl === card.titleUrl && card.titleUrl.startsWith(origin)), route);
    assert.ok(report.some(card => card.action && card.price), `Native purchase action or price missing on ${route}`);
    assert.ok(report.some(card => card.mediaHeight > 0), `Missing image cards on ${route}`);
    assert.ok(report.every(card => !card.mediaHeight || (card.fit === fit && card.imageClass.includes(fit === 'contain' ? 'size-medium' : 'size-woocommerce_thumbnail'))), `Incorrect image fitting on ${route}`);
    assert.ok(report.some((card, index) => index && Math.abs(card.top - report[index - 1].top) < 2), `Expected at least two cards per row on ${route} at ${width}px`);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth <= 2), `Horizontal overflow on ${route}`);
    if (route === '/' && width === 320) {
      const labelLines = await page.locator('.shop-toolbar label').evaluateAll(labels => labels.map(label => {
        const text = [...label.childNodes].find(child => child.nodeType === Node.TEXT_NODE && child.textContent.trim());
        const range = document.createRange();
        range.selectNodeContents(text);
        return [...range.getClientRects()].filter(rect => rect.width > 0).length;
      }));
      assert.deepEqual(labelLines, [1, 1], 'Toolbar labels should stay on one line at 320px');
    }
    assert.equal(await page.getByRole('navigation', {name: 'Footer'}).getByRole('link', {name: 'Returns and refunds', exact: true}).count(), 1);
    const first = page.locator('main li.shop-tile').first();
    await first.getByRole('button', {name: 'Save', exact: true}).waitFor();
    await first.getByRole('button', {name: 'Compare', exact: true}).waitFor();
    await first.getByRole('link', {name: 'Quick look', exact: true}).waitFor();
    const usableTargets = await first.locator('.shop-card-tools :is(button, a)').evaluateAll(controls => controls.every(control => {
      const rect = control.getBoundingClientRect();
      return rect.width >= 24 && rect.height >= 24;
    }));
    assert.ok(usableTargets, `An action has a small pointer target on ${route} at ${width}px`);
    assert.deepEqual(errors, []);
    if (edition === 'gridline' && route === '/' && [320, 1280].includes(width)) {
      await page.locator('#Browse').evaluate(element => element.scrollIntoView());
      await page.screenshot({path: path.join(captures, `gridline-${size}-${width}.png`)});
    }
    return {
      size, route, width, fit, palette, cards: report.length,
      widest: Math.max(...report.map(card => card.width)),
      tallest: Math.max(...report.map(card => card.height)),
      tallestImage: Math.max(...report.map(card => card.mediaHeight)),
    };
  } finally {
    await page.close();
  }
}

async function checkWithoutScripts(browser) {
  const page = await browser.newPage({javaScriptEnabled: false, viewport: {width: 320, height: 750}});
  try {
    await page.goto(origin + '/shop/');
    const first = page.locator('main li.shop-tile').first();
    assert.equal(await first.getByRole('button', {name: 'Save', exact: true}).count(), 0);
    assert.equal(await first.getByRole('button', {name: 'Compare', exact: true}).count(), 0);
    const href = await first.getByRole('link', {name: 'Quick look', exact: true}).getAttribute('href');
    await first.getByRole('link', {name: 'Quick look', exact: true}).click();
    await page.waitForURL(href);
    assert.equal(await page.locator('.shop-product-layout h1').count(), 1);
  } finally {
    await page.close();
  }
}

async function checkCustomizer(browser, credentials) {
  const admin = JSON.parse(credentials);
  const page = await browser.newPage();
  const guest = await browser.newPage();
  try {
    await page.goto(origin + '/wp-login.php');
    await page.locator('#user_login').fill(admin.username);
    await page.locator('#user_pass').fill(admin.password);
    await Promise.all([page.waitForURL(url => url.pathname.startsWith('/wp-admin/')), page.locator('#wp-submit').click()]);
    await page.goto(origin + '/wp-admin/customize.php');
    await page.locator('#accordion-section-solidmint_colors .accordion-section-title').click();
    const size = page.locator('select[data-customize-setting-link="solidmint_card_size"]');
    assert.deepEqual(await size.locator('option').evaluateAll(options => options.map(o => o.value)), Object.keys(sizes));
    await size.selectOption('compact');
    const preview = page.locator('#customize-preview iframe').last().contentFrame();
    await preview.locator('body.solidmint-cards-compact').waitFor();
    await page.locator('select[data-customize-setting-link="solidmint_card_image_fit"]').selectOption('cover');
    await preview.locator('body.solidmint-cards-compact.solidmint-card-image-cover').waitFor();
    await guest.goto(origin);
    assert.equal(await guest.locator('body.solidmint-cards-standard.solidmint-card-image-contain').count(), 1);
    const saved = page.waitForResponse(response => response.url().includes('/wp-admin/admin-ajax.php') &&
      new URLSearchParams(response.request().postData() || '').get('action') === 'customize_save');
    await page.locator('#save').click();
    assert.equal((await (await saved).json()).success, true);
    await guest.reload();
    assert.equal(await guest.locator('body.solidmint-cards-compact.solidmint-card-image-cover').count(), 1);
  } finally {
    await page.close();
    await guest.close();
  }
}

(async () => {
  fs.mkdirSync(captures, {recursive: true});
  const container = docker(['compose', '-f', path.join(__dirname, 'compose.yaml'), 'run', '--detach', '--no-deps', '--entrypoint', 'sleep', 'cli', '1800']);
  const wp = (...args) => docker(['exec', container, 'wp', '--path=/var/www/html', ...args]);
  const previous = wp('option', 'get', 'stylesheet');
  const results = [];
  let browser;
  let customizer = false;
  const only = argumentsList.filter(argument => argument !== '--mobile-toolbar');
  assert.ok(only.every(edition => editions.includes(edition)));
  try {
    browser = await chromium.launch(process.env.SOLIDMINT_CHROMIUM ? {executablePath: process.env.SOLIDMINT_CHROMIUM} : {});
    for (const edition of only.length ? only : editions) {
      const zip = `solidmint-${edition}.zip`;
      wp('theme', 'install', `/dist/${zip}`, '--force', '--activate');
      const prior = JSON.parse(wp('eval', `echo wp_json_encode(array_map(static fn($name) => get_theme_mod($name, null), json_decode('${JSON.stringify(mods)}', true)));`));
      const palette = edition === 'gridline' ? 'retail-blue' : 'ocean';
      wp('theme', 'mod', 'set', mods[2], palette);
      const measurements = [];
      try {
        for (const size of Object.keys(sizes)) {
          wp('theme', 'mod', 'set', mods[0], size);
          const fit = size === 'roomy' ? 'cover' : 'contain';
          wp('theme', 'mod', 'set', mods[1], fit);
          const cases = mobileToolbarOnly ? [{route: '/', width: 320}] : routes.flatMap(route => widths.map(width => ({route, width})));
          for (let offset = 0; offset < cases.length; offset += 6) {
            measurements.push(...await Promise.all(cases.slice(offset, offset + 6).map(({route, width}) =>
              measure(browser, edition, size, route, width, fit, palette))));
          }
          if (!mobileToolbarOnly && edition === 'gridline' && size === 'roomy') {
            measurements.push(await measure(browser, edition, size, '/', 500, fit, palette));
            measurements.push(await measure(browser, edition, size, '/shop/', 1440, fit, palette));
          }
        }
        if (edition === 'gridline') {
          await checkWithoutScripts(browser);
          if (process.env.SOLIDMINT_QA_ADMIN) {
            wp('theme', 'mod', 'set', mods[0], 'standard');
            wp('theme', 'mod', 'set', mods[1], 'contain');
            await checkCustomizer(browser, process.env.SOLIDMINT_QA_ADMIN);
            customizer = true;
          }
        }
      } finally {
        for (const [index, mod] of mods.entries()) {
          if (prior[index] === null) wp('theme', 'mod', 'remove', mod);
          else wp('theme', 'mod', 'set', mod, prior[index]);
        }
      }
      const hash = createHash('sha256').update(fs.readFileSync(path.resolve(__dirname, '../dist', zip))).digest('hex');
      results.push({edition, zip, sha256: hash, measurements});
      console.log(`${edition}: ${measurements.length} catalog layout checks passed`);
    }
    const report = mobileToolbarOnly ? 'card-density-toolbar-v1.4.0.json' : 'card-density-v1.4.0.json';
    fs.writeFileSync(path.join(__dirname, report), JSON.stringify({customizer, themes: results}, null, 2) + '\n');
  } finally {
    try { await browser?.close(); wp('theme', 'activate', previous); }
    finally { docker(['rm', '--force', container]); }
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
