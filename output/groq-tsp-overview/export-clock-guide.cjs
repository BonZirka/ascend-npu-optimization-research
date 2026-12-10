// Export the source-only US10824188B2 reading path (Figures 1–9).
// Install Playwright or set PLAYWRIGHT_MODULE to an existing package location.
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');

(async () => {
  const input = new URL(pathToFileURL(path.join(__dirname, 'index.html')));
  input.hash = 'clock-start';
  const output = process.argv[2] || path.join(__dirname, 'clock-synchronization-guide.pdf');
  const browser = await chromium.launch({headless: true});
  try {
    const page = await browser.newPage({viewport: {width: 1366, height: 900}, reducedMotion: 'reduce'});
    await page.goto(input.href);
    await page.waitForFunction(() => !document.querySelector('#clock-page').hidden);
    await page.evaluate(async () => {
      await document.fonts.ready;
      await Promise.all([...document.querySelectorAll('#clock-page img')].map(image => image.decode()));
      document.title = 'Groq synchronization - US10824188B2, Figures 1–9';
    });
    await page.emulateMedia({media: 'print'});
    await page.pdf({
      path: output,
      preferCSSPageSize: true,
      printBackground: true,
      displayHeaderFooter: true,
      headerTemplate: '<span></span>',
      footerTemplate: '<div style="font-family:Arial,sans-serif;font-size:8px;color:#526574;width:100%;text-align:center">Groq clock synchronization · <span class="pageNumber"></span> / <span class="totalPages"></span></div>',
    });
    console.log(output);
  } finally {
    await browser.close();
  }
})().catch(error => { console.error(error); process.exitCode = 1; });
