/* Objets du film : stylo doré, bulles de dialogue qui éclatent, sablier, mobilier en pâte à modeler. */
import { THREE, argile, or, mesh, boiteRonde, sphere, rng, clamp, mix, E, p, texTexte, ombreContact } from './moteur.js';

/* ---------- stylo doré (axe +Y, centré, longueur L) ---------- */
export function creerStylo(L = .18) {
  const g = new THREE.Group(), k = L / .15;
  const mOr = or(), mOr2 = new THREE.MeshStandardMaterial({ color: 0xffe3a3, metalness: 1, roughness: .18, envMapIntensity: 1.3 });
  const laque = new THREE.MeshStandardMaterial({ color: 0x15110e, metalness: .2, roughness: .14, envMapIntensity: 1 });
  const lathe = (pts, m) => mesh(new THREE.LatheGeometry(pts.map(([r, y]) => new THREE.Vector2(r * k, y * k)), 40), m);
  g.add(lathe([[0, -.075], [.0007, -.0748], [.0016, -.071], [.0032, -.063], [.0034, -.062]], mOr2));                       // pointe
  g.add(lathe([[.0034, -.062], [.0046, -.06], [.0049, -.045], [.0051, -.036], [.0045, -.0358]], laque));                    // grip laqué
  g.add(lathe([[.0045, -.0358], [.0058, -.0355], [.0059, -.0335], [.0056, -.033]], mOr2));                                  // bague
  g.add(lathe([[.0056, -.033], [.0058, -.03], [.006, .018], [.0058, .0195]], mOr));                                          // corps
  g.add(lathe([[.0058, .0195], [.0065, .0198], [.0066, .023], [.0062, .0235]], laque));                                       // anneau
  g.add(lathe([[.0062, .0235], [.0063, .026], [.0063, .07], [.0058, .0735], [.004, .0752], [0, .0756]], mOr));             // capuchon
  const clip = mesh(boiteRonde(.0022 * k, .046 * k, .0034 * k, .001 * k), mOr2); clip.position.set(0, .05 * k, .0078 * k); g.add(clip);
  const bille = mesh(sphere(.0022 * k, 12, 10), mOr2); bille.position.set(0, .028 * k, .0082 * k); g.add(bille);
  g.traverse(o => { if (o.isMesh) { o.castShadow = true; o.receiveShadow = false; } });
  return g;
}

/* ---------- bulle de dialogue en pâte à modeler (face caméra) ---------- */
function formeBulle(l, h, queue) {
  const r = Math.min(h * .46, .2), s = new THREE.Shape(), x0 = -l / 2, y0 = -h / 2;
  s.moveTo(x0 + r, y0);
  if (queue) { const qx = queue * l * .28; s.lineTo(qx - .07, y0); s.lineTo(qx + queue * .02, y0 - .13); s.lineTo(qx + .07, y0); }
  s.lineTo(x0 + l - r, y0); s.quadraticCurveTo(x0 + l, y0, x0 + l, y0 + r);
  s.lineTo(x0 + l, y0 + h - r); s.quadraticCurveTo(x0 + l, y0 + h, x0 + l - r, y0 + h);
  s.lineTo(x0 + r, y0 + h); s.quadraticCurveTo(x0, y0 + h, x0, y0 + h - r);
  s.lineTo(x0, y0 + r); s.quadraticCurveTo(x0, y0, x0 + r, y0);
  return s;
}
export class Bulle {
  constructor(lignes, { h = .42, queue = -1, graine = 1 } = {}) {
    // la largeur de la bulle suit la longueur du texte (texte à ~60 % de la hauteur)
    const cx = document.createElement('canvas').getContext('2d'); cx.font = '900 100px Mont';
    const w100 = Math.max(...lignes.map(s => cx.measureText(s).width));
    const hpx = Math.round(lignes.length * 100 * 1.1 / .6), ppm = hpx / h, l = Math.max(h * 1.02, (w100 + 150) / ppm);
    this.g = new THREE.Group(); this.corps = new THREE.Group(); this.g.add(this.corps);
    this.mat = argile(0xffffff, { rugo: .7, relief: .6 }).clone();
    const geo = new THREE.ExtrudeGeometry(formeBulle(l, h, queue), { depth: .03, bevelEnabled: true, bevelThickness: .03, bevelSize: .028, bevelSegments: 5, curveSegments: 10 });
    geo.translate(0, 0, -.03);
    this.corps.add(mesh(geo, this.mat, { recoit: false }));
    const lpx = Math.round(l * ppm);
    this.matTexte = new THREE.MeshBasicMaterial({ map: texTexte(lignes, { l: lpx, h: hpx, taille: 100, couleur: '#ffffff', interligne: 1.1 }), color: 0x1f2a33, transparent: true, depthWrite: false, toneMapped: false });
    const txt = new THREE.Mesh(new THREE.PlaneGeometry(l * .98, h * .98), this.matTexte); txt.position.z = .032; this.corps.add(txt);
    // éclats (visibles seulement à l'éclatement)
    const r = rng(graine * 31 + 5); this.eclats = [];
    const matE = this.matEclat = argile(0xb9b5ae, { relief: .5 }).clone();
    for (let i = 0; i < 18; i++) {
      const m = mesh(sphere(1, 12, 8), matE, { ombre: false, recoit: false });
      const a = r() * Math.PI * 2, d = .3 + r() * .7;
      m.userData = { p0: new THREE.Vector3((r() - .5) * l * .85, (r() - .5) * h * .8, 0), v: new THREE.Vector3(Math.cos(a) * d * 1.7, Math.sin(a) * d * 1.2 + .5, (r() - .5) * .6), s: .022 + r() * .03, sq: new THREE.Vector3(1 + r() * .6, .6 + r() * .5, .7) };
      m.visible = false; this.g.add(m); this.eclats.push(m);
    }
    this.l = l; this.h = h;
  }
  /* a : apparition (temps), gris : 0..1, tE : instant de l'éclatement */
  maj(t, { a = 0, gris = 0, tE = 1e9, pos, camera, echelle = 1 }) {
    this.g.position.copy(pos); this.g.quaternion.copy(camera.quaternion);
    const k = p(t, a, a + .55), sApp = k <= 0 ? 0 : E.elast(k);
    const c = new THREE.Color(0xffffff).lerp(new THREE.Color(0xa9a59f), gris);
    this.mat.color.copy(c);
    this.matTexte.color.set(0x1f2a33).lerp(new THREE.Color(0x6e6a65), gris);
    const affaisse = gris * .06;                               // la bulle grise s'affaisse un peu
    const dE = t - tE;
    let s = sApp;
    if (dE > -.12 && dE < 0) s *= 1 + (dE + .12) / .12 * .22;   // gonfle juste avant d'éclater
    this.corps.visible = dE < 0 && s > .001;
    this.corps.scale.set(s * echelle * (1 + affaisse * .5), s * echelle * (1 - affaisse), s * echelle);
    this.corps.rotation.z = gris * .05 * Math.sin(t * 3);
    const vis = dE >= 0 && dE < .7;
    for (const e of this.eclats) {
      e.visible = vis; if (!vis) continue;
      const u = e.userData, f = (1 - dE / .7) ** 1.5;
      e.position.copy(u.p0).multiplyScalar(echelle).addScaledVector(u.v, dE * echelle).add(new THREE.Vector3(0, -1.6 * dE * dE * echelle, 0));
      e.scale.copy(u.sq).multiplyScalar(u.s * f * echelle);
    }
    this.g.visible = (this.corps.visible || vis);
  }
}

/* ---------- goutte de sueur ---------- */
export function goutte() {
  const g = new THREE.Group(), m = argile(0x8fd3f0, { rugo: .25, relief: 0 });
  const b = mesh(sphere(.016, 16, 12), m, { ombre: false }); g.add(b);
  const c = mesh(new THREE.ConeGeometry(.0145, .03, 16), m, { ombre: false }); c.position.y = .02; g.add(c);
  return g;
}

/* ---------- sablier en pâte à modeler ---------- */
export function creerSablier() {
  const g = new THREE.Group();
  const bois = argile(0xb7794a, { rep: 2 }), bois2 = argile(0x9c6338);
  const verre = new THREE.MeshStandardMaterial({ color: 0xe9f6ff, roughness: .08, metalness: 0, transparent: true, opacity: .34, envMapIntensity: 1.4, depthWrite: false });
  const sable = argile(0xf2c46b, { relief: .8, rep: 4 });
  for (const y of [-.29, .29]) {
    const d = mesh(new THREE.CylinderGeometry(.21, .21, .05, 40), bois); d.position.y = y; g.add(d);
    const d2 = mesh(new THREE.CylinderGeometry(.185, .185, .03, 40), bois2); d2.position.y = y - Math.sign(y) * .035; g.add(d2);
  }
  for (let i = 0; i < 3; i++) { const a = i / 3 * Math.PI * 2 + .5, c = mesh(new THREE.CylinderGeometry(.018, .018, .56, 14), bois); c.position.set(Math.cos(a) * .175, 0, Math.sin(a) * .175); g.add(c); }
  const pts = []; for (let i = 0; i <= 32; i++) { const y = -.255 + i / 32 * .51, u = Math.abs(y) / .255; pts.push(new THREE.Vector2(.018 + .13 * Math.sin(Math.min(1, u) * Math.PI * .5) ** 1.3 * (1 - .15 * u ** 6), y)); }
  const v = new THREE.Mesh(new THREE.LatheGeometry(pts, 40), verre); v.renderOrder = 2; g.add(v);
  // sable : tas du haut (diminue), tas du bas (augmente), filet
  const haut = mesh(new THREE.LatheGeometry([[0, .0], [.12, .0], [.1, .08], [.04, .17], [0, .2]].map(([x, y]) => new THREE.Vector2(x, y)), 32), sable, { ombre: false });
  const bas = mesh(new THREE.ConeGeometry(.125, .12, 32), sable, { ombre: false });
  const filet = mesh(new THREE.CylinderGeometry(.006, .006, .25, 8), sable, { ombre: false });
  g.add(haut, bas, filet);
  g.userData = { haut, bas, filet };
  g.traverse(o => { if (o.isMesh && o.material !== verre) o.castShadow = true; });
  return g;
}
export function majSablier(s, niveau, t) {          // niveau : 0 (plein en haut) … 1 (tout en bas)
  const { haut, bas, filet } = s.userData, n = clamp(niveau);
  haut.scale.set(1 - n * .55, Math.max(.02, 1 - n), 1 - n * .55); haut.position.y = .02 + n * .02; haut.rotation.x = Math.PI;
  haut.position.y = .03 + (1 - n) * .18;
  bas.scale.set(.6 + n * .4, .2 + n * .9, .6 + n * .4); bas.position.y = -.255 + bas.scale.y * .06;
  filet.visible = n < .98; filet.scale.x = filet.scale.z = 1 + .3 * Math.sin(t * 40);
  filet.position.y = -.12; filet.scale.y = .9;
}

/* ---------- mobilier ---------- */
export function chaise(couleur = 0xe07a4f) {
  const g = new THREE.Group(), m = argile(couleur), pied = argile(0x3b3330, { rugo: .4 });
  const assise = mesh(boiteRonde(.46, .07, .44, .03), m); assise.position.y = .44; g.add(assise);
  const dos = mesh(boiteRonde(.44, .36, .06, .03), m); dos.position.set(0, .7, -.2); dos.rotation.x = -.1; g.add(dos);
  for (const [x, z] of [[-.19, -.18], [.19, -.18], [-.19, .18], [.19, .18]]) { const l = mesh(new THREE.CylinderGeometry(.016, .016, .42, 10), pied); l.position.set(x, .2, z); g.add(l); }
  g.add(ombreContact(.36, .36, .22));
  return g;
}
export function plante(h = 1) {
  const g = new THREE.Group(), r = rng(h * 100 | 0);
  const pot = mesh(new THREE.CylinderGeometry(.17, .13, .3, 28), argile(0xd8875e)); pot.position.y = .15; g.add(pot);
  const terre = mesh(new THREE.CylinderGeometry(.155, .155, .02, 24), argile(0x5a3a26)); terre.position.y = .29; g.add(terre);
  const fe = argile(0x5f9e63), fe2 = argile(0x4b8752);
  for (let i = 0; i < 9; i++) {
    const a = i * 2.4, k = .45 + r() * .5, f = mesh(sphere(.09, 16, 12), i % 2 ? fe : fe2);
    f.scale.set(.55, 1.9 * k, .25); f.position.set(Math.cos(a) * .07, .32 + .2 * k * h, Math.sin(a) * .07); f.rotation.set(Math.sin(a) * .5, -a, Math.cos(a) * .5); g.add(f);
  }
  g.add(ombreContact(.3, .3, .25));
  return g;
}
