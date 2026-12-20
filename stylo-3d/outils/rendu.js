// Rendu image par image : node outils/rendu.js [debut] [fin] [travailleurs]   (1080x1920, 30 i/s)
//   images dans rendus/images/ ; ne recalcule que les images absentes ; ECHELLE=0.5 pour un aperçu
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs'); const serveur = require('./serveur.js');
const IPS = 30, ECH = Number(process.env.ECHELLE || 1);
const racine = path.join(__dirname, '..'), dir = path.join(racine, 'rendus/images' + (ECH === 1 ? '' : '-x' + ECH)); fs.mkdirSync(dir, { recursive: true });
const NB = Number(process.argv[4] || 3), MSAA = Number(process.env.MSAA ?? 4);
(async () => {
  const { srv, url } = await serveur(racine);
  const t0 = Date.now(); let fait = 0, total = 0;
  const ouvrir = async () => {
    const b = await chromium.launch({ args: ['--force-color-profile=srgb', '--disable-lcd-text', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--js-flags=--max-old-space-size=4096'] });
    const pg = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: ECH });
    pg.setDefaultTimeout(600000);
    pg.on('pageerror', e => console.error('ERREUR PAGE', e.message));
    await pg.goto(`${url}/index.html?msaa=${MSAA}`); await pg.waitForFunction('window.READY===true', null, { timeout: 600000 });
    return { b, pg };
  };
  const travail = async w => {
    let { b, pg } = await ouvrir();
    const duree = await pg.evaluate('window.DUREE');
    const n = Math.round(duree * IPS), f0 = Math.round(parseFloat(process.argv[2] || 0) * IPS), f1 = Math.min(n, process.argv[3] ? Math.round(parseFloat(process.argv[3]) * IPS) : n);
    if (w === 0) { total = f1 - f0; console.log(`${total} images (${duree} s), ${NB} travailleurs`); }
    for (let f = f0 + w; f < f1; f += NB) {
      const fic = path.join(dir, String(f).padStart(5, '0') + '.png');
      if (fs.existsSync(fic)) { fait++; continue; }
      for (let essai = 1; ; essai++) {
        try {
          await pg.evaluate(t => renderAt(t), f / IPS);
          await pg.screenshot({ path: fic + '.tmp.png', type: 'png', timeout: 600000 }); fs.renameSync(fic + '.tmp.png', fic);
          break;
        } catch (e) {
          console.error(`image ${f} : échec (essai ${essai}) — ${String(e.message).split('\n')[0]}`);
          if (essai >= 4) throw e;
          try { await b.close(); } catch (_) { }
          ({ b, pg } = await ouvrir());
        }
      }
      if (++fait % 30 === 0) { const s = (Date.now() - t0) / 1000; console.log(`${fait}/${total} — ${s.toFixed(0)} s — reste ~${((total - fait) * s / fait / 60).toFixed(1)} min`); }
    }
    await b.close();
  };
  await Promise.all([...Array(NB)].map((_, w) => travail(w)));
  srv.close(); console.log('FINI', ((Date.now() - t0) / 60000).toFixed(1), 'min');
})();
