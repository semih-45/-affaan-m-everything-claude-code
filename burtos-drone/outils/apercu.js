// Aperçu : node outils/apercu.js [x0.5] t1 t2 ...  -> rendus/apercu/<t>.jpg    (temps en secondes, ou kN = temps musical N)
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs'); const serveur = require('./serveur.js');
(async () => {
  let ts = process.argv.slice(2), dpr = .5; if (ts[0] && ts[0].startsWith('x')) dpr = parseFloat(ts.shift().slice(1));
  const racine = path.join(__dirname, '..'), out = path.join(racine, 'rendus/apercu'); fs.mkdirSync(out, { recursive: true });
  const { srv, url } = await serveur(racine);
  const b = await chromium.launch({ args: ['--disable-lcd-text', '--force-color-profile=srgb'] });
  const pg = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: dpr });
  pg.on('console', m => { if (['error', 'warning'].includes(m.type())) console.log('console:', m.text().slice(0, 600)); }); pg.on('pageerror', e => console.log('ERREUR:', e.message));
  await pg.goto(`${url}/index.html?msaa=0${process.env.EXTRA ? '&' + process.env.EXTRA : ''}`);
  await pg.waitForFunction('window.READY===true', null, { timeout: 90000 });
  for (const q of ts) {
    const t = q.startsWith('k') ? await pg.evaluate(k => { const m = window.BURTOS.musique; return m.drop + k * 60 / m.bpm; }, parseFloat(q.slice(1))) : parseFloat(q);
    const t0 = Date.now(); await pg.evaluate(t => renderAt(t), t); await pg.screenshot({ path: `${out}/${process.env.PREFIXE || ''}${q}.jpg`, type: 'jpeg', quality: 90, timeout: 300000 }); console.log(`${q} (t=${t.toFixed(2)}) : ${Date.now() - t0} ms`);
  }
  await b.close(); srv.close();
})().catch(e => { console.error(e); process.exit(1); });
