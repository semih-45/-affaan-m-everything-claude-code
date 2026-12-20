/* VENDEZ-MOI CE STYLO — point d'entrée : chaque image est une fonction pure du temps (renderAt(t)). */
import * as M from './moteur.js';
M.initialiserRendu();
await document.fonts.ready;
await Promise.all(['900 20px Mont', '800 20px Mont', '600 20px Mont'].map(f => document.fonts.load(f)));
const { creerFilm, majFilm } = await import('./film.js');
const { majUI } = await import('./ui.js');
creerFilm();
window.DUREE = M.DUREE;
window.renderAt = t => { t = Math.min(Math.max(t, 0), M.DUREE - 1e-4); majFilm(t); majUI(t); M.rendre(); return true; };
if (M.Q.get('play')) { const t0 = performance.now(); const b = () => { window.renderAt(((performance.now() - t0) / 1000) % M.DUREE); requestAnimationFrame(b); }; b(); }
else window.renderAt(parseFloat(M.Q.get('t') || '0'));
window.READY = true;
