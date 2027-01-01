/* BURTOS DRONE — moteur : rendu WebGL, flou de mouvement réel, post-traitement, temps musical, utilitaires.
   Chaque image est une fonction pure du temps t (rendu image par image, déterministe). */
import * as THREE from 'three';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
export { THREE };

// ---------- format ----------
export const Q = new URLSearchParams(location.search);
export const W = 1080, H = 1920, ASP = W / H;           // vertical 9:16 ; la 4K vient du rapport de pixels (x2)
export const CFG = window.BURTOS;
export const IPS = CFG.ips;

// ---------- temps musical ----------
export const B = 60 / CFG.musique.bpm;                  // durée d'un temps (s)
export const D = CFG.musique.drop;                      // le drop (s)
export const tb = k => D + k * B;                       // instant du temps musical k (0 = drop)
export const kt = t => (t - D) / B;                     // inverse : temps musical à l'instant t
export const DUREE = tb(CFG.dureeTemps);

// ---------- maths ----------
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const p = (t, a, b) => clamp((t - a) / (b - a));
export const mix = (a, b, k) => a + (b - a) * k;
export const smooth = x => x * x * (3 - 2 * x);
export const E = {
  in2: x => x * x, in3: x => x * x * x, in4: x => x ** 4, in5: x => x ** 5,
  out2: x => 1 - (1 - x) ** 2, out3: x => 1 - (1 - x) ** 3, out4: x => 1 - (1 - x) ** 4, out5: x => 1 - (1 - x) ** 5,
  io2: x => x < .5 ? 2 * x * x : 1 - (-2 * x + 2) ** 2 / 2,
  io3: x => x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2,
  io5: x => x < .5 ? 16 * x ** 5 : 1 - (-2 * x + 2) ** 5 / 2,
  outExpo: x => x >= 1 ? 1 : 1 - 2 ** (-10 * x),
  inExpo: x => x <= 0 ? 0 : 2 ** (10 * x - 10),
  back: x => 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2,
  back2: x => 1 + 4.2 * (x - 1) ** 3 + 3.2 * (x - 1) ** 2,
};
export const impulsion = (t, t0, k = 8) => (t < t0 ? 0 : Math.exp(-k * (t - t0)));
/* ressort amorti : 0 avant t0, tend vers 1 avec un léger rebond */
export const ressort = (t, t0, f = 2.2, am = 5) => (t <= t0 ? 0 : 1 - Math.exp(-am * (t - t0)) * Math.cos(2 * Math.PI * f * (t - t0)));
export const rng = seed => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let x = Math.imul(seed ^ seed >>> 15, 1 | seed); x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296; };
const hash1 = x => { const s = Math.sin(x * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
/* bruit lisse 1D (flottement du drone, tremblements) */
export const bruit = (x, g = 0) => { const i = Math.floor(x), f = smooth(x - i); return mix(hash1(i + g * 57.3), hash1(i + 1 + g * 57.3), f) * 2 - 1; };
/* courbe passant par des clés [[t, valeur], ...] (Hermite monotone : pas de dépassement) ; valeur = nombre ou tableau */
export function cle(t, L) {
  if (Array.isArray(L[0][1])) return L[0][1].map((_, j) => cle(t, L.map(([a, v]) => [a, v[j]])));
  const n = L.length; if (t <= L[0][0]) return L[0][1]; if (t >= L[n - 1][0]) return L[n - 1][1];
  let i = 0; while (t > L[i + 1][0]) i++;
  const d = j => (L[j + 1][1] - L[j][1]) / (L[j + 1][0] - L[j][0]);
  const pente = j => { if (j <= 0 || j >= n - 1) return 0; const a = d(j - 1), b = d(j); return a * b <= 0 ? 0 : 2 * a * b / (a + b); };
  const h0 = L[i + 1][0] - L[i][0], u = (t - L[i][0]) / h0, u2 = u * u, u3 = u2 * u;
  return (2 * u3 - 3 * u2 + 1) * L[i][1] + (u3 - 2 * u2 + u) * h0 * pente(i) + (-2 * u3 + 3 * u2) * L[i + 1][1] + (u3 - u2) * h0 * pente(i + 1);
}

// ---------- DOM ----------
export const h = (tag, cls, parent, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; if (parent) parent.appendChild(e); return e; };
export const css = (e, o) => { Object.assign(e.style, o); return e; };

// ---------- textures ----------
const chargeur = new THREE.TextureLoader();
export async function tex(url, { srgb = true, aniso = 8, repeat = false, mip = true } = {}) {
  const t = await chargeur.loadAsync(url);
  t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace; t.anisotropy = aniso;
  if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  if (!mip) { t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; }
  return t;
}
export const json = async url => (await fetch(url)).json();
/* halo radial doux (sprite additif) */
export function texHalo(taille = 256, courbe = 2.2) {
  const c = document.createElement('canvas'); c.width = c.height = taille;
  const g = c.getContext('2d'), d = g.createImageData(taille, taille);
  for (let y = 0; y < taille; y++) for (let x = 0; x < taille; x++) {
    const r = Math.hypot(x - taille / 2 + .5, y - taille / 2 + .5) / (taille / 2), v = Math.max(0, 1 - r) ** courbe, i = (y * taille + x) * 4;
    d.data[i] = d.data[i + 1] = d.data[i + 2] = 255; d.data[i + 3] = v * 255;
  }
  g.putImageData(d, 0, 0);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.NoColorSpace; return t;
}

// ---------- rendu ----------
export let renderer, bloom;
let rtScene, rtSomme, rtFin, demi, quad, camQuad, matCopie, matZoom, matFinal, PW, PH;
const SOMMET = 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }';
const SAIN = 'vec3 sain(vec3 c){ return (any(isnan(c)) || any(isinf(c))) ? vec3(0.) : clamp(c, vec3(0.), vec3(64.)); }';
const FINAL = {
  tDiffuse: { value: null }, res: { value: new THREE.Vector2(1, 1) }, zoom: { value: 0 }, zoomC: { value: new THREE.Vector2(.5, .5) },
  ca: { value: 0 }, flash: { value: 0 }, flashCol: { value: new THREE.Color(1, 1, 1) }, expo: { value: 1 }, sat: { value: 1 },
  vign: { value: .4 }, grain: { value: .03 }, graine: { value: 0 }, noir: { value: 0 }, teinte: { value: new THREE.Vector3(1, 1, 1) }, contraste: { value: 1 },
  leak: { value: 0 }, leakPos: { value: new THREE.Vector2(.5, .5) }, glitch: { value: 0 }, bary: { value: 0 },
};
/* étalonnage : courbe « neutre » (Khronos PBR Neutral) — la couleur des photos de produits reste celle des affiches */
const FRAG_FINAL = `
  uniform sampler2D tDiffuse; uniform vec2 res, zoomC, leakPos; uniform float zoom, ca, flash, expo, sat, vign, grain, graine, noir, contraste, leak, glitch, bary; uniform vec3 flashCol, teinte;
  varying vec2 vUv; ${SAIN}
  vec3 neutre(vec3 c){ float x = min(c.r, min(c.g, c.b)); float o = x < .08 ? x - 6.25*x*x : .04; c -= o; float pk = max(c.r, max(c.g, c.b));
    const float s = .76, d = .24; if (pk < s) return c; float n = 1. - d*d/(pk + d - s); c *= n/pk; float g = 1. - 1./(.15*(pk - n) + 1.); return mix(c, vec3(n), g); }
  vec3 srgb(vec3 c){ return mix(c*12.92, 1.055*pow(c, vec3(1./2.4)) - .055, step(.0031308, c)); }
  float hash(vec2 p){ p = fract(p*vec2(123.34, 456.21)); p += dot(p, p+45.32); return fract(p.x*p.y); }
  vec3 lire(vec2 uv, vec2 d){ return ca > 1e-5 ? sain(vec3(texture2D(tDiffuse, uv + d*ca).r, texture2D(tDiffuse, uv).g, texture2D(tDiffuse, uv - d*ca).b)) : sain(texture2D(tDiffuse, uv).rgb); }
  void main(){
    vec2 uv = vUv;
    if (abs(bary) > 1e-4) { vec2 q = (uv - .5) * vec2(res.x/res.y, 1.); uv = .5 + (uv - .5) * (1. + bary * (dot(q, q) - .33)); }
    if (glitch > 1e-3) { float b = floor(uv.y*38.), n = hash(vec2(b, graine)); uv.x += (n - .5) * glitch * step(.72, hash(vec2(b*3.1, graine + 4.))) * .12; }
    vec2 d = uv - zoomC; float L = length(d * vec2(res.x/res.y, 1.)); vec2 dir = normalize(d + 1e-5) * (.25 + L);
    vec3 col = vec3(0.);
    col = lire(uv, dir);
    col *= expo * teinte; col += flashCol * flash;
    vec2 lq = (uv - leakPos) * vec2(res.x/res.y, 1.); col += vec3(1., .5, .1) * leak * exp(-dot(lq, lq) * 12.);
    vec2 q = (vUv - .5) * vec2(res.x/res.y, 1.); col *= mix(1., smoothstep(1.02, .22, length(q)*1.35), vign);
    col = neutre(max(col, 0.));
    float l = dot(col, vec3(.2126, .7152, .0722)); col = max(mix(vec3(l), col, sat), 0.);
    col = srgb(clamp(col, 0., 1.)); col = (col - .5) * contraste + .5;
    float gr = hash(floor(uv*res*.5) + graine) - .5; l = clamp(l, 0., 1.); col += gr * grain * (1.1 - l);
    gl_FragColor = vec4(clamp(col, 0., 1.) * (1. - noir), 1.);
  }`;
/* flou radial (coup de zoom) : 14 lectures, décalées d'un pixel à l'autre */
const FRAG_ZOOM = `uniform sampler2D tDiffuse; uniform vec2 res, zoomC; uniform float zoom, graine; varying vec2 vUv; ${SAIN}
  float hash(vec2 p){ p = fract(p*vec2(123.34, 456.21)); p += dot(p, p+45.32); return fract(p.x*p.y); }
  void main(){ vec2 d = vUv - zoomC; float L = length(d * vec2(res.x/res.y, 1.)), j = hash(floor(vUv*res) + graine), tot = 0.; vec3 col = vec3(0.);
    for (int i = 0; i < 14; i++) { float k = (float(i) + j)/14., w = 1. - k*.5; col += sain(texture2D(tDiffuse, zoomC + d*(1. - zoom*k*(.35 + L)*1.5)).rgb) * w; tot += w; } gl_FragColor = vec4(col/tot, 1.); }`;
const cible = (w, h2, type, samples = 0) => new THREE.WebGLRenderTarget(w, h2, { type, samples: Math.max(samples, 0), minFilter: THREE.LinearFilter, magFilter: THREE.LinearFilter, depthBuffer: samples >= 0 });

export function initialiserRendu() {
  const canvas = document.getElementById('gl');
  renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance', stencil: false });
  renderer.setPixelRatio(window.devicePixelRatio); renderer.setSize(W, H, false); css(canvas, { width: W + 'px', height: H + 'px' });
  renderer.toneMapping = THREE.NoToneMapping; renderer.autoClear = false; renderer.setClearColor(0x000000, 1);
  PW = Math.round(W * window.devicePixelRatio); PH = Math.round(H * window.devicePixelRatio);
  const ms = Number(Q.get('msaa') ?? 0), HF = THREE.HalfFloatType;
  rtScene = cible(PW, PH, HF, ms); rtSomme = cible(PW, PH, HF, -1); rtFin = cible(PW, PH, HF, -1);
  demi = { a: cible(PW >> 1, PH >> 1, HF, ms), b: cible(PW >> 1, PH >> 1, HF, -1), c: cible(PW >> 1, PH >> 1, HF, -1) };   // demi-résolution : images très floues
  camQuad = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), null); quad.frustumCulled = false;
  matCopie = new THREE.ShaderMaterial({ uniforms: { tDiffuse: { value: null }, poids: { value: 1 } }, vertexShader: SOMMET, depthTest: false, depthWrite: false, transparent: true,
    blending: THREE.CustomBlending, blendEquation: THREE.AddEquation, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor,
    fragmentShader: `uniform sampler2D tDiffuse; uniform float poids; varying vec2 vUv; ${SAIN} void main(){ gl_FragColor = vec4(sain(texture2D(tDiffuse, vUv).rgb) * poids, 1.); }` });
  matZoom = new THREE.ShaderMaterial({ uniforms: { tDiffuse: { value: null }, res: { value: new THREE.Vector2(PW, PH) }, zoomC: FINAL.zoomC, zoom: FINAL.zoom, graine: FINAL.graine }, vertexShader: SOMMET, fragmentShader: FRAG_ZOOM, depthTest: false, depthWrite: false });
  matFinal = new THREE.ShaderMaterial({ uniforms: FINAL, vertexShader: SOMMET, fragmentShader: FRAG_FINAL, depthTest: false, depthWrite: false });
  FINAL.res.value.set(PW, PH);
  const br = Number(Q.get('bloomres') || .35);
  bloom = new UnrealBloomPass(new THREE.Vector2(Math.round(PW * br), Math.round(PH * br)), .6, .5, .8); bloom.setSize(PW * br, PH * br);
  const hp = bloom.materialHighPassFilter;
  hp.fragmentShader = hp.fragmentShader.replace('vec4 texel = texture2D( tDiffuse, vUv );',
    'vec4 texel = texture2D( tDiffuse, vUv ); if ( any( isnan( texel.rgb ) ) || any( isinf( texel.rgb ) ) ) texel = vec4( 0.0 ); texel.rgb = min( max( texel.rgb, vec3( 0.0 ) ), vec3( 24.0 ) );');
  if (!hp.fragmentShader.includes('isnan')) throw new Error('filtre du halo non modifié');
}
const passe = (mat, dest, efface) => { quad.material = mat; renderer.setRenderTarget(dest); if (efface) renderer.clear(); renderer.render(quad, camQuad); };

/* flou de mouvement continu : chaque matière qui a les uniformes mvp0 et mvp1 connaît sa position à l'écran au début et à la fin de la pose ;
   elle étale ses lectures de texture le long de ce trajet (aucun dédoublement, même avec peu de sous-images) */
export const mvp = () => ({ mvp0: { value: new THREE.Matrix4() }, mvp1: { value: new THREE.Matrix4() } });
export const TAILLE = { value: new THREE.Vector2(1, 1) };      // taille du rendu en cours (pixels)
export const GLSL_VIT = `uniform mat4 mvp0, mvp1; uniform vec2 taille; varying vec2 vV;
  vec2 trajet(vec3 q){ vec4 a = mvp0 * vec4(q, 1.), b = mvp1 * vec4(q, 1.); if (a.w < .05 || b.w < .05) return vec2(0.); vec2 d = (b.xy/b.w - a.xy/a.w)*.5*taille; return d * min(1., .28*taille.y/max(length(d), 1.)); }`;
const VPM = new THREE.Matrix4();
function noter(s, nom) {
  const c = s.camera; s.scene.updateMatrixWorld(); c.updateMatrixWorld(); VPM.copy(c.projectionMatrix); if (c.userData.dy) VPM.elements[9] -= c.userData.dy; VPM.multiply(c.matrixWorldInverse);
  s.scene.traverse(o => { const u = o.material && o.material.uniforms; if (u && u[nom]) u[nom].value.multiplyMatrices(VPM, o.matrixWorld); });
}

// ---------- scènes ----------
export const scenes = [];
export const ajouter = s => scenes.push(s);
/* temps déformé (ralentis et accélérations) : clés [temps musical réel, temps musical de la scène] ; hors des clés : inchangé */
export function remap(t) {
  for (const L of CFG.vitesse || []) { const k = kt(t); if (k >= L[0][0] && k <= L[L.length - 1][0]) return tb(cle(k, L)); }
  return t;
}
/* effets sur les accents de la musique : coup de zoom, rotation, secousse, aberration, lumière */
function effetsMusique(t) {
  const r = { punch: 0, rot: 0, sx: 0, sy: 0, ca: 0, expo: 0, leak: 0, lx: .5, ly: .3 }; let meilleur = 0;
  (CFG.accents || []).forEach(([k, f], i) => {
    const d = t - tb(k); if (d < 0 || d > 1.2) return;
    r.punch += .085 * f * Math.exp(-9 * d); r.rot += (i % 2 ? 1 : -1) * .02 * f * Math.exp(-8 * d) * Math.cos(d * 17);
    if (f >= .7) { const a = hash1(k) * 6.283, amp = 22 * f * Math.exp(-10 * d); r.sx += Math.cos(a + d * 42) * amp; r.sy += Math.sin(a * 1.7 + d * 35) * amp; }
    r.ca += .007 * f * Math.exp(-11 * d); r.expo += .16 * f * Math.exp(-13 * d);
    const lk = f >= .85 ? f * Math.exp(-7 * d) : 0; if (lk > meilleur) { meilleur = lk; r.leak = .16 * lk; r.lx = i % 2 ? .02 : .98; r.ly = .06 + hash1(k + 7.7) * .3; }
  });
  (CFG.pulsations || []).forEach(([k0, k1, f]) => { const kk = Math.floor(kt(t) + 1e-6); if (kk >= k0 && kk <= k1) { const e = Math.exp(-9 * (t - tb(kk))); r.punch += .018 * f * e; r.expo += .05 * f * e; } });
  return r;
}
const visibles = sc => sc.traverse(o => {                  // un objet d'opacité nulle n'est pas dessiné (gain important en rendu logiciel 4K)
  const m = o.material; if (!m || Array.isArray(m)) return;
  const a = m.uniforms && m.uniforms.alpha ? m.uniforms.alpha.value : m.transparent ? m.opacity : 1; o.visible = !o.userData.cache && a > .002;
});

/* durée de la pose (s) : réglage général, raccourci par une scène quand l'image doit rester lisible malgré la vitesse */
export const pose = (s, t) => (CFG.obturateur || .5) / IPS * (s.obtu ? s.obtu(t) : 1);
let derniere = null;
export const sousImage = { i: 0, n: 1 };                // numéro de la sous-image en cours (le flou d'objectif tourne d'une sous-image à l'autre)
export function rendre(t) {
  t = clamp(t, 0, DUREE - 1e-4); const ts = remap(t);
  const s = scenes.find(x => ts >= x.t0 && ts < x.t1) || scenes[scenes.length - 1];
  for (const o of scenes) if (o.dom) o.dom.style.display = o === s ? 'block' : 'none';
  derniere = s;
  // flou de mouvement : n sous-images réparties sur l'ouverture de l'obturateur, additionnées en lumière linéaire
  const n = Math.max(1, Math.round((s.sous ? s.sous(ts) : 1) * Number(Q.get('qsous') || 1))), obt = pose(s, ts);
  const jit = [[.125, -.375], [-.125, .375], [.375, .125], [-.375, -.125], [.25, .25], [-.25, -.25], [.06, .44], [-.44, .06]];
  const petit = PW > 1500 && s.demi && s.demi(ts) && !Q.get('plein'), rA = petit ? demi.a : rtScene, rB = petit ? demi.b : rtSomme, rC = petit ? demi.c : rtFin, LW = rA.width, LH = rA.height;
  renderer.setRenderTarget(rB); renderer.clear(); TAILLE.value.set(LW, LH);
  let fx = {};
  for (let i = 0; i < n; i++) {
    const inst = x => clamp(remap(clamp(t + x * obt, 0, DUREE - 1e-4)), s.t0, s.t1 - 1e-5), ti = n === 1 ? ts : inst((i + .5) / n - .5);
    let d0 = inst(i / n - .5), d1 = inst((i + 1) / n - .5); for (const c of s.coupes || []) { if (ti >= c) d0 = Math.max(d0, c + 1e-5); else d1 = Math.min(d1, c - 1e-5); }        // le trajet ne traverse jamais une coupe
    if (s.camera.clearViewOffset) s.camera.clearViewOffset(); s.update(d0); noter(s, 'mvp0'); s.update(d1); noter(s, 'mvp1');
    fx = s.update(ti) || {}; visibles(s.scene);
    if (n > 1) { const j = jit[i % 8]; s.camera.setViewOffset(LW, LH, j[0], j[1], LW, LH); } else s.camera.clearViewOffset && s.camera.clearViewOffset();
    if (s.camera.userData.dy) { s.camera.projectionMatrix.elements[9] -= s.camera.userData.dy; s.camera.projectionMatrixInverse.copy(s.camera.projectionMatrix).invert(); }   // décentrement vertical de l'objectif
    sousImage.i = i; sousImage.n = n; if (s.avantRendu) s.avantRendu(i, n, LW, LH);
    renderer.setRenderTarget(rA); renderer.clear(); renderer.render(s.scene, s.camera);
    matCopie.uniforms.tDiffuse.value = rA.texture; matCopie.uniforms.poids.value = 1 / n; passe(matCopie, rB, false);
  }
  if (n > 1) fx = s.update(ts) || {};                     // textes et habillage à l'instant exact de l'image
  const m = Q.get('sanseffets') ? { punch: 0, rot: 0, sx: 0, sy: 0, ca: 0, expo: 0, leak: 0, lx: .5, ly: .3 } : effetsMusique(t);
  const att = fx.calme ?? 1;
  bloom.strength = fx.bloom ?? .35; bloom.radius = fx.rayon ?? .55; bloom.threshold = fx.seuil ?? .9;
  if (bloom.strength > .002) bloom.render(renderer, null, rB, 0, false);
  const u = FINAL; u.graine.value = (Math.round(t * IPS) % 977) * 1.618; u.zoom.value = fx.zoom || 0; u.zoomC.value.set(fx.zx ?? .5, fx.zy ?? .5); u.tDiffuse.value = rB.texture;
  if (u.zoom.value > .004) { matZoom.uniforms.tDiffuse.value = rB.texture; matZoom.uniforms.res.value.set(LW, LH); passe(matZoom, rC, true); u.tDiffuse.value = rC.texture; }
  u.ca.value = (fx.ca ?? .0006) + m.ca * att;
  u.flash.value = fx.flash || 0; u.flashCol.value.set(fx.flashCol ?? 0xffffff); u.expo.value = (fx.expo ?? 1) * (1 + m.expo * att); u.sat.value = fx.sat ?? 1.02;
  u.vign.value = fx.vign ?? .4; u.grain.value = fx.grain ?? .035; u.noir.value = fx.noir || 0; u.contraste.value = fx.contraste ?? 1.03;
  u.teinte.value.set(...(fx.teinte || [1, 1, 1])); u.leak.value = m.leak * att; u.leakPos.value.set(m.lx, 1 - m.ly); u.glitch.value = fx.glitch || 0; u.bary.value = fx.bary || 0;
  passe(matFinal, null, true);
  // caméra virtuelle : coup de zoom + rotation + secousse, sans jamais laisser voir de bord noir
  const tx = m.sx * att, ty = m.sy * att, th = m.rot * att, c = Math.cos(th), sn = Math.abs(Math.sin(th));
  const couvre = Math.max((W * c + H * sn + 2 * Math.abs(tx)) / W, (W * sn + H * c + 2 * Math.abs(ty)) / H), ech = Math.max(1 + m.punch * att, couvre);
  document.getElementById('scene').style.transform = ech > 1.0001 ? `translate(${tx.toFixed(2)}px,${ty.toFixed(2)}px) rotate(${th.toFixed(5)}rad) scale(${ech.toFixed(4)})` : '';
}
