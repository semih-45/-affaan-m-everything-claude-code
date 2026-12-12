/* SCÈNE VILLE — sortie des nuages au-dessus d'Orléans, la ville en 3D (bâtiments IGN), la tour de burgers
   place du Martroi, puis l'explosion au ralenti sur le drop.
   Unités : mètres. x vers l'est, y vers le haut, z vers le sud. */
import * as M from '../moteur.js';
const { THREE, V, F, p, mix, E, clamp, CFG, tb, D } = M;

const T0 = 6.9, T1 = tb(4);
export const VILLE = { t0: T0, t1: T1 };

function texNuage(seed) {
  const n = 256, c = document.createElement('canvas'); c.width = c.height = n;
  const g = c.getContext('2d'), img = g.createImageData(n, n), r = M.rng(seed);
  const P = new Float32Array(512); for (let i = 0; i < 512; i++) P[i] = r();
  const vn = (x, y) => { const i = Math.floor(x), j = Math.floor(y), fx = x - i, fy = y - j, s = t => t * t * (3 - 2 * t);
    const h = (a, b) => P[((a * 73 + b * 151) & 511 + 512) % 512]; const u = s(fx), v = s(fy);
    return mix(mix(h(i, j), h(i + 1, j), u), mix(h(i, j + 1), h(i + 1, j + 1), u), v); };
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    let a = 0, amp = .5, fx = x / n * 5, fy = y / n * 5;
    for (let o = 0; o < 5; o++) { a += amp * vn(fx + o * 7.1, fy + o * 3.3); fx *= 2.02; fy *= 2.02; amp *= .5; }
    const d = Math.hypot(x / n - .5, y / n - .5) * 2, m = Math.max(0, 1 - d) ** 1.4;
    const v = clamp((a * m * 1.9 - .28) / .5);
    const k = (y * n + x) * 4; img.data[k] = img.data[k + 1] = img.data[k + 2] = 255; img.data[k + 3] = v * 255;
  }
  g.putImageData(img, 0, 0); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.NoColorSpace; return t;
}

export function creerVille() {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(F(42, 58), M.ASP, 1, 90000);
  const dom = M.h('div', 'calque', document.getElementById('ui'));
  const brouillard = new THREE.Color().setRGB(.05, .045, .05);
  const U = { temps: { value: 0 }, vague: { value: 0 }, tour: { value: new THREE.Vector3(0, 110, 0) }, tourLum: { value: 1 }, brCol: { value: brouillard }, brDens: { value: .00012 }, flash: { value: 0 } };
  let sol, burgers = [], halos = [], particules, onde, coque, faisceaux = [], nuages = [], plateforme, anneaux = [], hud = {};

  async function init() {
    const [data, texSol, ...prods] = await Promise.all([
      fetch('assets/geo/ville.json').then(r => r.json()), M.tex('assets/geo/nuit-region.jpg', { aniso: 16 }),
      ...CFG.tour.map(id => M.tex(`assets/produits/${id}.png`, { aniso: 8 })),
    ]);
    // ---- ciel ----
    scene.add(new THREE.Mesh(new THREE.SphereGeometry(80000, 48, 24), new THREE.ShaderMaterial({
      side: THREE.BackSide, depthWrite: false,
      vertexShader: `varying vec3 vD; void main(){ vD=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
      fragmentShader: `varying vec3 vD; float h(vec3 p){ p=fract(p*.3183+.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
        void main(){ float y=vD.y; vec3 c=mix(vec3(.05,.045,.05),vec3(.012,.018,.04),smoothstep(-.01,.14,y)); c=mix(c,vec3(.002,.003,.008),smoothstep(.12,.6,y));
          float s=step(.9985,h(floor(vD*900.)))*smoothstep(.05,.4,y); c+=vec3(.8,.85,1.)*s*.6; gl_FragColor=vec4(c,1.); }`,
    })));
    // ---- sol : lumières nocturnes de la région ----
    sol = new THREE.Mesh(new THREE.PlaneGeometry(73000, 73000), new THREE.ShaderMaterial({
      uniforms: { ...U, tex: { value: texSol }, basse: { value: 0 } },
      vertexShader: `varying vec2 vUv; varying vec3 vP; void main(){ vUv=uv; vec4 w=modelMatrix*vec4(position,1.); vP=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
      fragmentShader: `uniform sampler2D tex; uniform vec3 brCol, tour; uniform float brDens, tourLum, temps, flash; varying vec2 vUv; varying vec3 vP;
        uniform float basse; void main(){ vec3 c0=texture2D(tex,vUv).rgb; float l0=max(c0.r,max(c0.g,c0.b)); vec3 c=mix(c0*1.05, c0*pow(l0,1.7)*1.5+c0*.03, basse);
          float dt=length(vP.xz-tour.xz); c+=vec3(1.,.62,.2)*tourLum*.22*exp(-dt/90.);
          c+=vec3(1.,.8,.5)*flash*exp(-dt/500.)*.5;
          float f=1.-exp(-pow(brDens*length(vP-cameraPosition),2.)); gl_FragColor=vec4(mix(c,brCol,f),1.); }`,
    }));
    sol.rotation.x = -Math.PI / 2; scene.add(sol);
    construireBatiments(data); construireRues(data); construireEau(data);
    construireTour(prods);
    construireExplosion();
    // ---- nuages (sortie de la couche) ----
    const texN = [texNuage(3), texNuage(11), texNuage(29)], rn = M.rng(42);
    for (let i = 0; i < 46; i++) {
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: texN[i % 3], transparent: true, depthWrite: false, opacity: 1, color: 0x2a3348, fog: false }));
      const a = rn() * 6.283, d = 300 + rn() ** .7 * 5200;
      s.position.set(Math.cos(a) * d, 7600 + rn() * 2600, Math.sin(a) * d); const sz = 2200 + rn() * 3800; s.scale.set(sz, sz * .62, 1);
      s.material.rotation = rn() * 6.28; s.userData = { col: rn() }; nuages.push(s); scene.add(s);
    }
    // ---- HUD ----
    hud.reticule = M.h('div', 'abs', dom); M.css(hud.reticule, { width: '180px', height: '180px', marginLeft: '-90px', marginTop: '-90px' });
    ['0,0', '1,0', '0,1', '1,1'].forEach(c => { const [x, y] = c.split(',').map(Number); M.css(M.h('div', 'coin', hud.reticule), { left: x ? 'auto' : 0, right: x ? 0 : 'auto', top: y ? 'auto' : 0, bottom: y ? 0 : 'auto', borderLeftWidth: x ? 0 : '3px', borderRightWidth: x ? '3px' : 0, borderTopWidth: y ? 0 : '3px', borderBottomWidth: y ? '3px' : 0 }); });
    hud.nom = M.ligne(dom, CFG.orleans.nom, 'abs m9i ombre'); M.css(hud.nom, { fontSize: F('92px', '84px'), width: '1200px', marginLeft: '-600px', letterSpacing: '.06em' });
    hud.coord = M.h('div', 'abs hud', dom, CFG.orleans.coord); M.css(hud.coord, { fontSize: '24px', width: '800px', marginLeft: '-400px', textAlign: 'center', color: 'var(--j)' });
    hud.alt = M.h('div', 'abs hud', dom); M.css(hud.alt, { fontSize: '20px', left: F('64px', '48px'), top: F('60px', '110px'), lineHeight: 1.7 });
  }

  // ---------- bâtiments ----------
  function construireBatiments(data) {
    const B = data.batiments; let nv = 0, ni = 0;
    const toits = B.map(b => {
      const pts = []; for (let i = 1; i < b.length; i += 2) pts.push(new THREE.Vector2(b[i], -b[i + 1]));
      const tri = THREE.ShapeUtils.triangulateShape(pts, []); nv += pts.length * 4 + pts.length; ni += pts.length * 6 + tri.length * 3;
      return { pts, tri };
    });
    const pos = new Float32Array(nv * 3), nor = new Float32Array(nv * 3), mur = new Float32Array(nv * 4), cen = new Float32Array(nv * 2), idx = new Uint32Array(ni);
    let v = 0, k = 0; const r = M.rng(9);
    B.forEach((b, bi) => {
      const h = b[0], { pts, tri } = toits[bi], n = pts.length, rb = r();
      let cx = 0, cz = 0; pts.forEach(q => { cx += q.x; cz += q.y; }); cx /= n; cz /= n;
      let u = 0;
      for (let i = 0; i < n; i++) {
        const a = pts[i], c = pts[(i + 1) % n]; const ex = c.x - a.x, ez = c.y - a.y, L = Math.hypot(ex, ez) || 1;
        let nx = ez / L, nz = -ex / L; if (nx * ((a.x + c.x) / 2 - cx) + nz * ((a.y + c.y) / 2 - cz) < 0) { nx = -nx; nz = -nz; }
        const quad = [[a.x, 0, a.y, u, 0], [c.x, 0, c.y, u + L, 0], [c.x, h, c.y, u + L, h], [a.x, h, a.y, u, h]];
        quad.forEach(([x, y, z, uu, vv], j) => { pos.set([x, y, z], (v + j) * 3); nor.set([nx, 0, nz], (v + j) * 3); mur.set([uu, vv, rb, h], (v + j) * 4); cen.set([cx, cz], (v + j) * 2); });
        idx.set([v, v + 1, v + 2, v, v + 2, v + 3], k); v += 4; k += 6; u += L;
      }
      const v0 = v;
      pts.forEach(q => { pos.set([q.x, h, q.y], v * 3); nor.set([0, 1, 0], v * 3); mur.set([0, h, rb, h], v * 4); cen.set([cx, cz], v * 2); v++; });
      tri.forEach(t => { idx.set([v0 + t[0], v0 + t[2], v0 + t[1]], k); k += 3; });
    });
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.BufferAttribute(nor, 3));
    g.setAttribute('aMur', new THREE.BufferAttribute(mur, 4)); g.setAttribute('aCentre', new THREE.BufferAttribute(cen, 2));
    g.setIndex(new THREE.BufferAttribute(idx, 1));
    const m = new THREE.ShaderMaterial({ uniforms: U, side: THREE.DoubleSide,
      vertexShader: `attribute vec4 aMur; attribute vec2 aCentre; uniform float vague; varying vec3 vN, vP; varying vec4 vMur; varying float vM;
        void main(){ float d=length(aCentre); float m=1.-smoothstep(vague-420.,vague,d); m=m*m*(3.-2.*m); vM=m;
          vec3 q=position; q.y*=mix(.015,1.,m); vMur=aMur; vMur.y*=mix(.015,1.,m); vMur.w*=mix(.015,1.,m);
          vec4 w=modelMatrix*vec4(q,1.); vP=w.xyz; vN=normal; gl_Position=projectionMatrix*viewMatrix*w; }`,
      fragmentShader: `uniform vec3 tour, brCol; uniform float tourLum, brDens, flash, temps; varying vec3 vN, vP; varying vec4 vMur; varying float vM;
        float h21(vec2 p){ p=fract(p*vec2(233.34,851.73)); p+=dot(p,p+23.45); return fract(p.x*p.y); }
        void main(){ vec3 N=normalize(vN); float toit=step(.5,N.y);
          vec3 base=mix(vec3(.028,.03,.038),vec3(.045,.042,.046),vMur.z);
          float lune=max(dot(N,normalize(vec3(-.35,.75,.45))),0.)*.38+.1;
          vec3 c=base*lune*vec3(.55,.68,1.)*mix(1.,.7,toit);
          c+=vec3(1.,.55,.22)*exp(-max(vMur.y,0.)/5.)*.08*(1.-toit);
          if(toit<.5){
            float etage=3.05, cel=3.3; float fl=floor(vMur.y/etage), fy=fract(vMur.y/etage), cx=floor(vMur.x/cel), fx=fract(vMur.x/cel);
            float fen=step(.2,fx)*step(fx,.8)*step(.3,fy)*step(fy,.85)*step(1.,fl)*step(vMur.y,vMur.w-1.2);
            float r=h21(vec2(cx,fl)+vMur.z*97.); float lit=step(.62,r);
            vec3 wc=mix(vec3(1.,.66,.34),vec3(.72,.82,1.),step(.82,h21(vec2(fl,cx)+3.7)));
            float px=fwidth(vMur.x)+fwidth(vMur.y); float loin=smoothstep(.35,.9,px);
            vec3 emi=lit*wc*(.7+1.5*h21(vec2(cx+1.,fl)));
            c+=mix(fen*emi, wc*.16, loin)*mix(.2,1.,vM)*mix(1.,.3,smoothstep(260.,900.,cameraPosition.y));   // fenêtres atténuées en altitude (sinon taches de halo en 4K)
          }
          vec3 L=tour-vP; float dl=length(L); L/=dl;
          c+=vec3(1.,.66,.25)*tourLum*max(dot(N,L),0.)*5000./(dl*dl+6000.);
          c+=vec3(1.,.85,.6)*flash*max(dot(N,L),0.)*40000./(dl*dl+20000.);
          float f=1.-exp(-pow(brDens*length(vP-cameraPosition),2.)); gl_FragColor=vec4(mix(c,brCol,f),1.); }`,
    });
    scene.add(new THREE.Mesh(g, m));
  }

  // ---------- rues lumineuses + phares ----------
  function construireRues(data) {
    const LARG = { 1: 16, 2: 13, 3: 10, 4: 8, 5: 6 }; const segs = [];
    data.rues.forEach(r => { const imp = r[0]; let u = 0; for (let i = 1; i + 3 < r.length; i += 2) { const ax = r[i], ay = -r[i + 1], bx = r[i + 2], by = -r[i + 3], L = Math.hypot(bx - ax, by - ay); if (L < .5) continue; segs.push([ax, ay, bx, by, u, L, imp]); u += L; } });
    const n = segs.length, pos = new Float32Array(n * 12), at = new Float32Array(n * 12), idx = new Uint32Array(n * 6);
    segs.forEach(([ax, az, bx, bz, u, L, imp], i) => {
      const w = LARG[imp] / 2, nx = -(bz - az) / L * w, nz = (bx - ax) / L * w;
      [[ax + nx, az + nz, u, 1], [bx + nx, bz + nz, u + L, 1], [bx - nx, bz - nz, u + L, -1], [ax - nx, az - nz, u, -1]].forEach(([x, z, uu, s], j) => {
        pos.set([x, .5, z], (i * 4 + j) * 3); at.set([uu, s, imp], (i * 4 + j) * 3);
      });
      idx.set([i * 4, i * 4 + 1, i * 4 + 2, i * 4, i * 4 + 2, i * 4 + 3], i * 6);
    });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('aRue', new THREE.BufferAttribute(at, 3)); g.setIndex(new THREE.BufferAttribute(idx, 1));
    const m = new THREE.ShaderMaterial({ uniforms: U, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, polygonOffset: true, polygonOffsetFactor: -4,
      vertexShader: `attribute vec3 aRue; uniform float vague; varying vec3 vR, vP; void main(){ vR=aRue; vec4 w=modelMatrix*vec4(position,1.); vP=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
      fragmentShader: `uniform float temps, brDens, vague; uniform vec3 brCol; varying vec3 vR, vP;
        float h11(float x){ return fract(sin(x*127.1)*43758.5); }
        void main(){ float imp=vR.z, s=vR.y; float i0=imp<1.5?1.:imp<2.5?.85:imp<3.5?.6:imp<4.5?.42:.3;
          float bord=max(1.-s*s,0.); vec3 c=vec3(1.,.58,.2)*i0*.3*pow(bord,1.5);
          float voie=step(0.,s); float vit=mix(13.,22.,step(imp,2.5)); float esp=mix(70.,38.,step(imp,2.5));
          float x=(vR.x+(voie>.5?-1.:1.)*temps*vit)/esp; float id=floor(x); float f=fract(x);
          float voit=step(.55,h11(id+imp*13.+voie*7.))*smoothstep(.06,.0,abs(f-.5))*smoothstep(.15,.6,abs(s));
          c+=mix(vec3(1.,.12,.05)*1.5,vec3(1.,.95,.85)*2.,voie)*voit*step(imp,4.5)*(1.-smoothstep(500.,1100.,cameraPosition.y));   // phares visibles seulement à basse altitude
          c*=smoothstep(vague+200.,vague-300.,length(vP.xz))*.85+.15;
          float f2=1.-exp(-pow(brDens*length(vP-cameraPosition),2.)); gl_FragColor=vec4(c*(1.-f2),1.); }`,
    });
    scene.add(new THREE.Mesh(g, m));
  }

  // ---------- la Loire ----------
  function construireEau(data) {
    const geos = data.eau.map(e => { const pts = []; for (let i = 0; i < e.length; i += 2) pts.push(new THREE.Vector2(e[i], e[i + 1])); return new THREE.ShapeGeometry(new THREE.Shape(pts)); });
    geos.forEach(g => {
      const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ uniforms: U,
        vertexShader: `varying vec3 vP; void main(){ vec4 w=modelMatrix*vec4(position,1.); vP=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
        fragmentShader: `uniform vec3 tour, brCol; uniform float tourLum, temps, brDens; varying vec3 vP;
          float h(vec2 p){ return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453); }
          void main(){ vec3 Vd=normalize(vP-cameraPosition);
            vec2 q=vP.xz*.08+vec2(temps*.3,0.); float w=(h(floor(q))-.5)*.08+sin(vP.x*.05+temps*1.3)*.02;
            vec3 R=reflect(Vd,normalize(vec3(w,1.,w*.7)));
            vec3 c=vec3(.006,.012,.03)+vec3(.02,.03,.06)*pow(1.-max(-Vd.y,0.),3.);
            vec3 L=normalize(tour-vP); float g=pow(max(dot(R,L),0.),60.);
            c+=vec3(1.,.62,.22)*g*tourLum*2.5;
            c+=vec3(1.,.7,.35)*pow(max(dot(R,normalize(vec3(.2,.08,-1.))),0.),20.)*.12;
            float f=1.-exp(-pow(brDens*length(vP-cameraPosition),2.)); gl_FragColor=vec4(mix(c,brCol,f),1.); }`,
      }));
      m.rotation.x = -Math.PI / 2; m.position.y = .25; scene.add(m);
    });
  }

  // ---------- la tour de burgers ----------
  const TOUR = { y0: 14, ecart: .93 };
  function construireTour(prods) {
    const haloT = M.texHalo(128, 1.6);
    let y = TOUR.y0;
    prods.forEach((t, i) => {
      const asp = t.image.width / t.image.height, hgt = 46, w = hgt * asp;
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: t, transparent: true, depthWrite: false, fog: false }));
      s.scale.set(w, hgt, 1); s.position.set(0, y + hgt / 2, 0); s.userData = { y: y + hgt / 2, w, h: hgt, i };
      s.renderOrder = 10; burgers.push(s); scene.add(s);
      const hl = new THREE.Sprite(new THREE.SpriteMaterial({ map: haloT, color: new THREE.Color(1.2, .66, .12), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, opacity: .2 }));
      hl.scale.set(w * 2.1, hgt * 1.5, 1); hl.position.copy(s.position); hl.renderOrder = 9; halos.push(hl); scene.add(hl);
      y += hgt * TOUR.ecart;
    });
    U.tour.value.set(0, (TOUR.y0 + y) / 2, 0);
    // plateforme et anneaux
    plateforme = new THREE.Group(); scene.add(plateforme);
    const socle = new THREE.Mesh(new THREE.CylinderGeometry(52, 56, 6, 96), new THREE.MeshBasicMaterial({ color: 0x1c1a16 }));
    socle.position.y = 3; plateforme.add(socle);
    const mkAnneau = (r1, r2, col, y, seg = 160, arc = Math.PI * 2) => { const a = new THREE.Mesh(new THREE.RingGeometry(r1, r2, seg, 1, 0, arc), new THREE.MeshBasicMaterial({ color: col, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide })); a.rotation.x = -Math.PI / 2; a.position.y = y; plateforme.add(a); return a; };
    anneaux.push(mkAnneau(53, 56, new THREE.Color(5, 3.2, .6), 6.2), mkAnneau(62, 63.2, new THREE.Color(2, 1.3, .3), .8, 160, Math.PI * 1.4), mkAnneau(72, 72.8, new THREE.Color(1.2, .8, .2), .8, 160, Math.PI * .7), mkAnneau(84, 84.6, new THREE.Color(.8, .55, .15), .8, 120, Math.PI * 1.1));
    // faisceaux de projecteurs
    const fm = () => new THREE.ShaderMaterial({ uniforms: { alpha: { value: 1 } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
      vertexShader: `varying vec2 vUv; varying vec3 vN, vV; void main(){ vUv=uv; vN=normalize(normalMatrix*normal); vec4 mv=modelViewMatrix*vec4(position,1.); vV=normalize(-mv.xyz); gl_Position=projectionMatrix*mv; }`,
      fragmentShader: `uniform float alpha; varying vec2 vUv; varying vec3 vN, vV; void main(){ float e=pow(abs(dot(normalize(vN),vV)),1.5); float a=pow(clamp(vUv.y,0.,1.),1.6)*e*alpha; gl_FragColor=vec4(vec3(1.,.78,.4)*a*.22,1.); }` });
    for (let i = 0; i < 6; i++) {
      const a = i / 6 * Math.PI * 2 + .3, base = new THREE.Vector3(Math.cos(a) * 60, 4, Math.sin(a) * 60);
      const cible = new THREE.Vector3(Math.cos(a + 2.2) * 25, 330, Math.sin(a + 2.2) * 25), dir = cible.clone().sub(base), L = dir.length(); dir.normalize();
      const c = new THREE.Mesh(new THREE.CylinderGeometry(11, .7, L, 32, 1, true), fm());
      c.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir); c.position.copy(base).addScaledVector(dir, L / 2);
      faisceaux.push(c); scene.add(c);
    }
  }

  // ---------- explosion ----------
  function construireExplosion() {
    const n = 7000, r = M.rng(77), dir = new Float32Array(n * 4), typ = new Float32Array(n * 2);
    for (let i = 0; i < n; i++) {
      let x = r() * 2 - 1, y = r() * 2 - 1, z = r() * 2 - 1; const l = Math.hypot(x, y, z) || 1; x /= l; y /= l; z /= l; y = y * .7 + .25;
      dir.set([x, y, z, 30 + r() ** 1.5 * 190], i * 4); typ.set([r() < .55 ? 0 : r() < .7 ? 1 : 2, r()], i * 2);
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3));
    g.setAttribute('aDir', new THREE.BufferAttribute(dir, 4)); g.setAttribute('aType', new THREE.BufferAttribute(typ, 2));
    particules = new THREE.Points(g, new THREE.ShaderMaterial({
      uniforms: { tau: { value: -1 }, origine: { value: new THREE.Vector3(0, 110, 0) }, dpr: { value: window.devicePixelRatio }, hEcran: { value: M.H } },
      transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      vertexShader: `attribute vec4 aDir; attribute vec2 aType; uniform float tau, dpr, hEcran; uniform vec3 origine; varying vec3 vC; varying float vA;
        void main(){ float t=max(tau,0.); float k=1.6; float d=aDir.w*(1.-exp(-k*t))/k;
          vec3 p=origine+aDir.xyz*d+vec3(0.,-6.*t*t*(aType.x==1.?2.:.6),0.)+vec3(0.,aDir.y*40.,0.)*aType.y*.2;
          vec4 mv=modelViewMatrix*vec4(p,1.); gl_Position=projectionMatrix*mv;
          float vie=aType.x==0.?2.2:aType.x==1.?4.:3.2; float a=(1.-smoothstep(vie*.4,vie,t))*step(0.,tau);
          vec3 c=aType.x==0.?mix(vec3(2.4,1.5,.45),vec3(2.8,2.4,1.8),aType.y):aType.x==1.?vec3(.5,.3,.12)*1.2:vec3(2.,.6,.1);
          vC=c; vA=a; float s=aType.x==0.?(1.5+aType.y*2.5):aType.x==1.?(2.5+aType.y*4.):(1.2+aType.y*2.);
          gl_PointSize=s*dpr*(260./max(-mv.z,1.))*(hEcran/1080.)*mix(1.6,1.,smoothstep(0.,.4,t)); }`,
      fragmentShader: `varying vec3 vC; varying float vA; void main(){ float d=length(gl_PointCoord-.5)*2.; gl_FragColor=vec4(vC*vA*smoothstep(1.,.1,d),1.); }`,
    }));
    particules.frustumCulled = false; scene.add(particules);
    onde = new THREE.Mesh(new THREE.RingGeometry(.86, 1, 160), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.6, 1.1, .35), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
    onde.rotation.x = -Math.PI / 2; onde.position.y = 2; scene.add(onde);
    coque = new THREE.Mesh(new THREE.SphereGeometry(1, 64, 32), new THREE.ShaderMaterial({ uniforms: { alpha: { value: 0 } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
      vertexShader: `varying vec3 vN, vV; void main(){ vN=normalize(normalMatrix*normal); vec4 mv=modelViewMatrix*vec4(position,1.); vV=normalize(-mv.xyz); gl_Position=projectionMatrix*mv; }`,
      fragmentShader: `uniform float alpha; varying vec3 vN, vV; void main(){ float f=pow(max(1.-abs(dot(normalize(vN),normalize(vV))),0.),4.); gl_FragColor=vec4(vec3(1.,.75,.3)*f*alpha*.7,1.); }` }));
    scene.add(coque);
  }

  // ---------- caméra ----------
  const regard = new THREE.Vector3();
  function poseCamera(t, cam = camera) {
    if (t < 8.35) {
      // descente : altitude exponentielle, vue plongeante -> oblique
      const u = p(t, T0, 8.35), e = E.io3(u);
      const alt = Math.exp(mix(Math.log(9800), Math.log(520), E.io2(u)));
      const ang = mix(.9, 2.15, e);
      const rad = mix(60, 900, E.in2(p(u, .45, 1)));
      cam.position.set(Math.cos(ang) * rad, alt, Math.sin(ang) * rad);
      const tilt = E.io2(p(u, .45, 1));
      regard.set(0, mix(0, 120, tilt), 0);
      cam.up.set(Math.cos(ang + Math.PI) * (1 - tilt) + 0, tilt, Math.sin(ang + Math.PI) * (1 - tilt)).normalize();
      cam.lookAt(regard);
    } else {
      // orbite au ralenti autour de la tour ; au drop, l'orbite se recentre sur le burger héros qui jaillit de la tour :
      // la caméra le suit et tourne autour de lui au ralenti (l'explosion et la ville défilent derrière), puis plonge dedans
      const ang = 2.15 + ralentiOrbite(t);
      const recul = E.out3(p(t, D, D + 1.6)), grue = Math.sin(Math.PI * p(t, D, D + 1.5));
      let rad = mix(900, 175, E.out3(p(t, 8.35, 9.8))) + recul * 55 - grue * 25;
      let y = mix(520, 70, E.out3(p(t, 8.35, 9.8))) + mix(0, 90, E.io2(p(t, 9.2, D))) + recul * 25 + grue * 45, cx = 0, cz = 0;
      regard.set(0, mix(110, 150, E.io2(p(t, 8.6, D))) + recul * 10, 0);
      if (t > D) {
        const H = heros(t, vHeros), suit = E.io2(p(t, D, D + .6)), approche = E.io2(p(t, D + .1, D + 1.2)), plonge = E.in3(p(t, tb(3), T1));
        cx = H.x * suit; cz = H.z * suit;
        rad = mix(mix(rad, F(120, 100), approche), 12, plonge);
        y = mix(mix(y, H.y + 14, approche), H.y + 2, plonge);
        regard.lerp(H, E.io2(p(t, D, D + .4)));
      }
      cam.position.set(cx + Math.cos(ang) * rad, y, cz + Math.sin(ang) * rad);
      cam.up.set(0, 1, 0); cam.lookAt(regard);
      if (t > D) { const s = M.impulsion(t, D, 3.2) * 4.5; cam.position.x += Math.sin(t * 87) * s; cam.position.y += Math.cos(t * 71) * s; }
    }
    cam.near = Math.max(1, cam.position.y * .02); cam.updateProjectionMatrix(); cam.updateMatrixWorld();
  }
  // bullet time : au drop, l'explosion est au ralenti mais la caméra tourne vite autour (≈ 110°), puis ralentit
  function ralentiOrbite(t) { return M.ralenti(t, [[8.35, .55], [9.4, .22], [D - .1, .14], [D + .08, 1.75], [D + 1.0, 1.5], [D + 1.55, .25], [T1, .55]]); }

  const tauExp = t => M.ralenti(t, [[D, 2.6], [D + .1, 1.8], [D + .24, .2], [D + 1.2, .14], [tb(3), .7], [T1, 2.2]]);
  // burger héros (le Big States, au milieu de la tour : 3e de CFG.tour) : jaillit vers le haut, du côté où passe la caméra en milieu de plan
  const vHeros = new THREE.Vector3(); let dirHeros = null;
  function heros(t, out) {
    if (!dirHeros) { const a = 2.15 + ralentiOrbite(D) + 1.1; dirHeros = new THREE.Vector3(Math.cos(a) * .75, .55, Math.sin(a) * .75).normalize(); }
    const tau = Math.max(0, tauExp(t)), d = 150 * (1 - Math.exp(-tau * 1.25));
    return out.set(0, burgers[2].userData.y, 0).addScaledVector(dirHeros, d);
  }

  function update(t) {
    U.temps.value = t;
    poseCamera(t);
    // ville qui se construit (vague depuis le centre)
    U.vague.value = mix(0, 3200, E.out2(p(t, 7.45, 8.7)));
    U.brDens.value = mix(.000045, .00017, p(camera.position.y, 6000, 400));
    sol.material.uniforms.basse.value = p(camera.position.y, 3500, 900);
    // nuages
    nuages.forEach(s => {
      const dy = s.position.y - camera.position.y;
      s.material.opacity = (1 - p(t, 7.05, 7.6)) * .95 * clamp(1 - Math.abs(dy) / 6000);
      const c = s.userData.col; s.material.color.setRGB(.10 + c * .05, .11 + c * .05, .16 + c * .06);
    });
    // tour
    const tau = t >= D ? tauExp(t) : -1;
    const allumage = E.out3(p(t, 7.8, 8.8));
    U.tourLum.value = allumage * (1 + .5 * M.impulsion(t, D, 2));
    burgers.forEach((s, i) => {
      const d = s.userData;
      if (tau < 0) {
        const flotte = Math.sin(t * 1.3 + i * 1.7) * 1.2;
        s.position.set(0, d.y + flotte, 0); s.material.rotation = Math.sin(t * .8 + i) * .02; s.material.opacity = allumage;
        s.scale.set(d.w, d.h, 1);
      } else {
        if (i === 2) heros(t, s.position);                                          // le burger que la caméra suit
        else {
          const a = 2.15 + ralentiOrbite(D + 1.3) + Math.PI * .5 + i * 1.45, up = .08 + (i - 2) * .14, dir = new THREE.Vector3(Math.cos(a), up, Math.sin(a)).normalize();
          const dist = F(250, 110) * (1 - Math.exp(-tau * 1.25));
          s.position.set(dir.x * dist, d.y + dir.y * dist, dir.z * dist);
        }
        s.material.rotation = tau * (i % 2 ? .5 : -.45);
        const g = 1 + tau * .06; s.scale.set(d.w * g, d.h * g, 1);
      }
      halos[i].position.copy(s.position); halos[i].material.opacity = .2 * allumage * (tau < 0 ? 1 : Math.exp(-tau * 1.5));
    });
    // explosion
    particules.material.uniforms.tau.value = tau; particules.userData.cache = tau < 0; particules.material.uniforms.origine.value.copy(U.tour.value);
    const ko = tau > 0 ? tau : 0;
    onde.scale.setScalar(1 + 900 * (1 - Math.exp(-ko * 1.1))); onde.material.opacity = tau > 0 ? Math.exp(-ko * 2.2) * .8 : 0;
    coque.position.copy(U.tour.value); coque.scale.setScalar(1 + 420 * (1 - Math.exp(-ko * 1.6))); coque.material.uniforms.alpha.value = tau > 0 ? Math.exp(-ko * 6) * .6 : 0;
    U.flash.value = M.impulsion(t, D, 7);
    // plateforme, anneaux, faisceaux
    anneaux.forEach((a, i) => { a.rotation.z = t * (i % 2 ? -.25 : .18) * (i + 1); a.material.opacity = allumage; });
    faisceaux.forEach((f, i) => { f.material.uniforms.alpha.value = allumage * (tau < 0 ? 1 : Math.exp(-tau * 1.2)) * (.7 + .3 * Math.sin(t * 2 + i)); });
    // HUD
    const vec = new THREE.Vector3(0, 0, 0).project(camera);
    const sx = (vec.x * .5 + .5) * M.W, sy = (-vec.y * .5 + .5) * M.H;
    const hk = p(t, 7.3, 7.75) * (1 - p(t, 8.35, 8.75));
    M.css(hud.reticule, { left: sx + 'px', top: sy + 'px', opacity: hk, transform: `scale(${mix(1.8, 1, E.out3(p(t, 7.3, 7.75)))}) rotate(${(1 - E.out3(p(t, 7.3, 7.8))) * 45}deg)` });
    M.css(hud.nom, { left: '50%', top: (sy - F(190, 220)) + 'px', opacity: 1 - p(t, 8.3, 8.6) });
    M.lettresMontent(hud.nom, t, 7.4, .4, .03);
    M.css(hud.coord, { left: '50%', top: (sy - F(92, 112)) + 'px', opacity: p(t, 7.6, 7.9) * (1 - p(t, 8.3, 8.6)) });
    hud.alt.innerHTML = `ALT. ${Math.round(camera.position.y).toLocaleString('fr-FR')} M<br>VITESSE ${(Math.max(0, (camera.position.y - 500)) / 9.4).toFixed(0)} M/S`;
    hud.alt.style.opacity = p(t, 7.0, 7.3) * (1 - p(t, 8.2, 8.5)) * .8;
    // effets globaux
    const nuage = 1 - p(t, T0, 7.35);
    const fuite = E.in3(p(t, tb(3.2), T1));
    return {
      bloom: .5 + .5 * M.impulsion(t, D, 5) + fuite * .6, rayon: .55, seuil: .85,
      flash: E.in2(nuage) * 1.2 + M.impulsion(t, D, 22) * .5 + fuite * .7, flashCol: t < 8 ? 0x2a3550 : 0xffc640,
      zoom: E.in2(p(t, 7.35, 7.9)) * (1 - p(t, 7.9, 8.3)) * .25 + M.impulsion(t, D, 9) * .22 + fuite * .6, ca: .0009 + M.impulsion(t, D, 4) * .006 + fuite * .004,
      vign: .72, sat: 1.08,
    };
  }

  return { id: 'ville', t0: T0, t1: T1, scene, camera, dom, init, update };
}
