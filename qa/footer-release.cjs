// Recheck the final ZIP bytes after the footer-widget default changed.
const assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');
const {createHash} = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const {chromium} = require(process.env.SOLIDMINT_PLAYWRIGHT || 'playwright');
const origin = 'http://localhost:18080';
const dist = path.resolve(__dirname, '../dist');
const captureDir = path.resolve(__dirname, '../.runtime/parity/release-footers');
const themes = ['bazaar', 'market', 'atlas', 'gridline', 'exchange', 'blockparty', 'gather', 'switchyard'];

function cli(args) {
  return execFileSync('docker', ['compose', '-f', path.join(__dirname, 'compose.yaml'), 'run', '--rm', 'cli', ...args],
    {timeout: 120000, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe']});
}

async function checkFooter(browser, edition, width) {
  const page = await browser.newPage({viewport: {width, height: 900}});
  try {
    const response = await page.goto(origin);
    assert.equal(response.status(), 200);
    assert.equal(await page.locator('footer .footer-widgets').count(), 0);
    assert.equal(await page.locator('footer .footer-column').count(), 4);
    const policy = page.locator('footer').getByRole('link', {name: 'Returns and refunds', exact: true});
    await policy.waitFor();
    const url = await policy.getAttribute('href');
    const policyPage = await page.request.get(url);
    assert.equal(policyPage.status(), 200);
    assert.match(await policyPage.text(), /<h2\b[^>]*>Start a return or report a problem<\/h2>/);
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth - innerWidth <= 2));
    await page.locator('footer').screenshot({path: path.join(captureDir, `${edition}-${width}.png`)});
    return {width, policy: url, status: 200};
  } finally {
    await page.close();
  }
}

(async () => {
  fs.mkdirSync(captureDir, {recursive: true});
  const browser = await chromium.launch(process.env.SOLIDMINT_CHROMIUM ? {executablePath: process.env.SOLIDMINT_CHROMIUM} : {});
  const report = [];
  try {
    for (const edition of themes) {
      const zip = `solidmint-${edition}.zip`;
      cli(['theme', 'install', `/dist/${zip}`, '--force', '--activate']);
      const widths = await Promise.all([320, 768, 1440].map(width => checkFooter(browser, edition, width)));
      report.push({edition, zip, sha256: createHash('sha256').update(fs.readFileSync(path.join(dist, zip))).digest('hex'), widths});
      console.log(`${edition}: visible WordPress refund link and clean footer at 320, 768, 1440 px`);
    }
    fs.writeFileSync(path.join(__dirname, 'footer-release.json'), JSON.stringify(report, null, 2) + '\n');
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
