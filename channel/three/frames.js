// Kareleri üretir: node frames.js <stil> <iş.json> <çıkış klasörü>
// iş.json: [[kareNo, sahneNo, t, ts], ...]
const http = require('http'), fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const [style, jobFile, outDir] = process.argv.slice(2);
const jobs = JSON.parse(fs.readFileSync(jobFile));
const root = __dirname;
const srv = http.createServer((q, r) => {
  const p = path.join(root, decodeURIComponent(q.url.split('?')[0]));
  if (!p.startsWith(root) || !fs.existsSync(p)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'Content-Type': p.endsWith('.js') ? 'text/javascript' : 'text/html' });
  fs.createReadStream(p).pipe(r);
}).listen(0, async () => {
  const port = srv.address().port;
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const pg = await b.newPage({ viewport: { width: 720, height: 1280 } });
  pg.on('pageerror', e => console.error('PAGE', e.message));
  await pg.goto(`http://127.0.0.1:${port}/index.html?style=${style}`);
  await pg.waitForFunction('window.ready === true', null, { timeout: 60000 });
  for (const [n, i, t, ts] of jobs) {
    const url = await pg.evaluate(([i, t, ts]) => window.renderFrame(i, t, ts), [i, t, ts]);
    fs.writeFileSync(path.join(outDir, `f${String(n).padStart(5, '0')}.jpg`), Buffer.from(url.split(',')[1], 'base64'));
  }
  await b.close(); srv.close();
});
