const playwright = require('playwright-core');

function launchBrowser(engine = 'chromium') {
  const executablePath = engine === 'chromium' ? process.env.BROWSER_PATH : undefined;
  return playwright[engine].launch({headless: true, ...(executablePath ? {executablePath} : {})});
}

function decodeFixtureImages(page) {
  return page.evaluate(async () => Promise.all(Array.from(document.images, async image => {
    image.loading = 'eager';
    try {
      await image.decode();
      return {src: image.currentSrc || image.src, loaded: image.complete && image.naturalWidth > 0};
    } catch (error) {
      return {src: image.currentSrc || image.src, loaded: false, decodeError: String(error)};
    }
  })));
}

module.exports = {launchBrowser, decodeFixtureImages};
