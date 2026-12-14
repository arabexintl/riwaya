// Photographs dist/og/<slug>/index.html into dist/og/<slug>.png (1200×630 share cards).
import { createServer } from 'node:http';
import { readFile, readdir, stat, rm } from 'node:fs/promises';
import { extname, join } from 'node:path';
import { chromium } from 'playwright';

const DIST = 'dist';
const TYPES = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.png': 'image/png',
  '.jpg': 'image/jpeg', '.woff2': 'font/woff2', '.woff': 'font/woff', '.svg': 'image/svg+xml' };
const server = createServer(async (req, res) => {
  try {
    let file = join(DIST, decodeURIComponent(new URL(req.url, 'http://x').pathname));
    if ((await stat(file).catch(() => null))?.isDirectory()) file = join(file, 'index.html');
    const body = await readFile(file);
    res.writeHead(200, { 'content-type': TYPES[extname(file)] || 'application/octet-stream' }).end(body);
  } catch { res.writeHead(404).end(); }
});
await new Promise((r) => server.listen(0, r));
const origin = `http://127.0.0.1:${server.address().port}`;

const slugs = (await readdir(join(DIST, 'og'), { withFileTypes: true })).filter((d) => d.isDirectory()).map((d) => d.name);
const browser = await chromium.launch(process.env.CHROMIUM_PATH ? { executablePath: process.env.CHROMIUM_PATH } : {});
const page = await browser.newPage({ viewport: { width: 1200, height: 630 } });
for (const slug of slugs) {
  await page.goto(`${origin}/og/${slug}/`, { waitUntil: 'networkidle' });
  await page.evaluate(async () => {
    await document.fonts.ready;
    // Shrink long titles until they fit the space between the top row and the footer.
    const h = document.getElementById('t');
    let size = 64;
    const s = h.firstElementChild;
    while (size > 36 && s.offsetHeight > h.clientHeight - 16) { size -= 2; h.style.fontSize = size + 'px'; }
  });
  await page.screenshot({ path: join(DIST, 'og', `${slug}.png`) });
  await rm(join(DIST, 'og', slug), { recursive: true });
  console.log('og', slug);
}
await browser.close();
server.close();
