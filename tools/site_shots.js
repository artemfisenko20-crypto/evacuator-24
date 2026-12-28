// site_shots.js — headless QA of the Evacuator 24 site (desktop / tablet / mobile)
// usage: node tools/site_shots.js [baseUrl]
const path = require('path');
const fs = require('fs');
const { chromium } = require('C:/Users/\u041c\u0430\u0437\u0430\u0439/AppData/Roaming/npm/node_modules/@playwright/mcp/node_modules/playwright');

const URL = process.argv[2] || 'http://localhost:8123/';
const OUT = path.join(__dirname, 'site-qa');
fs.mkdirSync(OUT, { recursive: true });

const jump = async (page, sel, block = 'start') => {
  await page.evaluate(([s, b]) => { const el = document.querySelector(s); if (el) el.scrollIntoView({ behavior: 'instant', block: b }); }, [sel, block]);
  await page.waitForTimeout(1400);
};

(async () => {
  const browser = await chromium.launch({
    headless: true, executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
    args: ['--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--ignore-gpu-blocklist', '--hide-scrollbars'],
  });
  const report = {};
  for (const vp of [
    { name: 'desktop', width: 1440, height: 900, mobile: false },
    { name: 'tablet', width: 820, height: 1180, mobile: true },
    { name: 'mobile', width: 390, height: 844, mobile: true },
  ]) {
    const ctx = await browser.newContext({
      viewport: { width: vp.width, height: vp.height },
      deviceScaleFactor: 1, isMobile: vp.mobile, hasTouch: vp.mobile,
      locale: 'ru-RU',
    });
    const page = await ctx.newPage();
    const logs = [];
    page.on('console', (m) => { const t = m.text(); if (!/GL Driver Message|ReadPixels/.test(t)) logs.push(m.type() + ': ' + t); });
    page.on('pageerror', (e) => logs.push('PAGEERROR: ' + e.message));
    page.on('requestfailed', (r) => logs.push('REQFAIL: ' + r.url() + ' ' + (r.failure() && r.failure().errorText)));
    const resp = await page.goto(URL, { waitUntil: 'load', timeout: 60000 });
    let ready = true;
    try { await page.waitForSelector('#stage.is-ready', { timeout: 45000 }); } catch (e) { ready = false; }
    try {
      await page.waitForFunction(() => { const l = document.querySelector('[data-loader]'); if (!l) return true; const cs = getComputedStyle(l); return cs.visibility === 'hidden' || parseFloat(cs.opacity) < 0.02; }, null, { timeout: 20000 });
    } catch (e) { logs.push('LOADER_STILL_VISIBLE'); }
    await page.waitForTimeout(2200);
    const info = await page.evaluate(() => {
      const s = document.getElementById('stage');
      const c = document.getElementById('stage-canvas');
      const r = s.getBoundingClientRect();
      const overflow = [];
      document.querySelectorAll('body *').forEach((el) => {
        const b = el.getBoundingClientRect();
        if (b.width > 0 && b.right > innerWidth + 1.5 && getComputedStyle(el).position !== 'fixed') overflow.push(el.tagName + '.' + (el.className || '').toString().slice(0, 30) + ':' + Math.round(b.right));
      });
      const imgs = Array.from(document.querySelectorAll('img')).map((i) => ({ src: i.getAttribute('src'), ok: i.complete && i.naturalWidth > 0 }));
      return {
        title: document.title, stageCls: s.className, stageRect: [Math.round(r.width), Math.round(r.height)],
        canvas: [c.width, c.height], scrollW: document.documentElement.scrollWidth, innerW: innerWidth,
        docH: document.documentElement.scrollHeight, overflow: overflow.slice(0, 6), brokenImgs: imgs.filter((i) => !i.ok && i.src),
        phoneLinks: document.querySelectorAll('a[href^="tel:"]').length,
      };
    });
    report[vp.name] = { status: resp && resp.status(), ready, info, logs };
    await page.screenshot({ path: path.join(OUT, vp.name + '-hero.png') });
    await jump(page, '#stage', 'center');
    await page.locator('#stage').screenshot({ path: path.join(OUT, vp.name + '-stage.png') });

    if (vp.name === 'desktop') {
      for (const [sel, nm] of [['#when', 'when'], ['#how', 'how'], ['#works', 'works'], ['#faq', 'faq'], ['#contacts', 'contacts']]) {
        await jump(page, sel, 'start');
        await page.screenshot({ path: path.join(OUT, 'desktop-' + nm + '.png') });
      }
      // lightbox
      await jump(page, '#works', 'start');
      await page.locator('[data-lightbox]').first().click();
      await page.waitForTimeout(500);
      const lbOpen = await page.evaluate(() => !document.getElementById('lightbox').hidden);
      await page.screenshot({ path: path.join(OUT, 'desktop-lightbox.png') });
      await page.keyboard.press('Escape');
      await page.waitForTimeout(300);
      const lbClosed = await page.evaluate(() => document.getElementById('lightbox').hidden);
      // rotate toggle
      await jump(page, '#stage', 'center');
      const before = await page.locator('#btn-rotate').getAttribute('aria-pressed');
      await page.locator('#btn-rotate').click();
      await page.waitForTimeout(200);
      const after = await page.locator('#btn-rotate').getAttribute('aria-pressed');
      const lbl = await page.locator('#btn-rotate [data-label]').textContent();
      await page.locator('#btn-rotate').click();
      // drag to rotate the model (pointer drag on canvas)
      const box = await page.locator('#stage-canvas').boundingBox();
      await page.mouse.move(box.x + box.width * 0.5, box.y + box.height * 0.5);
      await page.mouse.down();
      await page.mouse.move(box.x + box.width * 0.3, box.y + box.height * 0.5, { steps: 8 });
      await page.mouse.up();
      await page.waitForTimeout(600);
      const hintHidden = await page.evaluate(() => { const h = document.querySelector('[data-hint]'); return h ? h.classList.contains('is-hidden') : null; });
      await page.locator('#stage').screenshot({ path: path.join(OUT, 'desktop-stage-dragged.png') });
      report.desktop.interact = { lbOpen, lbClosed, before, after, lbl, hintHidden };
    }
    if (vp.name === 'tablet') {
      await page.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 500) { scrollTo({ top: y, behavior: 'instant' }); await new Promise(r => setTimeout(r, 160)); } });
      await page.waitForTimeout(700);
      await page.screenshot({ path: path.join(OUT, 'tablet-full.png'), fullPage: true });
    }
    if (vp.name === 'mobile') {
      await page.evaluate(() => scrollTo({ top: 0, behavior: 'instant' }));
      await page.waitForTimeout(300);
      await page.locator('#nav-toggle').click();
      await page.waitForTimeout(500);
      const expanded = await page.locator('#nav-toggle').getAttribute('aria-expanded');
      await page.screenshot({ path: path.join(OUT, 'mobile-menu.png') });
      await page.keyboard.press('Escape');
      await page.waitForTimeout(400);
      const expanded2 = await page.locator('#nav-toggle').getAttribute('aria-expanded');
      await page.evaluate(async () => { for (let y = 0; y < document.body.scrollHeight; y += 450) { scrollTo({ top: y, behavior: 'instant' }); await new Promise(r => setTimeout(r, 140)); } scrollTo({ top: 0, behavior: 'instant' }); });
      await page.waitForTimeout(700);
      await page.screenshot({ path: path.join(OUT, 'mobile-full.png'), fullPage: true });
      report.mobile.interact = { expanded, expanded2 };
    }
    await ctx.close();
  }
  fs.writeFileSync(path.join(OUT, 'report.json'), JSON.stringify(report, null, 1));
  console.log(JSON.stringify(report, null, 1));
  await browser.close();
})().catch((e) => { console.error('QA_FAIL', e); process.exit(1); });
