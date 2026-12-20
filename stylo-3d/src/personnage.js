/* Personnages en pâte à modeler aux proportions humaines (≈ 6,5 têtes, 1,80 m) : crâne et mâchoire
   modelés, yeux avec iris et paupières, nez, lèvres, oreilles, cheveux sculptés, mains à cinq doigts.
   Repère : le personnage regarde +Z, sa main droite est du côté -X, ses pieds sont en y = 0. */
import { THREE, argile, sphere, mesh, rng, clamp, mix, ombreContact, boiteRonde } from './moteur.js';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const HANCHE = .92;                  // articulation du bassin (debout)
const COU = .555;                    // base du cou, au-dessus du bassin
const CT = new THREE.Vector3(0, .142, .006);   // centre de la tête, au-dessus de la base du cou
const Z = new THREE.Vector3(0, 0, 1);
const ss = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
const dir = (x, y, z) => new THREE.Vector3(x, y, z ?? Math.sqrt(Math.max(0, 1 - x * x - y * y))).normalize();

/* ---------- forme de la tête : direction unitaire -> point de la surface ---------- */
export function crane(n) {
  const x = n.x, y = n.y, z = n.z, bas = clamp(-y);
  let px = x * .093 * (1 - .2 * bas ** 1.5), py = y * (y < 0 ? .11 : .123), pz = z * .106 * (1 - .14 * bas ** 1.6 * (z < 0 ? 2.4 : 1));
  if (z < 0) pz *= 1 + .07 * ss(-.4, .5, y);                                   // occiput
  pz += .008 * ss(.55, .95, -y) * ss(0, .7, z);                                // menton
  px *= 1 - .05 * ss(.2, .9, z) * ss(-.2, .4, y);                              // tempes
  for (const s of [-1, 1]) {
    const o = Math.exp(-((x - s * .36) ** 2 + 1.7 * (y - .1) ** 2) / .018) * ss(.5, .9, z); pz -= .007 * o;   // orbites
    const c = Math.exp(-((x - s * .56) ** 2 + (y + .14) ** 2) / .03) * ss(.3, .8, z); px += s * .004 * c; pz += .003 * c;   // pommettes
  }
  pz += .004 * Math.exp(-((y - .3) ** 2) / .006) * ss(.6, .95, z);              // arcade
  return new THREE.Vector3(px, py, pz);
}
function normaleCrane(n) {
  const a = Math.abs(n.y) < .9 ? new THREE.Vector3(0, 1, 0) : new THREE.Vector3(1, 0, 0);
  const t1 = a.clone().cross(n).normalize(), t2 = n.clone().cross(t1).normalize(), e = .002;
  const p = crane(n), p1 = crane(n.clone().addScaledVector(t1, e).normalize()), p2 = crane(n.clone().addScaledVector(t2, e).normalize());
  const N = p1.sub(p).cross(p2.sub(p)).normalize(); if (N.dot(p) < 0) N.negate(); return N;
}
/* point de la surface (repère du centre de la tête), décalé de prof le long de la normale */
const surf = (n, prof = 0) => crane(n).addScaledVector(normaleCrane(n), prof);
function surTete(obj, n, prof = 0, orienter = true) {
  obj.position.copy(surf(n, prof)); if (orienter) obj.quaternion.setFromUnitVectors(Z, normaleCrane(n)); return obj;
}

/* ---------- géométries ---------- */
/* tube à sections elliptiques : [y, rx, rz, dz], interpolées en douceur (Catmull-Rom) */
function loft(S, { seg = 40, pas = 6, ech = 1 } = {}) {
  const n = S.length, rings = [];
  const cr = (a, b, c, d, u) => .5 * (2 * b + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (-a + 3 * b - 3 * c + d) * u * u * u);
  for (let i = 0; i < n - 1; i++) for (let k = 0; k < (i === n - 2 ? pas + 1 : pas); k++) {
    const u = k / pas, A = S[Math.max(0, i - 1)], B = S[i], C = S[i + 1], D = S[Math.min(n - 1, i + 2)];
    rings.push([0, 1, 2, 3].map(j => cr(A[j], B[j], C[j], D[j], u)));
  }
  const pos = [], uv = [], idx = [];
  rings.forEach(([y, rx, rz, dz], j) => { for (let a = 0; a <= seg; a++) { const th = a / seg * Math.PI * 2; pos.push(Math.sin(th) * Math.max(0, rx) * ech, y, Math.cos(th) * Math.max(0, rz) * ech + dz); uv.push(a / seg, j / (rings.length - 1)); } });
  const L = seg + 1;
  for (let j = 0; j < rings.length - 1; j++) for (let a = 0; a < seg; a++) { const i0 = j * L + a; idx.push(i0, i0 + 1, i0 + L, i0 + 1, i0 + L + 1, i0 + L); }
  // bouchons
  for (const [j, sens] of [[0, 1], [rings.length - 1, -1]]) {
    const c = pos.length / 3, [y, , , dz] = rings[j]; pos.push(0, y, dz); uv.push(.5, j ? 1 : 0);
    for (let a = 0; a < seg; a++) { const i0 = j * L + a; if (sens > 0) idx.push(c, i0 + 1, i0); else idx.push(c, i0, i0 + 1); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv, 2)); g.setIndex(idx);
  g.computeVertexNormals();
  const nr = g.attributes.normal;                                // raccord sans couture
  for (let j = 0; j < rings.length; j++) { const a = j * L, b = j * L + seg; const v = new THREE.Vector3().fromBufferAttribute(nr, a).add(new THREE.Vector3().fromBufferAttribute(nr, b)).normalize(); nr.setXYZ(a, v.x, v.y, v.z); nr.setXYZ(b, v.x, v.y, v.z); }
  return g;
}
/* boudin effilé vers le bas (membres) : rayon r1 en haut, r2 en bas, longueur L */
function fuseau(r1, r2, L, seg = 24) {
  const pts = [];
  for (let i = 0; i <= 8; i++) { const a = Math.PI / 2 - i / 8 * Math.PI / 2; pts.push(new THREE.Vector2(Math.cos(a) * r1, Math.sin(a) * r1)); }
  for (let i = 1; i <= 8; i++) { const a = -i / 8 * Math.PI / 2; pts.push(new THREE.Vector2(Math.cos(a) * r2, -L + Math.sin(a) * r2)); }
  pts[0].x = 0; pts[pts.length - 1].x = 0;
  return new THREE.LatheGeometry(pts.reverse(), seg);
}
/* coquille de cheveux : suit le crâne, sort de la peau là où le masque vaut 1 */
function coquille(masque, epaisseur, seg = 80) {
  const g = new THREE.SphereGeometry(1, seg * 1.5, Math.round(seg * 1.1)), p = g.attributes.position, v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i).normalize();
    const m = masque(v), q = surf(v, mix(-.014, epaisseur(v), m));
    p.setXYZ(i, q.x, q.y, q.z);
  }
  g.computeVertexNormals(); return g;
}
/* ligne de cheveux selon l'azimut (0 = front, π = nuque) : table [azimut, hauteur] */
function ligne(table) {
  return n => {
    const a = Math.abs(Math.atan2(n.x, n.z));
    for (let i = 0; i < table.length - 1; i++) if (a <= table[i + 1][0]) { const [a0, h0] = table[i], [a1, h1] = table[i + 1]; return mix(h0, h1, ss(0, 1, (a - a0) / (a1 - a0))); }
    return table[table.length - 1][1];
  };
}

/* textures : œil (iris + pupille) et relief des cheveux (mèches) */
const cacheIris = new Map();
function texOeil(iris) {
  if (cacheIris.has(iris)) return cacheIris.get(iris);
  const c = document.createElement('canvas'); c.width = 512; c.height = 256; const g = c.getContext('2d');
  g.fillStyle = '#f6f1ea'; g.fillRect(0, 0, 512, 256);
  const cx = 128, cy = 128, r = 40;
  const gr = g.createRadialGradient(cx, cy, 4, cx, cy, r);
  const col = new THREE.Color(iris), fonce = col.clone().multiplyScalar(.45), clair = col.clone().lerp(new THREE.Color(1, .9, .7), .25);
  gr.addColorStop(0, '#' + clair.getHexString()); gr.addColorStop(.7, '#' + col.getHexString()); gr.addColorStop(1, '#' + fonce.getHexString());
  g.fillStyle = gr; g.beginPath(); g.arc(cx, cy, r, 0, 7); g.fill();
  g.strokeStyle = 'rgba(20,12,8,.55)'; g.lineWidth = 3; g.stroke();
  g.fillStyle = '#120c09'; g.beginPath(); g.arc(cx, cy, 16, 0, 7); g.fill();
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  cacheIris.set(iris, t); return t;
}
let _meches = null;
function texMeches() {
  if (_meches) return _meches;
  const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d'), r = rng(11);
  g.fillStyle = '#808080'; g.fillRect(0, 0, 512, 512); g.lineCap = 'round';
  for (let i = 0; i < 220; i++) {
    const x = r() * 512, w = 2 + r() * 5, v = r() < .5 ? 40 : 210;
    g.strokeStyle = `rgba(${v},${v},${v},${.25 + r() * .3})`; g.lineWidth = w;
    g.beginPath(); g.moveTo(x, -10); for (let y = 0; y <= 522; y += 40) g.lineTo(x + Math.sin(y * .012 + i) * 9, y); g.stroke();
  }
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.NoColorSpace; t.repeat.set(6, 1);
  return (_meches = t);
}
function matCheveux(c) {
  const m = new THREE.MeshStandardMaterial({ color: c, roughness: .62, metalness: 0, envMapIntensity: .5, bumpMap: texMeches(), bumpScale: 2.2 });
  return m;
}

/* ---------- le personnage ---------- */
export class Personnage {
  constructor(o = {}) {
    this.o = o = Object.assign({ peau: 0xe9b08a, cheveux: 0x3b2418, iris: 0x5a3a22, haut: 0xffffff, bas: 0x2f3a4f, chaussures: 0x6b3f25, semelle: 0x3a2618, coiffure: 'raie', tenue: 'pull', echelle: 1, graine: 1 }, o);
    const peau = argile(o.peau, { rugo: .7, relief: .55, rep: 3 }), haut = argile(o.haut), bas = argile(o.bas), chaus = argile(o.chaussures, { rugo: .5 });
    const manche = argile(o.manches ?? o.haut), chev = matCheveux(o.cheveux);
    const levres = argile(new THREE.Color(o.peau).lerp(new THREE.Color(0xb4544c), .3).getHex(), { rugo: .55, relief: .3 });
    this.mats = { peau, haut, bas, levres };
    const root = this.root = new THREE.Group();
    const corps = this.corps = new THREE.Group(); corps.scale.setScalar(o.echelle); root.add(corps);
    const bassin = this.bassin = new THREE.Group(); bassin.position.y = HANCHE; corps.add(bassin);
    const torse = this.torse = new THREE.Group(); bassin.add(torse);
    const large = o.tenue === 'blouson' ? 1.07 : 1, fem = o.feminin ? 1 : 0;

    // --- buste + bassin (le pantalon monte jusqu'à la taille)
    const S = [[-.15, .06, .045, 0], [-.12, .138, .078, 0], [-.06, .166, .1, 0], [.0, .172 + fem * .004, .108, 0], [.07, .168, .108, 0], [.16, .152 - fem * .012, .098, .004], [.27, .163, .108, .01],
      [.37, .178, .118 + fem * .01, .014], [.445, .19 - fem * .012, .11, .004], [.5, .172 - fem * .01, .094, -.004], [.54, .09, .066, -.006], [.565, .052, .048, -.006]];
    const haut3 = S.filter(s => s[0] >= 0).map(s => [s[0], s[1] * large, s[2] * large, s[3]]);
    if (o.tenue === 'blouson') haut3.unshift([-.07, .158 * large, .104 * large, 0]);
    const buste = mesh(loft(haut3), haut); torse.add(buste);
    const zAvant = y => { const T = haut3; if (y <= T[0][0]) return T[0][2] + T[0][3]; for (let i = 0; i < T.length - 1; i++) if (y <= T[i + 1][0]) { const k = (y - T[i][0]) / (T[i + 1][0] - T[i][0]), u = k * k * (3 - 2 * k); return mix(T[i][2] + T[i][3], T[i + 1][2] + T[i + 1][3], u); } return 0; };
    this.zAvant = zAvant;
    /* plaque une géométrie (plan XY, épaisseur en Z) sur l'avant du buste */
    const plaquer = (geo, y0, ecart = .004) => { const p = geo.attributes.position; for (let i = 0; i < p.count; i++) { const y = y0 + p.getY(i); p.setXYZ(i, p.getX(i), y, zAvant(y) + ecart + p.getZ(i)); } geo.computeVertexNormals(); return geo; };
    const pant = S.filter(s => s[0] <= .07).map(s => [s[0], s[1] * 1.012, s[2] * 1.012, s[3]]);
    if (o.tenue === 'blouson') pant.push([.03, .12, .08, 0], [.04, .03, .03, 0]); else pant.push([.118, .157, .102, .003], [.13, .09, .07, .003], [.135, .02, .02, .003]);
    const pantalon = mesh(loft(pant), bas); torse.add(pantalon);
    if (o.ceinture) {
      const c = mesh(new THREE.TorusGeometry(1, .14, 10, 56), argile(o.ceinture, { rugo: .5 })); c.rotation.x = Math.PI / 2; c.scale.set(.158, .101, .11); c.position.y = .11; torse.add(c);
      const boucle = mesh(boiteRonde(.035, .026, .01, .004), argile(0xd9b26a, { rugo: .35 })); boucle.position.set(0, .11, .104); torse.add(boucle);
    }

    // --- tête
    const tete = this.tete = new THREE.Group(); tete.position.y = COU; torse.add(tete);
    const cou = mesh(fuseau(.056, .06, .09), peau); cou.position.set(0, .085, -.012); tete.add(cou);
    const tc = this.tc = new THREE.Group(); tc.position.copy(CT); tete.add(tc);
    const g = new THREE.SphereGeometry(1, 80, 60), pp = g.attributes.position, v = new THREE.Vector3();
    for (let i = 0; i < pp.count; i++) { v.fromBufferAttribute(pp, i).normalize(); const q = crane(v); pp.setXYZ(i, q.x, q.y, q.z); }
    g.computeVertexNormals(); tc.add(mesh(g, peau));
    // oreilles
    for (const s of [-1, 1]) {
      const or = mesh(sphere(.021, 20, 14), peau); or.scale.set(.42, 1.45, 1); or.position.copy(surf(dir(s * .985, .02, -.12), -.004)); or.rotation.y = s * .3; tc.add(or);
      const lobe = mesh(sphere(.011, 12, 10), peau); lobe.position.copy(or.position).add(new THREE.Vector3(s * .002, -.022, .006)); tc.add(lobe);
    }
    // nez : arête + bout + ailes
    const arete = mesh(sphere(1, 24, 18), peau); arete.scale.set(.0105, .03, .012); arete.position.copy(surf(dir(0, -.1), .001)); arete.rotation.x = -.3; tc.add(arete);
    tc.add(surTete(mesh(sphere(.0112, 20, 16), peau), dir(0, -.25), .011, false));
    for (const s of [-1, 1]) tc.add(surTete(mesh(sphere(.0085, 14, 12), peau), dir(s * .11, -.285), .0055, false));
    // yeux : globe (iris peint) + paupières supérieure et inférieure + ligne de cils
    const matOeil = new THREE.MeshStandardMaterial({ map: texOeil(o.iris), roughness: .16, metalness: 0, envMapIntensity: 1.1 });
    const cils = argile(0x241712, { relief: 0, rugo: .6 });
    this.yeux = [-1, 1].map(s => {
      const n = dir(s * .36, .1), gr = new THREE.Group();
      gr.position.copy(crane(n)).addScaledVector(normaleCrane(n), -.0098); gr.rotation.y = s * .12; tc.add(gr);
      const globe = mesh(sphere(.0172, 32, 20), matOeil, { ombre: false }); gr.add(globe);
      const sup = new THREE.Group(), inf = new THREE.Group(); gr.add(sup, inf);
      sup.add(mesh(new THREE.SphereGeometry(.0172 * 1.14, 28, 12, 0, Math.PI * 2, 0, Math.PI / 2), peau, { ombre: false }));
      const ligneCils = mesh(new THREE.TorusGeometry(.0172 * 1.14, .0019, 6, 28, Math.PI), cils, { ombre: false }); ligneCils.rotation.x = Math.PI / 2; ligneCils.rotation.z = Math.PI; sup.add(ligneCils);
      inf.add(mesh(new THREE.SphereGeometry(.0172 * 1.1, 28, 12, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2), peau, { ombre: false }));
      return { s, globe, sup, inf };
    });
    // sourcils (recalculés selon l'expression)
    this.matSourcils = argile(o.sourcils ?? o.cheveux, { rugo: .7, relief: 0 });
    this.sourcils = [-1, 1].map(() => { const m = mesh(new THREE.BufferGeometry(), this.matSourcils, { ombre: false }); tc.add(m); return m; });
    // joues légèrement rosées
    if (o.joues) for (const s of [-1, 1]) { const j = surTete(mesh(sphere(.028, 18, 12), argile(new THREE.Color(o.peau).lerp(new THREE.Color(0xe8837a), .3).getHex(), { relief: .4 }), { ombre: false }), dir(s * .55, -.2), -.009); j.scale.z = .3; tc.add(j); }
    // bouche : lèvres sur un repère tangent au visage
    this.bouche = surTete(new THREE.Group(), dir(0, -.53), .001); tc.add(this.bouche);
    this.matTrait = argile(0x4a201c, { relief: 0, rugo: .6 });
    this.levreH = mesh(new THREE.BufferGeometry(), levres, { ombre: false }); this.levreB = mesh(sphere(.012, 20, 12), levres, { ombre: false });
    this.trait = mesh(new THREE.BufferGeometry(), this.matTrait, { ombre: false });
    this.ouverte = mesh(sphere(.02, 20, 14), argile(0x3a1412, { relief: 0 }), { ombre: false });
    this.dents = mesh(boiteRonde(.028, .008, .01, .003), argile(0xf8f4ec, { relief: 0, rugo: .4 }), { ombre: false });
    this.bouche.add(this.levreH, this.levreB, this.trait, this.ouverte, this.dents);
    this._expr = '';
    this.coiffer(o.coiffure, chev, o.graine);
    if (o.lunettes) this.lunettes(o.lunettes);

    // --- tenue
    if (o.tenue === 'chemise') {
      const colB = mesh(new THREE.CylinderGeometry(.063, .068, .028, 36, 1, true), argile(o.haut).clone()); colB.material.side = THREE.DoubleSide; colB.position.set(0, .558, -.006); colB.scale.z = .92; torse.add(colB);
      for (const s2 of [-1, 1]) {                                     // pointes du col rabattues sur la poitrine
        const f = new THREE.Shape(); f.moveTo(0, 0); f.lineTo(s2 * .062, -.006); f.lineTo(s2 * .03, -.062); f.lineTo(s2 * .004, -.03); f.closePath();
        const g = new THREE.ExtrudeGeometry(f, { depth: .002, bevelEnabled: true, bevelThickness: .003, bevelSize: .003, bevelSegments: 2 });
        torse.add(mesh(plaquer(g, .556, .003), haut));
      }
      if (o.cravate) {
        const cm = argile(o.cravate, { rugo: .6 });
        const nd = new THREE.Shape(); nd.moveTo(-.017, 0); nd.lineTo(.017, 0); nd.lineTo(.011, -.03); nd.lineTo(-.011, -.03); nd.closePath();
        torse.add(mesh(plaquer(new THREE.ExtrudeGeometry(nd, { depth: .008, bevelEnabled: true, bevelThickness: .005, bevelSize: .004, bevelSegments: 3 }), .552, .004), cm));
        const f = new THREE.Shape(); f.moveTo(-.011, 0); f.lineTo(.011, 0); f.lineTo(.03, -.24); f.lineTo(0, -.272); f.lineTo(-.03, -.24); f.closePath();
        const lame = new THREE.ExtrudeGeometry(f, { depth: .003, bevelEnabled: true, bevelThickness: .004, bevelSize: .004, bevelSegments: 3, curveSegments: 4 });
        const tess = lame.toNonIndexed(); torse.add(mesh(plaquer(subdiviser(tess, 3), .522, .004), cm));
      }
      const poche = new THREE.Shape(); poche.moveTo(-.028, 0); poche.lineTo(.028, 0); poche.lineTo(.028, -.055); poche.lineTo(0, -.064); poche.lineTo(-.028, -.055); poche.closePath();
      const gp = mesh(plaquer(subdiviser(new THREE.ExtrudeGeometry(poche, { depth: .001, bevelEnabled: true, bevelThickness: .002, bevelSize: .002, bevelSegments: 1 }).toNonIndexed(), 2), .43, .002), haut);
      gp.position.x = .085; torse.add(gp);
      for (let i = 0; i < 4; i++) { const y = .47 - i * .09, b2 = mesh(sphere(.005, 8, 6), argile(0xe8e0d4), { ombre: false }); b2.position.set(o.cravate ? .026 : 0, y, zAvant(y) + .003); torse.add(b2); }
    }
    if (o.tenue === 'blouson') {
      const fonce = argile(o.cotes ?? 0x23407e, { rep: 6 });
      const col = mesh(new THREE.TorusGeometry(1, .16, 12, 40), fonce); col.rotation.x = Math.PI / 2; col.scale.set(.082, .07, .09); col.position.set(0, .54, -.004); torse.add(col);
      const ceint = mesh(new THREE.TorusGeometry(1, .09, 10, 56), fonce); ceint.rotation.x = Math.PI / 2; ceint.scale.set(.166, .11, .2); ceint.position.y = -.055; torse.add(ceint);
      const zip = mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3([.0, .1, .2, .3, .4, .5, .54].map(y => new THREE.Vector3(0, y, zAvant(y) + .002))), 24, .0032, 6, false), argile(0xcfc8bd, { relief: 0, rugo: .4 }), { ombre: false }); torse.add(zip);
      const ts = mesh(new THREE.TorusGeometry(1, .12, 8, 32), argile(o.tshirt ?? 0xf3f0e8)); ts.rotation.x = Math.PI / 2; ts.scale.set(.06, .052, .06); ts.position.set(0, .556, -.004); torse.add(ts);
      this.poche = new THREE.Group(); this.poche.position.set(.1, .3, .12); torse.add(this.poche);
    }
    if (o.tenue === 'pull') {
      const col = mesh(new THREE.TorusGeometry(1, .12, 10, 36), argile(o.cotes ?? o.haut)); col.rotation.x = Math.PI / 2; col.scale.set(.07, .06, .075); col.position.set(0, .55, -.004); torse.add(col);
    }

    // --- bras : épaule -> coude -> poignet -> main
    const rBras = o.tenue === 'blouson' ? 1.1 : 1;
    this.bras = [-1, 1].map(s => {
      const ep = new THREE.Group(); ep.position.set(s * .168, .462, -.004); torse.add(ep);
      ep.add(mesh(sphere(.049 * rBras, 22, 16), manche));
      const hb = mesh(fuseau(.05 * rBras, .041 * rBras, .27), manche); ep.add(hb);
      const coude = new THREE.Group(); coude.position.y = -.28; ep.add(coude);
      coude.add(mesh(fuseau(.041 * rBras, .033 * rBras, .23), manche));
      if (o.poignets) { const p2 = mesh(new THREE.TorusGeometry(.034 * rBras, .01, 8, 20), argile(o.poignets)); p2.rotation.x = Math.PI / 2; p2.position.y = -.225; coude.add(p2); }
      coude.add(at(mesh(fuseau(.027, .025, .03), peau), 0, -.225, 0));
      const main = new THREE.Group(); main.position.y = -.255; coude.add(main);
      const paume = mesh(boiteRonde(.028, .082, .074, .013), peau); paume.position.y = -.042; main.add(paume);
      const doigts = [[.026, .03, .02], [.009, .034, .023], [-.009, .032, .021], [-.026, .025, .017]].map(([z, l1, l2]) => {
        const p1 = new THREE.Group(); p1.position.set(0, -.08, z); main.add(p1);
        p1.add(at(mesh(capsule2(.0098, l1), peau), 0, -l1 / 2, 0));
        const p2 = new THREE.Group(); p2.position.y = -l1; p1.add(p2);
        p2.add(at(mesh(capsule2(.0092, l2), peau), 0, -l2 / 2, 0));
        return { p1, p2 };
      });
      const pouce = new THREE.Group(); pouce.position.set(-s * .006, -.022, .036); main.add(pouce);
      pouce.add(at(mesh(capsule2(.0115, .03), peau), 0, -.015, 0));
      const pouce2 = new THREE.Group(); pouce2.position.y = -.032; pouce.add(pouce2);
      pouce2.add(at(mesh(capsule2(.0105, .02), peau), 0, -.01, 0));
      const prise = new THREE.Group(); prise.position.set(-s * .022, -.088, .004); main.add(prise);   // un objet tenu dans le poing
      return { s, ep, coude, main, doigts, pouce, pouce2, prise };
    });

    // --- jambes : hanche -> genou -> cheville
    this.jambes = [-1, 1].map(s => {
      const ha = new THREE.Group(); ha.position.set(s * .088, -.02, 0); bassin.add(ha);
      ha.add(mesh(fuseau(.088, .057, .41), bas));
      const ge = new THREE.Group(); ge.position.y = -.41; ha.add(ge);
      ge.add(mesh(fuseau(.056, .05, .37), bas));
      const pied = new THREE.Group(); pied.position.y = -.375; ge.add(pied);
      const ch = mesh(boiteRonde(.098, .075, .255, .036), chaus); ch.position.set(0, -.052, .05); pied.add(ch);
      const se = mesh(boiteRonde(.104, .02, .262, .009), argile(o.semelle, { rugo: .7 })); se.position.set(0, -.088, .05); pied.add(se);
      return { s, ha, ge, pied };
    });

    this.ombre = ombreContact(.34, .3, .32); root.add(this.ombre);
    this.pose({});
  }

  coiffer(type, chev, graine) {
    const tc = this.tc, r = rng(graine * 97 + 3);
    const ajouter = gm => tc.add(mesh(gm, chev));
    if (type === 'raie') {                    // cheveux courts, raie sur le côté, volume sur le devant
      const h = ligne([[0, .7], [.55, .62], [1.0, .5], [1.4, .36], [1.75, .2], [2.3, -.22], [Math.PI, -.42]]);
      ajouter(coquille(n => ss(h(n) - .04, h(n) + .05, n.y),
        n => .006 + .02 * ss(.3, .9, n.y) * ss(-.7, .5, n.z) - .009 * Math.exp(-((n.x + .3) ** 2) / .003) * ss(.45, .85, n.y) * ss(-.3, .5, n.z)));
    } else if (type === 'boucles') {          // côtés courts, boucles serrées sur le dessus
      const h = ligne([[0, .66], [.6, .58], [1.1, .44], [1.5, .3], [1.85, .16], [2.4, -.2], [Math.PI, -.36]]);
      ajouter(coquille(n => ss(h(n) - .03, h(n) + .04, n.y), n => .005 + .01 * ss(.2, .7, n.y)));
      const geos = [], N = 900;
      for (let i = 0; i < N; i++) {
        const y = 1 - (i + .5) / N * 1.2, rr = Math.sqrt(Math.max(0, 1 - y * y)), a = i * 2.39996, n = new THREE.Vector3(Math.cos(a) * rr, y, Math.sin(a) * rr).normalize();
        if (n.y < h(n) + .1) continue;
        const b = new THREE.SphereGeometry(.0085 + r() * .004, 8, 6); const q = surf(n, .0115 + r() * .004 + .005 * ss(.3, .9, n.y)); b.translate(q.x, q.y, q.z); geos.push(b);
      }
      ajouter(mergeGeometries(geos));
    } else if (type === 'chignon') {          // raie au milieu, chignon à l'arrière
      const h = ligne([[0, .68], [.6, .52], [1.2, .2], [1.8, -.2], [2.4, -.42], [Math.PI, -.5]]);
      ajouter(coquille(n => ss(h(n) - .04, h(n) + .04, n.y), n => .012 + .012 * ss(.3, .9, n.y) - .006 * Math.exp(-(n.x ** 2) / .002) * ss(.3, .9, n.y) * ss(0, .6, n.z)));
      const b = mesh(sphere(.052, 28, 20), chev); b.position.copy(surf(dir(0, .35, -.94), .03)); tc.add(b);
    } else if (type === 'long') {             // carré mi-long
      const h = ligne([[0, .66], [.7, .48], [1.3, -.1], [1.8, -.45], [Math.PI, -.6]]);
      const g = coquille(n => ss(h(n) - .04, h(n) + .04, n.y), n => .014 + .01 * ss(.3, .9, n.y));
      const p = g.attributes.position, w = new THREE.Vector3();
      for (let i = 0; i < p.count; i++) { w.fromBufferAttribute(p, i); if (w.y < .02 && w.z < .06) { const k = ss(.02, -.13, w.y) * ss(.06, -.04, w.z); p.setY(i, w.y - .07 * k); p.setX(i, w.x * (1 + .25 * k)); } }
      g.computeVertexNormals(); ajouter(g);
    } else if (type === 'court') {
      const h = ligne([[0, .7], [.6, .6], [1.1, .46], [1.5, .3], [1.85, .14], [2.4, -.25], [Math.PI, -.4]]);
      ajouter(coquille(n => ss(h(n) - .03, h(n) + .04, n.y), n => .007 + .008 * ss(.3, .9, n.y)));
    } else if (type === 'degarni') {          // couronne grisonnante
      ajouter(coquille(n => ss(1.15, 1.5, Math.abs(Math.atan2(n.x, n.z))) * ss(-.48, -.36, n.y) * ss(.3, .16, n.y), () => .008));
    }
  }

  lunettes(couleur) {
    const m = argile(couleur, { rugo: .4, relief: 0 }), tc = this.tc;
    for (const s of [-1, 1]) {
      const c = crane(dir(s * .36, .1));
      const cer = mesh(new THREE.TorusGeometry(.03, .0032, 8, 32), m, { ombre: false }); cer.scale.set(1.15, .9, 1); cer.position.set(c.x, c.y, c.z + .016); tc.add(cer);
      const br = mesh(new THREE.CylinderGeometry(.0026, .0026, .11, 6), m, { ombre: false }); br.rotation.x = Math.PI / 2; br.position.set(s * .088, c.y + .004, c.z - .045); tc.add(br);
    }
    const pont = mesh(new THREE.TorusGeometry(.012, .0028, 6, 12, Math.PI), m, { ombre: false }); const c0 = crane(dir(0, .12)); pont.position.set(0, c0.y - .002, c0.z + .014); tc.add(pont);
  }

  /* expression du visage : sourire (-1 … 1), ouverture de la bouche, sourcils */
  visage(sour, ouv, tri, hau, fac, bla) {
    const cle = [sour, ouv, tri, hau, fac, bla].map(x => Math.round(x * 30)).join(',');
    if (cle === this._expr) return; this._expr = cle;
    const c = sour, w = .026 + Math.max(0, c) * .004, zc = -.0055 - Math.max(0, c) * .003;
    const coin = (s, dy = 0) => new THREE.Vector3(s * w, c * .0065 + dy, zc);
    const courbe = pts => new THREE.CatmullRomCurve3(pts);
    const dyH = ouv * .007, dyB = -ouv * .016;
    const tube = (cv, r) => new THREE.TubeGeometry(cv, 24, r, 8, false);
    this.trait.geometry.dispose(); this.trait.geometry = tube(courbe([coin(-1), new THREE.Vector3(-w * .5, -c * .0035, -.001), new THREE.Vector3(0, -c * .0048, .0015), new THREE.Vector3(w * .5, -c * .0035, -.001), coin(1)]), .0024);
    this.levreH.geometry.dispose(); this.levreH.geometry = tube(courbe([coin(-1, .001), new THREE.Vector3(-w * .45, .0045 - c * .002 + dyH, .0005), new THREE.Vector3(0, .0038 - c * .003 + dyH, .0035), new THREE.Vector3(w * .45, .0045 - c * .002 + dyH, .0005), coin(1, .001)]), .0033);
    this.levreB.position.set(0, -.0085 - c * .004 + dyB, .0005); this.levreB.scale.set(1.55 - Math.abs(c) * .15, .5, .5);
    this.trait.visible = ouv < .2;
    this.ouverte.visible = this.dents.visible = ouv >= .05;
    this.ouverte.scale.set(1.15, Math.max(.05, ouv * .7), .45); this.ouverte.position.set(0, -.004 + dyB * .4, -.003);
    this.dents.position.set(0, .0005 + dyH * .6, -.0015);
    // sourcils : intérieur levé (triste), abaissé (fâché), tout levé (surpris), aplati (blasé)
    this.sourcils.forEach((m, i) => {
      const s = i ? 1 : -1, base = .31 + hau * .06 - bla * .03;
      const pts = [[.12, base + tri * .1 - fac * .07], [.3, base + .05 + tri * .02 - bla * .02], [.5, base + .01 - tri * .05 + fac * .02]].map(([x, y]) => surf(dir(s * x, y), .0035));
      m.geometry.dispose(); m.geometry = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 16, .0046, 8, false);
    });
  }

  /* pose complète à partir d'un objet de paramètres (tout ce qui manque prend la valeur de repos) */
  pose(q) {
    const d = (v, x) => (v ?? x);
    const assis = d(q.assis, 0);
    this.root.position.set(d(q.x, 0), d(q.y, 0), d(q.z, 0)); this.root.rotation.y = d(q.ry, 0);
    const e = d(q.echelle, 1); this.root.scale.setScalar(Math.max(1e-4, e)); this.root.visible = e > 1e-3;
    const sq = d(q.ecrase, 0), E0 = this.o.echelle;
    this.corps.scale.set(E0 * (1 + sq * .4), E0 * (1 - sq), E0 * (1 + sq * .4));
    this.bassin.position.y = mix(HANCHE, d(q.hauteurAssise, .5), assis) + d(q.saut, 0);
    this.bassin.rotation.x = d(q.bassinX, 0);
    this.torse.rotation.set(d(q.penche, 0) - assis * .04, d(q.torsion, 0), d(q.roulis, 0));
    this.tete.rotation.set(d(q.teteX, 0) - d(q.affaisse, 0) * .1, d(q.teteY, 0), d(q.teteZ, 0));
    // bras : av = levé vers l'avant, ec = écarté, tw = torsion, co = coude, doigts = poing (0 ouvert … 1 fermé)
    for (const b of this.bras) {
      const a = (b.s < 0 ? q.brasD : q.brasG) || {}, s = b.s;
      b.ep.rotation.set(-d(a.av, .06), d(a.tw, 0) * s, s * (d(a.ec, .1) - d(q.affaisse, 0) * .03));
      b.ep.position.x = s * .168; b.ep.position.y = .462 - d(q.haussement, 0) * .035 - d(q.affaisse, 0) * .012;
      b.coude.rotation.set(-d(a.co, .14), d(a.coY, 0) * s, 0);
      b.main.rotation.set(d(a.mx, 0), d(a.my, 0) * s, d(a.mz, 0) * s);
      const cu = d(a.doigts, .3);
      b.doigts.forEach((f, k) => { f.p1.rotation.z = -s * cu * (1.35 + k * .05); f.p2.rotation.z = -s * cu * 1.5; f.p1.rotation.x = (k - 1.5) * .04 * (1 - cu); });
      b.pouce.rotation.set(.55 + cu * .25, 0, -s * (.25 + cu * .65)); b.pouce2.rotation.z = -s * cu * .7;
    }
    for (const j of this.jambes) {
      const a = (j.s < 0 ? q.jambeD : q.jambeG) || {};
      j.ha.rotation.set(mix(0, -1.57, assis) - d(a.av, 0), 0, j.s * mix(.02, .07, assis));
      j.ge.rotation.set(mix(0, 1.57, assis) + d(a.ge, 0), 0, 0);
      j.pied.rotation.x = d(a.pied, 0);
    }
    // visage
    this.visage(d(q.sourire, .35), clamp(d(q.parle, 0)), d(q.triste, 0), d(q.sourcilsHaut, 0), d(q.fache, 0), d(q.blase, 0));
    const ouvY = clamp(d(q.yeux, 1)), sour = d(q.sourire, .35);
    const gx = d(q.regardX, 0), gy = d(q.regardY, 0);
    for (const y of this.yeux) {
      y.globe.rotation.set(-gy * .35, gx * .45 - y.s * .12, 0);
      y.sup.rotation.x = mix(.8, -.42, ouvY) + gy * -.15;
      y.inf.rotation.x = .66 - Math.max(0, sour) * .22 - (1 - ouvY) * .05;
    }
    this.ombre.visible = d(q.ombreSol, assis < .5);
    this.ombre.material.opacity = .32 * clamp(1 - d(q.saut, 0) * 3);
  }
}
/* découpe chaque triangle en n² petits triangles (pour pouvoir courber une forme plate) */
function subdiviser(geo, n) {
  const p = geo.attributes.position, out = [], A = new THREE.Vector3(), B = new THREE.Vector3(), C = new THREE.Vector3();
  for (let t = 0; t < p.count; t += 3) {
    A.fromBufferAttribute(p, t); B.fromBufferAttribute(p, t + 1); C.fromBufferAttribute(p, t + 2);
    const P = (i, j) => A.clone().multiplyScalar(1 - (i + j) / n).addScaledVector(B, i / n).addScaledVector(C, j / n);
    for (let i = 0; i < n; i++) for (let j = 0; j < n - i; j++) {
      out.push(P(i, j), P(i + 1, j), P(i, j + 1));
      if (i + j < n - 1) out.push(P(i + 1, j), P(i + 1, j + 1), P(i, j + 1));
    }
  }
  const g = new THREE.BufferGeometry().setFromPoints(out); g.computeVertexNormals(); return g;
}
function at(o, x, y, z) { o.position.set(x, y, z); return o; }
function capsule2(r, l) { return new THREE.CapsuleGeometry(r, Math.max(.001, l - 2 * r), 4, 10); }

/* respiration et micro-mouvements vivants, à ajouter à une pose */
export function vivant(t, graine = 0, f = 1) {
  const s = Math.sin(t * 2.1 + graine * 1.7), c = Math.sin(t * 1.3 + graine * 2.9);
  return { teteX: .025 * s * f, teteZ: .02 * c * f, roulis: .01 * c * f, ecrase: .006 * Math.sin(t * 2.4 + graine) * f };
}
/* clignement : 1 = ouvert ; clignements réguliers et déterministes */
export function cligne(t, graine = 0) {
  const per = 2.7 + (graine % 3) * .6, u = ((t + graine * .83) % per) / per;
  return u > .95 ? Math.abs(u - .975) / .025 * .9 + .1 : 1;
}
