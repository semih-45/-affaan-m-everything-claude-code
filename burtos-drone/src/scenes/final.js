/* Scène « final » (temps 36 à la fin) : le logo claque sur la grosse basse au-dessus de la ville, les 8 produits tournent autour, puis les informations pour commander. */
import * as M from '../moteur.js';
import { creerProduit, OPT, avantRendu } from '../photo3d.js';
import { creerVille, creerFaisceau } from '../ville.js';
import { creerGrains, majGrains, creerTitre, creerLogo3D } from '../objets.js';
import { MISE as MB } from './burgers.js';
const { THREE, tb, kt, E, mix, p, clamp, cle, bruit, ressort } = M;
const K = 36, FOV = 50, DL = 6.5, HH = Math.tan(FOV * Math.PI / 360) * DL, HL = HH * M.ASP, rad = Math.PI / 180;      // DL : distance du logo ; HH, HL : demi-hauteur et demi-largeur de l'image à cette distance
const LAC = -7.4, SIT = 8.4;                     // direction du regard (degrés) : vers le ciel dégagé, horizon à mi-hauteur
const YL = (1 - 2 * .272) * HH, RL = .305 * 2 * HL;   // centre du logo (27 % de la hauteur) et rayon (61 % de la largeur)
const TEL = '<svg viewBox="0 0 24 24"><path d="M7.2 3.6 9.6 3.3 11.2 7.6 9.3 9.2C10.3 11.6 12.2 13.6 14.7 14.7L16.4 12.8 20.6 14.4 20.4 16.9C20.2 18.9 18.7 20.3 16.7 20.3 9.8 20.3 3.7 14.2 3.7 7.3 3.7 5.3 5.2 3.8 7.2 3.6Z" fill="#FFC400"/></svg>';
export function creerFinal() {
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(FOV, M.ASP, .05, 6000), s = { id: 'final', t0: tb(K), t1: 1e6, scene, camera: cam }, G = new THREE.Group(), V = new THREE.Vector3(); cam.rotation.order = G.rotation.order = 'YXZ';
  const ui = s.dom = M.h('div', 'calque fin', document.getElementById('ui')), ligne = (c, x) => M.h('div', c, ui, x), h1 = ligne('h1', 'DE <i>20H</i> À <i>5H</i>'), h2 = ligne('h2', 'ORLÉANS ET JUSQU’À 30 KM AUTOUR'), tel = ligne('tel', `<u>${TEL}</u><b>06 42 55 24 72</b>`), res = ligne('res', '<span>SNAPCHAT <b>BUR-TOS45</b></span><em></em><span><b>BURTOS.FR</b></span>');
  let ciel, logo, titre, voile, halo, onde = [], f = [], P = [], grains = [], eclats = [];
  s.init = async () => {
    ciel = await creerVille('skyline', { zn: 62, zf: 5000, bord: .28, bordY: .8, expo: .80, gain: 1.1 }); scene.add(ciel); G.rotation.set(SIT * rad, -LAC * rad, 0); scene.add(G);
    // voile sombre derrière les textes
    voile = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms: { alpha: { value: 1 } }, transparent: true, depthTest: false, depthWrite: false, vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: 'uniform float alpha; varying vec2 vUv; void main(){ float y = 1. - vUv.y; gl_FragColor = vec4(.004, .006, .014, alpha*(.80*smoothstep(.43, .60, y) + .12)); }' })); voile.renderOrder = -6; voile.frustumCulled = false; scene.add(voile);
    const add = (geo, mat, o) => { const m = new THREE.Mesh(geo, mat); m.renderOrder = o; m.frustumCulled = false; G.add(m); return m; };
    halo = add(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: M.texHalo(256, 2.6), color: 0xff9a1e, transparent: true, depthTest: false, depthWrite: false, blending: THREE.AdditiveBlending }), -4); halo.position.set(0, YL, -DL - .5); halo.scale.setScalar(5.6);
    for (const [dx, k] of [[-15, 1], [15, -1], [-7, 1], [7, -1]]) { const q = creerFaisceau([.9, .93, 1], .7); q.userData = { k, a: Math.abs(dx) > 10 ? 1 : .6, r: Math.abs(dx) > 10 ? .30 : .13 }; const c = (-24) * rad, l = (LAC + dx) * rad; q.position.set(Math.sin(l) * Math.cos(c), Math.sin(c), -Math.cos(l) * Math.cos(c)).multiplyScalar(58); scene.add(q); f.push(q); }
    logo = await creerLogo3D(); G.add(logo.g);
    // ondes de choc dorées
    for (const k of [0, 4]) { const m = add(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms: { alpha: { value: 0 }, e: { value: .1 } }, transparent: true, depthTest: false, depthWrite: false, blending: THREE.AdditiveBlending, vertexShader: 'varying vec2 vUv; void main(){ vUv = uv*2. - 1.; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'uniform float alpha, e; varying vec2 vUv; void main(){ float r = length(vUv), a = smoothstep(1. - e, 1. - e*.25, r)*smoothstep(1., 1. - e*.2, r); gl_FragColor = vec4(vec3(1., .60, .12)*a*alpha, 1.); }' }), 190); m.userData.k = k; onde.push(m); }
    // les 8 produits, burgers refermés et tacos entiers, en couronne autour du logo
    const ids = M.CFG.burgers.flatMap((b, i) => [b.id, M.CFG.tacos[i].id]);
    for (const [i, id] of ids.entries()) { const q = await creerProduit(id), bu = !!MB[id]; q.bu = bu; q.i = i; G.add(q.g); q.L.forEach((m, j) => { const o = m.userData; if (!bu && o.nom !== 'tacos') { o.cache = true; return; } m.scale.z = .5; m.position.set(o.base.x, o.base.y + (bu ? (MB[id].ferme[o.nom] ?? 0) * .62 : 0), 0); o.j = j; }); P.push(q); }
    titre = creerTitre([['ON TE LIVRE', .046, .572]]); scene.add(titre);
    const g = o => { const m = creerGrains(o); m.renderOrder = 320; G.add(m); return m; };
    grains = [g({ n: 60, graine: 401, lo: [-3, -3.4, -9], hi: [3, 4.2, -2], taille: [.008, .022], couleurs: [[1, .76, .3], [1, .6, .2], [.7, .8, 1]], force: [1, 4], vitesse: [.02, .18, .05], alea: .12 })];
    eclats = [0, 4].map((k, i) => { const m = g({ n: i ? 90 : 170, graine: 411 + i, lo: [0, YL, -DL + .2], hi: [1, 1, 1], taille: [.010, .030], couleurs: [[1, .74, .26], [1, .55, .14], [1, .92, .7]], force: [4, 16], vitesse: [0, .4, 1.4], alea: i ? 7 : 10, boum: tb(K + k) - .01, amorti: 2.9, chute: 1.1, dur: 1.5 }); m.userData.k = k; return m; });
    eclats.forEach(m => { m.parent.remove(m); scene.add(m); m.userData.monde = true; });
  };
  s.avantRendu = avantRendu;
  s.sous = t => { const u = kt(t) - K; return u < .5 ? 4 : u < 1 ? 2 : u < 1.4 ? 3 : 1; };
  const poser = t => { const u = kt(t) - K, r = E.out3(p(u, 0, 5)); cam.position.set(mix(-.35, .30, r) + bruit(t * .5, 41) * .04, mix(-.22, .10, r) + bruit(t * .45, 42) * .04, mix(.55, 0, r)); cam.rotation.set(SIT * rad + bruit(t * .6, 43) * .005 + mix(.035, -.016, r), -LAC * rad + bruit(t * .5, 44) * .005 + mix(-.055, .046, r), bruit(t * .4, 45) * .006); cam.updateProjectionMatrix(); };
  s.update = t => {
    const u = kt(t) - K, e0 = ressort(t, tb(K) - .012, 1.7, 5.6), c4 = M.impulsion(t, tb(K + 4), 6) * (u >= 4 ? 1 : 0), c1 = [1, 2, 3].reduce((a, q) => a + (u >= q ? M.impulsion(t, tb(K + q), 8) : 0), 0);
    OPT.ouv.value = 0; OPT.foc.value = DL; eclats.forEach(m => { const d = t - tb(K + m.userData.k); m.material.uniforms.alpha.value = d < 0 || d > 2.2 ? 0 : Math.exp(-1.7 * d); m.material.uniforms.lo.value.set(0, m.userData.k ? YL : YL * .25, -DL + .2).applyMatrix4(G.matrixWorld); });
    G.updateMatrixWorld(); majGrains([...grains, ...eclats], cam, t, poser, M.pose(s, t) / s.sous(t)); poser(t); cam.updateMatrixWorld(); const mg = G.matrixWorld;
    grains.forEach(m => { const q = m.userData.u; q.vp0.value.multiply(mg); q.vp1.value.multiply(mg); });            // ces poussières sont dans le repère du logo
    // logo : plein cadre à l'impact, puis il se place en haut avec un rebond
    logo.g.position.set(0, mix(0, YL, e0) + Math.sin(t * 1.3) * .012, -DL); logo.g.scale.setScalar(mix(.96 * HL, RL, e0) * (1 + .055 * c4 + .014 * c1)); logo.poser(t, 0, 1, u < 3.95 ? mix(-1.1, 1.1, p(u, 1.1, 1.9)) : mix(-1.1, 1.1, p(u, 4.0, 4.7))); logo.u.expo.value = 1 + .25 * M.impulsion(t, tb(K), 5) + .18 * c4;
    halo.material.color.setRGB(.30 + .55 * M.impulsion(t, tb(K), 5) + .30 * c4 + .06 * c1, .135 + .26 * M.impulsion(t, tb(K), 5) + .15 * c4 + .03 * c1, .012 + .03 * c4);
    onde.forEach(m => { const d = t - tb(K + m.userData.k), r = E.out3(clamp(d / .62)); m.userData.cache = d < 0 || d > .62; m.position.set(0, YL * Math.min(1, e0), -DL - .1); m.scale.setScalar(mix(1, m.userData.k ? 3.2 : 4.6, r)); m.material.uniforms.e.value = mix(.22, .045, r); m.material.uniforms.alpha.value = (1 - clamp(d / .62)) ** 2 * (m.userData.k ? .7 : 1.3); });
    f.forEach((q, i) => { q.quaternion.copy(cam.quaternion); q.rotateZ(-q.userData.k * (q.userData.r + .09 * Math.sin(t * .9 + i * 1.7)) - cam.rotation.z); q.scale.set(30, 104, 1); q.material.uniforms.alpha.value = (.22 + .16 * c1 + .34 * c4) * q.userData.a * p(u, .05, .5); });
    // couronne de produits : jaillit du logo puis tourne lentement ; ceux de devant passent plus bas et plus gros
    const tour = -.35 + 1.5 * E.out3(p(u, 0, 2.2)) + u * .16;
    P.forEach((q, i) => {
      const a = tour + i * Math.PI / 4, ar = clamp(ressort(t, tb(K) + .03 + i * .012, 1.35, 4.6), 0, 1.3), c = Math.cos(a), x = 1.27 * Math.sin(a), y = YL - 1.02 * c + (c > 0 ? .02 : -.02) * Math.abs(c), z = 1.05 * c, d = ar;
      q.g.position.set(x * d, mix(YL, y, d) + Math.sin(t * 1.5 + i * 1.3) * .03, -DL + z * d); const ech = (q.bu ? .262 : .375) * mix(.25, 1, clamp(d)) * (1 + .05 * c4); q.g.scale.setScalar(ech); q.g.rotation.set(.02, Math.sin(t * .9 + i) * .16, (q.bu ? .10 : -.06) * Math.sin(t * .8 + i * 2) + (1 - Math.min(1, d)) * 1.6 * (i % 2 ? 1 : -1));
      const o = z * d > 0 ? 210 + Math.round(z * 60) : 20 + Math.round((z + 1.2) * 60); q.L.forEach((m, j) => { if (m.userData.cache) return; m.renderOrder = o + (20 - j) * .01; const U = m.material.uniforms; U.alpha.value = p(ar, .02, .12); U.expo.value = mix(.66, 1.04, p(z, -1.1, .5)) * (1 + .12 * c4); U.lum.value.set(0, 2, 0); U.lumC.value.set(1, .82, .5); U.lumF.value = .12; });
    });
    // textes
    const t1 = tb(K + 1); titre.visible = u > .96; titre.userData.placer(cam, n => { const t0 = t1 + n * .014 - .02, z = ressort(t, t0, 2.5, 9); return { a: clamp((t - t0) / .05), z: (1 - z) * 2.6, rz: (1 - z) * (n % 2 ? .5 : -.5), ry: (1 - z) * .9, s: 1 + .05 * c4 }; });
    const mont = (el, k, dx = 0, s0 = .86) => { const z = ressort(t, tb(K + k) - .03, 1.9, 8), a = clamp((t - tb(K + k) + .03) / .09); M.css(el, { opacity: a, transform: `translate(-50%,0) translate(${((1 - z) * dx).toFixed(1)}px,${((1 - z) * 46).toFixed(1)}px) scale(${mix(s0, 1, z).toFixed(4)})` }); };
    mont(h1, 1.5, 0, .6); mont(h2, 2); mont(tel, 2.5, 0, .7); mont(res, 3); if (u > 4) { const e = .045 * c4; tel.style.transform = `translate(-50%,0) scale(${(1 + e).toFixed(4)})`; }
    return { bloom: .30 + .3 * M.impulsion(t, tb(K), 5), rayon: .62, seuil: .98, vign: .42, grain: .03, ca: .0007 + .003 * M.impulsion(t, tb(K), 7), contraste: 1.04, sat: 1.05, teinte: [.99, 1, 1.05], zoom: .42 * (1 - p(u, 0, .22)) ** 2, zy: .5 + .215 * Math.min(1, e0), flash: .55 * M.impulsion(t, tb(K), 32) + .05 * c4, flashCol: 0xffe0a0, calme: .75 };
  };
  return s;
}
