/* BURTOS 3D — assemblage des scènes et point d'entrée du rendu */
import * as M from './moteur.js';
import { creerEspace } from './scenes/espace.js';
import { creerVille } from './scenes/ville.js';
import { creerInterface } from './scenes/interface.js';
import { creerTelephone } from './scenes/telephone.js';
import { creerCarte } from './scenes/carte.js';

const etat = document.getElementById('scene');
M.css(etat, { width: M.W + 'px', height: M.H + 'px' });
M.initialiserRendu();
await document.fonts.ready;
await Promise.all(['900 20px Mont', 'italic 900 20px Mont', '800 20px Mont', '600 20px Mont', '700 20px Raj', '600 20px Raj', '400 20px Inter', '500 20px Inter', '600 20px Inter', '700 20px Inter'].map(f => document.fonts.load(f)));

const liste = [creerEspace('intro'), creerVille(), creerInterface(), creerTelephone(), creerCarte(), creerEspace('final')];
for (const s of liste) { await s.init(); M.ajouter(s); }
window.DUREE = M.DUREE; window.SCENES = M.scenes;
window.renderAt = t => { M.rendre(t); return true; };
if (M.Q.get('play')) {
  const t0 = performance.now(); const boucle = () => { M.rendre(((performance.now() - t0) / 1000) % M.DUREE); requestAnimationFrame(boucle); }; boucle();
} else M.rendre(parseFloat(M.Q.get('t') || '0'));
window.READY = true;
