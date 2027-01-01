/* Lettrage des affiches BUR-TOS (contours vectorisés) : lettres blanches cernées de noir, une image par lettre, animées dans l'espace */
import * as M from './moteur.js';
import { materiauPhoto } from './photo3d.js';
const { THREE } = M;
let L = null; const cache = {};
export async function chargerLettres() { L = L || await M.json('assets/lettrage/lettres.json'); return L; }
/* trace des contours (y vers le haut, hauteur de capitale = 1) dans un contexte 2D */
export function tracer(g, contours, x0, y0, s) {
  g.beginPath();
  for (const c of contours) {
    c.forEach((q, i) => {
      const P = j => [x0 + q[j] * s, y0 - q[j + 1] * s];
      if (i === 0) g.moveTo(...P(0)); else if (q.length === 2) g.lineTo(...P(0)); else g.bezierCurveTo(...P(0), ...P(2), ...P(4));
    });
    g.closePath();
  }
}
/* une lettre -> texture (taille : hauteur de capitale en pixels) */
function texLettre(ch, o) {
  const k = ch + JSON.stringify(o); if (cache[k]) return cache[k];
  const G = L.glyphes[ch]; if (!G) throw new Error('lettre absente du lettrage : ' + ch);
  const s = o.taille, m = Math.ceil(s * (o.cerne + .16)), c = document.createElement('canvas'); c.width = Math.ceil(G.l * s + 2 * m); c.height = Math.ceil(s * 1.3 + 2 * m);
  const g = c.getContext('2d'), y0 = m + s * 1.16; g.lineJoin = 'round';
  if (o.cerne) { g.save(); g.shadowColor = 'rgba(0,0,0,.55)'; g.shadowBlur = s * .05; g.shadowOffsetY = s * .045; g.shadowOffsetX = s * .02; tracer(g, G.c, m, y0, s); g.lineWidth = s * o.cerne * 2; g.strokeStyle = o.noir; g.stroke(); g.restore(); tracer(g, G.c, m, y0, s); g.fillStyle = o.noir; g.fill('evenodd'); }
  tracer(g, G.c, m, y0, s); g.fillStyle = o.blanc; g.fill('evenodd');
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.NoColorSpace; t.minFilter = THREE.LinearMipmapNearestFilter;
  return cache[k] = { t, l: G.l, larg: c.width / s, haut: c.height / s, bas: (c.height - y0) / s, m: m / s };
}
/* mot ou phrase : groupe centré, hauteur de capitale = 1 ; chaque lettre est un plan (userData.base = position de repos) */
export function mot(texte, { blanc = '#ffffff', noir = '#0a0705', cerne = .085, taille = 360, ecart = .035, espace = .42, net = false } = {}) {
  const g = new THREE.Group(), lettres = []; let x = 0;
  for (const ch of texte) {
    if (ch === ' ') { x += espace; continue; }
    const q = texLettre(ch, { blanc, noir, cerne, taille }), m = new THREE.Mesh(new THREE.PlaneGeometry(q.larg, q.haut), materiauPhoto(q.t));
    m.material.uniforms.expo.value = net ? 1.25 : .92; if (net) m.material.uniforms.ouv = { value: 0 }; m.userData.base = new THREE.Vector3(x + q.l / 2, q.haut / 2 - q.bas, 0); m.frustumCulled = false; lettres.push(m); g.add(m); x += q.l + ecart;
  }
  x -= ecart; lettres.forEach(m => { m.userData.base.x -= x / 2; m.position.copy(m.userData.base); });
  return { g, lettres, larg: x };
}

/* lettres en volume, comme une enseigne : plaque noire épaisse (le cerne des affiches) et face blanche lumineuse en relief */
const MAT3D = (face, o) => new THREE.ShaderMaterial({
  uniforms: { alpha: { value: 1 }, expo: { value: face ? o.expo : 1 }, col: { value: new THREE.Color(face ? o.face : o.plaque) }, bas: { value: new THREE.Vector3(...o.bas) }, haut: { value: new THREE.Vector3(...o.haut) }, lumi: { value: face ? 1 : 0 }, brume: { value: new THREE.Vector4(0, 0, 0, 0) } },
  vertexShader: 'varying vec3 vN, vP; varying float vY, vD; void main(){ vec4 m = modelMatrix * vec4(position, 1.); vP = m.xyz; vN = normalize(mat3(modelMatrix) * normal); vY = position.y; vec4 v = viewMatrix * m; vD = -v.z; gl_Position = projectionMatrix * v; }',
  fragmentShader: `uniform float alpha, expo, lumi; uniform vec3 col, bas, haut; uniform vec4 brume; varying vec3 vN, vP; varying float vY, vD;
    void main(){ vec3 n = normalize(vN), v = normalize(cameraPosition - vP); if (dot(n, v) < 0.) n = -n; float fr = pow(1. - max(dot(n, v), 0.), 3.), b = max(-n.y, 0.), h = max(n.y, 0.); vec3 r = reflect(-v, n);
      vec3 amb = bas*(b*.8 + .18) + haut*(h*.8 + .12), ref = mix(bas, haut, smoothstep(-.35, .35, r.y))*(.05 + .9*fr)*.9 + vec3(1., .9, .7)*pow(max(dot(r, normalize(vec3(-.4, .7, .6))), 0.), 40.)*1.2;
      vec3 c = lumi > .5 ? col*expo*(.86 + .14*smoothstep(-.5, .6, vY)) + amb*.25 : col*amb*2. + ref*.55; c = mix(c, brume.rgb, clamp(brume.a*vD, 0., .9)); if (alpha < .01) discard; gl_FragColor = vec4(c, alpha); }`, transparent: true });
function geo3D(ch, ep, bis, saillie) {
  const sp = new THREE.ShapePath(); for (const c of L.glyphes[ch].c) c.forEach((q, i) => { if (!i) sp.moveTo(q[0], q[1]); else if (q.length === 2) sp.lineTo(q[0], q[1]); else sp.bezierCurveTo(...q); });
  let aire = 0; for (const s of sp.subPaths) { const a = THREE.ShapeUtils.area(s.getPoints(8)); if (Math.abs(a) > Math.abs(aire)) aire = a; }
  const g = new THREE.ExtrudeGeometry(sp.toShapes(aire > 0), { depth: ep, bevelEnabled: true, bevelThickness: bis, bevelSize: saillie, bevelSegments: 4, curveSegments: 9 }); g.translate(-L.glyphes[ch].l / 2, -.5, -ep - bis); return g;
}
export function mot3D(texte, { ep = .34, expo = 1.15, face = '#fffaf0', plaque = '#0b0806', bas = [1, .52, .16], haut = [.22, .34, .75], ecart = .10, espace = .42 } = {}) {
  const g = new THREE.Group(), lettres = [], o = { expo, face, plaque, bas, haut }; let x = 0;
  for (const ch of texte) {
    if (ch === ' ') { x += espace; continue; } if (!L.glyphes[ch]) throw new Error('lettre absente du lettrage : ' + ch);
    const l = L.glyphes[ch].l, e = new THREE.Group(), pl = new THREE.Mesh(geo3D(ch, ep, .05, .105), MAT3D(false, o)), fa = new THREE.Mesh(geo3D(ch, .07, .018, .004), MAT3D(true, o)); fa.position.z = .075; pl.renderOrder = 200; fa.renderOrder = 201; pl.frustumCulled = fa.frustumCulled = false; e.add(pl, fa);
    e.userData = { base: new THREE.Vector3(x + l / 2, 0, 0), l, ch, n: lettres.length, alpha: a => { pl.material.uniforms.alpha.value = fa.material.uniforms.alpha.value = a; }, mats: [pl.material, fa.material] }; lettres.push(e); g.add(e); x += l + ecart;
  }
  x -= ecart; lettres.forEach(e => { e.userData.base.x -= x / 2; e.position.copy(e.userData.base); }); return { g, lettres, larg: x };
}
