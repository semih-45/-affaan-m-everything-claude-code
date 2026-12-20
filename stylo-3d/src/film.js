/* Le film : caméra, mise en scène des personnages et des objets, image par image (fonction pure du temps). */
import * as M from './moteur.js';
import { THREE, p, E, clamp, mix, pop, cles, CFG } from './moteur.js';
import { vivant, cligne } from './personnage.js';
import { creerDecors, POS } from './decors.js';
import { creerStylo, Bulle, goutte, creerSablier, majSablier } from './objets.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const QMAIN = new THREE.Quaternion().setFromEuler(new THREE.Euler(Math.PI / 2, 0, 0));
const B = CFG.bulles;
let D, stylo1, stylo2, stylo3, stylo4, bullesV, bulleAmi, bulleQ, sueur, serviette, sablier, etincelles;

/* ---------- caméra : clés [t, [position, cible, fov]] ---------- */
const SEM_W = [3.95, 1.8, 2.35, .3, 1.66, -.2, 40], SEM_W2 = [3.7, 1.8, 2.05, .3, 1.7, -.2, 40], SEM_CU = [1.12, 1.88, .7, .2, 1.76, -.27, 28];
const DIN_W = [12.35, 2.45, 3.1, 9.95, 1.2, -.88, 42], DIN_AMI = [8.15, 1.58, .4, 10.75, 1.38, -.95, 33], DIN_VEN = [12.1, 1.78, .55, 9.2, 1.2, -.95, 36], DIN_Q = [12.2, 1.66, .8, 9.5, 1.42, -.9, 37];
const VIDE = [20, 1.25, 3.0, 20, 1.25, 0, 30], TYPO = [24, 1.62, 3.4, 24, 1.12, 0, 30], FIN = [30, 2.38, 7.45, 30, 2.38, 0, 30], FIN2 = [30, 2.38, 6.85, 30, 2.38, 0, 30];
const CAM = [
  [0, [-8.6, 1.3, 10.62, -8.5, 1.13, 9, 30]],
  [3.8, [-8.45, 1.3, 10.42, -8.5, 1.14, 9, 30], E.io2],
  [4.95, SEM_W, E.io3],
  [8.6, SEM_W2, E.io2],
  [9.35, SEM_W2],
  [10.7, SEM_CU, E.io3],
  [10.95, SEM_CU],
  [11.55, [5.3, 2.6, 6.2, 5.3, 1.3, -.8, 38], E.in2],
  [12.15, DIN_W, E.out2],
  [14.4, DIN_W, E.io2],
  [15.2, DIN_AMI, E.io3],
  [16.85, DIN_AMI, E.io2],
  [17.35, DIN_VEN, E.io3],
  [18.15, DIN_VEN],
  [18.6, DIN_Q, E.io3],
  [18.95, DIN_Q],
  [19.4, [16.5, 2.2, 5.5, 17.5, 1.3, -.3, 34], E.in2],
  [19.85, VIDE, E.out2],
  [25.85, VIDE],
  [26.35, TYPO, E.io3],
  [31.9, TYPO],
  [32.45, FIN, E.io3],
  [35, FIN2, E.io2],
];

/* ---------- utilitaires de placement ---------- */
function monde(o) { o.updateWorldMatrix(true, false); const pos = new THREE.Vector3(), q = new THREE.Quaternion(), s = new THREE.Vector3(); o.matrixWorld.decompose(pos, q, s); return { pos, q }; }
function poser(obj, { pos, q }, qLocal = null, s = 1) { obj.position.copy(pos); obj.quaternion.copy(q); if (qLocal) obj.quaternion.multiply(qLocal); obj.scale.setScalar(Math.max(1e-4, s)); obj.visible = s > 1e-3; }
function melange(A, Bt, k) { return { pos: A.pos.clone().lerp(Bt.pos, k), q: A.q.clone().slerp(Bt.q, k) }; }
const dansMain = (perso, cote = 'D') => { const a = monde(perso.bras[cote === 'D' ? 0 : 1].prise); a.q.multiply(QMAIN); return a; };
const SM = 1.35;   // échelle du stylo tenu en main
/* point du monde vu en (x, y) pixels par une caméra de référence, à la distance d */
function camRef(k) { const c = new THREE.PerspectiveCamera(k[6], M.ASP, .1, 100); c.position.set(k[0], k[1], k[2]); c.lookAt(k[3], k[4], k[5]); c.updateMatrixWorld(); return c; }
const CAM_REF_SEM = camRef(SEM_W2);
function depuisEcran(cam, x, y, d) {
  const n = V(x / M.W * 2 - 1, 1 - y / M.H * 2, .5).unproject(cam).sub(cam.position).normalize();
  const av = V(0, 0, -1).applyQuaternion(cam.quaternion);
  return cam.position.clone().addScaledVector(n, d / n.dot(av));
}
/* décale un point (centre d'une bulle de l×h m) pour que la bulle reste dans l'image */
function dansCadre(pos, l, hb, px, marge = 50) {
  const cam = M.camera, q = pos.clone().project(cam), av = V(0, 0, -1).applyQuaternion(cam.quaternion);
  const d = pos.clone().sub(cam.position).dot(av), ppm = M.H / (2 * d * Math.tan(cam.fov * Math.PI / 360));
  const echelle = px / (l * ppm);
  let x = (q.x + 1) / 2 * M.W, y = (1 - q.y) / 2 * M.H; const hw = px / 2, hh = hb * echelle * ppm / 2;
  const nx = Math.min(Math.max(x, hw + marge), M.W - hw - marge), ny = Math.min(Math.max(y, hh + marge + 40), 1300 - hh);
  return { pos: depuisEcran(cam, nx, ny, d), echelle };
}
/* angle (rad) pour qu'un personnage tourne la tête vers un point du monde */
function versPoint(perso, cible) {
  const r = monde(perso.root), d = cible.clone().sub(r.pos), ry = perso.root.rotation.y;
  const a = Math.atan2(d.x, d.z) - ry; return Math.atan2(Math.sin(a), Math.cos(a));
}
const parler = (t, t0, t1, f = 1) => (t < t0 || t > t1) ? 0 : f * clamp(.25 + .75 * Math.abs(Math.sin(t * 11.5)) * (.6 + .4 * Math.sin(t * 4.3 + 1)));

export function creerFilm() {
  D = creerDecors(M.scene);
  stylo1 = creerStylo(); stylo2 = creerStylo(); stylo3 = creerStylo(); stylo4 = creerStylo();
  M.scene.add(stylo1, stylo2, stylo3, stylo4);
  bullesV = B.vendeur.map(([l], i) => new Bulle(l, { queue: 1, graine: i + 1 }));
  bulleAmi = new Bulle(B.ami[0], { queue: -1, graine: 7 });
  bulleQ = new Bulle(['?'], { h: .3, queue: 1, graine: 8 });
  for (const b of [...bullesV, bulleAmi, bulleQ]) M.scene.add(b.g);
  sueur = goutte(); M.scene.add(sueur);
  serviette = M.mesh(M.boiteRonde(.22, .006, .22, .003), M.argile(0xffffff, { relief: 1.2, rep: 1 })); M.scene.add(serviette);
  sablier = creerSablier(); M.scene.add(sablier);
  // étincelles autour du stylo (scène 1)
  const c = document.createElement('canvas'); c.width = c.height = 128; const g = c.getContext('2d');
  g.translate(64, 64); g.fillStyle = '#fff'; g.beginPath(); for (let i = 0; i < 8; i++) { const r = i % 2 ? 9 : 60, a = i / 8 * Math.PI * 2; g.lineTo(Math.cos(a) * r, Math.sin(a) * r); } g.fill();
  const tx = new THREE.CanvasTexture(c);
  etincelles = [[-.17, .2, .05, .55], [.16, .05, .08, 1.35], [-.1, -.17, .1, 2.1], [.13, .25, -.02, 2.75], [.02, -.05, .18, 3.2]].map(([x, y, z, t0]) => {
    const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tx, color: 0xfff1c2, transparent: true, depthWrite: false, toneMapped: false, blending: THREE.AdditiveBlending }));
    s.userData = { o: V(x, y, z), t0 }; M.scene.add(s); return s;
  });
  return D;
}

/* ================= image au temps t ================= */
export function majFilm(t) {
  // ---------- caméra ----------
  const c = cles(t, CAM);
  M.camera.position.set(c[0], c[1], c[2]); M.camera.fov = c[6]; M.camera.updateProjectionMatrix();
  const cible = V(c[3], c[4], c[5]);
 M.camera.lookAt(cible); M.camera.updateMatrixWorld();
  M.placerSoleil(V(cible.x, 0, cible.z - .3), 4.2);
  // décors visibles près de la caméra seulement
  for (const [g, x] of [[D.stylo.g, POS.stylo.x], [D.seminaire.g, POS.seminaire.x], [D.diner.g, POS.diner.x], [D.final.g, POS.final.x]]) g.visible = Math.abs(cible.x - x) < 8.5;

  seminaire(t); diner(t); vide(t); final(t);
  scene1(t);
  if (t > 3.85 && t < 4.95) {                                     // pendant son vol, la caméra suit le stylo des yeux
    const k = E.io3(p(t, 3.85, 4.95));
    M.camera.lookAt(cible.clone().lerp(stylo1.position, Math.min(1, Math.sin(k * Math.PI) * 1.5))); M.camera.updateMatrixWorld();
  }
}

/* ---------- 1. accroche : le stylo doré tourne ---------- */
function scene1(t) {
  const centre = V(POS.stylo.x, 1.2 + .022 * Math.sin(t * 2.2), POS.stylo.z);
  const qRot = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, t * .95, 0)).multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0, .42)));
  const s0 = 2.6 * pop(t, .05, .7);
  const A = { pos: centre, q: qRot };
  if (t < 3.85) poser(stylo1, A, null, s0);
  else if (t < 4.95) {
    const k = E.io3(p(t, 3.85, 4.95)), Bm = dansMain(D.seminaire.vendeur, 'D'), m = melange(A, Bm, k);
    m.pos.y += Math.sin(k * Math.PI) * .45;
    m.q.multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(0, Math.sin(k * Math.PI) * 4, 0)));
    poser(stylo1, m, null, mix(2.6, SM, E.io2(k)));
  } else if (t < 12.3) poser(stylo1, dansMain(D.seminaire.vendeur, 'D'), null, SM);
  else stylo1.visible = false;
  etincelles.forEach(s => {
    const u = s.userData, k = (t - u.t0) / .7, f = k > 0 && k < 1 ? Math.sin(k * Math.PI) : 0;
    s.position.copy(centre).add(u.o); s.scale.setScalar(.09 * f); s.visible = f > .01 && t < 3.9; s.material.rotation = k * 1.5;
  });
}

/* ---------- 2. salle de séminaire ---------- */
function seminaire(t) {
  const S = D.seminaire, v = S.vendeur;
  if (!S.g.visible) { for (const b of bullesV) b.g.visible = false; sueur.visible = false; return; }
  const kPas = E.io3(p(t, 5.3, 5.9)), kD = E.io3(p(t, 9.35, 10.05)), kAttrape = E.out3(p(t, 4.5, 4.92)), kBaisse = E.io3(p(t, 5.0, 5.6));
  const recep = S.sceptique;
  const teteRecep = monde(recep.tc).pos;
  const regardHaut = E.io2(p(t, 8.55, 8.8)) * (1 - E.io2(p(t, 9.3, 9.6)));
  const av = t < 5 ? mix(.06, 1.75, kAttrape) : mix(mix(1.75, 1.22, kBaisse), .2, kD);
  v.pose({
    x: .15, z: mix(-.5, -.27, kPas), ry: .62,
    penche: .1 * kPas * (1 - kD) + .05 * kD, affaisse: kD, haussement: -.3 * kD,
    teteX: mix(.15 * kPas, .3, kD) - regardHaut * .4 + .03 * Math.sin(t * 2), teteY: mix(-.12 * kPas, .1, kD) + regardHaut * .1, teteZ: -.06 * kD,
    brasD: { av, ec: -.06, co: t < 5 ? .45 : mix(.38, .25, kD), tw: -.1, doigts: t < 4.93 ? .15 : .88 },
    brasG: { av: mix(.15, .06, kD), ec: mix(.5, .12, kD), co: mix(1.55, .2, kD), tw: mix(-1.2, 0, kD), doigts: .5 },
    sourire: mix(t < 4.95 ? .55 : .8, -.85, kD), sourcilsHaut: mix(.35 + .3 * (parler(t, 5.55, 8.3) > .5 ? 1 : 0), -.1, kD), triste: kD,
    parle: parler(t, 5.55, 8.3), yeux: mix(cligne(t, 1), .72, kD), regardY: -.3 * kD + regardHaut * .5, regardX: .1,
    ecrase: t > 4.92 && t < 5.25 ? .04 * Math.sin((t - 4.92) / .33 * Math.PI) : 0,
  });
  // celui qui reçoit : bras croisés, blasé
  const secoue = Math.sin((t - 7.7) * 10) * .22 * clamp((t - 7.7) * 4) * clamp((8.6 - t) * 4);
  recep.pose({ x: recep.place.x, z: recep.place.z + .03, ry: Math.PI - .45, assis: 1, hauteurAssise: .5,
    brasD: { av: .52, ec: -.12, co: 1.85, tw: -1.05, doigts: .55 }, brasG: { av: .44, ec: -.1, co: 1.95, tw: -1.0, doigts: .55 },
    blase: 1, yeux: .55 * (cligne(t, 3) < .5 ? .3 : 1), sourire: -.15 - .2 * kD, teteY: -.12 + (t > 7.6 && t < 8.6 ? secoue : 0), teteX: -.05, teteZ: .05, regardX: -.25, ...vivant(t, 3, .5) });
  // le reste du public
  const cibleV = monde(v.tc).pos;
  S.public.forEach((pe, i) => {
    const yaw = clamp(versPoint(pe, cibleV), -.7, .7);
    pe.pose({ x: pe.place.x, z: pe.place.z + .03, ry: Math.PI, assis: 1, hauteurAssise: .5, teteY: yaw * .8, teteX: -.08,
      brasD: { av: .75, ec: -.05, co: .9, tw: -.3, doigts: .4 }, brasG: { av: .75, ec: -.05, co: .9, tw: -.3, doigts: .4 },
      sourire: [.3, .1, .45, .2, .25][i] - kD * .2, yeux: cligne(t, i + 4), ...vivant(t, i + 4, .7) });
  });
  // bulles : elles s'empilent, grisent puis éclatent
  bullesV.forEach((b, i) => {
    let monte = 0; for (let j = i + 1; j < 3; j++) monte += E.io3(p(t, B.vendeur[j][1], B.vendeur[j][1] + .3));
    const pos = depuisEcran(CAM_REF_SEM, 520 + (i - 1) * 18, 770 - monte * 258, 4.2);
    b.maj(t, { a: B.vendeur[i][1], gris: E.io2(p(t, B.gris[i], B.gris[i] + .25)), tE: B.eclats[i], pos, camera: M.camera, echelle: .85 });
  });
  // goutte de sueur
  const kS = p(t, 9.95, 10.9);
  sueur.visible = kS > 0 && kS < 1;
  if (sueur.visible) {
    const { pos, q } = monde(v.tc);
    const off = V(.098, .055 - .07 * E.in2(kS), .02).applyQuaternion(q);
    sueur.position.copy(pos).add(off); sueur.scale.setScalar(pop(t, 9.95, .3) * (1 - E.in3(p(t, 10.6, 10.9)))); sueur.quaternion.copy(q);
  }
}

/* ---------- 3. diner rétro ---------- */
function diner(t) {
  const Dn = D.diner, v = Dn.vendeur, a = Dn.ami;
  if (!Dn.g.visible) { stylo2.visible = false; serviette.visible = false; bulleAmi.g.visible = false; bulleQ.g.visible = false; return; }
  const ASSIS = { assis: 1, hauteurAssise: .53 };
  const repos = { av: .95, ec: .06, co: 1.0, tw: -.25, doigts: .35 };
  // --- l'ami : prend le stylo, le met dans sa poche, pose la serviette, parle, ressort le stylo
  const g1 = E.io3(p(t, 12.45, 12.95)), g2 = E.io3(p(t, 13.08, 13.42)), g3 = E.io3(p(t, 13.45, 13.8)), g4 = E.io3(p(t, 13.85, 14.25));
  const geste = E.io3(p(t, 14.55, 14.9)) * (1 - E.io3(p(t, 16.95, 17.3))), sort = E.io3(p(t, 18.35, 18.55)), leve = E.io3(p(t, 18.55, 18.9));
  const L = (k, A, Bv) => Object.fromEntries(Object.keys({ ...A, ...Bv }).map(n => [n, mix(A[n] ?? repos[n] ?? 0, Bv[n] ?? repos[n] ?? 0, k)]));
  let bG = { ...repos };
  bG = L(g1, bG, { av: 1.3, ec: -.14, co: .3, tw: -.05, doigts: .12 });
  if (t > 12.95) bG.doigts = mix(.12, .9, E.io2(p(t, 12.95, 13.08)));
  bG = L(g2, bG, { av: 1.05, ec: .08, co: 1.75, tw: -.35, doigts: .9 });
  bG = L(g3, bG, { av: .32, ec: -.22, co: 2.05, tw: -.95, doigts: .9 });
  bG = L(g4, bG, repos);
  bG = L(geste, bG, { av: 1.0, ec: .1, co: 1.05, tw: .35, doigts: .05, my: .4 });
  if (geste > 0) bG.co += .1 * Math.sin(t * 5) * geste;
  bG = L(sort, bG, { av: .4, ec: -.2, co: 2.0, tw: -.9, doigts: .9 });
  bG = L(leve, bG, { av: 1.35, ec: .1, co: 1.55, tw: -.2, doigts: .9 });
  const r1 = E.io3(p(t, 13.85, 14.12)), r2 = E.io3(p(t, 14.15, 14.5)), r3 = E.io3(p(t, 14.55, 14.9));
  let bD = { ...repos };
  bD = L(r1, bD, { av: 1.2, ec: .22, co: .3, tw: 0, doigts: .2 });
  if (t > 14.08) bD.doigts = .8;
  bD = L(r2, bD, { av: 1.45, ec: -.05, co: .08, tw: 0, doigts: .8 });
  if (t > 14.47) bD.doigts = mix(.8, .1, p(t, 14.47, 14.55));
  bD = L(r3, bD, repos);
  const yeuxAmi = (t > 13.1 && t < 13.45) ? .85 : cligne(t, 2);
  a.pose({ x: .86, z: -.86, ry: -Math.PI / 2, ...ASSIS, penche: .1 + .18 * r2 * (1 - r3) + .16 * g1 * (1 - g2), brasG: bG, brasD: bD,
    teteY: (t > 13.05 && t < 13.5) ? .35 : (t > 14.5 && t < 17.1) ? .05 : .0, teteX: (t > 12.4 && t < 13.05) ? .3 : (t > 13.85 && t < 14.55) ? .25 : .05,
    sourire: t > 18.4 ? mix(.3, .85, p(t, 18.4, 18.7)) : .4, sourcilsHaut: t > 18.4 ? .5 : (t > 14.6 && t < 17) ? .3 : .1,
    parle: parler(t, 14.6, 16.95), yeux: yeuxAmi, ...vivant(t, 2, .6) });
  // --- le vendeur : déprimé, puis cherche un stylo dans ses poches, puis hausse les épaules
  const s1 = E.io3(p(t, 17.05, 17.22)) * (1 - E.io3(p(t, 17.5, 17.62))), s2 = E.io3(p(t, 17.5, 17.68)) * (1 - E.io3(p(t, 18.15, 18.35))), s3 = E.io3(p(t, 18.3, 18.6));
  const tap = Math.sin(t * 30) * .12;
  let vD = { ...repos }, vG = { ...repos };
  vD = L(s1, vD, { av: .58, ec: -.18, co: 2.15 + tap, tw: -.75, doigts: .25 });
  vD = L(s2, vD, { av: .3, ec: .3, co: 1.35 + tap, tw: -.55, doigts: .25 }); vG = L(s2, vG, { av: .3, ec: .3, co: 1.35 - tap, tw: -.55, doigts: .25 });
  vD = L(s3, vD, { av: .75, ec: .42, co: 1.45, tw: 1.0, doigts: .02 }); vG = L(s3, vG, { av: .75, ec: .42, co: 1.45, tw: 1.0, doigts: .02 });
  const cherche = Math.max(s1, s2);
  v.pose({ x: -.86, z: -.86, ry: Math.PI / 2, ...ASSIS, brasD: vD, brasG: vG, haussement: s3, affaisse: t < 14.6 ? .6 : .1,
    teteX: t < 14.5 ? .22 : (t < 15.3 ? .32 : .03) + cherche * .32 - s3 * .08, teteY: cherche * Math.sin(t * 4.2) * .28, teteZ: s3 * .12,
    sourire: t < 14.5 ? -.45 : mix(.15, -.35, Math.max(cherche, s3)), triste: t < 14.5 ? .7 : .35 * cherche, sourcilsHaut: cherche * .7 + s3 * .9,
    yeux: cligne(t, 1), regardY: (t < 15.3 && t > 14.5) || cherche > .5 ? -.4 : 0, parle: t > 18.6 && t < 18.95 ? .35 : 0, ...vivant(t, 1, .6) });
  // --- le stylo : sur la table, dans la main de l'ami, dans sa poche, puis ressorti
  const surTable = { pos: V(POS.diner.x + .06, .1 + .797 + .006, -.62), q: new THREE.Quaternion().setFromEuler(new THREE.Euler(0, .35, Math.PI / 2)) };
  if (t < 12.98) poser(stylo2, surTable, null, SM);
  else if (t < 13.85) { const k = E.io2(p(t, 12.98, 13.1)); poser(stylo2, melange(surTable, dansMain(a, 'G'), k), null, SM * (1 - E.in2(p(t, 13.68, 13.85)))); }
  else if (t < 18.42) stylo2.visible = false;
  else poser(stylo2, dansMain(a, 'G'), null, SM * E.out3(p(t, 18.42, 18.55)));
  // --- la serviette
  const posServ = { pos: V(POS.diner.x - .28, .1 + .797, -.86), q: new THREE.Quaternion().setFromEuler(new THREE.Euler(0, .25, 0)) };
  if (t < 14.08) serviette.visible = false;
  else if (t < 14.48) { const m = monde(a.bras[0].prise); poser(serviette, { pos: m.pos, q: m.q }, new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0, Math.PI / 2)), E.out3(p(t, 14.08, 14.2))); }
  else { const m = monde(a.bras[0].prise); const k = E.io3(p(t, 14.48, 14.6)); const src = { pos: m.pos, q: m.q.clone().multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0, Math.PI / 2))) }; const r = melange(src, posServ, k); r.pos.y += .012 * Math.sin(p(t, 14.6, 14.85) * Math.PI); poser(serviette, r); }
  // --- bulles
  const teteA = monde(a.tc).pos, teteV = monde(v.tc).pos;
  const cA = dansCadre(teteA.clone().add(V(-.1, .5, .15)), bulleAmi.l, bulleAmi.h, 800);
  bulleAmi.maj(t, { a: B.ami[1], tE: 1e9, pos: cA.pos, camera: M.camera, echelle: cA.echelle * (t > B.ami[2] ? 1 - E.in2(p(t, B.ami[2], B.ami[2] + .2)) : 1) });
  if (t > B.ami[2] + .2) bulleAmi.g.visible = false;
  const cQ = dansCadre(teteV.clone().add(V(0, .42, .05)), bulleQ.l, bulleQ.h, 200);
  bulleQ.maj(t, { a: B.question, tE: 1e9, pos: cQ.pos, camera: M.camera, echelle: cQ.echelle * (1 - E.in2(p(t, 18.82, 18.97))) });
  if (t > 18.97) bulleQ.g.visible = false;
}

/* ---------- 4. sablier ---------- */
function vide(t) {
  const T = CFG.temps.urgence;
  const vis = t > T.sablier - .1 && t < T.sortie + .6;
  sablier.visible = vis; if (!vis) return;
  const s0 = pop(t, T.sablier, .65) * (1 - E.in3(p(t, T.sortie, T.sortie + .4)));
  const per = t < T.titre ? .62 : .42, ph = ((t - T.sablier) % per) / per;
  const pulse = 1 + (t < T.titre ? .06 : .1) * Math.exp(-ph * 7) * clamp((t - T.sablier - .5) * 3);
  sablier.position.set(POS.vide.x, 1.8 + .02 * Math.sin(t * 2) + E.in3(p(t, T.sortie, T.sortie + .4)) * .4, 0);
  sablier.scale.setScalar(Math.max(1e-4, .52 * s0 * pulse));
  sablier.rotation.set(.08 * Math.sin(t * 1.7), .5 * Math.sin(t * .8) + .3, .06 * Math.sin(t * 2.3));
  majSablier(sablier, p(t, T.sablier, T.sortie), t);
}

/* ---------- 5 & 6. stylo flottant, final ---------- */
function final(t) {
  // stylo de la typographie
  const vis3 = t > 25.8 && t < 32.5;
  if (vis3) {
    const q = new THREE.Quaternion().setFromEuler(new THREE.Euler(0, t * .45, 0)).multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(0, 0, 1.25)));
    poser(stylo3, { pos: V(24, .6 + .03 * Math.sin(t * 2), .45), q }, null, 4.2 * pop(t, 26.25, .6) * (1 - E.in3(p(t, 31.95, 32.35))));
  } else stylo3.visible = false;
  // final : tous les personnages surgissent du bas de l'écran
  const F = D.final;
  if (!F.g.visible) { stylo4.visible = false; return; }
  const X = [-.8, -.27, .27, .8], Zs = [0, .2, .2, 0];
  F.persos.forEach((pe, i) => {
    const t0 = 32.2 + [0, .14, .07, .21][i], k = p(t, t0, t0 + .6), monte = k <= 0 ? 0 : E.elast(k);
    const coucou = Math.sin((t - t0) * 9 + i) * .35 * clamp((t - t0 - .3) * 3);
    const salue = i === 2 || i === 3;
    pe.pose({ x: X[i], z: Zs[i], y: -1.3 * (1 - monte), ry: -X[i] * .25, echelle: k > 0 ? 1 : 0,
      brasD: i === 1 ? { av: .55, ec: .05, co: 1.75, tw: -.45, doigts: .9 } : { av: .1, ec: .14, co: .2 },
      brasG: salue ? { av: .25, ec: 2.5 + coucou * .3, co: .7 + coucou, tw: .3, doigts: 0 } : { av: .1, ec: .14, co: .2 },
      sourire: .85, sourcilsHaut: .35, yeux: cligne(t, i + 11), teteZ: .06 * Math.sin(t * 2 + i), ...vivant(t, i + 11, .6) });
  });
  poser(stylo4, dansMain(F.persos[1], 'D'), null, SM);
}
