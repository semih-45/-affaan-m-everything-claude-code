/* BURTOS DRONE — objets communs : particules (braises, neige, miettes, disques de lumière), titres fixés à l'écran, fond flou */
import * as M from './moteur.js';
import { OPT } from './photo3d.js';
import { mot } from './lettrage.js';
const { THREE, clamp, mix, E } = M;

/* ---- particules : chaque grain est un trait entre sa position au début et à la fin de la pose (vrai flou de mouvement), avec flou d'objectif ---- */
const S_GRAIN = `
  attribute vec3 iPos; attribute vec4 iA; attribute vec3 iCol, iVit; uniform mat4 vp0, vp1; uniform vec2 res, temps; uniform vec3 lo, dim; uniform float foc, ouv, maxi, px, focale, onde; uniform vec4 boum;
  varying vec2 vL; varying vec4 vF; varying vec3 vCol; varying float vRot, vCase;
  vec3 pos(float t){ if (boum.w > .5) { float d = max(t - boum.x, 0.); return lo + iVit*(1. - exp(-boum.y*d))/boum.y - vec3(0., .5*boum.z*d*d, 0.); }
    vec3 q = iPos + iVit * t + onde * vec3(sin(t*1.7 + iA.y*6.28), .4*sin(t*2.3 + iA.y*11.), cos(t*1.3 + iA.y*9.)); return lo + mod(q - lo, dim); }
  void main(){
    vec3 a = pos(temps.x), b = pos(temps.y); if (boum.w < .5 && distance(a, b) > .5*min(dim.x, min(dim.y, dim.z))) a = b;
    vec4 c0 = vp0 * vec4(a, 1.), c1 = vp1 * vec4(b, 1.); vec2 s0 = c0.xy/max(c0.w, .01)*res*.5, s1 = c1.xy/max(c1.w, .01)*res*.5, d = s1 - s0; float l = length(d);
    if (c0.w < .12 || c1.w < .12 || l > res.y*.9) { gl_Position = vec4(9., 9., 9., 1.); return; }
    vec2 dir = l > .01 ? d/l : vec2(1., 0.), nr = vec2(-dir.y, dir.x); float w = (c0.w + c1.w)*.5, r = iA.x * focale * res.y * .5 / w, coc = min(maxi, abs(1./w - 1./foc)*ouv)*px/1920., R = r + coc + .75;
    vL = position.xy * vec2(l*.5 + R, R); vF = vec4(l*.5, R, r, coc); vCol = iCol; vRot = iA.y*6.28 + iA.z*(temps.x + temps.y)*.5; vCase = iA.w;
    gl_Position = vec4(((s0 + s1)*.5 + dir*vL.x + nr*vL.y)/(res*.5), 0., 1.);
  }`;
const F_GRAIN = `
  uniform float alpha, mode, dur; uniform sampler2D atlas; varying vec2 vL; varying vec4 vF; varying vec3 vCol; varying float vRot, vCase;
  void main(){
    float dx = max(abs(vL.x) - vF.x, 0.), R = vF.y, etale = (2.*R)/(2.*R + 2.*vF.x); 
    if (mode < .5) {                                                  // disque de lumière : net si flou d'objectif, doux sinon
      float q = length(vec2(dx, vL.y))/R, net = clamp(vF.w/(vF.z + .5)*.6, 0., 1.), a = mix(pow(max(1. - q, 0.), dur), smoothstep(1., .9, q)*(.72 + .28*q*q), net);
      float f = min(1., (vF.z + .75)*(vF.z + .75)/(R*R)*1.0) * etale * a * alpha; if (f < .002) discard; gl_FragColor = vec4(vCol * f, f);
    } else {                                                          // miette photographiée
      vec2 q = vec2(sign(vL.x)*dx, vL.y)/R; float c = cos(vRot), s = sin(vRot); q = mat2(c, -s, s, c) * q; if (max(abs(q.x), abs(q.y)) > .98) discard;
      vec2 cs = vec2(mod(vCase, 4.), floor(vCase/4.)), uv = (cs + .5 + q*.5)/4.; uv.y = 1. - uv.y; float lod = log2(max(256.*.5/R*(1. + vF.w*1.2), 1.)); vec4 t = textureLod(atlas, uv, min(lod, 5.)); float a = t.a*etale*alpha; if (a < .004) discard; gl_FragColor = vec4(t.rgb*vCol, a);
    } }`;
export function creerGrains({ n = 60, graine = 1, lo = [-4, -4, -6], hi = [4, 4, 4], taille = [.01, .03], vitesse = [0, .1, 0], alea = .1, couleurs = [[1, .6, .2]], force = [1, 1], miettes = null, cases = [0, 12], additif = true, onde = .1, dur = 2, tourne = 2, boum = null, amorti = 2.5, chute = 0 }) {
  const r = M.rng(graine), g = new THREE.InstancedBufferGeometry(), A = [], P = [], C = [], V = []; g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.instanceCount = n;
  for (let i = 0; i < n; i++) {
    P.push(...lo.map((a, j) => mix(a, hi[j], r()))); A.push(mix(taille[0], taille[1], r() ** 1.6), r(), (r() * 2 - 1) * tourne, Math.floor(mix(cases[0], cases[1], r() * .999)));
    const c = couleurs[Math.floor(r() * couleurs.length)], f = mix(force[0], force[1], r()); C.push(c[0] * f, c[1] * f, c[2] * f); if (boum === null) V.push(...vitesse.map(v => v * mix(.5, 1.5, r()) + (r() * 2 - 1) * alea));
    else { const c = r() * 2 - 1, a = r() * 6.2832, q = alea * (.25 + .9 * r() ** .7), s1 = Math.sqrt(1 - c * c); V.push(vitesse[0] + s1 * Math.cos(a) * q, vitesse[1] + s1 * Math.sin(a) * q, vitesse[2] + c * q * .7); }       // gerbe : vitesses réparties dans une sphère
  }
  const at = (nom, t, k) => g.setAttribute(nom, new THREE.InstancedBufferAttribute(new Float32Array(t), k)); at('iPos', P, 3); at('iA', A, 4); at('iCol', C, 3); at('iVit', V, 3);
  const u = { vp0: { value: new THREE.Matrix4() }, vp1: { value: new THREE.Matrix4() }, res: OPT.res, temps: { value: new THREE.Vector2() }, lo: { value: new THREE.Vector3(...lo) }, dim: { value: new THREE.Vector3(...hi.map((v, j) => v - lo[j])) },
    foc: OPT.foc, ouv: OPT.ouv, maxi: { value: 70 }, px: OPT.px, focale: { value: 1 }, onde: { value: onde }, alpha: { value: 1 }, mode: { value: miettes ? 1 : 0 }, boum: { value: new THREE.Vector4(boum ?? 0, amorti, chute, boum === null ? 0 : 1) }, atlas: { value: miettes }, dur: { value: dur } };
  const mat = new THREE.ShaderMaterial({ uniforms: u, vertexShader: S_GRAIN, fragmentShader: F_GRAIN, transparent: true, depthTest: false, depthWrite: false, blending: miettes ? THREE.NormalBlending : THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: additif ? THREE.OneFactor : THREE.OneMinusSrcAlphaFactor });
  const m = new THREE.Mesh(g, mat); m.frustumCulled = false; m.userData.u = u; return m;
}
/* à appeler à chaque image : matrices de la caméra au début et à la fin de la pose. poser(t) place la caméra à l'instant t. */
const A4 = new THREE.Matrix4();
export function majGrains(L, cam, t, poser, duree = 1 / 60) {
  poser(t + duree / 2); cam.updateMatrixWorld(); const v1 = new THREE.Matrix4().multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
  poser(t - duree / 2); cam.updateMatrixWorld(); const v0 = A4.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse).clone();
  poser(t); cam.updateMatrixWorld(); const f = cam.projectionMatrix.elements[5];
  for (const m of L) { const u = m.userData.u; u.vp0.value.copy(v0); u.vp1.value.copy(v1); u.temps.value.set(t - duree / 2, t + duree / 2); u.focale.value = f; }
}

/* ---- titre en lettres d'affiche, fixé à l'écran : lignes = [[texte, hauteur de capitale (fraction de l'écran), y (0 = haut, 1 = bas)], ...] ---- */
export function creerTitre(lignes, { ordre = 300, dist = 5, largeur = .86 } = {}) {
  const g = new THREE.Group(), L = lignes.map(([texte, h, y], i) => {
    const w = mot(texte, { net: true }); w.h = Math.min(h, largeur * M.W / M.H / w.larg); w.y = y; w.rang = i; w.lettres.forEach(m => { m.renderOrder = ordre + i; }); g.add(w.g); return w;
  });
  let c = 0; L.forEach(w => w.lettres.forEach(m => { m.userData.n = c++; })); g.userData = { L, n: c };
  /* cam : caméra ; e(n) → {z, ry, rx, rz, a, dx, dy, s} état de la lettre n (z en hauteurs de lettre, vers la caméra) */
  g.userData.placer = (cam, e) => {
    const th = Math.tan(cam.fov * Math.PI / 360) * dist, dy = cam.userData.dy || 0; g.position.copy(cam.position); g.quaternion.copy(cam.quaternion);
    L.forEach(w => { const s = w.h * 2 * th; w.g.scale.setScalar(s); w.g.position.set(0, (1 - 2 * w.y - dy) * th, -dist);
      w.lettres.forEach(m => { const o = e(m.userData.n, w, m) || {}; const b = m.userData.base; m.position.set(b.x + (o.dx || 0), b.y + (o.dy || 0), o.z || 0); m.rotation.set(o.rx || 0, o.ry || 0, o.rz || 0); m.scale.setScalar(o.s ?? 1); m.material.uniforms.alpha.value = o.a ?? 1; }); });
  };
  return g;
}

/* ---- fond : photo de ville très floue, loin derrière ; bouge un peu avec la caméra ---- */
export function creerFond(carte, ordre = -20) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: carte, transparent: true, depthTest: false, depthWrite: false })); m.renderOrder = ordre; m.frustumCulled = false;
  m.userData.placer = (cam, { a = 1, lum = 1, dx = 0, dy = 0, zoom = 1, roule = 0 } = {}) => {
    const P = 80, hh = 2 * P * Math.tan(cam.fov * Math.PI / 360) * 1.3 * zoom, X = new THREE.Vector3(1, 0, 0).applyQuaternion(cam.quaternion), Y = new THREE.Vector3(0, 1, 0).applyQuaternion(cam.quaternion), Z = new THREE.Vector3(0, 0, -1).applyQuaternion(cam.quaternion);
    m.scale.set(hh * M.ASP, hh, 1); m.quaternion.copy(cam.quaternion); m.rotateZ(roule); m.position.copy(cam.position).addScaledVector(Z, P).addScaledVector(X, dx * hh).addScaledVector(Y, (dy - (cam.userData.dy || 0) * .38) * hh); m.material.opacity = a; m.material.color.setScalar(lum);
  };
  return m;
}
/* légende : point + trait + texte, accroché à un point 3D (calque HTML, toujours net) */
export function creerLegende(parent, texte, cote = 1) {                          // cote : 1 texte à droite du trait, -1 à gauche, 0 centré dessous
  const nl = texte.split('<br>').length * 18; const e = M.h('div', 'legende' + (cote < 0 ? ' gauche' : ''), parent), pt = M.h('i', 'pt', e), tr = M.h('i', 'tr', e), tx = M.h('b', '', e, texte);
  let lt = 0;
  return { e, maj(x, y, k, long = 130, dy = 0) {
    if (!lt) { lt = tx.offsetWidth; } const a = clamp(k * 3), e1 = E.out3(clamp(k * 1.6)), L = Math.hypot(long, dy), v = E.out3(clamp(k * 1.8 - .5)), ang = Math.atan2(dy, cote ? long * cote : long); M.css(e, { opacity: a, transform: `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)` }); M.css(tr, { width: L * e1 + 'px', transform: `rotate(${ang}rad)` });
    let gx = cote > 0 ? long * e1 + 12 - 22 * (1 - v) : cote < 0 ? -long * e1 - 12 + 22 * (1 - v) - lt : long * e1 - lt / 2; gx = clamp(x + gx, 20, M.W - 20 - lt) - x;
    M.css(tx, { opacity: v, transform: `translate(${gx.toFixed(1)}px,${(dy * e1 - (cote ? nl : -6 + 14 * (1 - v))).toFixed(1)}px)`, textAlign: cote > 0 ? 'left' : cote < 0 ? 'right' : 'center' }); pt.style.transform = `translate(-50%,-50%) scale(${(.6 + .4 * E.out3(clamp(k * 2))).toFixed(3)})`; } };
}
/* ---- logo BUR-TOS : disque épais (le vrai logo des deux côtés), tranche dorée, reflet qui passe ; poser(t, tour, alpha, reflet) ---- */
export async function creerLogo3D() {
  const t = await M.tex('assets/logo/logo-disque.png', { aniso: 16 }), g = new THREE.Group(), EP = .13, u = { carte: { value: t }, alpha: { value: 1 }, reflet: { value: -2 }, expo: { value: 1 } };
  const face = () => new THREE.ShaderMaterial({ uniforms: { ...u, taille: M.TAILLE, ...M.mvp() }, transparent: true, depthTest: false, depthWrite: false, side: THREE.FrontSide, vertexShader: `varying vec2 vUv; varying vec3 vN, vP; ${M.GLSL_VIT} void main(){ vUv = uv; vV = trajet(position); vec4 m = modelMatrix * vec4(position, 1.); vP = m.xyz; vN = normalize(mat3(modelMatrix) * normal); gl_Position = projectionMatrix * viewMatrix * m; }`,
    fragmentShader: `uniform sampler2D carte; uniform float alpha, reflet, expo; varying vec2 vUv, vV; varying vec3 vN, vP; void main(){ vec4 c; float lv = length(vV); if (lv < 1.4) c = texture2D(carte, vUv); else { vec2 dx = dFdx(vUv), dy = dFdy(vUv), ts = vec2(textureSize(carte, 0)), d = dx*vV.x + dy*vV.y; float pas = max(length(dx*ts), length(dy*ts)), N = clamp(ceil(lv*.34), 4., 16.), lod = log2(max(pas*max(1., lv/N*.8), 1.)); c = vec4(0.); for (int i = 0; i < int(N); i++) { vec4 q = textureLod(carte, vUv + d*((float(i) + .5)/N - .5), lod); c += vec4(q.rgb*q.a, q.a); } c = vec4(c.rgb/max(c.a, 1e-4), c.a/N); } vec2 q = vUv - .5; float r = length(q)*2., a = c.a*smoothstep(1., .992, r); if (a*alpha < .003) discard;
      float b = exp(-pow((q.x + q.y*.55 - reflet)*9., 2.)), f = abs(dot(normalize(vN), normalize(cameraPosition - vP))); vec3 col = c.rgb*expo*(.35 + .65*f) + vec3(1., .93, .74)*b*.34; col += vec3(1., .8, .35)*smoothstep(.955, .985, r)*.35; gl_FragColor = vec4(col, a*alpha); }` });
  const av = new THREE.Mesh(new THREE.CircleGeometry(1, 128), face()), ar = new THREE.Mesh(av.geometry, face()); av.position.z = EP / 2; ar.position.z = -EP / 2; ar.rotation.y = Math.PI;
  const tr = new THREE.Mesh(new THREE.CylinderGeometry(.996, .996, EP, 128, 1, true).rotateX(Math.PI / 2), new THREE.ShaderMaterial({ uniforms: u, transparent: true, depthTest: false, depthWrite: false, side: THREE.FrontSide, vertexShader: 'varying vec3 vN, vP; varying float vZ; void main(){ vec4 m = modelMatrix * vec4(position, 1.); vP = m.xyz; vN = normalize(mat3(modelMatrix) * normal); vZ = position.z; gl_Position = projectionMatrix * viewMatrix * m; }',
    fragmentShader: 'uniform float alpha; varying vec3 vN, vP; varying float vZ; void main(){ vec3 v = normalize(cameraPosition - vP), n = normalize(vN); float s = pow(max(dot(n, normalize(v + normalize(vec3(-.5, .8, .5)))), 0.), 24.); vec3 c = mix(vec3(.30, .14, .01), vec3(1., .62, .05), .25 + .75*max(n.y*.5 + .5, 0.)) * (.8 + .2*cos(vZ*150.)) + s*vec3(1.3, 1., .6); gl_FragColor = vec4(c, alpha); }' }));
  tr.renderOrder = 200; av.renderOrder = ar.renderOrder = 201; g.add(tr, av, ar); g.traverse(o => { o.frustumCulled = false; });
  return { g, u, poser(t, tour = 0, alpha = 1, reflet = -2) { g.rotation.set(Math.sin(t * .9) * .03, tour + Math.sin(t * .7) * .05, 0); u.alpha.value = alpha; u.reflet.value = reflet; } };
}
