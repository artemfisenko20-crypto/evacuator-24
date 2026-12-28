// stage_debug.js — inspect what makes the stage background bright
const path = require('path');
const { chromium } = require('C:/Users/\u041c\u0430\u0437\u0430\u0439/AppData/Roaming/npm/node_modules/@playwright/mcp/node_modules/playwright');
const OUT = path.join(__dirname, 'site-qa');
(async () => {
  const browser = await chromium.launch({
    headless: true, executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe',
    args: ['--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--ignore-gpu-blocklist', '--hide-scrollbars'],
  });
  const ctx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
  const page = await ctx.newPage();
  await page.goto('http://localhost:8123/', { waitUntil: 'load' });
  await page.waitForSelector('#stage.is-ready', { timeout: 45000 });
  await page.waitForTimeout(1500);
  const stage = page.locator('#stage');
  await stage.scrollIntoViewIfNeeded();
  await page.waitForTimeout(500);
  await stage.screenshot({ path: path.join(OUT, 'dbg-0-base.png') });
  const info = await page.evaluate(() => {
    const e = window.__evac;
    return {
      floorVisible: e.floor.visible, floorColor: e.floorMat.color.getHexString(), floorOpacity: e.floorMat.opacity,
      envInt: e.floorMat.envMapIntensity, metal: e.floorMat.metalness, rough: e.floorMat.roughness,
      sceneEnvSet: !!e.scene.environment, sceneBg: e.scene.background, toneMapping: e.renderer.toneMapping,
      exposure: e.renderer.toneMappingExposure, children: e.scene.children.map(c => c.type + ':' + (c.name || c.material && c.material.name || '')),
      matType: e.floorMat.type, envIntensity: e.scene.environmentIntensity,
    };
  });
  console.log(JSON.stringify(info, null, 1));
  // experiment 1: hide floor
  await page.evaluate(() => { window.__evac.floor.visible = false; });
  await page.waitForTimeout(400);
  await stage.screenshot({ path: path.join(OUT, 'dbg-1-nofloor.png') });
  // experiment 2: floor visible but scene.environment = null
  await page.evaluate(() => { const e = window.__evac; e.floor.visible = true; e.scene.environment = null; });
  await page.waitForTimeout(400);
  await stage.screenshot({ path: path.join(OUT, 'dbg-2-noenv.png') });
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
