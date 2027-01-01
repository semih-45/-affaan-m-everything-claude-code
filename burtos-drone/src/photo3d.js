/* BURTOS DRONE — photos en volume : chaque étage d'un burger (ou chaque morceau d'un tacos) est découpé dans la vraie photo
   de l'affiche, puis posé sur un relief calculé à partir de cette photo. Mise au point (flou d'objectif) calculée par pixel. */
import * as M from './moteur.js';
const { THREE, clamp } = M;

/* flou d'objectif et de mouvement : points répartis dans un disque (angle d'or) et le long du trajet de la pose ; c = rayon du disque, vit = trajet, en pixels d'écran ; alpha direct.
   Les textures sont lues telles quelles (sans décodage sRGB par texel, 6 fois plus lent en rendu logiciel) : moyenne en gamma 2, puis décodage exact. */
export const GLSL_FLOU = `
  uniform float tour, prises; varying vec2 vV;
  vec3 lin(vec3 c){ return mix(c/12.92, pow((c + .055)/1.055, vec3(2.4)), step(.04045, c)); }
  vec4 flou(sampler2D s, vec2 uv, float c, vec2 vit){
    vec2 dx = dFdx(uv), dy = dFdy(uv), ts = vec2(textureSize(s, 0)); float lv = length(vit), px = length(dx*ts), py = length(dy*ts), pas = max(px, py);          // texels par pixel d'écran
    if (c < .8 && lv < 1.4) { if (min(min(uv.x, uv.y), min(1. - uv.x, 1. - uv.y)) < 0.) return vec4(0.); float l = log2(max(mix(min(px, py), pas, .6), 1.)), l0 = floor(l); vec4 q = textureLod(s, uv, l0); if (l > l0) q = mix(q, textureLod(s, uv, l0 + 1.), l - l0); return vec4(lin(q.rgb), q.a); }
    if (textureLod(s, uv, log2(max(pas * max(c, lv*.5), 1.)) + 1.4).a < .004) return vec4(0.);
    int n = int(clamp(ceil(max(c * .9, lv * .34)), 4., prises)); float N = float(n), ecart = max(sqrt((3.14*c*c + 2.*c*lv)/N), lv/N) * .9, lod = max(log2(max(pas * ecart, 1.)), 0.);
    vec4 S = vec4(0.); vec2 v = vec2(cos(tour), sin(tour)), mg = exp2(lod)*1.6/ts; const mat2 G = mat2(-.737369, .675490, -.675490, -.737369);
    for (int i = 0; i < n; i++) { v = G * v; float h = fract((float(i) + .5) * .6180340 + tour * .15) - .5; vec2 o = v * sqrt((float(i) + .5)/N) * c + vit * h; vec2 w = uv + dx*o.x + dy*o.y, f = smoothstep(vec2(0.), mg, w) * smoothstep(vec2(0.), mg, 1. - w); vec4 q = textureLod(s, w, lod + h * .96); q.a *= f.x*f.y; S += vec4(q.rgb*q.rgb*q.a, q.a); }
    return vec4(lin(sqrt(S.rgb / max(S.a, 1e-4))), S.a / N);
  }`;
/* réglages communs de l'objectif, modifiés à chaque image par la scène */
export const OPT = { foc: { value: 6 }, ouv: { value: 0 }, maxi: { value: 46 }, px: { value: M.H * window.devicePixelRatio }, tour: { value: 0 }, prises: { value: 16 }, res: { value: new THREE.Vector2(M.W * window.devicePixelRatio, M.H * window.devicePixelRatio) } };
/* avant chaque sous-image : taille réelle du rendu, nombre de points du flou, rotation */
export const avantRendu = (i, n, l, h) => { OPT.px.value = h; OPT.res.value.set(l, h); OPT.prises.value = n >= 3 ? 8 : n === 2 ? 10 : 14; OPT.tour.value = i * 2.1; };

export function materiauPhoto(carte, { double = true, additif = false } = {}) {
  return new THREE.ShaderMaterial({
    uniforms: { carte: { value: carte }, alpha: { value: 1 }, expo: { value: 1 }, teinte: { value: new THREE.Vector3(1, 1, 1) }, foc: OPT.foc, ouv: OPT.ouv, maxi: OPT.maxi, px: OPT.px, tour: OPT.tour, prises: OPT.prises,
      lum: { value: new THREE.Vector3(0, 0, 0) }, lumC: { value: new THREE.Vector3(1, .8, .5) }, lumF: { value: 0 }, ombreY: { value: new THREE.Vector2(0, 0) }, brume: { value: new THREE.Vector4(0, 0, 0, 0) }, bords: { value: 0 }, taille: M.TAILLE, ...M.mvp() },          // bords : 1 = les plis en biais et flous s'effacent (caméra tout près)
    vertexShader: `attribute vec3 lisse; varying vec2 vUv; varying float vD; varying vec3 vN, vP, vL; ${M.GLSL_VIT}
      void main(){ vUv = uv; vV = trajet(position); vec4 m = modelMatrix * vec4(position, 1.); vP = m.xyz; vec4 v = viewMatrix * m; vD = -v.z; vN = normalize(mat3(modelMatrix) * normal); vL = mat3(modelMatrix) * lisse; gl_Position = projectionMatrix * v; }`,
    fragmentShader: `uniform sampler2D carte; uniform float alpha, expo, foc, ouv, maxi, px, lumF, bords; uniform vec3 teinte, lum, lumC; uniform vec2 ombreY; uniform vec4 brume;
      varying vec2 vUv; varying float vD; varying vec3 vN, vP, vL; ${GLSL_FLOU}
      void main(){
        float c = min(maxi, abs(1./max(vD, .02) - 1./foc) * ouv) * px / 1920.;
        vec4 q = flou(carte, vUv, c, vV); float a = q.a * alpha * smoothstep(.02, .22, vD); if (bords > 0.) { vec3 o = normalize(cameraPosition - vP); float ga = min(abs(dot(normalize(vL), o)), abs(dot(normalize(vN), o)) + .18); a *= mix(1., smoothstep(.05, .46, ga), bords * smoothstep(3., 12., c * 1920. / px)); } if (a < .003) discard;
        vec3 col = q.rgb * expo * teinte;
        if (lumF > 0.) { vec3 n = gl_FrontFacing ? vN : -vN; vec3 l = normalize(lum - vP); vec3 v = normalize(cameraPosition - vP); float s = pow(max(dot(n, normalize(l + v)), 0.), 22.); float df = max(dot(n, l), 0.);
          col += lumC * lumF * (q.rgb * df * .9 + s * .30 * (.25 + dot(q.rgb, vec3(.4)))); }
        col = mix(col, brume.rgb, clamp(brume.a * vD, 0., .96));
        gl_FragColor = vec4(col, a);
      }`,
    transparent: true, depthTest: false, depthWrite: false, side: double ? THREE.DoubleSide : THREE.FrontSide, blending: additif ? THREE.AdditiveBlending : THREE.NormalBlending,
  });
}

/* un relief : grille de profondeurs (Float32) + photo détourée ; les fichiers ne sont lus qu'une fois même si un produit sert dans plusieurs scènes */
const CACHE = {};
export async function creerRelief(dossier, c) {
  const cl = `${dossier}/${c.nom}`, [carte, buf] = await (CACHE[cl] = CACHE[cl] || Promise.all([M.tex(cl + '.webp', { srgb: false, aniso: 1 }), fetch(cl + '.bin').then(r => r.arrayBuffer())]));
  carte.wrapS = carte.wrapT = THREE.ClampToEdgeWrapping; carte.flipY = false; carte.minFilter = THREE.LinearMipmapNearestFilter; carte.needsUpdate = true;
  const z = new Float32Array(buf), nx = c.nx, ny = c.ny, [mx, my] = c.marge, pos = new Float32Array((nx + 1) * (ny + 1) * 3), uv = new Float32Array((nx + 1) * (ny + 1) * 2), idx = [];
  const larg = c.x[1] - c.x[0], haut = c.y[1] - c.y[0], cx = (c.x[0] + c.x[1]) / 2, cy = (c.y[0] + c.y[1]) / 2;
  for (let j = 0; j <= ny; j++) for (let i = 0; i <= nx; i++) {
    const n = j * (nx + 1) + i, u = -mx + (1 + 2 * mx) * i / nx, v = -my + (1 + 2 * my) * j / ny;
    pos[n * 3] = (u - .5) * larg; pos[n * 3 + 1] = (.5 - v) * haut; pos[n * 3 + 2] = z[n]; uv[n * 2] = u; uv[n * 2 + 1] = v;
    if (i < nx && j < ny) idx.push(n, n + nx + 1, n + 1, n + 1, n + nx + 1, n + nx + 2);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setIndex(idx); g.computeVertexNormals();
  // orientation d'ensemble (relief très adouci) : sert à effacer en douceur, sans lambeaux, les surfaces que la caméra frôle
  let a = Float32Array.from(z), b = new Float32Array(z.length); const ray = Math.max(2, Math.round(Math.max(nx, ny) * .06)), W = nx + 1, H = ny + 1;
  for (let q = 0; q < 2; q++) for (const [n1, n2, d1, d2] of [[H, W, W, 1], [W, H, 1, W]]) { for (let j = 0; j < n1; j++) { let t = 0; const o = j * d1, lu = i => a[o + clamp(i, 0, n2 - 1) * d2]; for (let i = -ray; i <= ray; i++) t += lu(i); for (let i = 0; i < n2; i++) { b[o + i * d2] = t / (2 * ray + 1); t += lu(i + ray + 1) - lu(i - ray); } } [a, b] = [b, a]; }
  const li = new Float32Array(W * H * 3), px = larg * (1 + 2 * mx) / nx, py = haut * (1 + 2 * my) / ny, V = new THREE.Vector3(), zz = (i, j) => a[clamp(j, 0, ny) * W + clamp(i, 0, nx)];
  for (let j = 0; j < H; j++) for (let i = 0; i < W; i++) { V.set(-(zz(i + 1, j) - zz(i - 1, j)) / (2 * px), (zz(i, j + 1) - zz(i, j - 1)) / (2 * py), 1).normalize(); li.set([V.x, V.y, V.z], (j * W + i) * 3); }
  g.setAttribute('lisse', new THREE.BufferAttribute(li, 3));
  const m = new THREE.Mesh(g, materiauPhoto(carte)); m.frustumCulled = false; m.userData = { base: new THREE.Vector3(cx, cy, 0), larg, haut, nom: c.nom };
  return m;
}
/* un produit entier : groupe de reliefs, de bas en haut (le haut recouvre le bas, comme sur la photo) */
export async function creerProduit(id) {
  const dossier = `assets/couches/${id}`, d = await M.json(`${dossier}/couches.json`), g = new THREE.Group(), L = await Promise.all(d.couches.map(c => creerRelief(dossier, c)));
  L.forEach((m, i) => { m.renderOrder = 100 - i; m.position.copy(m.userData.base); g.add(m); });
  return { id, g, L, par: Object.fromEntries(L.map(m => [m.userData.nom, m])) };
}
