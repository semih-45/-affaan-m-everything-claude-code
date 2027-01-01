// Rendu image par image (vertical 9:16, 30 i/s) : node outils/rendu.js [debut] [fin] [travailleurs]     (secondes ; kN = temps musical N)
//   ECHELLE=2 (défaut) -> 2160x3840 dans rendus/images ; ECHELLE=.5 -> aperçu 540x960 dans rendus/images-x0.5 ; EXTRA="scenes=burgers" pour n'ouvrir qu'une scène
//   Ne recalcule que les images absentes : supprimer les images d'une plage pour la refaire (outils/refaire.py).
//   PAS=16 : calcule d'abord une image sur 16 (vue d'ensemble de toute la vidéo), puis les autres.
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs'); const serveur = require('./serveur.js');
const IPS = 30, ECH = Number(process.env.ECHELLE || 2), PAS = Number(process.env.PAS || 1), NB = Number(process.argv[4] || 2), EXTRA = process.env.EXTRA ? '&' + process.env.EXTRA : '';
const racine = path.join(__dirname, '..'), dir = path.join(racine, 'rendus/images' + (ECH === 2 ? '' : '-x' + ECH)); fs.mkdirSync(dir, { recursive: true });
(async () => {
  const { srv, url } = await serveur(racine); const t0 = Date.now(); let fait = 0, neuves = 0, total = 0, file = null;
  const ouvrir = async () => {
    const b = await chromium.launch({ args: ['--force-color-profile=srgb', '--disable-lcd-text', '--js-flags=--max-old-space-size=4096'] });
    const pg = await b.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: ECH }); pg.setDefaultTimeout(600000); pg.on('pageerror', e => console.error('ERREUR PAGE', e.message));
    await pg.goto(`${url}/index.html?rendu=1${EXTRA}`); await pg.waitForFunction('window.READY===true', null, { timeout: 600000 }); return { b, pg };
  };
  const travail = async w => {
    let { b, pg } = await ouvrir();
    if (file === null) {
      const d = await pg.evaluate('({duree: window.DUREE, drop: window.BURTOS.musique.drop, b: 60 / window.BURTOS.musique.bpm})'), lire = (s, def) => s === undefined || s === '-' ? def : s.startsWith('k') ? d.drop + parseFloat(s.slice(1)) * d.b : parseFloat(s);
      const n = Math.ceil(d.duree * IPS - 1e-6), f0 = Math.round(lire(process.argv[2], 0) * IPS), f1 = Math.min(n, Math.round(lire(process.argv[3], d.duree + 1) * IPS)), tout = [...Array(Math.max(0, f1 - f0))].map((_, i) => f0 + i);
      file = [...tout.filter(f => f % PAS === 0), ...tout.filter(f => f % PAS !== 0)]; total = file.length; console.log(`${total} images (${f0} à ${f1 - 1}), échelle ${ECH}, ${NB} travailleurs`);
    }
    while (file.length) {
      const f = file.shift(), fic = path.join(dir, String(f).padStart(5, '0') + '.jpg'); if (fs.existsSync(fic)) { fait++; continue; }
      for (let essai = 1; ; essai++) {
        try { await pg.evaluate(t => renderAt(t), f / IPS); await pg.screenshot({ path: fic + '.tmp', type: 'jpeg', quality: ECH >= 2 ? 94 : 92, timeout: 600000 }); fs.renameSync(fic + '.tmp', fic); break; }
        catch (e) { console.error(`image ${f} : échec (essai ${essai}) — ${String(e.message).split('\n')[0]}`); if (essai >= 4) throw e; try { await b.close(); } catch (_) { } ({ b, pg } = await ouvrir()); }
      }
      fait++; if (++neuves % 20 === 0) { const s = (Date.now() - t0) / 1000; console.log(`${fait}/${total} — ${s.toFixed(0)} s — ${(s / neuves).toFixed(2)} s/image — reste ~${((total - fait) * s / neuves / 60).toFixed(1)} min`); }
    }
    await b.close();
  };
  await Promise.all([...Array(NB)].map((_, w) => new Promise(r => setTimeout(r, w * 1500)).then(() => travail(w))));
  srv.close(); console.log('FINI', ((Date.now() - t0) / 60000).toFixed(1), 'min');
})().catch(e => { console.error(e); process.exit(1); });
