// Öffnet öffentliche Themenseiten (discover) wie ein Besucher ohne Konto und liest, was die Seite anzeigt. Kommt eine Bot-Prüfung, wird abgebrochen.
const { chromium } = require('playwright'); const fs = require('fs');
const [,, listCsv, out, shot] = process.argv;
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36';
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ locale: 'de-DE', viewport: { width: 1300, height: 1800 }, userAgent: UA });
  await ctx.route('**/*', r => ['image', 'media', 'font'].includes(r.request().resourceType()) && !shot ? r.abort() : r.continue());
  const res = {};
  for (const t of listCsv.split(',')) {
    const p = await ctx.newPage();
    try {
      await p.goto('https://www.tiktok.com/discover/' + encodeURIComponent(t), { waitUntil: 'domcontentloaded', timeout: 30000 });
      await p.waitForTimeout(3500); for (let i = 0; i < 3; i++) { await p.mouse.wheel(0, 5000); await p.waitForTimeout(1300); }
      const cap = await p.locator('[class*=captcha], #captcha_container').count();
      const v = await p.$$eval('a[href*="/video/"]', as => as.map(a => { let c = a; for (let i = 0; i < 4 && c.parentElement; i++) c = c.parentElement; return [a.href, (c.innerText || '').replace(/\s+/g, ' ').slice(0, 220)]; }));
      res[t] = { cap, v, titel: await p.title(), text: (await p.evaluate(() => document.body.innerText)).slice(0, 600) }; console.log(t, 'captcha', cap, 'videos', v.length);
      if (shot) await p.screenshot({ path: shot });
    } catch (e) { res[t] = { err: e.message.slice(0, 100) }; console.log(t, e.message.slice(0, 80)); }
    fs.writeFileSync(out, JSON.stringify(res)); await p.close();
  }
  await b.close();
})();
