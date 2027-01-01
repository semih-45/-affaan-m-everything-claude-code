/* Scène « burgers » (temps 4 à 20) : un seul vol de drone à travers les 4 burgers des affiches.
   4 temps par burger : 0 gros plan qui défile sur la matière · 1 recul, le burger entier et son nom · 2 ouverture étage par étage, ingrédients · 3 la caméra passe au travers. */
import * as M from '../moteur.js';
import { creerProduit, OPT, avantRendu } from '../photo3d.js';
import { creerGrains, majGrains, creerTitre, creerFond, creerLegende } from '../objets.js';
import { creerTacosUn, poserTacos, D0 } from './tacos.js';
const { THREE, tb, kt, E, mix, p, clamp, cle, bruit } = M;
const L = 10;                                   // distance entre deux burgers
const PHI = .05;                                // on garde l'angle de la photo d'origine (c'est là qu'elle est la plus réaliste)
/* ferme : décalage de chaque étage quand le burger se referme ; haut : étages qui montent au passage de la caméra ; passe : hauteur du passage ;
   macro : trajet du gros plan [x0, y0, x1, y1] ; legendes : [étage, côté, x, y, longueur, dy, texte] (x, y en rayons, depuis le centre de l'étage) */
export const MISE = {
  'le-big-states': { ferme: { pain_haut: -.06, steak1: 0, steak2: .05, bacon: .15, ring1: .33, ring2: .33, pain_bas: .52 }, haut: ['pain_haut', 'steak1', 'steak2', 'bacon'], passe: -.45, recul: 10.2,
    macro: [-.30, -.88, .12, .40], titre: [['LE BIG', .036, .713], ['STATES', .084, .81]],
    legendes: [['steak1', 1, .80, .10, 74, -58, 'CHEDDAR'], ['steak2', -1, -.84, -.02, 70, -34, 'DOUBLE<br>STEAK'], ['bacon', 1, .94, -.02, 58, 46, 'BACON<br>DE BŒUF'], ['ring1', -1, -.50, -.06, 84, 52, 'OIGNON<br>RINGS']] },
  'le-spicy': { ferme: { pain_haut: -.40, sauce: -.30, jal1: -.22, jal2: -.24, jal3: -.20, jal4: -.24, jal5: -.22, bacon: -.05, steak1: 0, steak2: .05, pain_bas: .14 }, haut: ['pain_haut', 'sauce', 'jal2', 'jal4', 'jal5', 'jal1', 'jal3'], passe: -.06, recul: 10.3,
    macro: [.30, -.92, -.15, .24], titre: [['LE', .036, .705], ['SPICY', .098, .82]], libres: ['jal1', 'jal2', 'jal3', 'jal4', 'jal5'],
    legendes: [['sauce', 1, .78, -.02, 70, -46, 'SAUCE<br>BIGGY'], ['jal1', -1, -.14, .02, 92, -40, 'JALAPEÑOS'], ['bacon', 1, .92, .04, 56, 30, 'BACON<br>DE BŒUF'], ['steak1', -1, -.86, -.06, 62, 44, 'DOUBLE<br>STEAK<br>CHEDDAR']] },
  'le-montagnard': { ferme: { pain_haut: -.18, sauce: -.09, galette: 0, steak1: .04, steak2: .08, pain_bas: .12 }, haut: ['pain_haut', 'sauce', 'galette'], passe: -.17, recul: 10.0,
    macro: [-.25, -.80, .10, .34], titre: [['LE', .036, .715], ['MONTAGNARD', .08, .81]],
    legendes: [['sauce', -1, -.84, -.02, 62, -44, 'SAUCE<br>BIGGY'], ['galette', 1, .88, .02, 56, -30, 'GALETTE<br>DE POMMES<br>DE TERRE'], ['steak1', -1, -.86, -.08, 60, 44, 'DOUBLE<br>STEAK<br>CHEDDAR']] },
  'le-mac-10': { ferme: { pain_haut: -.44, sauce: -.32, goutte1: -.3, goutte2: -.3, poulet: -.16, steak1: 0, steak2: .05, pain_bas: .24 }, haut: ['pain_haut', 'sauce', 'goutte1', 'goutte2', 'poulet'], passe: -.05, recul: 10.3,
    macro: [.28, -.88, -.12, .32], titre: [['LE', .036, .71], ['MAC-10', .092, .815]], libres: ['goutte1', 'goutte2'],
    legendes: [['sauce', -1, -.72, .04, 66, -44, 'SAUCE<br>FUMÉE'], ['poulet', 1, .86, .06, 56, -34, 'TRANCHE<br>DE POULET<br>FUMÉE'], ['steak1', -1, -.86, -.06, 60, 40, 'DOUBLE<br>STEAK'], ['steak1', 1, .80, .0, 64, 44, 'FROMAGE<br>FONDU']] },
};
const AMB = {                                   // ambiance de chaque burger : particules et lumière
  'le-big-states': { lum: .74, teinte: [1, .62, .2] }, 'le-spicy': { lum: .7, teinte: [1, .3, .06] }, 'le-montagnard': { lum: .72, teinte: [.55, .8, 1] }, 'le-mac-10': { lum: .66, teinte: [1, .75, .45] },
};
export function creerBurgers() {
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(34, M.ASP, .03, 400), B = [], fonds = [], grains = [];
  const s = { id: 'burgers', t0: tb(4), t1: tb(20), scene, camera: cam };
  const ui = s.dom = M.h('div', 'calque', document.getElementById('ui')); let taco;
  s.init = async () => {
    const atlas = await M.tex('assets/miettes/atlas.webp');
    for (const [i, b] of M.CFG.burgers.entries()) {
      if (M.Q.get('burger') && M.Q.get('burger') !== b.id) { B.push(null); continue; }
      const q = await creerProduit(b.id), z = -i * L, a = AMB[b.id]; q.mise = MISE[b.id]; q.amb = a; q.zc = z; q.g.position.z = z; scene.add(q.g);
      const r = M.rng(11 + i * 7); q.L.forEach((m, j) => { Object.assign(m.userData, { i: j, rx: r() * 2 - 1, ry: r() * 2 - 1, rz: r() * 2 - 1 }); m.scale.z = .62; m.renderOrder = 100 - j - i * 12; });
      q.titre = creerTitre(q.mise.titre); scene.add(q.titre); q.leg = q.mise.legendes.map(l => ({ l, o: creerLegende(ui, l[6], l[1]) }));
      const f = creerFond(await M.tex(`assets/fonds/${b.fond}.jpg`), -20 + i); scene.add(f); fonds[i] = f;
      // disques de lumière flous, miettes et étincelles autour du burger
      const zone = (x, y, z0, z1) => ({ lo: [-x, -y, z + z0], hi: [x, y, z + z1] }), id = b.id;
      const G = [creerGrains({ n: 24, graine: 5 + i, ...zone(5, 5, -7, -2), taille: [.02, .06], couleurs: [a.teinte], force: [.4, 1.3], vitesse: [0, .15, 0] }),
        creerGrains({ n: id === 'le-montagnard' ? 30 : 20, graine: 31 + i, ...zone(2.6, 3.2, -1.5, 6), taille: [.045, .11], miettes: atlas, cases: [0, 12], vitesse: [0, -.25, 0], alea: .12, tourne: 1.6 }),
        id === 'le-montagnard' ? creerGrains({ n: 170, graine: 71, ...zone(3, 3.6, -3, 7), taille: [.008, .028], couleurs: [[.85, .93, 1]], force: [.7, 1.5], vitesse: [.35, -1.1, .1], alea: .25, dur: 1.2, onde: .22 })
        : id === 'le-spicy' ? creerGrains({ n: 110, graine: 72, ...zone(3, 3.6, -3, 7), taille: [.006, .02], couleurs: [[1, .42, .08], [1, .25, .04], [1, .7, .25]], force: [3, 14], vitesse: [.1, 1.3, 0], alea: .4, dur: 1.5, onde: .2 })
        : creerGrains({ n: 40, graine: 73 + i, ...zone(3, 3.5, -3, 7), taille: [.006, .016], couleurs: [[1, .78, .4], [1, .55, .15]], force: [2, 7], vitesse: [0, .5, 0], alea: .25, dur: 1.4 })];
      if (id === 'le-mac-10') G.push(creerGrains({ n: 12, graine: 91, ...zone(1.7, 1.8, -.6, 3), taille: [.03, .075], miettes: atlas, cases: [12, 15], vitesse: [0, -.4, 0], alea: .12, tourne: .8 }));
      G.forEach((m, n) => { m.renderOrder = n ? 119 + n : -5; }); G.forEach(m => { scene.add(m); grains.push(m); }); q.grains = G; B.push(q);
    }
    // le premier tacos, au bout du vol : la scène suivante reprend exactement ce cadrage
    if (!M.Q.get('burger')) { taco = await creerTacosUn(scene, 0, { z0: -4 * L, ordre: 30 }); taco.fond = creerFond(await M.tex(`assets/fonds/${taco.fondNom}.jpg`), -16); scene.add(taco.fond); }
  };
  s.avantRendu = avantRendu;
  const phase = t => ((kt(t) % 4) + 4) % 4;
  s.sous = t => { const u = phase(t); return u > 3.78 ? 26 : u > 3.5 ? 12 : u > 3.05 ? 9 : u < .12 ? 5 : u > 2.66 ? 4 : u > .78 && u < 1.25 ? 4 : u < .78 ? 2 : 1; };
  s.obtu = t => { const u = phase(t); return 1 - .55 * p(u, .06, .2) * (1 - p(u, .66, .84)); };       // gros plans : pose plus courte, la matière reste nette
  s.demi = t => { const u = phase(t); return u < .96 || u > 2.78; };               // gros plans : la photo est agrandie 2 fois, le calcul en 1080p garde tout son détail (gagne 4 fois en temps)
  const etat = t => { const k = kt(t), i = clamp(Math.floor((k - 4) / 4), 0, 3); return { k, i, u: k - 4 - 4 * i, q: B[i] || B.find(x => x) }; };
    const poser = t => {                          // caméra à l'instant t
    const { u, i, q } = etat(t), m = q.mise, sg = i % 2 ? -1 : 1, R = m.recul, der = i === 3, suiv = der ? taco ? taco.mise.macro : [0, 0] : (B[i + 1] || q).mise.macro, arr = der ? D0 : 4;   // après le passage, on arrive en gros plan (distance arr) sur le produit suivant
    const d = cle(u, [[0, 4.0], [.8, 4.25], [1.0, R * .9], [1.25, R], [2, R - .25], [2.66, R - .15], [2.96, 4.5], [3.40, 1.7], [3.54, .1], [3.72, -3.2], [4, -(L - arr)]]);
    const x = cle(u, [[0, m.macro[0]], [.8, m.macro[2]], [1.05, 0], [3.42, 0], [4, suiv[0]]]), y = cle(u, [[0, m.macro[1]], [.8, m.macro[3]], [1.05, .02], [2.66, .02], [3.0, m.passe], [3.5, m.passe], [4, suiv[1]]]);
    const a = sg * cle(u, [[0, .16], [.8, .02], [1.05, -.30], [2, -.04], [2.68, .2], [3.05, .10], [3.5, 0], [4, der ? -.14 : -.16]]), el = cle(u, [[0, .02], [.8, .05], [1.1, .06], [2.68, .03], [3.05, 0], [4, der ? 0 : .02]]);
    cam.fov = cle(u, [[0, 36], [.8, 36], [1.05, 34], [2.68, 34], [2.96, 54], [3.5, 58], [3.75, 64], [4, 36]]); cam.userData.dy = cle(u, [[0, 0], [.75, 0], [1.05, .22], [2.68, .22], [2.98, 0]]);
    const tr = .012; cam.rotation.order = 'YXZ'; cam.rotation.set(-el + bruit(t * .9, 1) * tr, a + bruit(t * .8, 2) * tr, sg * cle(u, [[0, -.10], [.8, -.03], [1.1, .035], [2.68, -.03], [3.0, .10], [3.45, -.06], [3.7, .05], [4, der ? .12 : .10]]));
    const w = E.io2(p(u, 3.44, 3.58)), dn = d + L;     // on tourne d'abord autour de ce burger, puis autour du suivant
    cam.position.set(x + Math.sin(a) * mix(d, dn, w) * Math.cos(el), y + Math.sin(el) * Math.max(mix(d, dn, w), 0), mix(q.zc + Math.cos(a) * d, q.zc - L + Math.cos(a) * dn, w)); cam.updateProjectionMatrix();
    return { d, u, q, i, a, der };
  };
  const V = new THREE.Vector3();
  s.update = t => {
    const actifs = []; B.forEach((b, j) => { if (!b) return; const v = kt(t) - 4 - 4 * j, la = v > -1.1 && v < 4.1; b.v = v; if (la) actifs.push(...b.grains); b.grains.forEach(g => { g.material.uniforms.alpha.value = la ? p(v, -1.1, -.4) : 0; }); });
    majGrains(actifs, cam, t, poser, M.pose(s, t) / s.sous(t)); const { d, u, q, i, a, der } = poser(t);
    const dedans = p(u, 2.75, 3.0) * (1 - p(u, 3.5, 3.66)); const suivant = E.io2(p(u, 3.08, 3.38)); OPT.foc.value = mix(Math.max(1.25, d - .5), d + L - .5, suivant); OPT.ouv.value = mix(210, 46, dedans); OPT.maxi.value = 40;
    B.forEach(b => {
      if (!b) return; const v = b.v, vis = v > -1.22 && v < 3.72; b.g.visible = vis; b.titre.visible = vis && v > .98 && v < 3.2; if (!vis) { b.leg.forEach(l => { l.o.e.style.opacity = 0; }); return; }
      const j = B.indexOf(b), t1 = tb(5 + 4 * j), t2 = tb(6 + 4 * j), ferm = E.in2(p(v, .72, .98)), ouv = v < .98 ? 1 - ferm : M.ressort(t, t1 + .03, 1.55, 5.2), grand = M.ressort(t, t2, 1.35, 5), trav = E.io2(p(v, 2.66, 3.12)), sort = E.in2(p(v, 3.28, 3.6)), n = b.L.length, H = b.mise.haut;
      b.L.forEach((m, c) => {
        const o = m.userData, f = b.mise.ferme[o.nom] ?? 0, up = H.includes(o.nom), rang = up ? H.length - 1 - H.indexOf(o.nom) : c - H.length, sens = up ? 1 : -1;
        m.position.set(o.base.x, o.base.y + f * (1 - ouv) + sens * (.05 + rang * .055) * grand + sens * trav * (.40 + rang * .34) + sens * sort * .5, 0); m.rotation.order = 'YXZ';
        m.scale.z = mix(mix(.62, .34, trav), .10, p(v, 3.05, 3.4)); if (b.mise.libres && b.mise.libres.includes(o.nom)) { const e = grand * .16 + trav * .55; m.position.x += o.base.x * e; m.position.z += o.rz * .5 * grand; m.position.y += o.ry * .10 * grand; }
        const fl = Math.sin(t * 1.7 + c * 1.3) * .012; m.position.y += fl * ouv; m.rotation.set(-PHI + o.rx * .05 * grand - sens * trav * .10, o.ry * .10 * grand + Math.sin(t * 1.1 + c) * .015, o.rz * .03 * ouv + o.rz * .05 * grand);
        const U = m.material.uniforms; U.bords.value = p(v, 2.9, 3.1); U.alpha.value = p(v, -1.2, -.95); U.expo.value = mix(.55, 1.02, p(v, -1, -.45)); U.lum.value.set(mix(-5, 5, p(v, 0, 3)), 3, b.zc + 5); U.lumC.value.set(...b.amb.teinte).lerp(V.set(1, 1, 1), .55); U.lumF.value = .14;
      });
      // nom du burger : les lettres arrivent de l'avant sur le temps 1, repartent vers la caméra au passage
      if (b.titre.visible) b.titre.userData.placer(cam, nL => { const t0 = t1 + nL * .021, z = M.ressort(t, t0, 2.5, 9), w = E.in3(p(v, 2.66 + nL * .010, 2.98 + nL * .010)); return { a: clamp((t - t0) / .05) * (1 - p(w, .25, .8)), z: (1 - z) * 2.6 + w * 5, rz: (1 - z) * (nL % 2 ? .5 : -.5), ry: (1 - z) * .9 + w * (nL % 2 ? .8 : -.8), dy: w * .5 }; });
      b.leg.forEach(({ l, o }, c) => { const m = b.par[l[0]], k = p(v, 1.3 + c * .10, 1.72 + c * .10), f = 1 - p(v, 2.64 + c * .015, 2.75 + c * .015); if (k <= 0 || f <= 0) { o.e.style.opacity = 0; return; }
        V.set(l[2], l[3], .42).applyMatrix4(m.matrixWorld.compose(m.position, m.quaternion, m.scale).premultiply(b.g.matrixWorld)); V.project(cam); o.maj((V.x + 1) * 540, (1 - V.y - cam.userData.dy) * 960, k, l[4], l[5]); o.e.style.opacity = Math.min(o.e.style.opacity, f); });
    });
    fonds.forEach((f, j) => { if (!f) return; const seul = !B[j + 1] && j === i; const vis = j === i ? 1 : j === i + 1 ? p(u, 3.2, 3.56) : 0; f.visible = vis > 0; f.userData.placer(cam, { a: vis, lum: q.amb.lum * mix(1, .8, p(u, .7, 1)), dx: a * .30, dy: (q.mise.macro[1] - cam.position.y) * .018, zoom: 1.12 + (seul || j === i ? .3 * E.in2(p(u, 2.7, 3.7)) : .25 * (1 - E.out2(p(u, 3.4, 4)))) }); });
    if (taco) { const v = kt(t) - 20, vis = v > -.95; taco.g.visible = vis; if (vis) poserTacos(taco, v, t, { libre: false }); taco.fond.userData.placer(cam, { a: der ? p(u, 3.2, 3.56) : 0, lum: .78, dx: a * .30, dy: -cam.position.y * .02, zoom: 1.12 + .25 * (1 - E.out2(p(u, 3.4, 4))) }); }
    return { zoom: .28 * E.in2(p(u, 2.72, 2.95)) * (1 - p(u, 2.98, 3.12)) + .42 * E.in2(p(u, 3.36, 3.6)) * (1 - p(u, 3.62, 3.9)) + .16 * (1 - p(u, 0, .18)) + .22 * p(u, .8, .95) * (1 - p(u, 1.0, 1.2)), bloom: .22, rayon: .6, seuil: 1.0, vign: .55, grain: .03, ca: .0007, contraste: 1.05, sat: 1.05 };
  };
  return s;
}
