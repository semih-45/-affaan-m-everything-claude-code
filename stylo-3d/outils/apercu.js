// Aperçu : node outils/apercu.js [xÉCHELLE] t1 t2 ...  -> rendus/apercu/<t>.jpg   (x0.5 par défaut = 540x960)
//   EXTRA="test=perso" pour passer des paramètres à la page
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs'); const serveur = require('./serveur.js');
(async () => {
  let ts = process.argv.slice(2), dpr = .5;
  if (ts[0] && ts[0].startsWith('x')) dpr = parseFloat(ts.shift().slice(1));
  const racine = path.join(__dirname, '..'), out = path.join(racine, 'rendus/apercu'); fs.mkdirSync(out, { recursive: true });
  const { srv, url } = await serveur(racine);
  const b = await chromium.launch({ args: ['--disable-lcd-text', '--force-color-profile=srgb', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const pg = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: dpr });
  pg.on('console', m => { if (['error', 'warning'].includes(m.type())) console.log('console:', m.text().slice(0, 300)); });
  pg.on('pageerror', e => { console.log('ERREUR:', e.message, e.stack); process.exit(1); });
  await pg.goto(`${url}/index.html?msaa=${dpr >= 1 ? 4 : 0}${process.env.EXTRA ? '&' + process.env.EXTRA : ''}`);
  await pg.waitForFunction('window.READY===true', null, { timeout: 300000 });
  for (const t of ts) {
    const t0 = Date.now(); await pg.evaluate(t => renderAt(t), parseFloat(t));
    await pg.screenshot({ path: `${out}/${(process.env.PREFIXE || 'a')}-${String(t).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 88 });
    console.log(`t=${t} : ${Date.now() - t0} ms`);
  }
  await b.close(); srv.close();
})();
