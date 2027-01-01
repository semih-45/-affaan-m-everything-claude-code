/* Scène « tacos » (temps 20 à 36) : la caméra enchaîne les 4 tacos des affiches, 4 temps chacun.
   0 gros plan qui glisse sur la garniture · 1 le tacos entier et son nom · 2 les morceaux jaillissent, avec leurs noms · 3 la caméra plonge dedans vers le tacos suivant. */
import * as M from '../moteur.js';
import { creerProduit, OPT, avantRendu } from '../photo3d.js';
import { creerGrains, majGrains, creerTitre, creerFond, creerLegende, creerLogo3D } from '../objets.js';
const { THREE, tb, kt, E, mix, p, clamp, cle, bruit } = M;
const L = 10, N = 4, K0 = 20;                    // écart entre deux tacos, temps par tacos, premier temps
export const D0 = 2.75, DLOGO = 5.7;             // distance de la caméra au début de chaque gros plan, et devant le logo à la fin
/* roule : inclinaison du tacos ; bouche : point où la caméra plonge ; macro : trajet du gros plan [x0, y0, x1, y1] ;
   vol : place de chaque morceau une fois sorti [x, y (pixels de l'image 1080 × 1920), profondeur, rotation] ;
   legendes : [morceau, côté du texte, place du point sur le tacos (rien pour un morceau : le point se pose dessus, du côté du texte), x, y du texte (pixels), texte] */
export const MISE = {
  'poulet-merguez': { roule: -.20, bouche: [-.42, -.02], macro: [-.70, -.18, .18, .02], titre: [['TACOS', .030, .655], ['POULET', .066, .735], ['MERGUEZ', .066, .825]],
    vol: { pou3: [185, 205, 2.4, -.35], merg2: [625, 225, 2.4, -.25], merg1: [385, 415, 2.6, .35], fr2: [965, 372, 2.0, .35], fr5: [690, 455, 2.2, -.4], fr3: [115, 470, 2.0, .5], merg3: [955, 1310, 3.0, .4], pou4: [75, 1735, 3.8, .5], fr1: [1010, 1745, 3.5, -.5], pou2: [95, 1275, 2.9, .5], fr7: [885, 58, 1.0, .7] },
    legendes: [['pou3', 1, 0, 322, 150, 'POULET<br>CURRY'], ['merg2', 1, 0, 775, 162, 'RONDELLES<br>DE MERGUEZ'], ['fr5', 1, 0, 830, 520, 'FRITES'], ['tacos', -1, [-.50, -.38], 250, 1165, 'SAUCE<br>SAMOURAÏ'], ['tacos', 1, [.12, -.32], 690, 1185, 'SAUCE<br>FROMAGÈRE']] },
  'steak-poulet': { roule: -.20, bouche: [-.30, .0], macro: [.25, -.24, -.55, .10], titre: [['TACOS', .030, .655], ['VIANDE HACHÉE', .066, .735], ['POULET CURRY', .066, .815]],
    vol: { viande: [300, 325, 1.3, .16], pou3: [850, 250, 2.2, -.3], pou1: [655, 465, 1.8, .4], fr5: [985, 575, 2.2, .5], fr2: [600, 62, 1.2, -.7], fr1: [85, 570, 2.0, .6], pou2: [65, 1735, 3.8, .5], pou5: [995, 1290, 3.1, -.5], fr3: [1010, 1765, 3.5, .7] },
    legendes: [['viande', 1, 0, 545, 168, 'VIANDE<br>HACHÉE'], ['pou3', 0, 0, 890, 378, 'POULET<br>CURRY'], ['fr5', -1, 0, 858, 566, 'FRITES'], ['tacos', -1, [-.50, -.36], 240, 1165, 'SAUCE<br>BIGGY'], ['tacos', 1, [.14, -.32], 690, 1180, 'SAUCE<br>FROMAGÈRE']] },
  'cordon-bleu-tenders': { roule: -.16, bouche: [-.30, -.05], macro: [-.55, .16, .12, -.22], titre: [['TACOS', .030, .655], ['CORDON-BLEU', .066, .735], ['TENDERS', .066, .82]],
    vol: { cordon: [430, 335, .9, .05], ten1: [880, 415, 2.1, -.25], fr3: [95, 150, 2.0, .5], fr1: [95, 560, 2.2, .7], fr2: [1010, 205, 1.6, -.6], ten2: [70, 1735, 3.6, .5], fr4: [1000, 1300, 3.2, -.6], fr5: [1005, 1770, 3.6, .7] },
    legendes: [['cordon', 1, 0, 745, 159, 'CORDON-<br>BLEU'], ['ten1', 0, 0, 930, 556, 'TENDERS'], ['fr3', 1, 0, 195, 126, 'FRITES'], ['tacos', -1, [-.56, -.42], 240, 1170, 'SAUCE<br>BIGGY'], ['tacos', 1, [.14, -.36], 690, 1185, 'SAUCE<br>FROMAGÈRE']] },
  'steak-tenders': { roule: -.18, bouche: [-.28, .02], macro: [.20, -.22, -.50, .12], titre: [['TACOS', .030, .655], ['VIANDE', .070, .735], ['TENDERS', .070, .83]],
    vol: { viande: [245, 330, 1.8, .2], ten1: [785, 325, 2.0, -.3], ten2: [535, 455, 2.3, .35], fr6: [985, 560, 2.2, .5], fr3: [665, 100, 1.3, -.7], fr2: [80, 590, 2.1, .6], fr4: [70, 1740, 3.8, .5], fr5: [1000, 1300, 3.2, -.6], fr8: [1005, 1770, 3.6, .7] },
    legendes: [['viande', 1, 0, 395, 146, 'VIANDE<br>HACHÉE'], ['ten1', 1, 0, 862, 140, 'TENDERS'], ['fr6', -1, 0, 850, 590, 'FRITES'], ['tacos', -1, [-.56, -.38], 240, 1165, 'SAUCE<br>BIGGY'], ['tacos', 1, [.18, -.34], 690, 1185, 'SAUCE<br>FROMAGÈRE']] },
};
const AMB = { rose: [1, .55, .75], bleu: [.5, .75, 1], violet: [.8, .6, 1], jaune: [1, .72, .25] }, V = new THREE.Vector3(), V2 = new THREE.Vector3(), T1 = new THREE.Matrix4();

/* un tacos : la photo entière, toujours pleine comme sur l'affiche, et les morceaux qui en jaillissent */
export async function creerTacosUn(scene, i, { z0 = 0, ordre = 91 } = {}) {
  const b = M.CFG.tacos[i], q = await creerProduit(b.id), r = M.rng(41 + i * 9); q.i = i; q.mise = MISE[b.id]; q.teinte = AMB[b.fond]; q.zc = z0 - i * L; q.fondNom = b.fond; q.g.position.z = q.zc; scene.add(q.g);
  q.base = q.par.tacos; q.morceaux = q.L.filter(m => m !== q.base); q.base.renderOrder = ordre; q.base.scale.z = .7;
  q.morceaux.forEach((m, j) => { const v = q.mise.vol[m.userData.nom] || [540, 300, 1, .3]; Object.assign(m.userData, { vol: v, i: j, rx: r() * 2 - 1, ry: r() * 2 - 1, d: r() * .05, but: new THREE.Vector3() }); m.scale.z = .7; m.renderOrder = ordre + 1 + Math.round(v[2] * 9); });
  return q;
}
/* pose d'un tacos (v : temps depuis son arrivée) — sert aussi à la fin de la scène des burgers, pour enchaîner sans coupure */
export function poserTacos(b, v, t, { libre = true } = {}) {
  const j = b.i, t1 = tb(K0 + N * j + 1), t2 = tb(K0 + N * j + 2), jet = M.ressort(t, t2 - .03, 1.5, 5.4), fin = E.in2(p(v, 2.98, 3.52)), pose = M.ressort(t, t1 - .05, 1.5, 5.5), sgn = j % 2 ? -1 : 1, rz = mix(0, b.mise.roule, E.io2(p(v, .70, 1.10)));
  const elan = Math.sin(Math.PI * p(v, 1.72, 2.02)) * (v < 2.02 ? 1 : 0);                              // il se tasse juste avant d'éclater
  b.g.rotation.order = 'ZYX'; b.g.rotation.set(.03 + Math.sin(t * 1.1 + j) * .02, Math.sin(t * .9 + j) * .05 + sgn * .10 * (1 - pose) * p(v, .6, 1), rz + Math.sin(t * 1.3 + j) * .015 + fin * .06); b.g.position.set(0, Math.sin(t * 1.5 + j) * .015 - .06 * jet * (1 - fin), b.zc); b.g.scale.set(1 + .035 * elan, 1 - .05 * elan, 1).multiplyScalar(1 + .05 * M.impulsion(t, t2, 9));
  const ouvert = libre && t > t2 - .035; b.base.position.copy(b.base.userData.base);
  b.morceaux.forEach(m => { const o = m.userData, e = ouvert ? clamp(M.ressort(t, t2 - .03 + o.d, 1.2, 7.6), 0, 1.25) : 0, w = fin, arc = Math.sin(Math.PI * clamp(e)) * .14; m.userData.cache = !ouvert || e <= .002;
    m.position.set(mix(o.base.x, o.but.x, e) + o.but.x * w * 1.1, mix(o.base.y, o.but.y, e) + arc + o.but.y * w * 1.1, mix(0, o.but.z, e) + w * 2.4);
    m.rotation.order = 'ZYX'; m.rotation.set(o.rx * .30 * e + Math.sin(t * 1.5 + o.i) * .05 * e, o.ry * .34 * e + Math.sin(t * 1.3 + o.i * 2) * .06 * e, o.vol[3] * e * .8 - rz * e + o.vol[3] * w * 1.1 + Math.sin(t * 1.2 + o.i) * .04 * e); });
  b.L.forEach(m => { const U = m.material.uniforms; U.alpha.value = p(v, -.95, -.7); U.expo.value = mix(.5, 1.03, p(v, -.85, -.2)); U.lum.value.set(mix(-5, 5, p(v, 0, 3)), 3, b.zc + 5); U.lumC.value.set(...b.teinte).lerp(V.set(1, 1, 1), .6); U.lumF.value = .13; });
  b.g.updateMatrixWorld(true);
}
/* pose de la caméra au début du gros plan du tacos i (reprise telle quelle à la fin de la scène précédente) */
export const DEPART = i => { const m = MISE[M.CFG.tacos[i].id].macro, sg = i % 2 ? -1 : 1; return { x: m[0], y: m[1], d: D0, a: sg * .14, el: 0, rz: sg * -.12, fov: 36 }; };

export function creerTacos() {
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(34, M.ASP, .03, 400), B = [], nb = M.CFG.tacos.length; cam.rotation.order = 'YXZ'; let logo;
  const s = { id: 'tacos', t0: tb(K0), t1: tb(K0 + N * nb), scene, camera: cam }, ui = s.dom = M.h('div', 'calque', document.getElementById('ui'));
  s.init = async () => {
    const atlas = await M.tex('assets/miettes/atlas.webp');
    for (const [i, b] of M.CFG.tacos.entries()) {
      if (M.Q.get('taco') && M.Q.get('taco') !== b.id) { B.push(null); continue; }              // essai d'un seul tacos
      const q = await creerTacosUn(scene, i), z = q.zc, a = q.teinte; B.push(q);
      q.titre = creerTitre(q.mise.titre); scene.add(q.titre); q.leg = q.mise.legendes.map(l => ({ l, o: creerLegende(ui, l[5], l[1]) })); q.fond = creerFond(await M.tex(`assets/fonds/${b.fond}.jpg`), -20 + i); scene.add(q.fond);
      const zone = (x, y, z0, z1) => ({ lo: [-x, -y, z + z0], hi: [x, y, z + z1] });
      q.grains = [creerGrains({ n: 22, graine: 205 + i, ...zone(4, 4.4, -7, -2), taille: [.02, .06], couleurs: [a], force: [.4, 1.2], vitesse: [0, .15, 0] }), creerGrains({ n: 22, graine: 231 + i, ...zone(1.8, 2.4, -1.5, 4.5), taille: [.03, .075], miettes: atlas, cases: [0, 12], vitesse: [0, -.3, 0], alea: .14, tourne: 1.8 }),
        creerGrains({ n: 60, graine: 273 + i, ...zone(2.2, 2.8, -3, 5), taille: [.005, .014], couleurs: [[1, .78, .4], a], force: [2, 8], vitesse: [0, .7, 0], alea: .3, dur: 1.4 }),
        creerGrains({ n: 60, graine: 311 + i, lo: [q.mise.bouche[0], q.mise.bouche[1] + .1, z + .3], hi: [0, 0, 0], taille: [.012, .05], miettes: atlas, cases: [0, 15], vitesse: [0, 1.6, 1.4], alea: 3.4, tourne: 5, boum: tb(K0 + N * i + 2) - .02, amorti: 2.6, chute: 2.2 })];
      q.grains.forEach((m, n) => { m.renderOrder = n ? 129 + n : -5; scene.add(m); });
      // place des morceaux : du pixel voulu vers l'espace, avec la vraie caméra au milieu de l'éclatement
      const tv = tb(K0 + N * i + 2.5); poserTacos(q, 2.5, tv); poser(tv); cam.updateMatrixWorld(); T1.copy(q.g.matrixWorld).invert();
      q.morceaux.forEach(m => { const [X, Y, zz] = m.userData.vol; V.set(X / 540 - 1, 1 - Y / 960 - cam.userData.dy, .5).unproject(cam).sub(cam.position); m.userData.but.copy(cam.position).addScaledVector(V, (z + zz - cam.position.z) / V.z).applyMatrix4(T1); });
    }
    logo = await creerLogo3D(); logo.g.position.z = -nb * L; scene.add(logo.g);
  };
  s.avantRendu = avantRendu;
  const phase = t => (((kt(t) - K0) % N) + N) % N;
  s.sous = t => { const u = phase(t); return u > 3.5 ? 14 : u > 3.3 ? 28 : u > 3.2 ? 12 : u < .12 ? 5 : u > 2.94 || (u > .76 && u < 1.16) ? 4 : u > 1.94 && u < 2.26 ? 5 : u < .78 ? 2 : 1; };
  s.obtu = t => { const u = phase(t); return 1 - .55 * p(u, .06, .2) * (1 - p(u, .66, .84)); };       // gros plans : pose plus courte, la matière reste nette
  s.demi = t => { const u = phase(t); return u > 3.14; };                          // plongée d'un tacos à l'autre : calcul en 1080p, invisible dans la vitesse
  const etat = t => { const k = kt(t), i = clamp(Math.floor((k - K0) / N), 0, nb - 1); return { i, u: k - K0 - N * i, q: B[i] || B.find(x => x) }; };
  const poser = t => {
    const { u, i, q } = etat(t), m = q.mise, sg = i % 2 ? -1 : 1, der = i === nb - 1, sv = der ? [0, 0] : (MISE[M.CFG.tacos[i + 1].id]).macro, arr = der ? DLOGO : D0, [bx, by] = m.bouche;
    const d = cle(u, [[0, D0], [.78, D0 + .25], [1.0, 6.25], [1.24, 6.9], [2, 6.6], [2.96, 6.45], [3.22, 4.6], [3.44, 1.4], [3.55, .1], [3.74, -3.1], [4, -(L - arr)]]);
    const x = cle(u, [[0, m.macro[0]], [.78, m.macro[2]], [1.06, 0], [2.95, 0], [3.3, bx], [3.56, bx], [4, sv[0]]]), y = cle(u, [[0, m.macro[1]], [.78, m.macro[3]], [1.06, -.02], [2.95, .05], [3.3, by], [3.56, by], [4, sv[1]]]);
    const a = sg * cle(u, [[0, .14], [.78, 0], [1.1, -.24], [2, .02], [2.96, .12], [3.5, 0], [4, der ? 0 : -.14]]), el = cle(u, [[0, 0], [1.06, .05], [2.9, .03], [3.4, 0]]);
    cam.fov = cle(u, [[0, 36], [.78, 36], [1.02, 34], [2.95, 34], [3.25, 50], [3.56, 62], [4, 36]]); cam.userData.dy = cle(u, [[0, 0], [.74, 0], [1.08, .24], [1.95, .24], [2.3, .17], [2.95, .17], [3.25, 0]]);
    cam.rotation.set(-el + bruit(t * .9, 11) * .012, a + bruit(t * .8, 12) * .012, sg * cle(u, [[0, -.12], [.78, -.02], [1.1, .04], [2.9, -.03], [3.3, .12], [3.6, -.06], [4, der ? 0 : .12]])); const w = E.io2(p(u, 3.44, 3.58)), dn = d + L; cam.position.set(x + Math.sin(a) * mix(d, dn, w) * Math.cos(el), y + Math.sin(el) * Math.max(mix(d, dn, w), 0), mix(q.zc + Math.cos(a) * d, q.zc - L + Math.cos(a) * dn, w)); cam.updateProjectionMatrix(); return { d, u, q, i, a, der };
  };
  s.update = t => {
    const actifs = []; B.forEach((b, j) => { if (!b) return; const v = kt(t) - K0 - N * j, la = v > -.9 && v < N + .1; b.v = v; if (la) actifs.push(...b.grains); b.grains.forEach((g, n) => { g.material.uniforms.alpha.value = !la ? 0 : n === 3 ? (v > 1.9 && v < 3.5 ? 1 : 0) : p(v, -.9, -.3); }); });
    majGrains(actifs, cam, t, poser, M.pose(s, t) / s.sous(t)); const { d, u, q, i, a, der } = poser(t);
    const dans = p(u, 3.02, 3.26) * (1 - p(u, 3.56, 3.7)), suiv = E.io2(p(u, 3.18, 3.46)); OPT.foc.value = mix(Math.max(1.1, d - .35), d + L - .35, suiv); OPT.ouv.value = mix(mix(mix(150, 200, p(u, .8, 1.15)), 62, p(u, 1.95, 2.12)), 46, dans); OPT.maxi.value = 40;
    B.forEach((b, j) => {
      if (!b) return; const v = b.v, vis = v > -.95 && v < 3.66; b.g.visible = vis; b.titre.visible = vis && v > .98 && v < 3.3; if (!vis) { b.leg.forEach(l => { l.o.e.style.opacity = 0; }); return; }
      poserTacos(b, v, t); const t1 = tb(K0 + N * j + 1);
      if (b.titre.visible) b.titre.userData.placer(cam, n => { const t0 = t1 + n * .016, z = M.ressort(t, t0, 2.5, 9), w = E.in3(p(v, 2.96 + n * .006, 3.22 + n * .006)); return { a: clamp((t - t0) / .05) * (1 - p(w, .25, .8)), z: (1 - z) * 2.6 + w * 5, rz: (1 - z) * (n % 2 ? .5 : -.5), ry: (1 - z) * .9 + w * (n % 2 ? .8 : -.8), dy: w * .5 }; });
      b.leg.forEach(({ l, o }, c) => { const m = b.par[l[0]], k = p(v, 2.06 + c * .05, 2.40 + c * .05), f = 1 - p(v, 2.98 + c * .01, 3.08 + c * .01); if (!m || k <= 0 || f <= 0) { o.e.style.opacity = 0; return; }
        const ecran = (x, y, z) => { V.set(x, y, z).applyMatrix4(m.matrixWorld).project(cam); return [(V.x + 1) * 540, (1 - V.y - cam.userData.dy) * 960]; }; let X, Y;
        if (l[2]) [X, Y] = ecran(l[2][0], l[2][1], .2);
        else {                                                                                                // point posé sur le morceau (vu comme une ellipse), dans la direction du texte
          const [cx, cy] = ecran(0, 0, 0), [ax, ay] = ecran(m.userData.larg / 2, 0, 0), [hx, hy] = ecran(0, m.userData.haut / 2, 0), A = Math.hypot(ax - cx, ay - cy), H = Math.hypot(hx - cx, hy - cy), dx = l[3] - cx, dy = l[4] - cy, D = Math.hypot(dx, dy), an = Math.atan2(dy, dx) - Math.atan2(ay - cy, ax - cx), R = A * H / Math.hypot(H * Math.cos(an), A * Math.sin(an));
          const g = Math.min(.66 * R, D * .7); X = cx + dx / D * g; Y = cy + dy / D * g;
        }
        o.maj(X, Y, k, l[1] ? Math.max(8, (l[3] - X) * l[1]) : l[3] - X, l[4] - Y); o.e.style.opacity = Math.min(o.e.style.opacity, f); });
    });
    B.forEach((b, j) => { if (!b) return; const vis = j === i ? 1 : j === i + 1 ? p(u, 3.42, 3.76) : 0; b.fond.visible = vis > 0; b.fond.userData.placer(cam, { a: vis, lum: mix(.78, .62, p(u, .78, 1.1)) * (j === i && der ? 1 - .55 * p(u, 3.5, 4) : 1), dx: a * .30, dy: -cam.position.y * .02, zoom: 1.12 + (j === i ? .28 * E.in2(p(u, 2.98, 3.7)) : 0) }); });
    logo.g.visible = der && u > 3.3; if (logo.g.visible) logo.poser(t, (1 - E.out2(p(u, 3.42, 4))) * -7.5, p(u, 3.45, 3.62));
    return { zoom: .30 * E.in2(p(u, 2.98, 3.2)) * (1 - p(u, 3.22, 3.34)) + .44 * E.in2(p(u, 3.38, 3.6)) * (1 - p(u, 3.64, 3.92)) + .16 * (1 - p(u, 0, .16)) + .24 * p(u, .76, .92) * (1 - p(u, .98, 1.16)), bloom: .22, rayon: .6, seuil: 1.0, vign: .55, grain: .03, ca: .0007, contraste: 1.05, sat: 1.05, flash: der ? .5 * E.in3(p(u, 3.9, 4)) : 0, flashCol: 0xffe2a0 };
  };
  return s;
}
