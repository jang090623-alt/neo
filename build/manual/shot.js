// node shot.js in.html out.png : .pg 하나를 2배 해상도 그림으로
const { chromium } = require('playwright');
(async () => { const b = await chromium.launch(), p = await b.newPage({ deviceScaleFactor: 1.6, viewport: { width: 1300, height: 1100 } }); await p.goto('file://' + require('path').resolve(process.argv[2])); await (await p.$('.pg')).screenshot({ path: process.argv[3] }); await b.close(); })();
