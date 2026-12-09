// Aperçu : node outils/apercu.js h|v [échelle] t1 t2 ...  -> rendus/apercu/<f>-<t>.jpg
//   échelle = rapport de pixels (0.5 -> 960x540 ; 2 -> 4K). Défaut 0.5.
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs'); const serveur = require('./serveur.js');
(async () => {
  let [fmt, ...ts] = process.argv.slice(2); let dpr = 0.5;
  if (ts[0] && ts[0].startsWith('x')) dpr = parseFloat(ts.shift().slice(1));
  const v = fmt === 'v', racine = path.join(__dirname, '..'), out = path.join(racine, 'rendus/apercu'); fs.mkdirSync(out, { recursive: true });
  const { srv, url } = await serveur(racine);
  const b = await chromium.launch({ args: ['--disable-lcd-text', '--force-color-profile=srgb'] });
  const pg = await b.newPage({ viewport: v ? { width: 1080, height: 1920 } : { width: 1920, height: 1080 }, deviceScaleFactor: dpr });
  pg.on('console', m => { if (['error', 'warning'].includes(m.type())) console.log('console:', m.text().slice(0, 300)); });
  pg.on('pageerror', e => console.log('ERREUR:', e.message));
  await pg.goto(`${url}/index.html?format=${fmt}&msaa=${dpr >= 1 ? 4 : 0}${process.env.EXTRA ? "&" + process.env.EXTRA : ""}`);
  await pg.waitForFunction('window.READY===true', null, { timeout: 180000 });
  for (const t of ts) {
    const t0 = Date.now(); await pg.evaluate(t => renderAt(t), parseFloat(t));
    await pg.screenshot({ path: `${out}/${fmt}-${String(t).padStart(6, '0')}.jpg`, type: 'jpeg', quality: 88 });
    console.log(`t=${t} : ${Date.now() - t0} ms`);
  }
  await b.close(); srv.close();
})();
