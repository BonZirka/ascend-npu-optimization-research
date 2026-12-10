// Export the introductory reading path; interactive models stay in the HTML.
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
      document.querySelector('#clock-older-details').open = false;
      document.querySelector('#clock-newer-details').open = false;
      document.body.classList.add('clock-guide-print');
      document.title = 'Groq synchronization - The 2020 mechanism with an optional 2024 comparison';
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
