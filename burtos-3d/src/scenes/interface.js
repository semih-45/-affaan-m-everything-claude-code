/* SCÈNE INTERFACE — carrousel 3D des produits, sélection du tacos Steak Tenders puis du burger Le Spicy,
   ajout au panier, bouton Commander. Futuriste mais sobre. */
import * as M from '../moteur.js';
const { THREE, V, F, p, mix, E, clamp, CFG, tb } = M;

const T0 = tb(4), T1 = tb(16);
const N = CFG.produits.length, R = 7.2, PAS = Math.PI * 2 / N;

export function creerInterface() {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(F(34, 50), M.ASP, .1, 400);
  const dom = M.h('div', 'calque', document.getElementById('ui'));
  const items = [], ui = {};
  const iSel = CFG.selection.map(id => CFG.produits.findIndex(q => q.id === id));
  const U = { temps: { value: 0 } };
  let sol, faisceau, poussiere, ondes = [], etincelles;
  const CHOCS = [5, 9, 13];

  async function init() {
    const texs = await Promise.all(CFG.produits.map(q => M.tex(`assets/produits/${q.id}.png`, { aniso: 8 })));
    scene.fog = new THREE.Fog(0x05060a, 12, 34);
    scene.background = new THREE.Color(0x040508);
    // fond : halo et dégradé
    const fond = new THREE.Mesh(new THREE.PlaneGeometry(140, 70), new THREE.ShaderMaterial({ depthWrite: false, fog: false,
      vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
      fragmentShader: `varying vec2 vUv; void main(){ vec2 q=vUv-vec2(.5,.42); float g=exp(-dot(q*vec2(1.,2.2),q*vec2(1.,2.2))*9.);
        vec3 c=vec3(.006,.007,.012)+vec3(.42,.26,.05)*g*.16; gl_FragColor=vec4(c,1.); }` }));
    fond.position.set(0, 10, -40); scene.add(fond);
    // sol : grille fine qui s'estompe, reflet sombre
    sol = new THREE.Mesh(new THREE.PlaneGeometry(200, 200), new THREE.ShaderMaterial({ uniforms: U, transparent: false, fog: false,
      vertexShader: `varying vec3 vP; void main(){ vec4 w=modelMatrix*vec4(position,1.); vP=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
      fragmentShader: `uniform float temps; varying vec3 vP;
        float ligne(float x, float l){ float f=abs(fract(x)-.5); return smoothstep(l, 0., f-.5+l); }
        void main(){ vec2 g=vP.xz/1.6; vec2 w=max(fwidth(g),vec2(1e-4)); vec2 a=smoothstep(w*1.2,vec2(0.),abs(fract(g)-.5)-.5+w*.6);
          float grille=max(a.x,a.y)*.5; float d=length(vP.xz-vec2(0.,1.)); float att=exp(-d*.075);
          vec3 c=vec3(.004,.0045,.007)+vec3(.9,.6,.12)*grille*att*.14+vec3(.35,.22,.05)*exp(-d*d*.02)*.05;
          float anneau=smoothstep(.06,0.,abs(d-${R.toFixed(1)}-.0))*.0; c+=vec3(1.,.7,.2)*anneau;
          gl_FragColor=vec4(c,1.); }` }));
    sol.rotation.x = -Math.PI / 2; scene.add(sol);
    // produits
    const haloT = M.texHalo(128, 1.5);
    CFG.produits.forEach((q, i) => {
      const t = texs[i], asp = t.image.width / t.image.height, burger = q.type === 'BURGER';
      const hgt = burger ? 2.7 : 3.1 / asp, w = hgt * asp;
      const g = new THREE.Group(); scene.add(g);
      const mat = new THREE.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, fog: true, color: new THREE.Color(1, 1, 1) });
      const plan = new THREE.Mesh(new THREE.PlaneGeometry(w, hgt), mat); plan.position.y = .38 + hgt / 2; plan.renderOrder = 5; g.add(plan);
      const refl = new THREE.Mesh(new THREE.PlaneGeometry(w, hgt), new THREE.ShaderMaterial({ uniforms: { map: { value: t }, alpha: { value: .3 } }, transparent: true, depthWrite: false,
        vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
        fragmentShader: `uniform sampler2D map; uniform float alpha; varying vec2 vUv; void main(){ vec4 c=texture2D(map,vec2(vUv.x,1.-vUv.y)); float f=smoothstep(.55,1.,vUv.y); gl_FragColor=vec4(c.rgb,c.a*f*alpha); }` }));
      refl.position.y = -(.38 + hgt / 2); refl.renderOrder = 4; g.add(refl);
      const socle = new THREE.Mesh(new THREE.CylinderGeometry(1.25, 1.35, .14, 64), new THREE.MeshBasicMaterial({ color: 0x101012 })); socle.position.y = .07; g.add(socle);
      const anneau = new THREE.Mesh(new THREE.TorusGeometry(1.3, .025, 8, 96), new THREE.MeshBasicMaterial({ color: new THREE.Color(2.2, 1.45, .3) })); anneau.rotation.x = Math.PI / 2; anneau.position.y = .15; g.add(anneau);
      const halo = new THREE.Sprite(new THREE.SpriteMaterial({ map: haloT, color: new THREE.Color(1.3, .72, .12), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, opacity: 0 }));
      halo.scale.set(w * 2.2, hgt * 1.8, 1); halo.position.y = plan.position.y; g.add(halo);
      items.push({ q, g, plan, refl, anneau, halo, mat, w, hgt, burger });
    });
    // faisceau sur le produit choisi
    faisceau = new THREE.Mesh(new THREE.CylinderGeometry(.5, 2.1, 9, 48, 1, true), new THREE.ShaderMaterial({ uniforms: { alpha: { value: 0 } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
      vertexShader: `varying vec2 vUv; varying vec3 vN, vV; void main(){ vUv=uv; vN=normalize(normalMatrix*normal); vec4 mv=modelViewMatrix*vec4(position,1.); vV=normalize(-mv.xyz); gl_Position=projectionMatrix*mv; }`,
      fragmentShader: `uniform float alpha; varying vec2 vUv; varying vec3 vN, vV; void main(){ float e=pow(abs(dot(normalize(vN),vV)),2.); gl_FragColor=vec4(vec3(1.,.8,.45)*pow(clamp(1.-vUv.y,0.,1.),1.4)*e*alpha*.35,1.); }` }));
    faisceau.position.set(0, 4.5, R); scene.add(faisceau);
    // poussière dorée
    const n = 900, r = M.rng(3), pos = new Float32Array(n * 3), ph = new Float32Array(n);
    for (let i = 0; i < n; i++) { pos.set([(r() - .5) * 30, r() * 9, (r() - .5) * 26], i * 3); ph[i] = r() * 6.28; }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('phase', new THREE.BufferAttribute(ph, 1));
    poussiere = new THREE.Points(g, new THREE.ShaderMaterial({ uniforms: { ...U, dpr: { value: window.devicePixelRatio } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      vertexShader: `attribute float phase; uniform float temps, dpr; varying float vA; void main(){ vec3 p=position; p.y+=sin(temps*.6+phase)*.4; p.x+=cos(temps*.4+phase*1.3)*.3;
        vec4 mv=modelViewMatrix*vec4(p,1.); gl_Position=projectionMatrix*mv; vA=.5+.5*sin(temps*2.+phase*3.); gl_PointSize=(1.5+2.*fract(phase*7.))*dpr*12./max(-mv.z,1.); }`,
      fragmentShader: `varying float vA; void main(){ float d=length(gl_PointCoord-.5)*2.; gl_FragColor=vec4(vec3(1.,.75,.3)*smoothstep(1.,0.,d)*vA*.8,1.); }` }));
    poussiere.frustumCulled = false; scene.add(poussiere);
    // ondes de choc + étincelles sur les coups de la musique (sélection du tacos, du burger, « commander »)
    ondes = CHOCS.map(() => {
      const m = new THREE.Mesh(new THREE.RingGeometry(.9, 1, 128), new THREE.MeshBasicMaterial({ color: new THREE.Color(3.2, 2.1, .45), transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
      m.rotation.x = -Math.PI / 2; m.position.set(0, .06, R); scene.add(m); return m;
    });
    const ne = 420, re = M.rng(91), dir = new Float32Array(ne * 4);
    for (let i = 0; i < ne; i++) { const a = re() * 6.283, el = .15 + re() * 1.2, v = 3 + re() ** 1.5 * 9; dir.set([Math.cos(a) * Math.cos(el), Math.sin(el), Math.sin(a) * Math.cos(el), v], i * 4); }
    const ge = new THREE.BufferGeometry(); ge.setAttribute('position', new THREE.BufferAttribute(new Float32Array(ne * 3), 3)); ge.setAttribute('aDir', new THREE.BufferAttribute(dir, 4));
    etincelles = new THREE.Points(ge, new THREE.ShaderMaterial({ uniforms: { tau: { value: -1 }, alpha: { value: 0 }, dpr: { value: window.devicePixelRatio }, hEcran: { value: M.H } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      vertexShader: `attribute vec4 aDir; uniform float tau, dpr, hEcran; varying float vA;
        void main(){ float t=max(tau,0.); float r0=.75+fract(aDir.w*3.71)*.8; vec3 p=vec3(0.,1.7,${R.toFixed(1)})+aDir.xyz*(r0+aDir.w*(1.-exp(-2.2*t))/2.2)+vec3(0.,-4.5*t*t,0.);
          vec4 mv=modelViewMatrix*vec4(p,1.); gl_Position=projectionMatrix*mv; vA=smoothstep(0.,.08,t)*(1.-smoothstep(.25,1.2,t))*step(0.,tau)*.75;
          gl_PointSize=(2.+fract(aDir.w*7.31)*3.)*dpr*(14./max(-mv.z,1.))*(hEcran/1080.); }`,
      fragmentShader: `varying float vA; void main(){ float d=length(gl_PointCoord-.5)*2.; gl_FragColor=vec4(vec3(2.6,1.7,.45)*vA*smoothstep(1.,.1,d),1.); }` }));
    etincelles.frustumCulled = false; scene.add(etincelles);
    construireUI();
  }

  function construireUI() {
    const st = M.h('style', '', document.head);
    st.textContent = `
      .ui-tete{position:absolute;left:${F(64, 48)}px;top:${F(52, 96)}px;font:700 ${F(22, 24)}px Raj;letter-spacing:.3em;color:#fff}
      .ui-tete b{color:var(--j);font-weight:700}
      .ui-tete .trait{width:${F(380, 300)}px;height:2px;margin-top:12px;background:linear-gradient(90deg,var(--j),rgba(255,210,26,0))}
      .ui-panier{position:absolute;right:${F(64, 48)}px;top:${F(44, 86)}px;transform-origin:100% 0;zoom:1.25;display:flex;align-items:center;gap:18px;padding:14px 26px 14px 18px;border-radius:22px;
        background:rgba(14,14,18,.82);border:1.5px solid rgba(255,210,26,.45)}
      .ui-panier .sac{position:relative;width:54px;height:54px;border-radius:16px;background:var(--j);display:flex;align-items:center;justify-content:center}
      .ui-panier .sac svg{width:30px;height:30px}
      .ui-panier .nb{position:absolute;right:-10px;top:-10px;min-width:30px;height:30px;border-radius:15px;background:#fff;color:#111;font:900 18px Mont;display:flex;align-items:center;justify-content:center;box-shadow:0 0 16px rgba(255,255,255,.6)}
      .ui-panier .txt{font:700 16px Raj;letter-spacing:.25em;color:rgba(255,255,255,.7);line-height:1.2}
      .ui-panier .tot{font:900 30px Mont;color:#fff;letter-spacing:.01em}
      .ui-fiche{position:absolute;left:${F(64, 48)}px;${F('bottom:150px', 'bottom:330px')};width:${F(640, 984)}px;padding:26px 30px 26px 32px;border-radius:26px;
        background:linear-gradient(135deg,rgba(22,22,28,.88),rgba(8,8,10,.8));border:1.5px solid rgba(255,210,26,.38);box-shadow:0 30px 60px rgba(0,0,0,.45)}
      .ui-fiche .type{display:inline-block;font:700 18px Raj;letter-spacing:.3em;color:#111;background:var(--j);padding:4px 14px;border-radius:8px}
      .ui-fiche .nom{font:900 italic ${F(64, 72)}px Mont;line-height:1.05;margin-top:14px;color:#fff;white-space:nowrap}
      .ui-fiche .det{font:600 ${F(21, 25)}px Mont;color:rgba(255,255,255,.72);margin-top:10px;line-height:1.35}
      .ui-fiche .prix{position:absolute;right:28px;top:22px;font:900 ${F(46, 52)}px Mont;color:var(--j);text-shadow:0 0 24px rgba(255,190,0,.5)}
      .ui-btn{position:absolute;display:flex;align-items:center;justify-content:center;gap:16px;border-radius:999px;font:900 ${F(28, 32)}px Mont;letter-spacing:.06em;white-space:nowrap}
      .ui-ajout{left:${F(64, 48)}px;${F('bottom:60px', 'bottom:220px')};height:${F(72, 84)}px;padding:0 40px;background:var(--j);color:#111;box-shadow:0 0 40px rgba(255,190,0,.45)}
      .ui-ajout .plus{width:40px;height:40px;border-radius:50%;background:#111;color:var(--j);display:flex;align-items:center;justify-content:center;font:900 32px Mont;line-height:1}
      .ui-cmd{left:50%;${F('bottom:84px', 'bottom:200px')};height:${F(96, 110)}px;padding:0 64px;background:var(--j);color:#111;box-shadow:0 0 60px rgba(255,190,0,.6);font-size:${F(36, 40)}px}
      .ui-cmd .fl{font-size:1.1em}
      .ui-onde{position:absolute;border-radius:999px;border:3px solid var(--j);pointer-events:none}
      .ui-vol{position:absolute;width:150px;height:150px;object-fit:contain;filter:drop-shadow(0 0 18px rgba(255,190,0,.8))}`;
    ui.tete = M.h('div', 'ui-tete', dom, `BURTOS · <b>${CFG.interface.titre}</b> · ${CFG.interface.horaires}<div class="trait"></div>`);
    const sac = `<svg viewBox="0 0 24 24"><path fill="#111" d="M7 7V6a5 5 0 0 1 10 0v1h3l-1 14H5L4 7h3zm2 0h6V6a3 3 0 0 0-6 0v1z"/></svg>`;
    ui.panier = M.h('div', 'ui-panier', dom, `<div class="sac">${sac}<div class="nb">0</div></div><div><div class="txt">${CFG.interface.panier}</div><div class="tot">0 ${CFG.devise}</div></div>`);
    ui.nb = ui.panier.querySelector('.nb'); ui.tot = ui.panier.querySelector('.tot');
    ui.fiches = iSel.map(i => { const q = CFG.produits[i]; const f = M.h('div', 'ui-fiche', dom, `<span class="type">${q.type}</span><div class="nom">${q.nom}</div><div class="det">${CFG.details[q.id] || ''}</div><div class="prix">${q.prix} ${CFG.devise}</div>`); return f; });
    ui.ajout = M.h('div', 'ui-btn ui-ajout', dom, `<span class="plus">+</span>${CFG.interface.ajouter}`);
    ui.cmd = M.h('div', 'ui-btn ui-cmd', dom, `${CFG.interface.commander} · ${CFG.selection.length * 8} ${CFG.devise} <span class="fl">→</span>`);
    ui.onde = M.h('div', 'ui-onde', dom);
    ui.reticule = M.h('div', 'abs', dom);
    ['0,0', '1,0', '0,1', '1,1'].forEach(c => { const [x, y] = c.split(',').map(Number); M.css(M.h('div', 'coin', ui.reticule), { left: x ? 'auto' : 0, right: x ? 0 : 'auto', top: y ? 'auto' : 0, bottom: y ? 0 : 'auto', width: '44px', height: '44px', borderLeftWidth: x ? 0 : '4px', borderRightWidth: x ? '4px' : 0, borderTopWidth: y ? 0 : '4px', borderBottomWidth: y ? '4px' : 0 }); });
    ui.vols = iSel.map(i => { const im = M.h('img', 'ui-vol', dom); im.src = `assets/produits/${CFG.produits[i].id}.png`; return im; });
  }

  // angle du carrousel : tourne vite puis se pose sur le 1er choix, puis sur le 2e
  function angle(t) {
    const a1 = -iSel[0] * PAS, a2 = -iSel[1] * PAS;                     // du tacos au burger : le menu tourne d'un seul cran, sans tour complet
    if (t < tb(5)) return mix(a1 + Math.PI * 2.4, a1, E.out4(p(t, T0, tb(5))));
    if (t < tb(7)) return a1;
    if (t < tb(9)) return mix(a1, a2, E.io3(p(t, tb(7), tb(9))));
    return a2 - E.in2(p(t, tb(12), T1)) * .9;
  }
  const v3 = new THREE.Vector3();
  function ecran(v) { v3.copy(v).project(camera); return [(v3.x * .5 + .5) * M.W, (-v3.y * .5 + .5) * M.H]; }

  function update(t) {
    U.temps.value = t;
    // caméra : légère orbite, poussées sur les temps forts
    const doux = t0 => t < t0 ? 0 : (1 - Math.exp(-14 * (t - t0))) * Math.exp(-2.5 * (t - t0));   // poussée de caméra progressive (plus de saut)
    const pousse = doux(tb(5)) + doux(tb(9));
    const recul = E.io3(p(t, tb(12), tb(14)));
    const ang = Math.sin(t * .35) * .08 + mix(-.06, .06, p(t, T0, T1));
    const dist = F(13.6, 17.5) - pousse * .6 + recul * F(1.6, 2.4) + (1 - E.out3(p(t, T0, T0 + .9))) * 6;
    camera.position.set(Math.sin(ang) * dist, F(2.6, 3.6) + recul * .8, R + Math.cos(ang) * dist - R);
    camera.lookAt(0, F(1.55, 1.2) + recul * .2, R - 3.2); camera.updateMatrixWorld();
    const phi = angle(t);
    const choix = t < tb(7) ? 0 : t < tb(11) ? 1 : -1;
    // intensité de sélection de chaque produit choisi : montée sur le coup, descente douce (aucun changement brutal de lumière ni de taille)
    const SEL = [[tb(5), tb(6.55), tb(7.05)], [tb(9), tb(11.8), tb(12.5)]];          // [coup, début de la descente, fin de la descente]
    const sel = SEL.map(([a, b, c]) => E.out3(p(t, a, a + .3)) * (1 - M.smooth(p(t, b, c))));
    const leveS = SEL.map(([a, b, c]) => E.out4(p(t, a, a + .8)) * (1 - M.smooth(p(t, b, c))));
    const focus = M.smooth(p(t, tb(5), tb(5) + .3)) * (1 - M.smooth(p(t, tb(11.8), tb(12.6))));   // les autres produits s'assombrissent pendant les choix
    items.forEach((it, i) => {
      const a = i * PAS + phi, x = Math.sin(a) * R, z = Math.cos(a) * R;
      const front = clamp(1 - Math.abs(Math.atan2(Math.sin(a), Math.cos(a))) / (PAS * .8));
      const atterrit = E.out3(p(t, T0 + i * .03, T0 + .55 + i * .03));
      it.g.position.set(x, (1 - atterrit) * 6, z);
      it.g.rotation.y = Math.atan2(camera.position.x - x, camera.position.z - z);
      const j = iSel.indexOf(i), si = j >= 0 ? sel[j] : 0, lv = j >= 0 ? leveS[j] : 0;
      const ajout = j >= 0 ? M.impulsion(t, j ? tb(10) : tb(6), 5) : 0;
      const s = 1 + lv * .18 + ajout * .12 + Math.sin(t * 1.4 + i) * .01;
      it.plan.scale.setScalar(s); it.refl.scale.setScalar(s); it.plan.position.y = (.38 + it.hgt / 2) * s + lv * .25 + Math.sin(t * 1.2 + i * 1.7) * .06;
      it.refl.position.y = -it.plan.position.y;
      const lum = mix(.72 + .2 * front, mix(.3 + .2 * front, .95, si), focus);
      it.mat.color.setScalar(lum); it.mat.opacity = atterrit;
      it.refl.material.uniforms.alpha.value = .28 * atterrit * lum;
      it.halo.material.opacity = .06 * front * (1 - si) + .35 * lv + ajout * .4 * si;
      const ka = mix(.6 + front * .4, 1.6, si); it.anneau.material.color.setRGB(2.2 * ka, 1.45 * ka, .3);
    });
    CHOCS.forEach((k, j) => {                                                  // ondes de choc (au ralenti, avec la musique)
      const d = t - tb(k), o = ondes[j];
      if (d < 0 || d > 1) { o.material.opacity = 0; return; }
      o.scale.setScalar(.6 + E.out3(d) * 10); o.material.opacity = (1 - d) ** 1.6 * .8;
    });
    let dmin = 99; for (const k of CHOCS) { const d = t - tb(k); if (d >= 0 && d < dmin) dmin = d; }
    etincelles.material.uniforms.tau.value = dmin < 1.3 ? dmin : -1; etincelles.material.uniforms.alpha.value = dmin < 1.3 ? 1 : 0;
    faisceau.material.uniforms.alpha.value = Math.max(sel[0], sel[1]);
    // HUD
    M.css(ui.tete, { opacity: p(t, T0 + .2, T0 + .6), transform: `translateX(${(1 - E.out4(p(t, T0 + .2, T0 + .7))) * -60}px)` });
    const pk = p(t, T0 + .3, T0 + .7); M.css(ui.panier, { opacity: pk, transform: `translateY(${(1 - E.out4(pk)) * -40}px) scale(${1 + .18 * (M.impulsion(t, tb(7), 6) + M.impulsion(t, tb(11), 6))})` });
    const nb = t < tb(7) ? 0 : t < tb(11) ? 1 : 2; ui.nb.textContent = nb; ui.tot.textContent = `${nb * 8} ${CFG.devise}`;
    ui.fiches.forEach((f, k) => {
      const a = k ? tb(9) : tb(5), b = k ? tb(11.6) : tb(7.6);
      const kin = E.out4(p(t, a, a + .4)), kout = p(t, b, b + .3);
      M.css(f, { opacity: kin * (1 - kout), transform: `translateX(${(1 - kin) * -80 - kout * 60}px)` });
    });
    const ab = (t >= tb(5) && t < tb(7.6)) || (t >= tb(9) && t < tb(11.6));
    const ap = t < tb(7.6) ? p(t, tb(5.2), tb(5.6)) * (1 - p(t, tb(7.2), tb(7.6))) : p(t, tb(9.2), tb(9.6)) * (1 - p(t, tb(11.2), tb(11.6)));
    const appui = M.impulsion(t, tb(6), 9) + M.impulsion(t, tb(10), 9);
    M.css(ui.ajout, { opacity: ab ? ap : 0, transform: `scale(${1 - appui * .08})` });
    // reticule autour du produit choisi
    if (choix >= 0) {
      const it = items[iSel[choix]], c = it.g.position, hh = it.hgt * it.plan.scale.y;
      const [x0, y0] = ecran(v3.set(c.x - it.w * .62, c.y + .2, c.z)), [x1, y1] = ecran(new THREE.Vector3(c.x + it.w * .62, c.y + .55 + hh * 1.05, c.z));
      const k = E.out3(p(t, choix ? tb(9) : tb(5), (choix ? tb(9) : tb(5)) + .25)), m = (1 - k) * 60;
      M.css(ui.reticule, { left: Math.min(x0, x1) - m + 'px', top: Math.min(y0, y1) - m + 'px', width: Math.abs(x1 - x0) + 2 * m + 'px', height: Math.abs(y1 - y0) + 2 * m + 'px', opacity: k * (1 - p(t, choix ? tb(10.6) : tb(6.6), choix ? tb(11) : tb(7))) });
    } else ui.reticule.style.opacity = 0;
    // vol vers le panier
    ui.vols.forEach((im, k) => {
      const a = k ? tb(10) : tb(6), u = p(t, a, a + M.B);
      if (u <= 0 || u >= 1) { im.style.opacity = 0; return; }
      const it = items[iSel[k]], c = it.g.position; const [sx, sy] = ecran(new THREE.Vector3(c.x, c.y + 1.6, c.z));
      const r = ui.panier.getBoundingClientRect(), cx = (r.left + 40) / (window.devicePixelRatio ? 1 : 1), cy = r.top + 40;
      const e = E.io3(u), x = mix(sx, cx, e), y = mix(sy, cy, e) - Math.sin(u * Math.PI) * 220;
      M.css(im, { left: x - 75 + 'px', top: y - 75 + 'px', opacity: clamp((1 - u) * 4), transform: `scale(${mix(1.6, .35, e)}) rotate(${u * 25}deg)` });
    });
    // bouton commander
    const ck = E.back(p(t, tb(13), tb(13.6))), cp = M.impulsion(t, tb(15), 7);
    M.css(ui.cmd, { opacity: clamp(ck * 2) * (1 - p(t, tb(15.6), T1)), transform: `translateX(-50%) scale(${mix(.6, 1, ck) * (1 - cp * .1)})` });
    const ou = p(t, tb(15), tb(15) + .5);
    if (ou > 0 && ou < 1) { const r = ui.cmd.getBoundingClientRect(); M.css(ui.onde, { left: r.left - ou * 80 + 'px', top: r.top - ou * 80 + 'px', width: r.width + ou * 160 + 'px', height: r.height + ou * 160 + 'px', opacity: 1 - ou }); }
    else ui.onde.style.opacity = 0;
    const entree = 1 - p(t, T0, T0 + .35);
    return { bloom: .32 + .3 * pousse, rayon: .45, seuil: .97, flash: E.in2(entree) * .65 + doux(tb(15)) * .14 + E.in3(p(t, tb(15.4), T1)) * .7, flashCol: 0xffc640,
      zoom: E.in2(entree) * .4 + E.in3(p(t, tb(15.4), T1)) * .45, ca: .0008 + pousse * .002, vign: .7 };
  }
  const B2 = M.B * 2;
  return { id: 'interface', t0: T0, t1: T1, scene, camera, dom, init, update };
}
