// Usage: EDUCOURSE_NODE_MODULES points to the directory containing playwright.
const path = require('path');
const fs = require('fs');
const { pathToFileURL } = require('url');
const { firefox } = require(process.env.EDUCOURSE_PLAYWRIGHT || require.resolve('playwright', {
  paths: process.env.EDUCOURSE_NODE_MODULES ? [process.env.EDUCOURSE_NODE_MODULES] : [process.cwd()]
}));
(async () => {
  const root = path.resolve(__dirname, '../..');
  const out = path.join(root, 'tmp/process-diagrams');
  fs.mkdirSync(out, { recursive: true });
  const browser = await firefox.launch({ headless: true, timeout: 30000,
    ...(process.env.EDUCOURSE_FIREFOX ? { executablePath: process.env.EDUCOURSE_FIREFOX } : {}) });
  try {
    const page = await browser.newPage({ viewport: { width: 1280, height: 2100 }, deviceScaleFactor: 2 });
    await page.goto(pathToFileURL(path.join(__dirname, 'process-diagrams.html')).href);
    await page.evaluate(() => document.fonts.ready);
    for (let i = 1; i <= 4; i++) {
      const item = page.locator('#p' + i);
      const metrics = await item.evaluate(el => ({ height: el.clientHeight, content: el.scrollHeight,
        footerBottom: el.querySelector('footer').getBoundingClientRect().bottom - el.getBoundingClientRect().top }));
      if (metrics.content > metrics.height || metrics.footerBottom > metrics.height - 20) {
        throw new Error('Page overflow: ' + i + ' ' + JSON.stringify(metrics));
      }
      await item.screenshot({ path: path.join(out, `page-${i}.png`) });
      console.log('Rendered page ' + i + ': ' + JSON.stringify(metrics));
    }
  } finally { await browser.close(); }
})().catch(err => { console.error(err); process.exitCode = 1; });
