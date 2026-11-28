const assert = require('node:assert/strict');
const {test} = require('node:test');
const {decodeFixtureImages, launchBrowser} = require('../qa_browser.cjs');

test('a corrupt image reports a decode error while valid media still passes', async () => {
  const browser = await launchBrowser();
  try {
    const page = await browser.newPage();
    await page.setContent('<img src="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 width=%271%27 height=%271%27/%3E">' +
      '<img src="data:image/png;base64,AAAA">');
    const [valid, corrupt] = await decodeFixtureImages(page);
    assert.equal(valid.loaded, true);
    assert.equal(corrupt.loaded, false);
    assert.match(corrupt.decodeError, /decode|encoding/i);
    assert.match(corrupt.src, /^data:image\/png/);
  } finally {
    await browser.close();
  }
});
