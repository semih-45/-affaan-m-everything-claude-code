/* BURTOS DRONE — assemblage des scènes et point d'entrée du rendu */
import * as M from './moteur.js';
import { chargerLettres } from './lettrage.js';
import { OPT } from './photo3d.js';
import { creerOuverture } from './scenes/ouverture.js';
import { creerBurgers } from './scenes/burgers.js';
import { creerTacos } from './scenes/tacos.js';
import { creerFinal } from './scenes/final.js';

M.initialiserRendu();
await Promise.all([chargerLettres(), ...['600 20px Raj', '700 20px Raj', '900 20px Mont', '800 20px Mont', '600 20px Mont'].map(f => document.fonts.load(f))]);
const toutes = { ouverture: creerOuverture, burgers: creerBurgers, tacos: creerTacos, final: creerFinal };
const choix = M.Q.get('scenes') ? M.Q.get('scenes').split(',') : Object.keys(toutes);
for (const n of choix) { const s = toutes[n](); await s.init(); M.ajouter(s); }
window.DUREE = M.DUREE; window.renderAt = t => { M.rendre(t); return true; };
window.atelier = { M, OPT };                       // pour les essais depuis la console
window.READY = true;
