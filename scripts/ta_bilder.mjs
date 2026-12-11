// Tar en skärmbild (bild.png) av varje simulering som saknar egen bild.
// Körs i GitHub Actions före bygget; bilderna committas inte.
import { chromium } from 'playwright';
import { readdirSync, existsSync, statSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { pathToFileURL } from 'node:url';

const rot = resolve(import.meta.dirname, '..');
const hoppa = new Set(['scripts', '_site', 'mall', 'node_modules']);
const mappar = readdirSync(rot).filter(m =>
  !m.startsWith('.') && !m.startsWith('_') && !hoppa.has(m) &&
  statSync(join(rot, m)).isDirectory() && existsSync(join(rot, m, 'index.html')) &&
  !['bild.png', 'bild.jpg', 'bild.webp'].some(b => existsSync(join(rot, m, b))));

const browser = await chromium.launch();
for (const m of mappar) {
  const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
  try {
    await page.goto(pathToFileURL(join(rot, m, 'index.html')).href, { waitUntil: 'load', timeout: 20000 });
    await page.waitForTimeout(3000);
    await page.screenshot({ path: join(rot, m, 'bild.png') });
    console.log('bild:', m);
  } catch (e) { console.log('ingen bild för', m, e.message); }
  await page.close();
}
await browser.close();
