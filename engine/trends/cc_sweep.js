// Geht auf der öffentlichen Trend-Seite (ohne Login) alle Branchen × Zeiträume einer Region durch, wie ein Besucher
// per Klick, und speichert die Top-3-Hashtags, die die Seite dafür lädt.
const { chromium } = require('playwright');
const fs = require('fs');
const [,, region, outfile] = process.argv;
const UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36';
const IND = process.env.IND_LIST ? process.env.IND_LIST.split('|') : ['All', 'News & Entertainment', 'Games', 'Education', 'Food & Beverage', 'Pets', 'Sports & Outdoor',
  'Beauty & Personal Care', 'Tech & Electronics', 'Travel', 'Apparel & Accessories', 'Household Products',
  'Home Improvement', 'Baby, Kids & Maternity', 'Vehicle & Transportation', 'Health'];
const PER = ['Last 7 days', 'Last 30 days', 'Last 90 days'];
const esc = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ locale: 'en-US', viewport: { width: 1400, height: 1600 }, userAgent: UA });
  const page = await ctx.newPage();
  const res = [];
  const grab = async (label, act) => {
    try {
      const [r] = await Promise.all([
        page.waitForResponse(x => x.url().includes('GetHashtagList'), { timeout: 15000 }),
        act(),
      ]);
      const body = JSON.parse(await r.text());
      res.push({ label, post: r.request().postData(), items: body.items || [], base: body.BaseResp });
      console.log('ok', label.join(' / '), (body.items || []).map(i => i.hashtagName).join(', '));
    } catch (e) { res.push({ label, error: e.message.slice(0, 120) }); console.log('miss', label.join(' / '), e.message.slice(0, 80)); }
    fs.writeFileSync(outfile, JSON.stringify(res));
    await page.waitForTimeout(2500);
  };
  const pick = async (nth, text) => {
    await page.locator('.cc-select').nth(nth).click();
    await page.waitForTimeout(700);
    await page.locator('.byted-select-option:visible').filter({ hasText: new RegExp('^' + esc(text) + '$') }).first().click();
  };
  await grab(['All', 'Last 7 days'], () => page.goto(`https://ads.tiktok.com/creative/creativeCenter/trends/hashtag?period=7&region=${region}`, { waitUntil: 'domcontentloaded', timeout: 60000 }));
  await page.waitForTimeout(4000);
  let per = 0; let dir = 1;
  for (let i = 0; i < IND.length; i++) {
    if (i > 0) await grab([IND[i], PER[per]], () => pick(0, IND[i]));
    for (let k = 1; k < PER.length; k++) {
      per += dir;
      await grab([IND[i], PER[per]], () => pick(1, PER[per]));
    }
    dir = -dir;
  }
  await browser.close();
  console.log('FERTIG', res.length);
})();
