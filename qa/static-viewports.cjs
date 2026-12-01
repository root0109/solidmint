// Renders the static fixture pages at phone, tablet, landscape and desktop sizes and fails on overflow, broken images,
// script errors, wrong computed card typography or missing campaign pieces.
//   python3 qa/static-fixtures.py && node qa/static-viewports.cjs [edition-or-page-prefix]
const { chromium } = require('playwright');
const fs = require('fs'); const path = require('path'); const { pathToFileURL } = require('url');
const fx = path.join(__dirname, '..', '.runtime', 'fx'); const shots = path.join(__dirname, '..', '.runtime', 'shots');
fs.mkdirSync(shots, { recursive: true });
const viewports = [[320, 640, 1], [360, 780, 1], [390, 844, 1], [412, 915, 1], [600, 900, 1], [768, 1024, 1], [820, 1180, 1], [844, 390, 1], [1024, 768, 0], [1280, 800, 0], [1440, 900, 0], [1920, 1080, 0]];
const only = process.argv[2]; const widthFilter = process.env.VP ? process.env.VP.split(',').map(Number) : null;
const metrics = () => {
  const vw = innerWidth, over = document.documentElement.scrollWidth - vw;
  const offenders = [...document.querySelectorAll('body *')].filter(e => { const r = e.getBoundingClientRect(); const cs = getComputedStyle(e); const scroller = (n) => { for (let a = n.parentElement; a && a !== document.body; a = a.parentElement) { const o = getComputedStyle(a).overflowX; if ((o === 'auto' || o === 'scroll') && a.scrollWidth > a.clientWidth) return true; } return false; }; return r.width && (r.right > vw + 1 || r.left < -1) && cs.position !== 'fixed' && !e.closest('.screen-reader-text') && !scroller(e); }).slice(0, 4).map(e => `${e.className}`.slice(0, 40));
  const imgs = [...document.querySelectorAll('img')].filter(i => !i.complete || !i.naturalWidth).length;
  const card = document.querySelector('li.shop-tile:not(.shop-tile-text)');
  const t = card && getComputedStyle(card.querySelector('.shop-card-title')), p = card && getComputedStyle(card.querySelector('.price')), c = card && getComputedStyle(card.querySelector('.shop-card-category'));
  const cards = [...document.querySelectorAll('li.shop-tile:not(.shop-tile-text)')].map(x => x.getBoundingClientRect());
  const per = cards.length ? cards.filter(r => Math.abs(r.top - cards[0].top) < 2).length : 0;
  return { over, offenders, imgs, per, title: t && [t.fontSize, t.fontWeight], price: p && [p.fontSize, p.fontWeight], cat: c && [c.fontSize, c.fontWeight],
    radius: card && getComputedStyle(card).borderRadius, rail: !!document.querySelector('.shop-campaign-rail'), garland: getComputedStyle(document.querySelector('.site-header'), '::before').content !== 'none',
    countdown: (document.querySelector('[data-countdown-text]') || {}).textContent || null };
};
(async () => {
  const browser = await chromium.launch(); const failures = []; let runs = 0; const radii = {};
  const files = fs.readdirSync(fx).filter(f => f.endsWith('.html') && (!only || f.startsWith(only)));
  for (const file of files) for (const [w, h, touch] of viewports.filter(v => !widthFilter || widthFilter.includes(v[0]))) {
    const ctx = await browser.newContext({ viewport: { width: w, height: h }, hasTouch: !!touch, isMobile: !!touch }); const page = await ctx.newPage(); const errors = [];
    page.on('pageerror', e => errors.push(String(e)));
    await page.goto(pathToFileURL(path.join(fx, file)).href); await page.evaluate(() => { document.querySelectorAll('[data-store-enhanced]').forEach(e => e.hidden = false); document.querySelectorAll('img[loading=lazy]').forEach(i => i.loading = 'eager'); });
    await page.waitForTimeout(/campaign|festival/.test(file) ? 1300 : 200); const m = await page.evaluate(metrics); runs++;
    const bad = [];
    if (m.over > 0 || m.offenders.length) bad.push(`overflow ${m.over} ${m.offenders}`);
    if (m.imgs) bad.push(`broken images ${m.imgs}`);
    if (errors.length) bad.push(`js ${errors[0]}`);
    if (m.title && (m.title[1] < 600 || m.price[1] < 700 || parseFloat(m.cat[0]) > 13)) bad.push(`typography ${JSON.stringify([m.title, m.price, m.cat])}`);
    if (file.endsWith('-campaign.html') || file.startsWith('festival-')) { if (!m.rail) bad.push('no banner rail'); if (!m.garland) bad.push('no festival garland'); if (!/\d\d:\d\d:\d\d/.test(m.countdown || '')) bad.push(`countdown not ticking: ${m.countdown}`); }
    if (file.endsWith('-home.html') && w === 1280) radii[file.split('-')[0]] = m.radius;
    if (bad.length) failures.push(`${file} @${w}x${h}: ${bad.join('; ')}`);
    if ([390, 768, 1440].includes(w) && /^(bazaar|blockparty|gridline|atlas)-(home|campaign)|^festival-(diwali|holi|fire-sale)/.test(file)) await page.screenshot({ path: path.join(shots, `${file.replace('.html', '')}-${w}.png`) });
    await ctx.close();
  }
  await browser.close();
  console.log(`runs ${runs}, failing ${failures.length}`); failures.slice(0, 25).forEach(f => console.log(' ', f));
  const distinct = new Set(Object.values(radii)); console.log('card radius per edition @1280:', JSON.stringify(radii), 'distinct:', distinct.size);
  process.exit(failures.length || distinct.size < 5 ? 1 : 0);
})();
