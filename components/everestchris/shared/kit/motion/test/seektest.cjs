// KitMotion seek-safety regression test.
// Loads demo/ in headless Chrome and checks that the full DOM state of every frame (30fps) is identical
// whether the timeline is seeked forward, in reverse, or in random order, with suppressEvents true or false.
// Usage: node test/seektest.cjs demo [--no-customease]
// Env: PUPPETEER_CORE = path to a puppeteer-core install (default: the copy bundled with the hyperframes CLI in the npx cache)
//      CHROME         = path to a Chrome / chrome-headless-shell binary (default: ~/.cache/puppeteer chrome-headless-shell)
const fs0 = require('fs'), path0 = require('path');
function findFirst(globs) { for (const g of globs) { try { if (fs0.existsSync(g)) return g; } catch (e) {} } return null; }
function findPuppeteer() {
  if (process.env.PUPPETEER_CORE) return process.env.PUPPETEER_CORE;
  const npx = path0.join(process.env.HOME, '.npm/_npx');
  for (const d of fs0.existsSync(npx) ? fs0.readdirSync(npx) : []) { const p = path0.join(npx, d, 'node_modules/puppeteer-core'); if (fs0.existsSync(path0.join(npx, d, 'node_modules/hyperframes')) && fs0.existsSync(p)) return p; }
  throw new Error('puppeteer-core not found; set PUPPETEER_CORE');
}
function findChrome() {
  if (process.env.CHROME) return process.env.CHROME;
  const base = path0.join(process.env.HOME, '.cache/puppeteer/chrome-headless-shell');
  for (const v of fs0.existsSync(base) ? fs0.readdirSync(base).sort().reverse() : []) { const p = findFirst([path0.join(base, v, 'chrome-headless-shell-mac-arm64/chrome-headless-shell'), path0.join(base, v, 'chrome-headless-shell-mac-x64/chrome-headless-shell'), path0.join(base, v, 'chrome-headless-shell-linux64/chrome-headless-shell')]); if (p) return p; }
  throw new Error('chrome-headless-shell not found; set CHROME');
}
const puppeteer = require(findPuppeteer());
const http = require('http'), fs = require('fs'), path = require('path');
const ROOT = process.argv[2];
const NOCE = process.argv.includes('--no-customease');
const FPS = 30, DUR = 16;
const types = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.woff2': 'font/woff2' };
const srv = http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(req.url.split('?')[0]));
  fs.readFile(p.endsWith('/') ? p + 'index.html' : p, (e, d) => {
    if (e) { res.writeHead(404); return res.end(); }
    let body = d;
    if (NOCE && p.endsWith('index.html')) body = Buffer.from(d.toString().replace(/<script src="[^"]*CustomEase[^"]*"><\/script>/, ''));
    res.writeHead(200, { 'content-type': types[path.extname(p)] || 'application/octet-stream' }); res.end(body);
  });
}).listen(0);
const port = () => srv.address().port;

function mulberry(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

async function openPage(browser) {
  const page = await browser.newPage();
  await page.setViewport({ width: 1920, height: 1080 });
  await page.evaluateOnNewDocument(() => { window.__timelines = {}; });
  page.on('pageerror', e => console.log('PAGEERROR', e.message));
  await page.goto(`http://127.0.0.1:${port()}/index.html`, { waitUntil: 'networkidle0' });
  await page.waitForFunction(() => !!(window.__timelines && window.__timelines.main), { polling: 100, timeout: 20000 }).catch(async e => { console.log('wait fail', await page.evaluate(() => ({ gsap: !!window.gsap, km: !!window.KitMotion, tl: Object.keys(window.__timelines || {}) }))); throw e; });
  return page;
}
const snapFn = (t, suppress) => {
  const tl = window.__timelines.main; tl.totalTime(t, suppress);
  const out = [];
  const props = ['transform', 'opacity', 'filter', 'width', 'height', 'color', 'backgroundColor', 'borderColor', 'strokeDashoffset'];
  document.querySelectorAll('#grid *').forEach((el, i) => {
    const cs = getComputedStyle(el);
    let s = props.map(p => { let v = cs[p]; if (p === 'transform' && (v === 'matrix(1, 0, 0, 1, 0, 0)')) v = 'none'; if (p === 'filter' && v === 'blur(0px)') v = 'none'; return v; }).join('|');
    s += '|' + (typeof el.className === 'string' ? el.className : '');
    if (!el.children.length) s += '|' + el.textContent;
    const v = el.style.getPropertyValue('--km-shimmer-x'); if (v) s += '|sx' + v;
    out.push(s);
  });
  return out;
};
(async () => {
  const browser = await puppeteer.launch({ executablePath: findChrome(), args: ['--no-sandbox'] });
  const times = []; for (let f = 0; f <= DUR * FPS; f++) times.push(+(f / FPS).toFixed(4));
  const usingCE = await (await openPage(browser)).evaluate(() => window.KitMotion.usingCustomEase);
  console.log('usingCustomEase =', usingCE);
  async function run(order, suppress) {
    const page = await openPage(browser);
    const res = {};
    for (const t of order) res[t] = await page.evaluate(snapFn, t, suppress);
    await page.close();
    return res;
  }
  const fwd = await run(times, true);
  const rev = await run([...times].reverse(), true);
  const r = mulberry(42); const shuf = [...times]; for (let i = shuf.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)); [shuf[i], shuf[j]] = [shuf[j], shuf[i]]; }
  const rnd = await run(shuf, true);
  const rndEv = await run(shuf, false);
  let bad = 0;
  for (const [name, other] of [['reverse', rev], ['random', rnd], ['random+events', rndEv]]) {
    let diffs = 0;
    for (const t of times) {
      const a = fwd[t], b = other[t];
      if (a.length !== b.length) { diffs++; if (diffs < 5) console.log(name, t, 'node count differs', a.length, b.length); continue; }
      for (let i = 0; i < a.length; i++) if (a[i] !== b[i]) { diffs++; if (diffs < 8) console.log(name, 't=' + t, 'node', i, '\n  fwd:', a[i], '\n  oth:', b[i]); break; }
    }
    console.log(`${name}: ${diffs} of ${times.length} frames differ from forward seek`);
    bad += diffs;
  }
  await browser.close(); srv.close();
  process.exit(bad ? 1 : 0);
})();
