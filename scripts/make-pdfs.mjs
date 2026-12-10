// Builds one PDF per article from the built site (dist/), using headless Chromium.
// Output: dist/pdf/<slug>.pdf  (served at /riwaya/pdf/<slug>.pdf)
import { createServer } from 'node:http';
import { readFile, readdir, mkdir, stat } from 'node:fs/promises';
import { extname, join } from 'node:path';
import { chromium } from 'playwright';

const DIST = 'dist', BASE = '/riwaya', SITE = 'arabexinternational.com/riwaya';
const TYPES = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.png': 'image/png',
  '.jpg': 'image/jpeg', '.woff2': 'font/woff2', '.woff': 'font/woff', '.svg': 'image/svg+xml', '.json': 'application/json' };

const server = createServer(async (req, res) => {
  try {
    let p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    if (p.startsWith(BASE)) p = p.slice(BASE.length) || '/';
    let file = join(DIST, p);
    if ((await stat(file).catch(() => null))?.isDirectory()) file = join(file, 'index.html');
    const body = await readFile(file);
    res.writeHead(200, { 'content-type': TYPES[extname(file)] || 'application/octet-stream' }).end(body);
  } catch { res.writeHead(404).end(); }
});
await new Promise((r) => server.listen(0, r));
const origin = `http://127.0.0.1:${server.address().port}`;

const slugs = (await readdir(join(DIST, 'posts'), { withFileTypes: true })).filter((d) => d.isDirectory()).map((d) => d.name);
await mkdir(join(DIST, 'pdf'), { recursive: true });
const browser = await chromium.launch(process.env.CHROMIUM_PATH ? { executablePath: process.env.CHROMIUM_PATH } : {});
const page = await browser.newPage();
for (const slug of slugs) {
  await page.goto(`${origin}${BASE}/posts/${slug}/`, { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  await page.pdf({
    path: join(DIST, 'pdf', `${slug}.pdf`), format: 'A4', printBackground: true,
    margin: { top: '18mm', bottom: '18mm', left: '18mm', right: '18mm' },
    displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: `<div style="font:8px sans-serif;color:#888;width:100%;padding:0 18mm;display:flex;justify-content:space-between"><span>${SITE}/posts/${slug}/</span><span><span class="pageNumber"></span> / <span class="totalPages"></span></span></div>`,
  });
  console.log('pdf', slug);
}
await browser.close();
server.close();
