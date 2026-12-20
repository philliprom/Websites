// Öffnet öffentliche Hashtag-Seiten (ohne Login) nacheinander und liest die Hashtag-Zahlen, die die Seite selbst lädt.
const { chromium } = require('playwright');
const fs = require('fs');
const [,, tagsCsv, outfile] = process.argv;
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36';
(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ locale: 'de-DE', viewport: { width: 1300, height: 1400 }, userAgent: UA });
  const out = {};
  for (const tag of tagsCsv.split(',')) {
    const page = await ctx.newPage();
    let got = null;
    page.on('response', async r => {
      if (r.url().includes('/api/challenge/detail/')) { try { got = JSON.parse(await r.text()); } catch (e) {} }
    });
    try { await page.goto('https://www.tiktok.com/tag/' + encodeURIComponent(tag), { waitUntil: 'domcontentloaded', timeout: 45000 }); } catch (e) {}
    for (let i = 0; i < 20 && !got; i++) await page.waitForTimeout(500);
    const ch = got && got.challengeInfo ? got.challengeInfo : null;
    out[tag] = ch ? { views: (ch.stats || {}).viewCount, videos: (ch.statsV2 || ch.stats || {}).videoCount, desc: (ch.challenge || {}).desc } : { error: got ? JSON.stringify(got).slice(0, 120) : 'keine Antwort' };
    console.log(tag, JSON.stringify(out[tag]));
    fs.writeFileSync(outfile, JSON.stringify(out));
    await page.close();
    await new Promise(r => setTimeout(r, 1500));
  }
  await browser.close();
})();
