/* BURTOS 3D — moteur : rendu WebGL, post-traitement, temps musical, utilitaires.
   Chaque image est une fonction pure du temps t (rendu image par image, déterministe). */
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
export { THREE };

// ---------- format ----------
export const Q = new URLSearchParams(location.search);
export const V = Q.get('format') === 'v';
export const W = V ? 1080 : 1920, H = V ? 1920 : 1080, ASP = W / H;
export const CFG = window.BURTOS3D;
export const F = (h, v) => (V ? v : h);
// zone sûre des réseaux (version Snapchat : ?zone=snap) : textes et contacts gardés hors des bandes masquées
// par l'interface de l'app (≈ 150 px en haut et 340 px en bas d'une image 1080×1920)
export const ZONE_SURE = Q.get('zone') === 'snap';

// ---------- temps musical ----------
export const B = 60 / CFG.musique.bpm;          // durée d'un temps (s)
export const D = CFG.musique.drop;              // le drop (s)
export const tb = k => D + k * B;               // instant du temps musical k (0 = drop)
export const DUREE = tb(CFG.dureeTemps);

// ---------- maths ----------
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const p = (t, a, b) => clamp((t - a) / (b - a));
export const mix = (a, b, k) => a + (b - a) * k;
export const smooth = x => x * x * (3 - 2 * x);
export const E = {
  in2: x => x * x, in3: x => x * x * x, in4: x => x ** 4,
  out2: x => 1 - (1 - x) ** 2, out3: x => 1 - (1 - x) ** 3, out4: x => 1 - (1 - x) ** 4, out5: x => 1 - (1 - x) ** 5,
  io2: x => x < .5 ? 2 * x * x : 1 - (-2 * x + 2) ** 2 / 2,
  io3: x => x < .5 ? 4 * x ** 3 : 1 - (-2 * x + 2) ** 3 / 2,
  io5: x => x < .5 ? 16 * x ** 5 : 1 - (-2 * x + 2) ** 5 / 2,
  expo: x => x <= 0 ? 0 : x >= 1 ? 1 : x < .5 ? 2 ** (20 * x - 10) / 2 : (2 - 2 ** (-20 * x + 10)) / 2,
  outExpo: x => x >= 1 ? 1 : 1 - 2 ** (-10 * x),
  inExpo: x => x <= 0 ? 0 : 2 ** (10 * x - 10),
  back: x => 1 + 2.70158 * (x - 1) ** 3 + 1.70158 * (x - 1) ** 2,
  back2: x => 1 + 4.2 * (x - 1) ** 3 + 3.2 * (x - 1) ** 2,
};
export const impulsion = (t, t0, k = 8) => (t < t0 ? 0 : Math.exp(-k * (t - t0)));
export const rng = seed => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let x = Math.imul(seed ^ seed >>> 15, 1 | seed); x = x + Math.imul(x ^ x >>> 7, 61 | x) ^ x; return ((x ^ x >>> 14) >>> 0) / 4294967296; };
/* ralenti : intègre une vitesse variable. cles = [[t, vitesse], ...] (vitesse interpolée linéairement) */
export function ralenti(t, cles) {
  let acc = 0;
  for (let i = 0; i < cles.length - 1; i++) {
    const [ta, va] = cles[i], [tb2, vb] = cles[i + 1];
    if (t <= ta) break;
    const te = Math.min(t, tb2), u = (te - ta) / (tb2 - ta);
    acc += (te - ta) * (va + (va + (vb - va) * u)) / 2;
  }
  const [tl, vl] = cles[cles.length - 1];
  if (t > tl) acc += (t - tl) * vl;
  return acc;
}
export const geoVec = (lat, lon, r = 1) => {        // position sur la sphère (texture équirectangulaire three.js)
  const a = THREE.MathUtils.degToRad(lat), b = THREE.MathUtils.degToRad(lon);
  return new THREE.Vector3(r * Math.cos(a) * Math.cos(b), r * Math.sin(a), -r * Math.cos(a) * Math.sin(b));
};

// ---------- DOM ----------
export const h = (tag, cls, parent, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; if (parent) parent.appendChild(e); return e; };
export const css = (e, o) => { Object.assign(e.style, o); return e; };
/* « UN *MOT* JAUNE » -> conteneur de mots ; chaque mot contient des lettres (pour les animations) */
export function ligne(parent, texte, cls, parLettre = true) {
  const c = h('div', 'ligne ' + (cls || ''), parent);
  c.mots = []; c.lettres = [];
  texte = texte.replace(/\s*\|\s*/g, V ? ' | ' : ' ');          // « | » = retour à la ligne en format vertical
  texte.split(' ').forEach(m => {
    if (m === '|') { h('span', 'saut', c); return; }
    const jaune = /^\*.*\*$/.test(m); m = m.replace(/\*/g, '');
    const mot = h('span', 'mot' + (jaune ? ' j' : ''), c);
    if (parLettre) [...m].forEach(ch => c.lettres.push(h('span', 'l', mot, ch)));
    else mot.textContent = m;
    c.mots.push(mot);
  });
  return c;
}
/* apparitions typographiques */
export function lettresMontent(el, t, t0, duree = .5, ecart = .022, amp = 1) {
  el.lettres.forEach((l, i) => {
    const k = p(t, t0 + i * ecart, t0 + i * ecart + duree), e = E.out4(k);
    l.style.opacity = clamp(k * 2.2);
    l.style.transform = `translate3d(0,${(1 - e) * 0.55 * amp}em,0) rotateX(${(1 - e) * -70}deg)`;
  });
}
export function motsClaquent(el, t, t0, ecart = .07, duree = .32, depart = 1.8) {
  el.mots.forEach((m, i) => {
    const k = p(t, t0 + i * ecart, t0 + i * ecart + duree), e = E.back(k);
    m.style.opacity = clamp(k * 3);
    m.style.transform = `translate3d(0,${(1 - e) * 40}px,0) scale(${mix(depart, 1, E.out3(k))})`;
    m.style.filter = k > 0 && k < 1 ? `blur(${(1 - E.out3(k)) * 10}px)` : '';
  });
}
export function disparait(el, t, t0, duree = .35) {
  const k = p(t, t0, t0 + duree); if (k <= 0) return 1;
  el.style.opacity = 1 - k; el.style.filter = k > 0 ? `blur(${k * 14}px)` : ''; el.style.transform = (el.dataset.tf || '') + ` scale(${1 + k * .12})`;
  return 1 - k;
}

// ---------- textures ----------
const chargeur = new THREE.TextureLoader();
export async function tex(url, { srgb = true, aniso = 8, repeat = false, mip = true } = {}) {
  const t = await chargeur.loadAsync(url);
  t.colorSpace = srgb ? THREE.SRGBColorSpace : THREE.NoColorSpace;
  t.anisotropy = aniso;
  if (repeat) t.wrapS = t.wrapT = THREE.RepeatWrapping;
  if (!mip) { t.generateMipmaps = false; t.minFilter = THREE.LinearFilter; }
  return t;
}
/* halo radial doux (sprite additif) */
export function texHalo(taille = 256, courbe = 2.2) {
  const c = document.createElement('canvas'); c.width = c.height = taille;
  const g = c.getContext('2d'), d = g.createImageData(taille, taille);
  for (let y = 0; y < taille; y++) for (let x = 0; x < taille; x++) {
    const r = Math.hypot(x - taille / 2 + .5, y - taille / 2 + .5) / (taille / 2);
    const v = Math.max(0, 1 - r) ** courbe;
    const i = (y * taille + x) * 4; d.data[i] = d.data[i + 1] = d.data[i + 2] = 255; d.data[i + 3] = v * 255;
  }
  g.putImageData(d, 0, 0);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.NoColorSpace; return t;
}

// ---------- rendu ----------
export let renderer, composer, bloom, final, renderPass;
const FINAL = {
  uniforms: {
    tDiffuse: { value: null }, res: { value: new THREE.Vector2(1, 1) }, zoom: { value: 0 }, zoomC: { value: new THREE.Vector2(.5, .5) },
    ca: { value: 0.0006 }, flash: { value: 0 }, flashCol: { value: new THREE.Color(1, 1, 1) }, expo: { value: 1 }, sat: { value: 1.05 },
    vign: { value: .55 }, grain: { value: .035 }, graine: { value: 0 }, noir: { value: 0 }, teinte: { value: new THREE.Vector3(1, 1, 1) }, contraste: { value: 1.04 },
    leak: { value: 0 }, leakPos: { value: new THREE.Vector2(.5, .5) },
  },
  vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: `
    uniform sampler2D tDiffuse; uniform vec2 res, zoomC, leakPos; uniform float zoom, ca, flash, expo, sat, vign, grain, graine, noir, contraste, leak; uniform vec3 flashCol, teinte;
    varying vec2 vUv;
    vec3 aces(vec3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14), 0., 1.); }
    vec3 srgb(vec3 c){ return mix(c*12.92, 1.055*pow(c, vec3(1./2.4)) - .055, step(.0031308, c)); }
    float hash(vec2 p){ p = fract(p*vec2(123.34, 456.21)); p += dot(p, p+45.32); return fract(p.x*p.y); }
    vec3 sain(vec3 c){ return (any(isnan(c)) || any(isinf(c))) ? vec3(0.) : min(max(c, vec3(0.)), vec3(64.)); }
    vec3 lire(vec2 uv, vec2 d){ return sain(vec3(texture2D(tDiffuse, uv + d*ca).r, texture2D(tDiffuse, uv).g, texture2D(tDiffuse, uv - d*ca).b)); }
    void main(){
      vec2 uv = vUv, d = uv - zoomC; float L = length(d * vec2(res.x/res.y, 1.));
      vec2 dir = normalize(d + 1e-5) * (.35 + L);
      vec3 col = vec3(0.);
      if (zoom > .0005) {
        float tot = 0.;
        for (int i = 0; i < 18; i++) { float k = float(i)/17.; float w = 1. - k*.6; col += lire(zoomC + d*(1. - zoom*k*L*1.6), dir) * w; tot += w; }
        col /= tot;
      } else col = lire(uv, dir);
      #ifdef DIAG
        vec3 brut = texture2D(tDiffuse, uv).rgb;
        if (any(isnan(brut))) { gl_FragColor = vec4(1., 0., 1., 1.); return; }
        if (any(isinf(brut))) { gl_FragColor = vec4(0., 1., 1., 1.); return; }
        if (max(brut.r, max(brut.g, brut.b)) > 6.) { gl_FragColor = vec4(0., 1., 0., 1.); return; }
      #endif
      col *= expo * teinte;
      col += flashCol * flash;
      vec2 lq = (uv - leakPos) * vec2(res.x/res.y, 1.); col += vec3(1., .5, .1) * leak * exp(-dot(lq, lq) * 12.);   // lueur chaude sur les coups
      col = aces(col);
      float l = dot(col, vec3(.2126, .7152, .0722)); col = mix(vec3(l), col, sat);
      col = (col - .5) * contraste + .5;
      col = srgb(clamp(col, 0., 1.));
      vec2 q = (uv - .5) * vec2(res.x/res.y, 1.); float v = smoothstep(1.15, .35, length(q) * (res.x > res.y ? 1. : 1.6));
      col *= mix(1., v, vign);
      col += (hash(uv*res + graine) - .5) * grain;
      gl_FragColor = vec4(col * (1. - noir), 1.);
    }`,
};
export function initialiserRendu() {
  const canvas = document.getElementById('gl');
  renderer = new THREE.WebGLRenderer({ canvas, antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance', stencil: false });
  renderer.setPixelRatio(window.devicePixelRatio); renderer.setSize(W, H, false);
  css(canvas, { width: W + 'px', height: H + 'px' });
  renderer.toneMapping = THREE.NoToneMapping;
  const pw = Math.round(W * window.devicePixelRatio), ph = Math.round(H * window.devicePixelRatio);
  const rt = new THREE.WebGLRenderTarget(pw, ph, { type: Q.get('rt') === '8' ? THREE.UnsignedByteType : THREE.HalfFloatType, samples: Number(Q.get('msaa') ?? 4) });
  composer = new EffectComposer(renderer, rt);
  composer.setPixelRatio(1); composer.setSize(pw, ph);
  renderPass = new RenderPass(new THREE.Scene(), new THREE.PerspectiveCamera());
  composer.addPass(renderPass);
  const br = Number(Q.get('bloomres') || .35);                 // résolution de travail du halo lumineux (fraction de l'image)
  bloom = new UnrealBloomPass(new THREE.Vector2(Math.round(pw * br), Math.round(ph * br)), .6, .5, .8);
  // le filtre d'entrée du halo ignore les pixels invalides (NaN / infini) : sinon ils s'étalent en taches carrées
  const hp = bloom.materialHighPassFilter;
  hp.fragmentShader = hp.fragmentShader.replace('vec4 texel = texture2D( tDiffuse, vUv );',
    'vec4 texel = texture2D( tDiffuse, vUv ); if ( any( isnan( texel.rgb ) ) || any( isinf( texel.rgb ) ) ) texel = vec4( 0.0 ); texel.rgb = min( max( texel.rgb, vec3( 0.0 ) ), vec3( 64.0 ) );');
  if (!hp.fragmentShader.includes('isnan')) throw new Error('filtre du halo non modifié');
  hp.needsUpdate = true;
  composer.addPass(bloom);
  if (Q.get('diag')) { FINAL.defines = { DIAG: 1 }; }
  final = new ShaderPass(FINAL); final.uniforms.res.value.set(pw, ph);
  composer.addPass(final);
}

// ---------- scènes ----------
export const scenes = [];
export const ajouter = s => scenes.push(s);
let derniere = null;
// ---------- vitesse variable (ralentis rythmiques) ----------
export function remap(t) {
  for (const [k0, k1, a, type] of CFG.ralentis || []) {
    if (t < tb(k0) || t >= tb(k1)) continue;
    const k = Math.floor((t - D) / B + 1e-9), u = (t - tb(k)) / B;
    if (type !== 'doux') return tb(k) + B * (a * u + (1 - a) * u * u * u);
    // « doux » : vitesse continue 1 - A·cos(2πu) (ralenti sur chaque temps, accélération entre deux temps),
    // avec une entrée (premier temps) et une sortie (dernier temps) progressives : jamais de saut de vitesse
    const A = 1 - a, w = 2 * Math.PI, sn = Math.sin(w * u), cs = Math.cos(w * u);
    const premier = k === k0, dernier = k === k1 - 1;
    let s;
    if (premier && dernier) s = u;
    else if (premier) s = u - A * (u * sn / w + (cs - 1) / (w * w));
    else if (dernier) s = u - A * (sn / w - u * sn / w - (cs - 1) / (w * w));
    else s = u - A * sn / w;
    return tb(k) + B * s;
  }
  return t;
}
// ---------- effets sur les accents de la musique ----------
const hash = x => { const s = Math.sin(x * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
function effetsMusique(t) {
  const r = { punch: 0, rot: 0, sx: 0, sy: 0, ca: 0, expo: 0, flou: 0, flash: 0, leak: 0, lx: .5, ly: .3 };
  let meilleur = 0;
  (CFG.accents || []).forEach(([k, f0], i) => {
    const d = t - tb(k); if (d < 0 || d > 1.2) return;
    const att = (CFG.attenuation || []).find(([a, b]) => k >= a && k < b);
    const f = f0 * (att ? att[2] : 1), fc = f0 * (att ? (att[3] ?? att[2]) : 1);   // f : mouvements (zoom, rotation, secousse) ; fc : couleur et lumière
    const e = Math.exp(-11 * d);
    r.punch += .13 * f * e;                                                   // coup de zoom
    r.rot += (i % 2 ? 1 : -1) * .04 * f * Math.exp(-8 * d) * Math.cos(d * 17);   // coup de rotation (± 2,3°) qui revient en oscillant
    if (f0 >= .7) { const a = hash(k) * 6.283, amp = 30 * f * Math.exp(-10 * d); r.sx += Math.cos(a + d * 42) * amp; r.sy += Math.sin(a * 1.7 + d * 35) * amp; }
    r.ca += .016 * fc * Math.exp(-12 * d); r.expo += .14 * fc * Math.exp(-16 * d); r.flou += .07 * f * Math.exp(-16 * d);   // (pas d'éclat additif : il délave les noirs)
    const lk = f0 >= .85 ? fc * Math.exp(-7 * d) : 0; if (lk > meilleur) { meilleur = lk; r.leak = .25 * lk; r.lx = i % 2 ? .02 : .98; r.ly = .04 + hash(k + 7.7) * .3; }   // lueur dans un coin, alternée
  });
  const P = CFG.pulsations;
  if (P) {
    const kk = Math.floor((t - D) / B), d = t - tb(kk);
    const exclu = (P.sauf || []).some(([a, b]) => kk >= a && kk <= b);
    if (kk >= P.debut && kk <= P.fin && !exclu) { const e = Math.exp(-10 * d); r.punch += .02 * (P.force / .14) * e; r.expo += .08 * e; }
  }
  return r;
}
// coupes de cadrage sur les temps (« zoom cuts ») : [premier temps, dernier temps, [[échelle, décalage x, décalage y], ...]]
function cadrage(t) {
  for (const [k0, k1, liste] of CFG.coupes || []) {
    if (t >= tb(k0) && t < tb(k1)) { const j = Math.floor((t - tb(k0)) / B + 1e-9); return liste[j % liste.length]; }
  }
  return [1, 0, 0];
}

export function rendre(t) {
  t = clamp(t, 0, DUREE - 1e-4);
  const tSortie = t;
  t = remap(t);                                                  // temps de la scène (ralentis)
  const vitesse = (remap(Math.min(tSortie + .005, DUREE - 1e-4)) - remap(Math.max(tSortie - .005, 0))) / .01;
  const s = scenes.find(s => t >= s.t0 && t < s.t1) || scenes[scenes.length - 1];
  for (const o of scenes) if (o.dom) o.dom.style.display = o === s ? 'block' : 'none';
  if (derniere !== s && s.entree) s.entree();
  derniere = s;
  const fx = s.update(t) || {};
  renderPass.scene = s.scene; renderPass.camera = s.camera;
  // les objets transparents à opacité nulle ne sont pas dessinés (gain important en rendu logiciel 4K)
  s.scene.traverse(o => {
    const m = o.material; if (!m || Array.isArray(m)) return;
    let a = 1;
    if (m.uniforms && m.uniforms.alpha) a = m.uniforms.alpha.value;
    else if (m.transparent) a = m.opacity;
    if (o.userData.toujours) return;
    o.visible = o.userData.cache ? false : a > .002;
  });
  bloom.strength = Q.get('diag') ? 0 : (fx.bloom ?? .7); bloom.radius = fx.rayon ?? .55; bloom.threshold = fx.seuil ?? .85;
  const u = final.uniforms;
  u.zoom.value = fx.zoom || 0; u.zoomC.value.set(fx.zx ?? .5, fx.zy ?? .5); u.ca.value = fx.ca ?? .0008;
  u.flash.value = fx.flash || 0; u.flashCol.value.set(fx.flashCol || 0xffffff); u.expo.value = fx.expo ?? 1; u.sat.value = fx.sat ?? 1.06;
  u.vign.value = fx.vign ?? .6; u.grain.value = fx.grain ?? .03; u.graine.value = (t * 30 | 0) * 1.618; u.noir.value = fx.noir || 0;
  u.contraste.value = fx.contraste ?? 1.04;
  if (fx.teinte) u.teinte.value.set(...fx.teinte); else u.teinte.value.set(1, 1, 1);
  // effets synchronisés sur la musique (temps de sortie) + flou de vitesse pendant les accélérations
  const m = Q.get('sanseffets') ? { punch: 0, rot: 0, sx: 0, sy: 0, ca: 0, expo: 0, flou: 0, flash: 0, leak: 0, lx: .5, ly: .3 } : effetsMusique(tSortie);
  u.zoom.value += m.flou + Math.max(0, vitesse - 1.25) * .04; u.ca.value += m.ca; u.expo.value *= 1 + m.expo;
  if (m.flash > 1e-3) {                                                         // éclat blanc chaud, mélangé à l'éclat de la scène
    const fs = u.flash.value, cs = u.flashCol.value.clone(), cm = new THREE.Color(1, .9, .68);
    u.flash.value = fs + m.flash; u.flashCol.value.copy(cs.multiplyScalar(fs).add(cm.multiplyScalar(m.flash)).multiplyScalar(1 / (fs + m.flash)));
  }
  u.leak.value = m.leak; u.leakPos.value.set(m.lx, 1 - m.ly);
  // caméra virtuelle : coup de zoom + rotation + secousse + coupes de cadrage, sans jamais laisser voir de bord noir
  const [sc, ox, oy] = Q.get('sanseffets') ? [1, 0, 0] : cadrage(tSortie);
  const tx = m.sx + ox * W, ty = m.sy + oy * H, th = m.rot, c = Math.cos(th), sn = Math.abs(Math.sin(th));
  const couvre = Math.max((W * c + H * sn + 2 * Math.abs(tx)) / W, (W * sn + H * c + 2 * Math.abs(ty)) / H);
  const ech = Math.max(sc * (1 + m.punch), couvre);
  const cont = document.getElementById('scene');
  cont.style.transform = (ech > 1.0001 || Math.abs(tx) + Math.abs(ty) > .01 || Math.abs(th) > 1e-5) ? `translate(${tx.toFixed(2)}px,${ty.toFixed(2)}px) rotate(${th.toFixed(5)}rad) scale(${ech.toFixed(4)})` : '';
  u.graine.value = (tSortie * 30 | 0) * 1.618;
  if (Q.get('chrono')) {
    const gl = renderer.getContext(), px = new Uint8Array(4), sync = () => gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px);
    const T = []; let t0 = performance.now();
    composer.passes.forEach(pa => { pa.__r = pa.__r || pa.render.bind(pa); pa.render = (...a) => { pa.__r(...a); sync(); const t1 = performance.now(); T.push(Math.round(t1 - t0)); t0 = t1; }; });
    composer.render(); window.CHRONO = T;
    composer.passes.forEach(pa => { pa.render = pa.__r; });
  } else composer.render();
}
