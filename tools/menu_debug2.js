const path = require('path');
const { chromium } = require('C:/Users/\u041c\u0430\u0437\u0430\u0439/AppData/Roaming/npm/node_modules/@playwright/mcp/node_modules/playwright');
(async () => {
  const browser = await chromium.launch({ headless: true, executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', args: ['--hide-scrollbars'] });
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, locale: 'ru-RU' });
  const page = await ctx.newPage();
  await page.goto(process.argv[2] || 'https://artemfisenko20-crypto.github.io/evacuator-24/', { waitUntil: 'load', timeout: 60000 });
  await page.waitForSelector('#stage.is-ready', { timeout: 45000 });
  await page.waitForTimeout(1500);
  await page.evaluate(() => document.querySelector('#stage').scrollIntoView({ behavior: 'instant', block: 'center' }));
  await page.waitForTimeout(1200);
  await page.evaluate(() => scrollTo({ top: 0, behavior: 'instant' }));
  await page.waitForTimeout(300);
  const before = await page.evaluate(() => ({ exp: document.getElementById('nav-toggle').getAttribute('aria-expanded'), cls: document.body.className, sy: scrollY }));
  await page.locator('#nav-toggle').click();
  await page.waitForTimeout(500);
  const after = await page.evaluate(() => {
    const nav = document.getElementById('main-nav'); const cs = getComputedStyle(nav); const b = document.getElementById('nav-toggle');
    const r = nav.getBoundingClientRect();
    return { exp: b.getAttribute('aria-expanded'), cls: document.body.className, sy: scrollY, navCls: nav.className, op: cs.opacity, vis: cs.visibility, tr: cs.transform, rect: [r.x, r.y, r.width, r.height], active: document.activeElement && document.activeElement.id };
  });
  console.log('BEFORE', JSON.stringify(before));
  console.log('AFTER', JSON.stringify(after));
  await page.screenshot({ path: path.join(__dirname, 'site-qa', 'dbg-menu-pub.png') });
  await browser.close();
})();
