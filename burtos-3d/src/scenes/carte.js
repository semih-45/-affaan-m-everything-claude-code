/* SCÈNE CARTE — de la position partagée à la zone de livraison : Orléans et son agglomération,
   puis le rayon de 30 km et les communes alentour. Données IGN (contours des communes, routes). */
import * as M from '../moteur.js';
const { THREE, V, F, p, mix, E, clamp, CFG, tb } = M;

const T0 = tb(28), T1 = tb(40);

export function creerCarte() {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(F(40, 56), M.ASP, 10, 400000);
  const dom = M.h('div', 'calque', document.getElementById('ui'));
  const U = { temps: { value: 0 }, rayon: { value: 0 }, balayage: { value: 0 } };
  const lieux = [], ui = {};
  let anneau, radar;

  async function init() {
    const [data, tex] = await Promise.all([fetch('assets/geo/carte.json').then(r => r.json()), M.tex('assets/geo/nuit-region.jpg', { aniso: 16 })]);
    scene.background = new THREE.Color(0x020305);
    scene.fog = new THREE.FogExp2(0x020305, .0000085);
    // sol : la région la nuit, assombrie, avec quadrillage cartographique
    const sol = new THREE.Mesh(new THREE.PlaneGeometry(73000, 73000), new THREE.ShaderMaterial({ uniforms: { ...U, tex: { value: tex } }, fog: false,
      vertexShader: `varying vec2 vUv; varying vec3 vP; void main(){ vUv=uv; vec4 w=modelMatrix*vec4(position,1.); vP=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
      fragmentShader: `uniform sampler2D tex; uniform float rayon, balayage, temps; varying vec2 vUv; varying vec3 vP;
        void main(){ vec3 c=texture2D(tex,vUv).rgb; float l=dot(c,vec3(.3,.55,.15)); c=mix(vec3(l)*vec3(1.,.82,.55),c,.65)*.62;
          vec2 g=vP.xz/2000.; vec2 w=max(fwidth(g),vec2(1e-4)); vec2 a=smoothstep(w*1.5,vec2(0.),abs(fract(g)-.5)-.5+w*.7); c+=vec3(.12,.1,.06)*max(a.x,a.y)*.25;
          float d=length(vP.xz); float dedans=1.-smoothstep(rayon-250.,rayon,d);
          c+=vec3(1.,.72,.12)*dedans*(.004+.03*smoothstep(rayon*.55,rayon,d));
          float ang=atan(vP.z,vP.x); float s=fract((ang/6.2832)-balayage); c+=vec3(1.,.75,.2)*pow(s,14.)*dedans*.1;
          float bord=1.-smoothstep(30000.,36000.,d); gl_FragColor=vec4(c*bord,1.); }` }));
    sol.rotation.x = -Math.PI / 2; scene.add(sol);
    // contours des autres communes (fins, discrets)
    const segAutres = [];
    data.autresCommunes.forEach(c => c.forEach(r => { for (let i = 0; i + 3 < r.length; i += 2) segAutres.push(r[i], 2, -r[i + 1], r[i + 2], 2, -r[i + 3]); }));
    const gA = new THREE.BufferGeometry(); gA.setAttribute('position', new THREE.Float32BufferAttribute(segAutres, 3));
    scene.add(new THREE.LineSegments(gA, new THREE.ShaderMaterial({ transparent: true, depthWrite: false,
      vertexShader: `varying vec3 vP; void main(){ vec4 w=modelMatrix*vec4(position,1.); vP=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
      fragmentShader: `varying vec3 vP; void main(){ float d=length(vP.xz); gl_FragColor=vec4(vec3(.2,.18,.15),(1.-smoothstep(24000.,34000.,d))*.8); }` })));
    // anneau de 30 km + graduations
    anneau = new THREE.Group(); scene.add(anneau);
    const ruban = (r1, r2, col, seg = 256) => { const m = new THREE.Mesh(new THREE.RingGeometry(r1, r2, seg), new THREE.MeshBasicMaterial({ color: col, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide })); m.rotation.x = -Math.PI / 2; m.position.y = 6; anneau.add(m); return m; };
    anneau.fort = ruban(.985, 1, new THREE.Color(4, 2.7, .5)); anneau.doux = ruban(.94, .985, new THREE.Color(.5, .33, .06));
    anneau.r10 = ruban(.333, .336, new THREE.Color(.8, .55, .12)); anneau.r20 = ruban(.663, .667, new THREE.Color(.8, .55, .12));
    // les lieux desservis
    const haloT = M.texHalo(128, 1.4);
    const noms = [...CFG.carte.proches, ...CFG.carte.loin];
    noms.forEach((nom, k) => {
      const L = data.lieux.find(l => l.nom === nom); if (!L) { console.warn('lieu absent', nom); return; }
      const proche = k < CFG.carte.proches.length, idx = proche ? k : k - CFG.carte.proches.length;
      const pos = new THREE.Vector3(L.x, 0, -L.y);
      const g = new THREE.Group(); g.position.copy(pos); scene.add(g);
      // contour + remplissage de la commune
      const lignes = [], formes = [];
      L.contour.forEach(r => { const pts = []; for (let i = 0; i < r.length; i += 2) { pts.push(new THREE.Vector2(r[i] - L.x, r[i + 1] - L.y)); lignes.push(r[i] - L.x, 8, -(r[i + 1] - L.y)); if (i + 2 < r.length) lignes.push(r[i + 2] - L.x, 8, -(r[i + 3] - L.y)); } formes.push(pts); });
      const gl = new THREE.BufferGeometry(); gl.setAttribute('position', new THREE.Float32BufferAttribute(lignes, 3));
      const contour = new THREE.LineSegments(gl, new THREE.LineBasicMaterial({ color: new THREE.Color(3, 2, .4), transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false }));
      g.add(contour);
      const remplis = formes.map(pts => { const sh = new THREE.Shape(pts); const m = new THREE.Mesh(new THREE.ShapeGeometry(sh), new THREE.MeshBasicMaterial({ color: new THREE.Color(1, .7, .1), transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide })); m.rotation.x = -Math.PI / 2; m.position.y = 4; g.add(m); return m; });
      // faisceau vertical + halo
      const faisceau = new THREE.Mesh(new THREE.CylinderGeometry(1, 1, 1, 24, 1, true), new THREE.ShaderMaterial({ uniforms: { alpha: { value: 0 } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
        vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
        fragmentShader: `uniform float alpha; varying vec2 vUv; void main(){ gl_FragColor=vec4(vec3(1.,.75,.25)*pow(clamp(1.-vUv.y,0.,1.),2.)*alpha,1.); }` }));
      g.add(faisceau);
      const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: haloT, color: new THREE.Color(2.5, 1.6, .35), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, opacity: 0 })); g.add(halo);
      // étiquette
      const et = M.h('div', 'lieu' + (proche ? ' proche' : '') + (nom === 'ORLÉANS' ? ' centre' : ''), dom, `<span>${nom}</span>${proche || !L.km ? '' : `<em>${Math.round(L.km)} KM</em>`}`);
      const trait = M.h('div', 'lieu-trait', dom), point = M.h('div', 'lieu-point', dom);
      const t0 = proche ? tb(28.5 + idx * .5) : tb(33 + idx * .5);
      lieux.push({ nom, g, pos, contour, remplis, faisceau, halo, et, trait, point, t0, proche, place: (V && CFG.carte.etiquettesVertical && CFG.carte.etiquettesVertical[nom]) || (CFG.carte.etiquettes || {})[nom] || [0, 36] });
    });
    construireUI();
  }

  function construireUI() {
    const st = M.h('style', '', document.head);
    st.textContent = `
      .lieu{position:absolute;display:flex;align-items:center;gap:10px;white-space:nowrap;font:800 ${F(24, 26)}px Mont;color:#fff;letter-spacing:.02em;
        padding:7px 16px;border-radius:30px;background:rgba(8,8,10,.8);border:1.5px solid rgba(255,210,26,.55)}
      .lieu-trait{position:absolute;height:2px;background:linear-gradient(90deg,rgba(255,210,26,.95),rgba(255,210,26,.5));transform-origin:0 50%}
      .lieu-point{position:absolute;width:14px;height:14px;margin:-7px 0 0 -7px;border-radius:50%;background:#fff;box-shadow:0 0 0 3px var(--j),0 0 16px 4px rgba(255,200,0,.9)}
      .lieu em{font:700 ${F(18, 19)}px Raj;font-style:normal;letter-spacing:.14em;color:var(--j);margin-left:4px}
      .lieu.proche{font-size:${F(26, 28)}px;border-color:rgba(255,210,26,.9)}
      .lieu.centre{font-size:${F(36, 38)}px;background:var(--j);color:#111;padding:10px 24px}
      .carte-titre{position:absolute;left:0;right:0;top:${F(56, M.ZONE_SURE ? 230 : 120)}px;text-align:center}
      .carte-km{position:absolute;left:0;right:0;top:${F(40, M.ZONE_SURE ? 230 : 110)}px;text-align:center}
      .carte-min{position:absolute;left:50%;transform:translateX(-50%);bottom:${F(52, 150)}px;width:${F(1300, 960)}px;text-align:center;padding:16px 30px;border-radius:18px;
        background:rgba(8,8,10,.72);border:1.5px solid rgba(255,210,26,.5);font:600 ${F(30, 34)}px Mont;color:#fff;line-height:1.3}
      .carte-min b{color:var(--j)}
      .carte-src{position:absolute;right:18px;bottom:12px;font:600 12px Raj;letter-spacing:.1em;color:rgba(255,255,255,.4)}`;
    ui.titre = M.h('div', 'carte-titre', dom);
    ui.t1 = M.ligne(ui.titre, CFG.carte.titre, 'm9i ombre'); M.css(ui.t1, { fontSize: F('66px', '64px') });
    ui.t2 = M.ligne(ui.titre, CFG.carte.sousTitre, 'm9i ombre j'); M.css(ui.t2, { fontSize: F('46px', '48px'), marginTop: '6px' });
    ui.km = M.ligne(dom, CFG.carte.rayon, 'carte-km m9i ombre'); M.css(ui.km, { fontSize: F('104px', '112px') });
    ui.min = M.h('div', 'carte-min', dom, CFG.carte.minimum.replace('minimum de commande', '<b>minimum de commande</b>'));
    ui.src = M.h('div', 'carte-src', dom, CFG.carte.source);
  }

  const v3 = new THREE.Vector3();
  function ecran(v) { v3.copy(v).project(camera); return [(v3.x * .5 + .5) * M.W, (-v3.y * .5 + .5) * M.H, v3.z]; }

  function update(t) {
    U.temps.value = t;
    // caméra : de la place du Martroi vers l'agglomération, puis le rayon de 30 km, puis on s'envole
    // ralenti pendant la coupure de la basse (temps 29 à 31,5), puis coup de fouet sur les trois coups 31,5 - 32 - 32,5
    const tc = T0 + M.ralenti(t, [[T0, 1], [tb(28.9), 1], [tb(29.1), .3], [tb(31.4), .3], [tb(31.55), 2.4], [tb(33), 1]]);
    const coup = M.smooth(p(t, tb(28.9), tb(29.2))) * (1 - p(t, tb(31.45), tb(31.5)));   // la coupure (pour l'étalonnage)
    const z1 = E.out3(p(tc, T0, tb(30))), z2 = E.out3(p(t, tb(31.5), tb(33.2))), envol = E.in3(p(t, tb(38.8), T1));
    const alt = Math.exp(mix(mix(Math.log(1100), Math.log(F(19000, 26000)), z1), Math.log(F(72000, 98000)), z2)) * (1 + envol * 3);
    const incl = mix(mix(0, .62, z1), .72, z2);                     // inclinaison (rad depuis la verticale)
    const azim = -.35 + (tc - T0) * .045;
    const recul = Math.tan(incl) * alt;
    camera.position.set(Math.sin(azim) * recul, alt, Math.cos(azim) * recul);
    camera.up.set(-Math.sin(azim), 0, -Math.cos(azim)).lerp(new THREE.Vector3(0, 1, 0), clamp(incl * 1.4)).normalize();
    camera.lookAt(0, 0, mix(0, F(2500, 4000), z2));
    camera.near = Math.max(5, alt * .01); camera.updateProjectionMatrix(); camera.updateMatrixWorld();
    // anneau de 30 km
    const r = 30000 * E.out4(p(t, tb(31.5), tb(33)));
    U.rayon.value = r; U.balayage.value = (t - tb(31.5)) * .45;
    anneau.scale.setScalar(Math.max(r, 1)); anneau.visible = r > 10;
    const pulse = Math.max(M.impulsion(t, tb(32), 6), M.impulsion(t, tb(32.5), 6), M.impulsion(t, tb(33), 4));
    anneau.fort.material.opacity = 1; anneau.doux.material.opacity = .6 + pulse;
    anneau.r10.material.opacity = anneau.r20.material.opacity = p(t, tb(33), tb(34)) * .8;
    // lieux
    const echelle = alt / 20000;
    lieux.forEach(L => {
      const k = p(t, L.t0, L.t0 + .35), e = E.back(k), vis = k > 0;
      const h = (L.proche ? 1400 : 2600) * Math.max(echelle, .25) * E.out3(k);
      L.faisceau.scale.set(Math.max(echelle * 90, 12), Math.max(h, 1), Math.max(echelle * 90, 12)); L.faisceau.position.y = h / 2;
      L.faisceau.material.uniforms.alpha.value = vis ? .9 * clamp(k * 3) : 0;
      L.halo.scale.setScalar(Math.max(echelle * 2600, 300) * (1 + M.impulsion(t, L.t0, 6))); L.halo.position.y = 30; L.halo.material.opacity = vis ? .8 : 0;
      L.contour.material.opacity = vis ? clamp(k * 2) * (L.proche ? .9 : .7) : 0;
      L.remplis.forEach(m => { m.material.opacity = vis ? (.05 + .12 * M.impulsion(t, L.t0, 4)) * clamp(k * 2) : 0; });
      const [sx, sy, sz] = ecran(L.pos);
      const cache = L.proche && L.nom !== 'ORLÉANS' ? 1 - p(t, tb(31.2), tb(31.7)) : 1;
      L.al = vis && sz < 1 ? clamp(k * 3) * (1 - envol) * cache : 0;
      let ang = L.place[0] * Math.PI / 180; const len = L.place[1] * mix(.4, 1, E.out3(k));
      const w = L.et.offsetWidth, hh = L.et.offsetHeight;
      let mode = Math.abs(Math.cos(ang)) < .3 ? 'c' : Math.cos(ang) > 0 ? 'd' : 'g';
      let ex = sx + Math.cos(ang) * len;
      if (mode === 'd' && ex + w > M.W - 14) { ang = Math.PI - ang; mode = 'g'; ex = sx + Math.cos(ang) * len; }
      else if (mode === 'g' && ex - w < 14) { ang = Math.PI - ang; mode = 'd'; ex = sx + Math.cos(ang) * len; }
      const ey = sy - Math.sin(ang) * len;
      L.box = { x: mode === 'd' ? ex : mode === 'g' ? ex - w : clamp(ex - w / 2, 14, M.W - 14 - w), y: mode === 'c' ? (Math.sin(ang) > 0 ? ey - hh : ey) : ey - hh / 2, w, h: hh };
      L.sx = sx; L.sy = sy; L.e = e; L.mode = mode; L.vis = vis && sz < 1;
    });
    // anti-chevauchement : les étiquettes arrivées plus tard s'écartent des précédentes
    const placees = [];
    lieux.forEach(L => {
      if (L.al < .02) return;
      for (let it = 0; it < 6; it++) {
        let bouge = false;
        for (const o of placees) {
          const a = L.box, b = o.box, m = 6;
          if (a.x < b.x + b.w + m && a.x + a.w + m > b.x && a.y < b.y + b.h + m && a.y + a.h + m > b.y) {
            const bas = a.y + a.h / 2 >= b.y + b.h / 2;
            a.y = bas ? b.y + b.h + m : b.y - a.h - m; bouge = true;
          }
        }
        if (!bouge) break;
      }
      L.box.y = clamp(L.box.y, 14, M.H - 14 - L.box.h); placees.push(L);
    });
    lieux.forEach(L => {
      const b = L.box, ax = clamp(L.sx, b.x, b.x + b.w), ay = clamp(L.sy, b.y, b.y + b.h);
      const lg = Math.hypot(ax - L.sx, ay - L.sy), an = Math.atan2(ay - L.sy, ax - L.sx);
      M.css(L.et, { left: b.x + 'px', top: b.y + 'px', opacity: L.al, transformOrigin: L.mode === 'd' ? '0 50%' : L.mode === 'g' ? '100% 50%' : '50% 0', transform: `scale(${mix(.4, 1, L.e)})` });
      M.css(L.trait, { left: L.sx + 'px', top: L.sy - 1 + 'px', width: lg + 'px', opacity: L.al, transform: `rotate(${an}rad)` });
      M.css(L.point, { left: L.sx + 'px', top: L.sy + 'px', opacity: L.vis ? clamp((t - L.t0) / .1) * (1 - envol) : 0, transform: `scale(${1 + 1.2 * M.impulsion(t, L.t0, 7)})` });
    });
    // textes
    M.lettresMontent(ui.t1, t, T0 + .25, .4, .02); M.lettresMontent(ui.t2, t, T0 + .45, .4, .018);
    ui.titre.style.opacity = 1 - p(t, tb(31.2), tb(31.5));
    M.motsClaquent(ui.km, t, tb(31.5) - .04, M.B / 2, .22, 3.2); ui.km.style.opacity = 1 - envol;     // un mot par coup : 31,5 / 32 / 32,5
    ui.km.style.transform = `scale(${1 + p(t, tb(31.5), T1) * .05})`;
    const mk = E.out4(p(t, tb(35), tb(35.7))); M.css(ui.min, { opacity: mk * (1 - envol), transform: `translateX(-50%) translateY(${(1 - mk) * 40}px)` });
    ui.src.style.opacity = p(t, T0 + .5, T0 + 1) * (1 - envol);
    const entree = 1 - p(t, T0, T0 + .3);
    return { bloom: .55 + pulse * .6, rayon: .5, seuil: .8, flash: E.in2(entree) * .7 + M.impulsion(t, tb(31.5), 7) * .3 + envol * .95, flashCol: t > tb(38) ? 0x2a3550 : 0xffc640,
      zoom: E.in2(entree) * .3 + M.impulsion(t, tb(31.5), 6) * .2 + envol * .7, ca: .0008 + coup * .0015, vign: .72 + coup * .18, sat: 1.06 - coup * .35, contraste: 1.04 + coup * .06 };
  }
  return { id: 'carte', t0: T0, t1: T1, scene, camera, dom, init, update };
}
