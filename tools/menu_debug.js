const path = require('path');
const { chromium } = require('C:/Users/\u041c\u0430\u0437\u0430\u0439/AppData/Roaming/npm/node_modules/@playwright/mcp/node_modules/playwright');
(async () => {
  const browser = await chromium.launch({ headless: true, executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', args: ['--hide-scrollbars'] });
  const ctx = await browser.newContext({ viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true });
  const page = await ctx.newPage();
  await page.goto('http://localhost:8123/', { waitUntil: 'load' });
  await page.waitForTimeout(2500);
  await page.locator('#nav-toggle').click();
  await page.waitForTimeout(900);
  const info = await page.evaluate(() => {
    const nav = document.getElementById('main-nav');
    const b = document.getElementById('nav-toggle');
    const cs = getComputedStyle(nav);
    const bs = getComputedStyle(b);
    const r = nav.getBoundingClientRect();
    return { bodyCls: document.body.className, expanded: b.getAttribute('aria-expanded'), navCls: nav.className,
      pos: cs.position, top: cs.top, left: cs.left, z: cs.zIndex, opacity: cs.opacity, vis: cs.visibility, transform: cs.transform, display: cs.display,
      rect: [r.x, r.y, r.width, r.height], bg: cs.backgroundColor, bz: bs.zIndex, scrollY: scrollY,
      env: { innerW: innerWidth, innerH: innerHeight, vv: window.visualViewport ? [visualViewport.width, visualViewport.height, visualViewport.scale] : null },
      header: (() => { const h = document.querySelector('.hdr'); const hr = h.getBoundingClientRect(); const hc = getComputedStyle(h); return [hr.x, hr.y, hr.width, hr.height, hc.position, hc.zIndex]; })(),
    };
  });
  console.log(JSON.stringify(info, null, 1));
  await page.screenshot({ path: path.join(__dirname, 'site-qa', 'dbg-menu.png') });
  await browser.close();
})();
