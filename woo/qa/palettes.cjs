// Verify packaged colour presets with actual WordPress theme mods and responsive storefront pages.
const assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');
const {createHash} = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const playwright = require(process.env.SOLIDMINT_PLAYWRIGHT || 'playwright');

const origin = 'http://localhost:18080';
const editions = ['bazaar', 'market', 'atlas', 'gridline', 'exchange', 'blockparty', 'gather', 'switchyard'];
const profiles = ['original', 'ocean', 'forest', 'plum', 'terracotta'];
const routes = {
  '/': 'main .shop-home',
  '/shop/': 'main .shop-facets',
  '/product/dummy-devotional-study/': 'main .product_title',
  '/cart/': 'main .woocommerce-cart-form, main .wp-block-woocommerce-cart',
  '/checkout/': 'main form.woocommerce-checkout, main .wp-block-woocommerce-checkout',
  '/returns/': 'main .entry-content',
  '/my-account/': 'main .woocommerce-form-login',
};
const widths = [320, 768, 1440];
const tokenNames = ['bg', 'ink', 'action', 'header', 'highlight'];
const media = path.resolve(__dirname, '../.runtime/palettes');

function docker(args) {
  return execFileSync('docker', args, {encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'], timeout: 120000}).trim();
}

function cli(container, ...args) {
  return docker(['exec', container, 'wp', '--path=/var/www/html', ...args]);
}

function profileData(container, edition) {
  const folder = `/var/www/html/wp-content/themes/solidmint-${edition}`;
  const defaultPalette = JSON.parse(docker(['exec', container, 'cat', `${folder}/theme.json`])).settings.color.palette;
  const colors = JSON.parse(docker(['exec', container, 'cat', `${folder}/assets/palettes.json`]));
  return {...colors, original: defaultPalette.slice(0, 5).map(color => color.color)};
}

async function checkPage(page, profile, expected, route, width) {
  await page.setViewportSize({width, height: 840});
  const response = await page.goto(origin + route, {waitUntil: 'load'});
  assert.equal(response.status(), 200, route);
  assert.equal(new URL(page.url()).pathname, route, `Native route at ${route}`);
  assert.ok(await page.locator(routes[route]).count(), `Native route content at ${route}`);
  const computed = await page.evaluate(({profile, tokenNames}) => {
    const style = getComputedStyle(document.body);
    return {
      paletteClass: document.body.classList.contains('solidmint-palette-' + profile),
      colors: tokenNames.map(token => style.getPropertyValue('--shop-' + token).trim().toLowerCase()),
      editorAction: style.getPropertyValue('--wp--preset--color--action').trim().toLowerCase(),
      requests: [...document.querySelectorAll('link[href*="/assets/palettes/"]')].map(link => new URL(link.href).pathname),
      overflow: document.documentElement.scrollWidth - innerWidth,
    };
  }, {profile, tokenNames});
  assert.ok(computed.paletteClass, `Body palette at ${route}`);
  assert.deepEqual(computed.colors, expected, `${profile} tokens at ${route}`);
  assert.equal(computed.editorAction, expected[2], `${profile} WordPress editor action swatch at ${route}`);
  assert.equal(computed.requests.length, profile === 'original' ? 0 : 1);
  assert.ok(computed.requests.every(request => request.endsWith(`/${profile}.css`)));
  assert.ok(computed.overflow <= 1, `${route} at ${width}px overflows by ${computed.overflow}px`);
}

async function checkCustomizer(browser, credentials, availableProfiles, preview) {
  if (!credentials) return false;
  const admin = JSON.parse(credentials);
  const page = await browser.newPage();
  const guest = await browser.newPage();
  try {
    await page.goto(`${origin}/wp-login.php`);
    await page.locator('#user_login').fill(admin.username);
    await page.locator('#user_pass').fill(admin.password);
    await page.locator('#wp-submit').click();
    await page.goto(`${origin}/wp-admin/customize.php`);
    await page.locator('#accordion-section-solidmint_colors .accordion-section-title').click();
    const setting = page.locator('select[data-customize-setting-link="solidmint_color_palette"]');
    await setting.waitFor();
    assert.deepEqual(await setting.locator('option').evaluateAll(options => options.map(option => option.value)), availableProfiles);
    await setting.selectOption(preview);
    await page.frameLocator('#customize-preview iframe').locator(`body.solidmint-palette-${preview}`).waitFor();
    await guest.goto(origin);
    assert.equal(await guest.locator('body.solidmint-palette-original').count(), 1, 'Prior to publish, guests keep the original palette');
    const saved = page.waitForResponse(response => response.url().includes('/wp-admin/admin-ajax.php') &&
      new URLSearchParams(response.request().postData() || '').get('action') === 'customize_save');
    await page.locator('#save').click();
    assert.equal((await (await saved).json()).success, true);
    await guest.reload();
    assert.equal(await guest.locator(`body.solidmint-palette-${preview}`).count(), 1, 'The published Customizer choice should reach guests');
    return true;
  } finally {
    await page.close();
    await guest.close();
  }
}

(async () => {
  fs.mkdirSync(media, {recursive: true});
  const container = docker(['compose', '-f', path.join(__dirname, 'compose.yaml'), 'run', '--detach', '--no-deps', '--entrypoint', 'sleep', 'cli', '1800']);
  assert.match(container, /^[0-9a-f]{64}$/);
  const log = [];
  let customizer = false;
  let previous;
  let browser;
  try {
    previous = cli(container, 'option', 'get', 'stylesheet');
    browser = await playwright.chromium.launch(process.env.SOLIDMINT_CHROMIUM ? {executablePath: process.env.SOLIDMINT_CHROMIUM} : {});
    const fixture = cli(container, 'eval', 'echo wc_get_product_id_by_sku("PARITY-QA-DEVOTIONAL");');
    assert.match(fixture, /^[1-9][0-9]*$/, 'Run the disposable catalogue fixture first');
    const requestedEditions = process.argv.slice(2);
    assert.ok(requestedEditions.every(edition => editions.includes(edition)), 'Use known edition names');
    for (const edition of requestedEditions.length ? requestedEditions : editions) {
      const zip = `solidmint-${edition}.zip`;
      cli(container, 'theme', 'install', `/dist/${zip}`, '--force', '--activate');
      const swatches = profileData(container, edition);
      const availableProfiles = edition === 'gridline' ? [...profiles, 'retail-blue'] : profiles;
      assert.deepEqual(new Set(Object.keys(swatches)), new Set(availableProfiles));
      if (edition === 'gridline') {
        assert.deepEqual(swatches['retail-blue'], ['#f3f7ff', '#10254a', '#1b58bf', '#205fc5', '#ffe033']);
      }
      const entry = {edition, zip, sha256: createHash('sha256').update(fs.readFileSync(path.resolve(__dirname, '../dist', zip))).digest('hex'), cases: []};
      try {
        for (const [index, profile] of availableProfiles.entries()) {
          cli(container, 'theme', 'mod', 'set', 'solidmint_color_palette', profile);
          await Promise.all(Object.keys(routes).map(async (route, routeIndex) => {
            const width = widths[(index + routeIndex) % widths.length];
            const page = await browser.newPage();
            const errors = [];
            page.on('pageerror', error => errors.push(error.message));
            try {
              if (route === '/cart/' || route === '/checkout/') {
                await page.goto(`${origin}/?add-to-cart=${fixture}`);
              }
              await checkPage(page, profile, swatches[profile], route, width);
              assert.deepEqual(errors, [], route);
              if (['bazaar', 'gridline'].includes(edition) && route === '/') {
                await page.setViewportSize({width: 1440, height: 840});
                await page.screenshot({path: path.join(media, `${edition}-${profile}.png`)});
              }
              entry.cases.push({profile, route, width});
            } finally {
              await page.close();
            }
          }));
        }
        log.push(entry);
        console.log(`${edition}: ${entry.cases.length} route/palette checks passed`);
        if (edition === 'gridline') {
          cli(container, 'theme', 'mod', 'set', 'solidmint_color_palette', 'original');
          customizer = await checkCustomizer(browser, process.env.SOLIDMINT_QA_ADMIN, availableProfiles, 'retail-blue');
          if (customizer) console.log('WordPress Customizer live preview and publishing passed');
        }
      } finally {
        cli(container, 'theme', 'mod', 'set', 'solidmint_color_palette', 'original');
      }
    }
    fs.writeFileSync(path.join(__dirname, 'palette-v1.3.0.json'), JSON.stringify({customizer, editions: log}, null, 2) + '\n');
  } finally {
    try {
      await browser?.close();
      if (previous) cli(container, 'theme', 'activate', previous);
    } finally {
      docker(['rm', '--force', container]);
    }
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
