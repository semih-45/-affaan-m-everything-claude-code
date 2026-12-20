/* STYLO 3D — moteur : rendu WebGL, matériaux « pâte à modeler », utilitaires de temps et d'animation.
   Chaque image est une fonction pure du temps t (rendu image par image, déterministe). */
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
export { THREE };

export const Q = new URLSearchParams(location.search);
export const W = 1080, H = 1920, ASP = W / H;
export const CFG = window.STYLO;
export const DUREE = CFG.duree;

// ---------- maths et courbes ----------
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const p = (t, a, b) => clamp((t - a) / (b - a));
export const mix = (a, b, k) => a + (b - a) * k;
export const E = {
  lin: x => x,
  in2: x => x * x, in3: x => x * x * x,
  out2: x => 1 - (1 - x) ** 2, out3: x => 1 - (1 - x) ** 3, out4: x => 1 - (1 - x) ** 4, out5: x => 1 - (1 - x) ** 5,
  io2: x => x < .5 ? 2 * x * x : 1 - (-2 * x + 2) ** 2 / 2,
  io3: x => x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2,
  io4: x => x < .5 ? 8 * x ** 4 : 1 - (-2 * x + 2) ** 4 / 2,
  back: x => 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2,          // dépasse ~10 % puis revient
  backDoux: x => 1 + 2.2 * (x - 1) ** 3 + 1.2 * (x - 1) ** 2,
  inBack: x => 2.70158 * x ** 3 - 1.70158 * x * x,
  // rebond élastique amorti (apparitions « pop »)
  elast: x => x <= 0 ? 0 : x >= 1 ? 1 : 1 - Math.exp(-6.5 * x) * Math.cos(x * 10.5),
};
/* apparition avec rebond léger : 0 avant t0, ~1.08 vers t0+0.55d, 1 à la fin */
export const pop = (t, t0, d = .5) => { const k = p(t, t0, t0 + d); return k <= 0 ? 0 : E.elast(k); };
export const impulsion = (t, t0, k = 8) => (t < t0 ? 0 : Math.exp(-k * (t - t0)));
export const rng = seed => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let x = Math.imul(seed ^ seed >>> 15, 1 | seed); x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296; };
export const v3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
/* interpolation par clés : cles = [[t, valeur(s)...], ...] ; easing par segment (5e élément optionnel) */
export function cles(t, liste, ease = E.io3) {
  if (t <= liste[0][0]) return liste[0][1];
  for (let i = 0; i < liste.length - 1; i++) {
    const [ta, va] = liste[i], [tb, vb, eb] = liste[i + 1];
    if (t < tb) {
      const k = (eb || ease)((t - ta) / (tb - ta));
      return Array.isArray(va) ? va.map((x, j) => mix(x, vb[j], k)) : mix(va, vb, k);
    }
  }
  return liste[liste.length - 1][1];
}

// ---------- DOM ----------
export const h = (tag, cls, parent, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; if (parent) parent.appendChild(e); return e; };
export const css = (e, o) => { Object.assign(e.style, o); return e; };

// ---------- textures procédurales ----------
/* bruit de « pâte à modeler » : légères bosses et traces de doigts, en carte de relief */
function texPate(taille = 512) {
  const c = document.createElement('canvas'); c.width = c.height = taille;
  const g = c.getContext('2d'), r = rng(7);
  g.fillStyle = '#808080'; g.fillRect(0, 0, taille, taille);
  // grosses ondulations douces
  for (let i = 0; i < 260; i++) {
    const x = r() * taille, y = r() * taille, rad = 18 + r() * 60, v = r() < .5 ? 0 : 255;
    const gr = g.createRadialGradient(x, y, 0, x, y, rad);
    gr.addColorStop(0, `rgba(${v},${v},${v},${.05 + r() * .06})`); gr.addColorStop(1, `rgba(${v},${v},${v},0)`);
    g.fillStyle = gr;
    for (const dx of [-taille, 0, taille]) for (const dy of [-taille, 0, taille]) { g.save(); g.translate(dx, dy); g.beginPath(); g.arc(x, y, rad, 0, 7); g.fill(); g.restore(); }
  }
  // petites traces (empreintes) en arcs fins
  g.lineCap = 'round';
  for (let i = 0; i < 70; i++) {
    const x = r() * taille, y = r() * taille, rad = 10 + r() * 26, a = r() * 6.28;
    for (let k = 0; k < 4; k++) {
      g.strokeStyle = `rgba(${k % 2 ? 255 : 0},${k % 2 ? 255 : 0},${k % 2 ? 255 : 0},.05)`; g.lineWidth = 1.4;
      g.beginPath(); g.arc(x, y, rad + k * 2.4, a, a + 1.4); g.stroke();
    }
  }
  // grain fin
  const d = g.getImageData(0, 0, taille, taille);
  for (let i = 0; i < d.data.length; i += 4) { const n = (r() - .5) * 14; d.data[i] += n; d.data[i + 1] += n; d.data[i + 2] += n; }
  g.putImageData(d, 0, 0);
  const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.colorSpace = THREE.NoColorSpace; t.anisotropy = 4;
  return t;
}
let _pate = null;
export const pate = () => (_pate ||= texPate());

/* ombre de contact (dégradé radial) */
let _ombre = null;
function texOmbre() {
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const g = c.getContext('2d'), gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  gr.addColorStop(0, 'rgba(0,0,0,1)'); gr.addColorStop(.45, 'rgba(0,0,0,.55)'); gr.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.NoColorSpace; return t;
}
export function ombreContact(rx = .4, rz = .4, force = .32, couleur = 0x3a2a1a) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(rx * 2, rz * 2), new THREE.MeshBasicMaterial({ map: (_ombre ||= texOmbre()), color: couleur, transparent: true, opacity: force, depthWrite: false }));
  m.rotation.x = -Math.PI / 2; m.position.y = .004; m.renderOrder = 1; m.userData.toujours = true;
  return m;
}

/* texte sur canvas -> texture (bulles, enseignes, écrans) */
export function texTexte(lignes, { l = 1024, h = 256, taille = 96, couleur = '#1d2a33', fond = null, police = '900', interligne = 1.08, contour = 0, couleurContour = '#000', ecart = 0 } = {}) {
  const c = document.createElement('canvas'); c.width = l; c.height = h;
  const g = c.getContext('2d');
  if (fond) { g.fillStyle = fond; g.fillRect(0, 0, l, h); }
  g.font = `${police} ${taille}px Mont`; g.textAlign = 'center'; g.textBaseline = 'middle';
  if (ecart) g.letterSpacing = ecart + 'px';
  const large = Math.max(...lignes.map(s => g.measureText(s).width));            // ajuste la taille pour tenir dans la largeur
  if (large > l * .86) { taille = Math.floor(taille * l * .86 / large); g.font = `${police} ${taille}px Mont`; }
  if (lignes.length * taille * interligne > h * .82) { taille = Math.floor(h * .82 / (lignes.length * interligne)); g.font = `${police} ${taille}px Mont`; }
  const n = lignes.length, y0 = h / 2 - (n - 1) * taille * interligne / 2;
  lignes.forEach((s, i) => {
    if (contour) { g.lineJoin = 'round'; g.lineWidth = contour; g.strokeStyle = couleurContour; g.strokeText(s, l / 2, y0 + i * taille * interligne); }
    g.fillStyle = couleur; g.fillText(s, l / 2, y0 + i * taille * interligne);
  });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; t.generateMipmaps = true;
  return t;
}

// ---------- matériaux ----------
const cacheMat = new Map();
/* pâte à modeler mate : rugueuse, relief doux, aucune brillance métallique */
export function argile(couleur, { rugo = .78, relief = 1, rep = 2, brillant = false, emissif = null } = {}) {
  const cle = [couleur, rugo, relief, rep, brillant, emissif].join('|');
  if (cacheMat.has(cle)) return cacheMat.get(cle);
  const m = new THREE.MeshStandardMaterial({ color: couleur, roughness: brillant ? .22 : rugo, metalness: 0, envMapIntensity: brillant ? 1 : .55 });
  if (relief > 0) { m.bumpMap = pate(); m.bumpScale = 1.4 * relief; m.bumpMap.repeat.set(rep, rep); }
  if (emissif) { m.emissive = new THREE.Color(emissif); m.emissiveIntensity = 1; }
  cacheMat.set(cle, m); return m;
}
export const argileUnique = (couleur, o) => { const m = argile(couleur, o).clone(); return m; };
export function or() {
  return new THREE.MeshStandardMaterial({ color: 0xffc45a, metalness: 1, roughness: .26, envMapIntensity: 1.25 });
}

// ---------- géométries arrondies ----------
export const capsule = (r, l, cap = 10, rad = 18) => new THREE.CapsuleGeometry(r, l, cap, rad);
export const sphere = (r, ws = 32, hs = 24) => new THREE.SphereGeometry(r, ws, hs);
/* boîte aux arêtes arrondies (style figurine) */
export function boiteRonde(lx, ly, lz, r = .05, seg = 4) {
  const g = new THREE.BoxGeometry(lx, ly, lz, seg * 2 + 1, seg * 2 + 1, seg * 2 + 1);
  const pos = g.attributes.position, v = new THREE.Vector3(), hx = lx / 2 - r, hy = ly / 2 - r, hz = lz / 2 - r;
  for (let i = 0; i < pos.count; i++) {
    v.fromBufferAttribute(pos, i);
    const c = new THREE.Vector3(clamp(v.x, -hx, hx), clamp(v.y, -hy, hy), clamp(v.z, -hz, hz));
    const d = v.clone().sub(c); if (d.lengthSq() > 1e-12) d.normalize().multiplyScalar(r);
    v.copy(c.add(d)); pos.setXYZ(i, v.x, v.y, v.z);
  }
  g.computeVertexNormals(); return g;
}
export function mesh(geo, mat, { ombre = true, recoit = true } = {}) {
  const m = new THREE.Mesh(geo, mat); m.castShadow = ombre; m.receiveShadow = recoit; return m;
}

// ---------- rendu ----------
export let renderer, scene, camera, soleil;
export function initialiserRendu() {
  const canvas = document.getElementById('gl');
  renderer = new THREE.WebGLRenderer({ canvas, antialias: Number(Q.get('msaa') ?? 4) > 0, preserveDrawingBuffer: true, powerPreference: 'high-performance', stencil: false });
  renderer.setPixelRatio(window.devicePixelRatio); renderer.setSize(W, H, false);
  css(canvas, { width: W + 'px', height: H + 'px' });
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.NeutralToneMapping; renderer.toneMappingExposure = 1.0;
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.VSMShadowMap;

  scene = new THREE.Scene();
  scene.background = new THREE.Color(CFG.couleurs.creme);
  const pm = new THREE.PMREMGenerator(renderer);
  scene.environment = pm.fromScene(new RoomEnvironment(), .04).texture;
  scene.environmentIntensity = .9;

  camera = new THREE.PerspectiveCamera(30, ASP, .1, 200);

  // studio : ciel chaud + sol crème, lumière principale douce venue d'en haut à gauche
  const hemi = new THREE.HemisphereLight(0xfff4e6, 0xd9c6ae, 1.25); scene.add(hemi);
  soleil = new THREE.DirectionalLight(0xfff0dc, 2.4);
  soleil.castShadow = true; soleil.shadow.mapSize.set(2048, 2048);
  const sc = soleil.shadow.camera; sc.left = -5; sc.right = 5; sc.top = 5; sc.bottom = -5; sc.near = .5; sc.far = 30;
  soleil.shadow.radius = 9; soleil.shadow.blurSamples = 16; soleil.shadow.bias = -.0006; soleil.shadow.normalBias = .02;
  scene.add(soleil, soleil.target);
  const contre = new THREE.DirectionalLight(0xffe3c4, .55); contre.position.set(4, 3, -6); scene.add(contre);

  // sol infini : on ne voit que l'ombre portée sur le fond crème
  const sol = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), new THREE.ShadowMaterial({ color: 0x5a3e22, opacity: .22 }));
  sol.rotation.x = -Math.PI / 2; sol.receiveShadow = true; scene.add(sol);
}
/* la lumière principale (et son ombre) suit le point regardé par la caméra */
const DIR_SOLEIL = new THREE.Vector3(-4.5, 9, 6).normalize().multiplyScalar(14);
export function placerSoleil(cible, ouverture = 5) {
  soleil.target.position.copy(cible); soleil.position.copy(cible).add(DIR_SOLEIL);
  const sc = soleil.shadow.camera;
  if (sc.right !== ouverture) { sc.left = -ouverture; sc.right = ouverture; sc.top = ouverture; sc.bottom = -ouverture; sc.updateProjectionMatrix(); }
}
export function rendre() { renderer.render(scene, camera); }

/* projection d'un point 3D en pixels écran (1080x1920) */
export function versEcran(v) {
  const q = v.clone().project(camera);
  return { x: (q.x + 1) / 2 * W, y: (1 - q.y) / 2 * H, devant: q.z < 1 };
}
