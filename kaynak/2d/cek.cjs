// 2D çizim, birinci adım: modeli tarayıcıda açar, her iş için üç katman çeker (düz renk, derinlik+malzeme, yön).
// node cek.cjs <puppeteer-core yolu> [işler.json] ; Chrome başka yerdeyse CHROME ortam değişkenine yolunu yaz.
// iş: { ad, poz, yaw, stil, goz, agiz, chibi, kamera: { w, h, y, boy } }
const http = require('http'), fs = require('fs'), path = require('path');
const pp = require(path.resolve(process.argv[2] || 'puppeteer-core')), KOK = path.resolve(__dirname, '../..'), KIM = 'tizemi';
const isler = JSON.parse(fs.readFileSync(process.argv[3] || path.join(__dirname, 'isler.json'), 'utf8')), ARA = path.join(__dirname, 'katman');
const TUR = { '.js': 'text/javascript', '.png': 'image/png', '.glb': 'model/gltf-binary' };
const CHROME = process.env.CHROME || { win32: 'C:/Program Files/Google/Chrome/Application/chrome.exe', darwin: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' }[process.platform] || '/usr/bin/google-chrome';

const sunucu = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  if (u === '/') { r.writeHead(200, { 'content-type': 'text/html' }); return r.end('<link rel="icon" href="data:,"><canvas id="k"></canvas>'); }
  const f = path.join(KOK, u);
  if (!f.startsWith(KOK + path.sep) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'content-type': TUR[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
});

// sayfanın içinde çalışır
async function kare(i, kim) {
  const S = await import('/kaynak/2d/sahne2d.js'), { POZ, OLCU } = await import('/kaynak/2d/pozlar.js'), T = S.T;
  window.R ||= (() => { const r = new T.WebGLRenderer({ canvas: document.querySelector('#k'), antialias: false, alpha: true, preserveDrawingBuffer: true }); r.outputColorSpace = T.LinearSRGBColorSpace; r.setClearColor(0, 0); return r; })();
  window.D ||= {}; const K = window.D[i.chibi ? 'chibi' : 'tam'] ||= await S.kur(kim, i.chibi), z = K.z, t = i.t || 1;
  z.style(i.stil || 'sahne'); K.dekal.forEach((m) => { m.visible = true; }); Object.assign(K.M.MOVES, POZ);
  z.root.rotation.y = 0; z.reset(); z.force = i.poz; z.sh = null;
  for (let k = 0; k < 100; k++) z.perform(1 / 60, { t, beat: t * 2, kind: 'verse', energy: 0.8, on: false, since: 1, vowel: 'a', cheer: false, sad: 0, look: i.bak || 0 });
  z.root.rotation.y = i.yaw || 0; z.reset(); for (let k = 0; k < 60; k++) z.physics(1 / 60);
  if (i.goz) z.eyes(i.goz); if (i.agiz) z.mouth(i.agiz); if (i.chibi) S.kucult(K, OLCU);
  return S.cek(K, window.R, i.kamera);
}

sunucu.listen(0, '127.0.0.1', async () => {
  let kod = 0; fs.mkdirSync(ARA, { recursive: true });
  const b = await pp.launch({ executablePath: CHROME, headless: true, args: ['--enable-gpu', '--ignore-gpu-blocklist'] });
  try {
    const p = await b.newPage(); p.on('pageerror', (e) => { kod = 1; console.error(String(e)); }); p.on('console', (c) => c.type() === 'error' && console.error(c.text()));
    await p.goto(`http://127.0.0.1:${sunucu.address().port}/`);
    for (const i of isler) { (await p.evaluate(`(${kare})(${JSON.stringify(i)}, ${JSON.stringify(KIM)})`)).forEach((u, k) => fs.writeFileSync(path.join(ARA, `${i.ad}-${k}.png`), Buffer.from(u.split(',')[1], 'base64'))); console.log(i.ad); }
  } catch (e) { kod = 1; console.error(e); }
  await b.close(); process.exit(kod);
});
