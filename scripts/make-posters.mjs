// Photographs dist/poster-art/<id>/index.html into dist/posters/<id>.png (2160×2700, to download)
// and dist/posters/<id>.jpg (1080×1350, shown on the page and in link previews).
import { createServer } from 'node:http';
import { readFile, readdir, stat, rm } from 'node:fs/promises';
import { extname, join } from 'node:path';
import { chromium } from 'playwright';

const DIST = 'dist', ART = join(DIST, 'poster-art');
const TYPES = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.png': 'image/png',
  '.woff2': 'font/woff2', '.woff': 'font/woff', '.svg': 'image/svg+xml' };
const ids = (await readdir(ART, { withFileTypes: true }).catch(() => [])).filter((d) => d.isDirectory()).map((d) => d.name);
if (ids.length) {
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
  const browser = await chromium.launch(process.env.CHROMIUM_PATH ? { executablePath: process.env.CHROMIUM_PATH } : {});
  for (const [scale, ext] of [[2, 'png'], [1, 'jpg']]) {
    const page = await browser.newPage({ viewport: { width: 1080, height: 1350 }, deviceScaleFactor: scale });
    for (const id of ids) {
      await page.goto(`${origin}/poster-art/${id}/`, { waitUntil: 'networkidle' });
      const fits = await page.evaluate(async () => {
        await document.fonts.ready;
        // The title keeps to the strip above the card.
        const head = document.querySelector('header'), h = head.querySelector('h1');
        let t = 50;
        while (h.offsetHeight > head.clientHeight && t > 30) { t -= 2; h.style.fontSize = t + 'px'; }
        if (h.offsetHeight > head.clientHeight + 4) return false;
        // Largest text that fits the card: short hadiths fill it, long ones shrink.
        const card = document.querySelector('.card'), body = document.querySelector('.body');
        const room = () => body.scrollHeight <= body.clientHeight + 1;
        let s = 1.3;
        card.style.setProperty('--s', s);
        while (!room() && s > 0.55) { s -= 0.02; card.style.setProperty('--s', s); }
        return room();
      });
      if (!fits) throw new Error(`Poster "${id}" has too much text to fit. Please shorten it.`);
      await page.screenshot({ path: join(DIST, 'posters', `${id}.${ext}`), ...(ext === 'jpg' ? { type: 'jpeg', quality: 88 } : {}) });
    }
    await page.close();
  }
  await browser.close();
  server.close();
  await rm(ART, { recursive: true });
  console.log('posters', ids.length);
}
