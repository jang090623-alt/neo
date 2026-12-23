// frames.py 가 만든 그림을 저장: node render_frames.js [단계...]  → img/f_NN_K.jpg + frames_px.json
const { chromium } = require('playwright'), fs = require('fs'), path = require('path'), http = require('http');
const ROOT = path.join(__dirname, 'web'), OUT = path.join(__dirname, 'img'), PX = path.join(__dirname, 'frames_px.json'), T = { '.html': 'text/html', '.js': 'text/javascript' };
const srv = http.createServer((q, r) => fs.readFile(path.join(ROOT, q.url.split('?')[0]), (e, d) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': T[path.extname(q.url)] || 'application/octet-stream' }); r.end(d); }));
const cols = n => n === 4 ? 2 : n === 5 ? [3, 3, 3, 2, 2] : n;             // 한 쪽에 놓는 칸 수 (compose_laptop.py 와 같음)
(async () => {
  const port = 8800 + Math.floor(Math.random() * 900); await new Promise(r => srv.listen(port, r));
  const FR = JSON.parse(fs.readFileSync(path.join(ROOT, 'frames.json'))), only = process.argv.slice(2), jobs = [];
  for (const k of Object.keys(FR)) if (!only.length || only.includes(k)) FR[k].forEach((f, i) => { const c = [].concat(cols(FR[k].length)); jobs.push([k, i, f, c[i] || c[0]]); });
  const br = await chromium.launch({ args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] }), px = {};
  await Promise.all([0, 1, 2, 3].map(async w => {
    const p = await br.newPage(); p.on('pageerror', e => console.log('PE', e.message)); await p.goto(`http://localhost:${port}/render.html`); await p.waitForFunction(() => window.ready === true, null, { timeout: 60000 });
    for (let j; (j = jobs.shift());) {
      const [k, i, f, c] = j, W = c >= 3 ? 780 : 1190, H = 800, r = await p.evaluate(([f, W, H]) => window.renderFrame(f, W, H), [f, W, H]);
      const id = `f_${String(k).padStart(2, '0')}_${i + 1}`; px[id] = { W, H, labels: r.labels, dims: r.dims };
      const jpg = await p.evaluate(async u => { const im = new Image(); im.src = u; await im.decode(); const c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.drawImage(im, 0, 0); return c.toDataURL('image/jpeg', .9); }, r.img);
      fs.writeFileSync(path.join(OUT, id + '.jpg'), Buffer.from(jpg.split(',')[1], 'base64'));
    }
  }));
  const old = fs.existsSync(PX) ? JSON.parse(fs.readFileSync(PX)) : {}; fs.writeFileSync(PX, JSON.stringify({ ...old, ...px })); console.log(Object.keys(px).length, 'images'); await br.close(); srv.close();
})();
