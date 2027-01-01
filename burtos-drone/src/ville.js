/* BURTOS DRONE — ville de nuit : photos mises en volume grâce à leur carte de profondeur, rue bordée d'immeubles, phares, faisceaux */
import * as M from './moteur.js';
const { THREE } = M, LUS = {};                     // fichiers de ville déjà lus (une ville peut servir dans deux scènes)

/* matière « photo de nuit » : la photo telle quelle, ses lumières un peu poussées (elles rayonnent), brume avec la distance */
export function materiauVille(carte, { expo = 1, gain = 0, noir = 0, cote = THREE.DoubleSide } = {}) {
  return new THREE.ShaderMaterial({
    uniforms: { carte: { value: carte }, expo: { value: expo }, teinte: { value: new THREE.Vector3(1, 1, 1) }, gain: { value: gain }, noir: { value: noir }, biais: { value: 0 }, brume: { value: new THREE.Vector4(0, 0, 0, 0) }, taille: M.TAILLE, ...M.mvp() },
    vertexShader: `varying vec2 vUv; varying float vD; ${M.GLSL_VIT} void main(){ vUv = uv; vV = trajet(position); vec4 v = modelViewMatrix * vec4(position, 1.); vD = -v.z; gl_Position = projectionMatrix * v; }`,
    fragmentShader: `uniform sampler2D carte; uniform float expo, gain, noir, biais; uniform vec3 teinte; uniform vec4 brume; varying vec2 vUv, vV; varying float vD;
      vec3 lin(vec3 c){ return mix(c/12.92, pow((c + .055)/1.055, vec3(2.4)), step(.04045, c)); }
      vec3 lumiere(vec3 c){ c *= c; float m = max(c.r, max(c.g, c.b)), q = max(m - noir, 0.)/(1. - noir); return c * (q/max(m, 1e-4)) * (1. + gain*smoothstep(.25, 1., q)); }                     // texture lue sans décodage sRGB (plus rapide) : moyenne en gamma 2, décodage exact à la fin
      void main(){ float lv = length(vV); vec3 c;
        if (lv < 1.4) c = lumiere(texture2D(carte, vUv, biais).rgb);
        else { vec2 dx = dFdx(vUv), dy = dFdy(vUv), ts = vec2(textureSize(carte, 0)); float a = length(dx*ts), b = length(dy*ts), pas = mix(min(a, b), max(a, b), .5), N = clamp(ceil(lv*.34), 4., 11.), lod = log2(max(max(pas, pas*lv/N*.85), 1.)) + biais; vec2 d = dx*vV.x + dy*vV.y; c = vec3(0.);      // traînées de lumière continues
          for (int i = 0; i < int(N); i++) c += lumiere(textureLod(carte, vUv + d*((float(i) + .5)/N - .5), lod).rgb); c /= N; }
        c = vUv.x < -5. ? vec3(.004, .005, .009) : lin(sqrt(c)) * expo * teinte;              // u < -5 : toits, presque noirs
        c = mix(c, brume.rgb, 1. - exp(-brume.a*max(vD, 0.))); gl_FragColor = vec4(c, 1.); }`,
    side: cote,
  });
}
/* photo + grille de disparités (0 = loin, 1 = près). Vue de l'origine avec l'angle d'origine, l'image est exactement la photo ; dès que la caméra bouge, ce qui est près défile devant ce qui est loin.
   zn, zf : distances du plus près et du plus loin ; dec : disparité considérée comme l'infini ; bord : prolongement en miroir autour de la photo */
export async function creerVille(nom, { zn, zf, dec = 0, bord = 0, bordY = bord, expo = 1, gain = 0 }) {
  const b = `assets/ville/${nom}`, [carte, buf, d] = await (LUS[nom] = LUS[nom] || Promise.all([M.tex(b + '.jpg', { srgb: false }), fetch(b + '.bin').then(r => r.arrayBuffer()), M.json(b + '.json')]));
  carte.wrapS = carte.wrapT = THREE.MirroredRepeatWrapping;
  const S = new Float32Array(buf), { nx, ny, w, h, f } = d, mx = Math.round(nx * bord), my = Math.round(ny * bordY), X = nx + 2 * mx, Y = ny + 2 * my, pos = new Float32Array((X + 1) * (Y + 1) * 3), uv = new Float32Array((X + 1) * (Y + 1) * 2), idx = new Uint32Array(X * Y * 6);
  const mir = (i, n) => { i = Math.abs(i) % (2 * n); return i > n ? 2 * n - i : i; }, prof = s => 1 / (1 / zf + Math.max(0, s - dec) / (1 - dec) * (1 / zn - 1 / zf));
  let q = 0;
  for (let j = 0; j <= Y; j++) for (let i = 0; i <= X; i++) {
    const a = i - mx, c = j - my, n = j * (X + 1) + i, z = prof(S[mir(c, ny) * (nx + 1) + mir(a, nx)]), px = a / nx * w, py = c / ny * h;
    pos[n * 3] = (px - w / 2) / f * z; pos[n * 3 + 1] = -(py - h / 2) / f * z; pos[n * 3 + 2] = -z; uv[n * 2] = a / nx; uv[n * 2 + 1] = 1 - c / ny;
    if (i < X && j < Y) { idx[q++] = n; idx[q++] = n + X + 1; idx[q++] = n + 1; idx[q++] = n + 1; idx[q++] = n + X + 1; idx[q++] = n + X + 2; }
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setIndex(new THREE.BufferAttribute(idx, 1));
  const m = new THREE.Mesh(g, materiauVille(carte, { expo, gain })); m.frustumCulled = false; m.renderOrder = -50;
  /* point de l'espace vu au pixel (px, py) de la photo, à la distance z (par défaut : celle de la carte) */
  m.userData = { w, h, f, point: (px, py, z) => { z = z ?? prof(S[Math.round(py / h * ny) * (nx + 1) + Math.round(px / w * nx)]); return new THREE.Vector3((px - w / 2) / f * z, -(py - h / 2) / f * z, -z); } };
  return m;
}
/* rue bordée d'immeubles éclairés, le long de -z ; x0, x1 : façades gauche et droite ; sol : hauteur de la chaussée */
export async function creerRue({ x0 = -10, x1 = 10, z0 = 150, z1 = 2, sol = -1.7 }) {
  const g = new THREE.Group(), r = M.rng(23), T = {}, F = { a: [33, 21.6], b: [40, 30], c: [17, 15], d: [17, 15], e: [33, 21.6] };
  await Promise.all(Object.keys(F).map(async n => { const t = await M.tex(`assets/ville/facade-${n}.jpg`, { srgb: false }); t.wrapS = t.wrapT = THREE.MirroredRepeatWrapping; T[n] = t; }));
  const SOMBRE = { a: [.10, 1], b: [.16, .95], c: [.36, .5], d: [.38, .5], e: [.05, 1.15] };            // murs assombris [niveau de noir, exposition] : la nuit, seules les fenêtres se voient
  const ordre = ['d', 'a', 'b', 'c', 'e', 'a', 'd', 'b', 'c', 'e'];
  [[x0, -1], [x1, 1]].forEach(([x, s], c) => {
    let z = z1, i = 0;
    while (z < z0) {
      const l = M.mix(16, 27, r()), h = M.mix(58, 150, r()), n = ordre[(i * 3 + c * 4) % ordre.length], [fw, fh] = F[n], e = 24, x2 = x + s * M.mix(0, 1.4, r()), b = new THREE.BoxGeometry(e, h, l), p = b.attributes.position, N = b.attributes.normal, u = b.attributes.uv, du = r(), dv = r();
      for (let k = 0; k < p.count; k++) { const lat = Math.abs(N.getX(k)) > .5, toit = Math.abs(N.getY(k)) > .5; if (toit) u.setXY(k, -9, 0); else u.setXY(k, (lat ? p.getZ(k) : p.getX(k)) / fw + du, (p.getY(k) + h / 2) / fh + dv); }
      const m = new THREE.Mesh(b, materiauVille(T[n], { expo: M.mix(.62, .95, r()) * SOMBRE[n][1], gain: 2.2, noir: SOMBRE[n][0], cote: THREE.FrontSide })); m.position.set(x2 + s * e / 2, sol + h / 2, z + l / 2); m.renderOrder = -40; g.add(m);
      // rez-de-chaussée : vitrines éclairées, et corniche lumineuse en haut
      const v = new THREE.Mesh(new THREE.PlaneGeometry(l - .6, 4.6), materiauVille(T.d, { expo: 1.5, gain: .9 })); v.geometry.attributes.uv.array.forEach((q, k, a) => { a[k] = k % 2 ? .78 + q * .2 : q * l / 17; }); v.position.set(x2 - s * .06, sol + 2.3, z + l / 2); v.rotation.y = -s * Math.PI / 2; v.renderOrder = -39; v.material.uniforms.teinte.value.set(...[[1, .95, .85], [1, .45, .75], [.5, .8, 1.3], [1.1, .8, .45]][Math.floor(r() * 4)]); g.add(v);
      z += l + (i % 3 === 2 ? 3 : .2); i++;
    }
  });
  const t = await M.tex('assets/ville/rue.jpg', { srgb: false }); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1, 1);
  const L = z0 + 8, pg = new THREE.PlaneGeometry(x1 - x0 + 3, L), uv = pg.attributes.uv; for (let k = 0; k < uv.count; k++) uv.setY(k, uv.getY(k) * L / 80);
  const s = new THREE.Mesh(pg, materiauVille(t, { expo: 1.25, gain: .3 })); s.rotation.x = -Math.PI / 2; s.position.set((x0 + x1) / 2, sol - .03, z0 - L / 2); s.renderOrder = -41; g.add(s);
  return g;
}
/* traînées de phares : longs traits lumineux posés sur la chaussée, qui avancent avec le temps */
export function creerPhares({ x0 = -6, x1 = 6, z0 = 150, z1 = -60, sol = -1.7, n = 46, graine = 8 }) {
  const r = M.rng(graine), P = [], C = [], U = [], I = [], L = z0 - z1;
  for (let i = 0; i < n; i++) {
    const va = r() < .5, x = va ? M.mix(.8, x1, r()) : M.mix(x0, -.8, r()), y = sol + M.mix(.5, .75, r()), l = M.mix(5, 15, r()), z = z1 + r() * L, e = M.mix(.05, .11, r()), c = va ? [1, .06, .02] : [1, .84, .6], f = M.mix(2, 6, r());
    for (const d of [-.7, .7]) { const k = P.length / 3; P.push(x + d - e, y, z, x + d + e, y, z, x + d + e, y, z + l, x + d - e, y, z + l); for (let q = 0; q < 4; q++) C.push(c[0] * f, c[1] * f, c[2] * f); const s = va ? -1 : 1; U.push(0, 0, s, 1, 0, s, 1, 1, s, 0, 1, s); I.push(k, k + 2, k + 1, k, k + 3, k + 2); }
  }
  const g = new THREE.BufferGeometry(), A = (q, k) => new THREE.BufferAttribute(new Float32Array(q), k); g.setAttribute('position', A(P, 3)); g.setAttribute('col', A(C, 3)); g.setAttribute('q', A(U, 3)); g.setIndex(I);
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: { t: { value: 0 }, alpha: { value: 1 }, zone: { value: new THREE.Vector2(z1, L) } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    vertexShader: 'attribute vec3 col, q; uniform float t; uniform vec2 zone; varying vec3 vC; varying vec2 vQ; void main(){ vec3 p = position; float d = q.z*t*16.; p.z = position.z + d; vC = col; vQ = q.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(p, 1.); }',
    fragmentShader: 'uniform float alpha; varying vec3 vC; varying vec2 vQ; void main(){ float a = smoothstep(0., .3, vQ.y)*smoothstep(1., .3, vQ.y)*smoothstep(0., .4, vQ.x)*smoothstep(1., .6, vQ.x); gl_FragColor = vec4(vC*a*alpha, 1.); }' }));
  m.frustumCulled = false; m.renderOrder = -30; return m;
}
/* faisceau de projecteur : part du bas, s'élargit et se perd dans le ciel */
export function creerFaisceau(col = [1, .86, .6], force = .3) {
  const g = new THREE.PlaneGeometry(1, 1); g.translate(0, .5, 0);
  const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: { alpha: { value: 1 }, col: { value: new THREE.Vector3(...col).multiplyScalar(force) } }, transparent: true, depthTest: false, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'uniform float alpha; uniform vec3 col; varying vec2 vUv; void main(){ float l = mix(.045, .95, vUv.y), d = (vUv.x - .5)*2./l, a = exp(-d*d*3.2)*pow(1. - vUv.y, 1.25)*(.22/(l + .12))*smoothstep(0., .02, vUv.y); gl_FragColor = vec4(col*a*alpha, 1.); }' }));
  m.frustumCulled = false; m.renderOrder = -10; return m;
}
