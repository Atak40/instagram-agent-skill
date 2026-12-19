// node frames.js <iş.json> <çıkış klasörü> <sahne klasörü (kanal köküne göre)>
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const [jobFile, outDir, sceneDir] = process.argv.slice(2);
const jobs = JSON.parse(fs.readFileSync(jobFile));
const root = path.resolve(__dirname, '../..');
const TYPES = { '.js': 'text/javascript', '.html': 'text/html', '.png': 'image/png', '.jpg': 'image/jpeg' };
const srv = http.createServer((q, r) => {
  const p = path.join(root, decodeURIComponent(q.url.split('?')[0]));
  if (!p.startsWith(root) || !fs.existsSync(p)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'Content-Type': TYPES[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(r);
}).listen(0, async () => {
  const port = srv.address().port;
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const pg = await b.newPage({ viewport: { width: 720, height: 1280 } });
  pg.on('pageerror', e => console.error('PAGE', e.message)); pg.on('console', m => { if (m.type() === 'error') console.log('CON', m.text()); });
  await pg.goto(`http://127.0.0.1:${port}/araclar/threejs/index.html`);
  await pg.evaluate(d => window.init(d), '/' + sceneDir);
  await pg.waitForFunction('window.ready === true', null, { timeout: 120000 });
  for (const [n, i, t] of jobs) {
    const url = await pg.evaluate(([i, t]) => window.renderFrame(i, t), [i, t]);
    fs.writeFileSync(path.join(outDir, `f${String(n).padStart(5, '0')}.jpg`), Buffer.from(url.split(',')[1], 'base64'));
  }
  await b.close(); srv.close();
});
