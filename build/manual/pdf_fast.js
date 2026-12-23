// manual_laptop / manual_fast → PDF + 넘침·깨진 그림 검사
const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(); await Promise.all(['manual_laptop', 'manual_fast'].map(async f => { const p = await b.newPage(); await p.goto(`file://${__dirname}/${f}.html`, { waitUntil: 'load' });
  console.log(f, JSON.stringify(await p.evaluate(() => ({ broken: [...document.images].filter(i => !i.naturalWidth).map(i => i.src), over: [...document.querySelectorAll('.pg')].filter(e => [...e.querySelectorAll('*')].some(c => !c.closest('svg svg') && c.tagName !== 'path' && !c.closest('svg') && c.getBoundingClientRect().bottom > e.getBoundingClientRect().bottom + 1)).map(e => e.innerText.slice(0, 40).replace(/\n/g, ' ')) }))));
  await p.pdf({ path: `${__dirname}/${f}.pdf`, printBackground: true, preferCSSPageSize: true }); })); await b.close(); })();
