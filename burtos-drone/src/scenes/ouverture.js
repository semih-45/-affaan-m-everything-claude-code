/* Scène « ouverture » (début → temps 4) : vue de drone. Décollage d'un toit de New York, regard à gauche (burger géant), à droite (tacos géant), le vide,
   puis sur le drop la plongée, la rue, Times Square aux couleurs de BUR-TOS, et l'entrée dans l'écran « Le Big States ». */
import * as M from '../moteur.js';
import { creerProduit, OPT, avantRendu } from '../photo3d.js';
import { creerVille, creerRue, creerPhares, creerFaisceau, materiauVille } from '../ville.js';
import { creerGrains, majGrains } from '../objets.js';
import { mot3D } from '../lettrage.js';
import { creerHUD } from '../hud.js';
const { THREE, tb, kt, E, mix, p, clamp, cle, bruit, ressort } = M;
const rad = Math.PI / 180, V = new THREE.Vector3(), V2 = new THREE.Vector3(), Q = new THREE.Quaternion();
const dirv = (lacet, site, d) => new THREE.Vector3(Math.sin(lacet * rad) * Math.cos(site * rad), Math.sin(site * rad), -Math.cos(lacet * rad) * Math.cos(site * rad)).multiplyScalar(d);   // lacet > 0 = à droite
const VIDE = -4, COUPE = .93, FIN = 4;          // temps musicaux : regard dans le vide, passage dans la rue, entrée dans l'écran
export function creerOuverture() {
  const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(50, M.ASP, .05, 3000), s = { id: 'ouverture', t0: -1, t1: tb(FIN), scene, camera: cam }; cam.rotation.order = 'YXZ';
  const ui = s.dom = M.h('div', 'calque', document.getElementById('ui')), G1 = new THREE.Group(), G2 = new THREE.Group(), G3 = new THREE.Group(); scene.add(G1, G2, G3);
  const TACOS = M.Q.get('tacos') || 'poulet-merguez'; let hud, ciel, vide, times, rue, phares, ecran, parapet, burger, tacos, lettres, B3, halo = [], fx = [], grains = {}, final;
  s.init = async () => {
    hud = creerHUD(ui); await hud.pret;
    // ---- 1. le toit : la ville, le bord du toit, les produits géants, les lettres
    ciel = await creerVille('skyline', { zn: 62, zf: 5000, bord: .28, bordY: .8, expo: 1.06, gain: 1.1 }); G1.add(ciel);
    const tp = await M.tex('assets/ville/parapet.webp'); parapet = new THREE.Mesh(new THREE.PlaneGeometry(1.8, 1), new THREE.MeshBasicMaterial({ map: tp, transparent: true, depthTest: false, depthWrite: false })); parapet.renderOrder = 350; parapet.frustumCulled = false; G1.add(parapet);
    const th = M.texHalo(256, 2.4), sp = (col, o) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.MeshBasicMaterial({ map: th, color: new THREE.Color(...col), transparent: true, depthTest: false, depthWrite: false, blending: THREE.AdditiveBlending })); m.renderOrder = o; m.frustumCulled = false; G1.add(m); return m; };
    for (const [id, lac, site, d, ech, pos] of [['le-big-states', -21.6, 8.3, 46, 5.45, 'b'], [TACOS, 21.8, 7.4, 46, 9.2, 't']]) {
      const q = await creerProduit(id); q.pos = dirv(lac, site, d); q.g.position.copy(q.pos); q.g.scale.setScalar(ech); q.g.rotation.order = 'YXZ'; q.lac = lac; q.ech = ech; G1.add(q.g); q.L.forEach((m, i) => { m.scale.z = .62; m.userData.i = i; });
      q.halo = sp([1, .8, .6], -12); q.halo.position.copy(q.pos).multiplyScalar(1.03); q.halo.scale.setScalar(ech * 5.2);
      q.f = [-1, 1].map(k => { const f = creerFaisceau([.95, .95, 1], .75); f.position.copy(dirv(lac + k * 11, -24, d * 1.25)); f.userData.k = k; G1.add(f); return f; }); if (pos === 'b') burger = q; else tacos = q;
    }
    lettres = [mot3D('BUR'), mot3D('TOS')]; [[-20.5, -9.4, 5.2], [18.6, -7.6, 5.2]].forEach(([lac, site, ech], i) => { const w = lettres[i]; w.g.position.copy(dirv(lac, site, 38)); w.g.rotation.y = -lac * rad; w.g.scale.setScalar(ech); w.ech = ech; G1.add(w.g); });
    // ---- 2. le vide, vu d'en haut ; les lettres y tombent
    vide = await creerVille('vide', { zn: 38, zf: 420, bord: .3, expo: .95, gain: .7 }); G2.add(vide);
    B3 = mot3D('BUR-TOS'); B3.lettres.forEach(e => G2.add(e));
    // ---- 3. la rue, Times Square, l'écran
    times = await creerVille('times', { zn: 2.5, zf: 420, dec: .035, expo: 1.05, gain: .55 }); G3.add(times); const u = times.userData;
    times.quaternion.setFromUnitVectors(u.point(3344, 2190, 1).normalize(), new THREE.Vector3(0, 0, -1)); times.updateMatrixWorld();
    rue = await creerRue({ x0: -9.5, x1: 9.5, z0: 150, z1: 1.5 }); G3.add(rue); phares = creerPhares({ x0: -5.6, x1: 5.6 }); G3.add(phares);
    const dome = new THREE.Mesh(new THREE.SphereGeometry(900, 24, 12), new THREE.MeshBasicMaterial({ color: new THREE.Color(.0011, .0006, .0009), side: THREE.BackSide, depthWrite: false })); dome.renderOrder = -60; G3.add(dome);
    // écran d'arrivée : l'affiche en haute définition, posée exactement sur l'écran de la photo ; de près on voit ses points lumineux
    const zE = 108, C = [[3334, 1683], [3461, 1674], [3472, 1893], [3342, 1897]].map(([x, y]) => u.point(x, y, zE).applyMatrix4(times.matrixWorld)), te = await M.tex('assets/ville/ecran.jpg', { aniso: 16 });
    const ge = new THREE.PlaneGeometry(1, 1, 12, 20), pe = ge.attributes.position, ue = ge.attributes.uv; for (let i = 0; i < pe.count; i++) { const a = ue.getX(i), b = 1 - ue.getY(i); V.copy(C[0]).lerp(C[1], a); V2.copy(C[3]).lerp(C[2], a); V.lerp(V2, b); pe.setXYZ(i, V.x, V.y, V.z); }
    ecran = new THREE.Mesh(ge, new THREE.ShaderMaterial({ uniforms: { carte: { value: te }, pts: { value: 0 }, expo: { value: 1.12 }, taille: M.TAILLE, ...M.mvp() }, vertexShader: `varying vec2 vUv; ${M.GLSL_VIT} void main(){ vUv = uv; vV = trajet(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }`,
      fragmentShader: `uniform sampler2D carte; uniform float pts, expo; varying vec2 vUv, vV; const vec2 N = vec2(300., 500.);
        vec3 led(vec2 w, float lod){ vec3 a = textureLod(carte, w, lod).rgb; if (pts < .004) return a; vec2 g = fract(w*N) - .5, c = (floor(w*N) + .5)/N; float v = smoothstep(.46, .26, length(g))*2.3 + .10; return mix(a, textureLod(carte, c, 1.6).rgb*v, pts); }
        void main(){ vec2 dx = dFdx(vUv), dy = dFdy(vUv), ts = vec2(textureSize(carte, 0)), d = dx*vV.x + dy*vV.y; float lv = length(vV), pas = max(length(dx*ts), length(dy*ts)), n = lv < 1.4 ? 1. : clamp(ceil(lv*.5), 4., 20.), lod = log2(max(pas*max(1., lv/n*.8), 1.)); vec3 c = vec3(0.);
          for (int i = 0; i < int(n); i++) c += led(vUv + d*((float(i) + .5)/n - .5), lod); gl_FragColor = vec4(c/n*expo, 1.); }`, depthTest: false })); ecran.renderOrder = -20; ecran.frustumCulled = false; G3.add(ecran);
    // enseignes BUR-TOS accrochées aux immeubles de la rue
    for (const [n, x, y, z, l] of [['h-spicy', -7.4, 13, 52, 5.2], ['h-mac10', 7.2, 17, 40, 5.4], ['h-montagnard', -7.2, 9.5, 27, 4.8], ['b-burtos', 7.0, 8.5, 20, 5.6], ['h-bigstates', 7.3, 34, 66, 6], ['h-spicy', -7.3, 46, 74, 6], ['b-burtos', -6.8, 24, 44, 6.5]]) { const t = await M.tex(`assets/ville/aff-${n}.jpg`, { srgb: false }), r = t.image.height / t.image.width, m = new THREE.Mesh(new THREE.BoxGeometry(l, l * r, .35), materiauVille(t, { expo: 1.25, gain: .3 })); m.position.set(x, y, z); m.renderOrder = -38; G3.add(m); }
    // position d'arrivée devant l'écran : même cadrage que le premier gros plan de la scène suivante
    const X = C[1].clone().sub(C[0]).add(C[2]).sub(C[3]).multiplyScalar(.5), Y = C[0].clone().sub(C[3]).add(C[1]).sub(C[2]).multiplyScalar(.5), N = X.clone().cross(Y).normalize(), hp = Y.length();
    final = { but: C[0].clone().addScaledVector(X, 735 / 1800).addScaledVector(Y, -1709 / 3000), d: hp * 1505 / 3000 / 2 / Math.tan(18 * rad), N, X: X.normalize(), Y: Y.clone().normalize(), C }; final.pos = final.but.clone().addScaledVector(N, final.d);
    // ---- poussières et traits de vitesse
    const g = (o, G) => { const m = creerGrains(o); G.add(m); return m; };
    grains.toit = [g({ n: 46, graine: 3, lo: [-9, -7, -24], hi: [9, 7, -1.2], taille: [.006, .018], couleurs: [[1, .74, .42], [.55, .7, 1]], force: [.5, 2], vitesse: [.35, .05, .2], alea: .2 }, G1)];
    grains.chute = [g({ n: 240, graine: 4, lo: [-26, -50, -190], hi: [34, 20, 12], taille: [.02, .06], couleurs: [[1, .78, .45], [.7, .85, 1]], force: [1.5, 6], vitesse: [0, 0, 0], alea: .4 }, G2)];
    grains.rue = [g({ n: 260, graine: 6, lo: [-8, -1.5, -40], hi: [8, 110, 120], taille: [.008, .03], couleurs: [[1, .74, .38], [1, .5, .2], [.8, .9, 1]], force: [2, 9], vitesse: [0, 0, 0], alea: .3 }, G3)];
    grains.toit[0].renderOrder = 330; grains.chute[0].renderOrder = 330; grains.rue[0].renderOrder = 330;
  };
  s.avantRendu = avantRendu;
  s.sous = t => { const k = kt(t); const L = [-11, -10, -9, -7, -6, -5], arrive = L.some(q => k > q - .15 && k < q - .035), choc = L.some(q => k >= q - .035 && k < q + .12); return k < -12.9 ? 3 : k < -12.45 ? 1 : k < -11.7 ? 4 : arrive ? 16 : choc ? 6 : k < -8.6 ? 1 : k < -8.15 ? 9 : k < -7.8 ? 4 : k < -4.5 ? 1 : k < -3.6 ? 11 : k < -2.2 ? 8 : k < -1.4 ? 5 : k < -.1 ? 2 : k < COUPE ? 4 : k < 2.25 ? 5 : k < 3.1 ? 2 : 4; }; s.coupes = [tb(VIDE), tb(COUPE)];
  s.obtu = t => { const k = kt(t); return k < COUPE ? 1 : 1 - .68 * (1 - p(k, 1.95, 2.3)); };       // chute entre les immeubles : pose courte, on voit passer les fenêtres et les enseignes
  s.demi = t => { const k = kt(t); return (k > -12.4 && k < -11.75) || (k > -8.55 && k < -7.85) || (k > -4.45 && k < -3.7) || (k > .12 && k < 2.1) || (k > 3.2 && k < 3.9); };          // mouvements rapides : calcul en 1080p, invisible à l'œil
  /* caméra : fonction pure du temps musical ; renvoie les grandeurs utiles à l'affichage */
  const VISE = new THREE.Vector3(7.9, -41, -184);                       // le carrefour, tout en bas
  const poser = t => {
    const k = kt(t), fl = (a, g) => bruit(t * a, g); let alt, vit, rl = 0;
    if (k < VIDE) {
      const lac = cle(k, [[-14.3, 12.8], [-12.3, 6.2], [-12.08, -6], [-11.86, -25.2], [-11.5, -24.4], [-8.55, -21.3], [-8.28, 2], [-8.03, 24.8], [-7.7, 24], [-4.5, 21], [-4, 15]]);
      const sit = cle(k, [[-14.3, -3.2], [-13.1, 1.7], [-12.3, 2.6], [-11.8, 1.2], [-8.5, 1.8], [-8, 1.2], [-4.62, 1.8], [-4.3, -6], [-4, -34]]);
      rl = cle(k, [[-14.3, .025], [-12.35, -.01], [-12.05, .14], [-11.7, -.03], [-8.55, .012], [-8.25, -.15], [-7.8, .03], [-4.5, -.01], [-4, .06]]) + fl(.7, 3) * .006;
      cam.position.set(cle(k, [[-14.3, -.5], [-12, .5], [-8, -.8], [-4, .9]]) + fl(.5, 4) * .08, cle(k, [[-14.3, -.60], [-13.8, -.36], [-13.05, .9], [-12, 1.7], [-4, 2.4]]) + fl(.6, 5) * .07, cle(k, [[-14.3, 0], [-12, -3.2], [-8.2, -5.5], [-4, -6.5]]));
      cam.fov = cle(k, [[-14.3, 50], [-12.35, 50], [-12.1, 58], [-11.8, 50], [-8.5, 48], [-8.25, 58], [-7.9, 50], [-4.5, 49], [-4, 62]]); cam.rotation.set(sit * rad + fl(.8, 1) * .004, -lac * rad + fl(.7, 2) * .005, rl);
      alt = 381 + cam.position.y; vit = 14 + 9 * Math.abs(fl(.6, 9)) + 60 * p(k, -12.3, -12) * (1 - p(k, -11.9, -11.6)) + 60 * p(k, -8.5, -8.2) * (1 - p(k, -8.1, -7.8));
    } else if (k < COUPE) {
      const u = E.in3(p(k, -.04, 1.02)) * .9 + .10 * p(k, 0, 1), an = E.io2(p(k, -.62, -.1)) * (1 - p(k, 0, .25)), dz = -u * 166 + an * 5;
      const ty = cle(k, [[-4, 36], [-3.72, 11], [-3.4, -1.5], [-3.05, .5], [-.6, 0], [1, 0]]); rl = cle(k, [[-4, .10], [-3.4, -.02], [-.5, .09], [-.05, .05], [.95, -.42]]) + fl(.5, 3) * .01;
      const c = new THREE.Vector3(1.9, -5.4, 0), a = u; cam.position.set(mix(0, VISE.x * .97, a) + fl(.45, 4) * .25, mix(0, VISE.y * .99, a) + fl(.5, 5) * .22, 3 + dz);
      cam.fov = cle(k, [[-4, 62], [-3.5, 50], [-.7, 50], [-.1, 46], [.5, 66], [.95, 86]]); cam.rotation.set(ty * rad - .10 * (1 - a) + fl(.7, 1) * .006, -.035 * (1 - a) + fl(.6, 2) * .006, rl);
      alt = mix(381, 120, u) + an * 4; vit = 6 + 6 * Math.abs(fl(.6, 9)) + 240 * p(k, 0, .8);
    } else {
      // la rue : chute entre les immeubles, redressement, Times Square, puis l'écran
      const y = cle(k, [[COUPE, 104], [1.25, 52], [1.62, 11], [1.9, 2.4], [2.2, .7], [3.1, .9], [3.55, 5.5], [3.93, final.pos.y], [4, final.pos.y]]), z = cle(k, [[COUPE, 82], [1.25, 74], [1.62, 50], [1.9, 16], [2.2, 1.2], [3.05, -1.2], [3.5, -46], [3.90, final.pos.z + .4], [4, final.pos.z]]), x = cle(k, [[COUPE, .5], [1.6, -1.2], [2.1, .8], [2.7, .2], [3.1, .1], [3.9, final.pos.x], [4, final.pos.x]]);
      cam.position.set(x, y, z); const sit = cle(k, [[COUPE, -88], [1.22, -76], [1.6, -26], [1.88, 3], [2.2, 9.5], [3.0, 8.2], [3.5, 4]]), v = E.io2(p(k, 3.0, 3.75)); rl = cle(k, [[COUPE, .55], [1.3, .30], [1.75, -.16], [2.15, .05], [2.7, 0], [3.3, -.07], [3.8, 0], [4, 0]]);
      cam.fov = cle(k, [[COUPE, 86], [1.5, 84], [1.95, 74], [2.25, 57], [3.05, 54], [3.45, 62], [3.9, 36], [4, 36]]); cam.rotation.set(sit * rad + fl(.9, 1) * .006, cle(k, [[COUPE, 0], [1.7, .05], [2.2, -.02], [3, 0]]) + fl(.8, 2) * .006, rl);
      if (v > 0) { const q0 = cam.quaternion.clone(); const mt = new THREE.Matrix4().makeBasis(final.X, final.Y, final.N); Q.setFromRotationMatrix(mt); const vise = new THREE.Quaternion().setFromRotationMatrix(new THREE.Matrix4().lookAt(cam.position, final.but, new THREE.Vector3(Math.sin(rl), Math.cos(rl), 0))); q0.slerp(vise, v); q0.slerp(Q, E.io2(p(k, 3.55, 3.93))); cam.quaternion.copy(q0); }
      alt = Math.max(3, y); vit = cle(k, [[COUPE, 250], [1.6, 268], [2.1, 120], [2.6, 34], [3.1, 60], [3.6, 210], [4, 90]]);
    }
    cam.updateProjectionMatrix(); return { k, alt, vit, rl };
  };
  const ecranXY = q => { V.copy(q).project(cam); return [(V.x + 1) * 540, (1 - V.y) * 960]; };
  s.update = t => {
    const k0 = kt(t), dans = k0 < VIDE ? 1 : k0 < COUPE ? 2 : 3; G1.visible = dans === 1; G2.visible = dans === 2; G3.visible = dans === 3;
    const actifs = dans === 1 ? grains.toit : dans === 2 ? grains.chute : grains.rue; if (dans > 1) grains.chute[0].material.uniforms.alpha.value = mix(.25, 1, p(k0, -.1, .35)); grains.rue[0].material.uniforms.alpha.value = 1 - p(k0, 1.95, 2.5) * .85;
    majGrains(actifs, cam, t, poser, M.pose(s, t) / s.sous(t)); const { k, alt, vit, rl } = poser(t); cam.updateMatrixWorld(); OPT.ouv.value = 0; OPT.foc.value = 40;
    const coup = [-14, -13, -12, -11, -10, -9, -8, -7, -6, -5].reduce((a, q) => a + M.impulsion(t, tb(q), 7), 0);
    if (dans === 1) {
      const d0 = 1.95; parapet.userData.cache = k > -12.9; parapet.scale.setScalar(d0 * 2 * Math.tan(25 * rad) * 1.06); parapet.position.copy(dirv(12, 0, d0)).add(V.set(-.34, -.62 - .50, -.07)); parapet.rotation.set(0, -12 * rad, 0); parapet.material.color.setScalar(1.5);
      for (const q of [burger, tacos]) {
        const b = q === burger, kA = b ? -12 : -8, a = b ? 1 : 1, kc = b ? [-11, -10, -9] : [-7, -6, -5], e = kc.reduce((s2, c) => s2 + M.impulsion(t, tb(c), 6) * (k >= c ? 1 : 0), 0), ar = ressort(t, tb(kA) - .16, 1.1, 4.2), vis = p(k, kA - .42, kA - .25);
        q.g.position.copy(q.pos); q.g.position.y += Math.sin(t * 1.1 + (b ? 0 : 2)) * .35 - (1 - ar) * 7; q.g.scale.setScalar(q.ech * mix(.72, 1, ar) * (1 + e * .035)); q.g.rotation.set(.02, -q.lac * rad * .85 + Math.sin(t * .7 + (b ? 0 : 1.3)) * .07 + (1 - ar) * (b ? -.5 : .5), Math.sin(t * .9) * .018);
        q.L.forEach((m, i) => { const o = m.userData; m.position.copy(o.base); const n = q.L.length; if (n > 1 && b) { const r = (n - 1) / 2 - i; m.position.y += r * (.018 + e * .045) + Math.sin(t * 1.6 + i * 1.1) * .012; m.rotation.set(-.02, Math.sin(t * 1.2 + i) * .03, 0); } const U = m.material.uniforms; U.alpha.value = vis; U.expo.value = .84 + e * .12; U.teinte.value.set(1, .965, .93); U.lum.value.set(q.pos.x + Math.sin(t * .9) * 16, q.pos.y - 14, q.pos.z + 20); U.lumC.value.set(1, .74, .40); U.lumF.value = .32 + e * .25; U.brume.value.set(.010, .022, .060, .0022); });
        q.halo.quaternion.copy(cam.quaternion); q.halo.material.color.setRGB(.035 + e * .07, .034 + e * .045, .05 + e * .02); q.halo.material.opacity = vis; q.f.forEach(f => { f.quaternion.copy(cam.quaternion); f.rotateZ(-f.userData.k * (-.34 + .12 * Math.sin(t * .8 + f.userData.k)) - cam.rotation.z); f.scale.set(26, 92, 1); f.material.uniforms.alpha.value = (.42 + e * .4) * Math.max(0, ar) * vis; });
      }
      lettres.forEach((w, j) => w.lettres.forEach((e, i) => { const kk = (j ? -7 : -11) + i, t0 = tb(kk) - .075, a = clamp((t - t0) / .05), z = a > 0 ? 1 - E.out3(clamp((t - t0) / .13)) : 1, c = M.impulsion(t, tb(kk), 9), B = e.userData.base; e.visible = a > 0; e.position.set(B.x, B.y + Math.sin(t * 1.3 + i) * .012, z * 3.2 + .05 * Math.sin(t * 1.1 + i * 2)); e.rotation.set(z * .9, (i - 1) * -.10 + Math.sin(t * .8 + i) * .04, z * (i % 2 ? -.5 : .5)); e.scale.setScalar(1 + .10 * c); e.userData.alpha(a); e.userData.mats[1].uniforms.expo.value = .96 + c * .55; }));
    } else if (dans === 2) {
      B3.lettres.forEach((e, i) => { const t0 = tb(-3.42) + [.08, .28, .0, .20, .36, .13, .24][i], d = Math.max(0, t - t0), B = e.userData.base, z = -17 - 5 * d - 26 * d * d, am = cle(k, [[-4, 3.2], [-3.66, 0]]); e.visible = z > -178; e.position.set(B.x * 1.2 + d * (B.x * .55 + 1.5) + Math.sin(t * 2 + i) * .05, 1.9 + am - d * 8.6 + Math.cos(t * 1.7 + i * 2) * .07, z); e.scale.setScalar(1.2);
        e.rotation.set(d * [1.4, -1.1, .9, 2, -1.3, 1.1, -.8][i], d * [-.8, 1.2, -1.5, 1, .9, -1.2, 1.3][i] + (i - 3) * -.05, d * [.9, -.7, 1.1, -1.4, .8, -1, .6][i] + [.05, -.04, .05, 0, -.05, .04, -.05][i]); e.userData.alpha(1 - p(z, -150, -176)); e.userData.mats[1].uniforms.expo.value = .96; });
      vide.material.uniforms.expo.value = .95 + .1 * p(k, -.1, .4);
    } else { phares.material.uniforms.t.value = t; ecran.material.uniforms.pts.value = p(k, 3.60, 3.90) * .92; ecran.material.uniforms.expo.value = mix(1.1, 1.0, p(k, 3.5, 4)); ecran.userData.cache = k < 1.9; }
    const pl = p(k, 0, .6), sec = k > 0 && k < 2.2 ? 1 : 0;
    // ---- affichage
    const h = { helices: { a: 1 - p(k, 3.25, 3.5), dx: bruit(t * 1.1, 21) * 6 + bruit(t * 23, 31) * 4 * sec, dy: bruit(t * .9, 22) * 6 - E.in2(p(k, 3.1, 3.5)) * 330 + bruit(t * 27, 32) * 4 * sec + 10 * E.io2(p(k, -.6, -.1)) * (1 - p(k, 0, .2)) - 8, rz: -rl * .10 + bruit(t * .8, 23) * .006, s: 1.02 + .09 * pl * (1 - p(k, 1.9, 2.4)), lum: 1 + .10 * coup }, a: 1 - p(k, 3.3, 3.6), alt, vit, roulis: -rl }, on = p(k, -14.07, -13.97), cl = k < -13.8 ? (Math.sin(t * 97) > -.2 ? 1 : .35) : 1; h.coins = h.rec = h.visee = on * cl; h.jauges = E.out3(p(k, -14, -13.6)); h.viseeS = 1 + .12 * coup * .4;
    h.carte = ressort(t, tb(-14) + .02, 1.5, 7); h.li = [p(k, -13.12, -12.95), p(k, -12.87, -12.7)]; h.rang = E.io3(p(k, -12.5, -12.05)); h.coche = [p(k, -11.72, -11.45), p(k, -7.72, -7.45)]; h.carteP = .05 * (M.impulsion(t, tb(-11.7), 8) * (k > -11.7 ? 1 : 0) + M.impulsion(t, tb(-7.7), 8) * (k > -7.7 ? 1 : 0)); h.carteA = 1 - p(k, .5, .9); h.rec *= 1 - p(k, -12.5, -12.2); h.jauges *= 1 - .55 * p(k, -12.3, -12) * (1 - p(k, -4.5, -4)); h.visee *= 1 - p(k, -12.3, -12.1) * (1 - p(k, -4.3, -4)); h.visee *= 1 - p(k, -3.3, -3.05) + p(k, .1, .3);
    if (k >= -3.06 && k < .12) { const n = Math.min(3, Math.floor(k + 3.06) + 1), d = t - tb(n - 4); h.compte = { n: String(4 - n), a: clamp((t - tb(-3.06)) / .05) * (1 - p(k, -.04, .10)), s: 1 + .10 * Math.exp(-9 * Math.max(d, 0)) + E.in3(p(k, -.12, .12)) * 2.2, sb: 1 + .75 * Math.exp(-13 * Math.max(d + .02, 0)), v: clamp(k - (n - 4)) }; if (n > 3) h.compte = null; }
    if (k > 2.28 && k < 3.62) { const c = final.C.map(ecranXY), x0 = Math.min(c[0][0], c[3][0]), x1 = Math.max(c[1][0], c[2][0]), y0 = Math.min(c[0][1], c[1][1]), y1 = Math.max(c[2][1], c[3][1]), e = E.out3(p(k, 2.28, 2.62)), mg = mix(300, 14, e); h.cadre = { x: x0 - mg, y: y0 - mg, w: x1 - x0 + 2 * mg, h: y1 - y0 + 2 * mg, a: p(k, 2.28, 2.4) * (1 - p(k, 3.4, 3.6)), t: '1 BURGER', ta: p(k, 2.55, 2.65) * (1 - p(k, 3.3, 3.5)) }; h.visee *= 1 - p(k, 2.2, 2.35); }
    hud.maj(t, h);
    const fl = M.impulsion(t, tb(-14), 12) * .05, pz = p(k, 0, .9);
    return { bloom: dans === 1 ? .34 : .30, rayon: .62, seuil: .95, vign: .5, grain: .034, ca: .0007 + .002 * pz * (1 - p(k, 2, 2.4)), contraste: dans === 1 ? 1.0 : 1.06, sat: 1.06, flash: fl + .5 * M.impulsion(t, tb(COUPE), 16) * (k > COUPE - .1 ? 1 : 0) * 0 + .32 * E.in3(p(k, 3.86, 4)), flashCol: k < 0 ? 0xbcd0ff : 0xffe9b8, teinte: dans === 1 ? [.97, 1, 1.10] : [1, 1, 1],
      zoom: dans === 2 ? .5 * E.in2(pz) : dans === 3 ? .12 * (1 - p(k, 1.5, 2.1)) + .34 * E.in2(p(k, 3.1, 3.6)) * (1 - p(k, 3.72, 3.95)) : 0, zx: dans === 3 && k > 3 ? ecranXY(final.but)[0] / 1080 : .5, zy: dans === 3 && k > 3 ? 1 - ecranXY(final.but)[1] / 1920 : .5, noir: k < -16 ? .0 : 0, calme: k < 0 ? .8 : 1 };
  };
  return s;
}
