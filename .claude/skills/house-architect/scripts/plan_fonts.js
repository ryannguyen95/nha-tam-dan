// Re-render the floor-plan SVG with the site font (Be Vietnam Pro) so plan labels match the page.
// usage: node plan_fonts.js <plan.svg> <out.png> [scale=1.5]   (needs playwright-core + Chrome; Google Fonts via the browser)
const fs = require('fs');
const pw = require(process.env.PW_PATH || '/Users/nguyendinhphuc/Documents/Rynex/projects/az-technology/node_modules/playwright-core');
(async () => {
  const [svgPath, out, sc] = process.argv.slice(2); const scale = +(sc || 1.5);
  let svg = fs.readFileSync(svgPath, 'utf8').replace(/font-family="[^"]*"/g, `font-family="'Be Vietnam Pro',sans-serif"`)
    .replace(/font-weight="bold"/g, 'font-weight="600"');
  const w = +svg.match(/width="(\d+)"/)[1], h = +svg.match(/height="(\d+)"/)[1];
  const b = await pw.chromium.launch({ executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome' });
  const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: scale });
  await p.setContent(`<html><head><link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;500;600&display=swap" rel="stylesheet"><style>body{margin:0;background:#fff}</style></head><body>${svg}</body></html>`, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  const ok = await p.evaluate(() => document.fonts.check('600 12px "Be Vietnam Pro"'));
  await p.screenshot({ path: out, clip: { x: 0, y: 0, width: w, height: h } });
  await b.close(); console.log('font loaded:', ok); process.exit(ok ? 0 : 2);
})();
