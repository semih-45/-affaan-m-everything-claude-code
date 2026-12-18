// Rendu 4K image par image : node outils/rendu.js h|v [debut] [fin] [travailleurs]
//   h -> 3840x2160 (16:9)   v -> 2160x3840 (9:16) ; 30 i/s ; images dans rendus/images-<f>/ puis encodage (outils/encoder.sh)
//   VERSION=snapchat-15s : version courte définie dans config/versions.json (montage de passages de la pub,
//   coupés sur les temps) -> rendus/images-<f>-<version>/ ; debut et fin sont alors des temps de la version.
const { chromium } = require('playwright'); const path = require('path'); const fs = require('fs'); const serveur = require('./serveur.js');
const fmt = process.argv[2] || 'h', v = fmt === 'v', IPS = 30;
const ECH = Number(process.env.ECHELLE || 2);              // 2 = 4K ; 0.5 = aperçu 960x540
const VERSION = process.env.VERSION || '', racine = path.join(__dirname, '..');
const VERS = VERSION ? JSON.parse(fs.readFileSync(path.join(racine, 'config/versions.json'), 'utf8'))[VERSION] : null;
if (VERSION && !VERS) throw new Error('version inconnue dans config/versions.json : ' + VERSION);
const dir = path.join(racine, 'rendus/images-' + fmt + (VERSION ? '-' + VERSION : '') + (ECH === 2 ? '' : '-x' + ECH)); fs.mkdirSync(dir, { recursive: true });
const NB = Number(process.argv[5] || 3), MSAA = Number(process.env.MSAA ?? 4);
// passages d'une version : [début, fin] en secondes de la pub ou en temps musicaux ('k4' = tb(4)) ;
// renvoie la durée de la version et le temps de la pub à montrer à l'instant u de la version
function montage(liste, B, D) {
  const val = x => (typeof x === 'number' ? x : D + parseFloat(String(x).slice(1)) * B);
  const P = liste.map(([a, b]) => [val(a), val(b)]); let U = 0;
  const debuts = P.map(([a, b]) => { const u = U; U += b - a; return u; });
  return { duree: U, source: u => { let i = P.length - 1; while (i > 0 && u < debuts[i] - 1e-9) i--; return P[i][0] + (u - debuts[i]); } };
}
(async () => {
  const { srv, url } = await serveur(racine);
  const t0 = Date.now(); let fait = 0, total = 0;
  const ouvrir = async () => {
    const b = await chromium.launch({ args: ['--force-color-profile=srgb', '--disable-lcd-text', '--js-flags=--max-old-space-size=4096'] });
    const pg = await b.newPage({ viewport: v ? { width: 1080, height: 1920 } : { width: 1920, height: 1080 }, deviceScaleFactor: ECH });
    pg.setDefaultTimeout(600000);
    pg.on('pageerror', e => console.error('ERREUR PAGE', e.message));
    await pg.goto(`${url}/index.html?format=${fmt}&msaa=${MSAA}${VERS && VERS.zone ? '&zone=' + VERS.zone : ''}`); await pg.waitForFunction('window.READY===true', null, { timeout: 600000 });
    return { b, pg };
  };
  const travail = async w => {
    let { b, pg } = await ouvrir();
    let duree = await pg.evaluate('window.DUREE'), tSource = u => u;
    if (VERS) {
      const { B, D } = await pg.evaluate(() => ({ B: 60 / window.BURTOS3D.musique.bpm, D: window.BURTOS3D.musique.drop }));
      const m = montage(VERS.passages, B, D); duree = m.duree; tSource = m.source;
    }
    const n = Math.ceil(duree * IPS - 1e-6), f0 = Math.round(parseFloat(process.argv[3] || 0) * IPS), f1 = Math.min(n, process.argv[4] ? Math.round(parseFloat(process.argv[4]) * IPS) : n);
    if (w === 0) { total = f1 - f0; console.log(`${fmt}${VERSION ? ' ' + VERSION : ''} : ${total} images (${duree.toFixed(3)} s), ${NB} travailleurs`); }
    for (let f = f0 + w; f < f1; f += NB) {
      const fic = path.join(dir, String(f).padStart(5, '0') + '.jpg');
      if (fs.existsSync(fic)) { fait++; continue; }
      for (let essai = 1; ; essai++) {
        try {
          await pg.evaluate(t => renderAt(t), tSource(f / IPS));
          await pg.screenshot({ path: fic + '.tmp', type: 'jpeg', quality: 94, timeout: 600000 }); fs.renameSync(fic + '.tmp', fic);
          break;
        } catch (e) {
          console.error(`image ${f} : échec (essai ${essai}) — ${String(e.message).split('\n')[0]}`);
          if (essai >= 4) throw e;
          try { await b.close(); } catch (_) { }
          ({ b, pg } = await ouvrir());
        }
      }
      if (++fait % 25 === 0) { const s = (Date.now() - t0) / 1000; console.log(`${fmt} : ${fait}/${total} — ${s.toFixed(0)} s — reste ~${((total - fait) * s / fait / 60).toFixed(0)} min`); }
    }
    await b.close();
  };
  await Promise.all([...Array(NB)].map((_, w) => travail(w)));
  srv.close(); console.log('FINI', fmt, ((Date.now() - t0) / 60000).toFixed(1), 'min');
})();
