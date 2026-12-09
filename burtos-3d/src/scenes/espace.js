/* SCÈNES ESPACE — intro (logo + texte, puis chute vers Orléans) et final (remontée, logo, coordonnées).
   Terre la nuit (texture 8K), nuages, atmosphère, lever de soleil, médaillon du logo en 3D. */
import * as M from '../moteur.js';
const { THREE, V, F, p, mix, E, clamp, CFG, tb } = M;

const ORL = { lat: 47.9025, lon: 1.909 };
const O = M.geoVec(ORL.lat, ORL.lon);
const EST = new THREE.Vector3(0, 1, 0).cross(O).normalize();
const NORD = O.clone().cross(EST).normalize();
const RT = 6371;                                    // rayon terrestre (km) : 1 unité = 1 rayon
let TEX = null;                                     // textures partagées entre intro et final
async function textures() {
  if (TEX) return TEX;
  const [nuit, jour, nuages, logo, region] = await Promise.all([
    M.tex('assets/terre/nuit-8k.jpg', { aniso: 16 }), M.tex('assets/terre/jour-4k.jpg'), M.tex('assets/terre/nuages-8k.jpg', { srgb: false }),
    M.tex(CFG.marque.logo, { aniso: 16 }), M.tex('assets/geo/nuit-region.jpg', { aniso: 16 }),
  ]);
  TEX = { nuit, jour, nuages, logo, region, halo: M.texHalo(256, 2.4), haloDoux: M.texHalo(256, 1.4) };
  return TEX;
}

/* bruit 3D compact (étoiles / nébuleuse) */
const BRUIT = `
  float h31(vec3 p){ p = fract(p*.3183099+.1); p *= 17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
  float vn(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*(3.-2.*f);
    return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x), mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x), f.y),
               mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x), mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x), f.y), f.z); }
  float fbm(vec3 p){ float a=.5, s=0.; for(int i=0;i<5;i++){ s+=a*vn(p); p=p*2.03+17.1; a*=.5; } return s; }`;

function creerTerre(T, sc) {
  const g = new THREE.Group(); sc.add(g);
  const U = { soleil: { value: new THREE.Vector3(1, 0, 0) }, gainNuit: { value: 2.2 }, detail: { value: 0 }, temps: { value: 0 }, camPos: { value: new THREE.Vector3() } };
  const sol = new THREE.Mesh(new THREE.SphereGeometry(1, 384, 192), new THREE.ShaderMaterial({
    uniforms: { ...U, tNuit: { value: T.nuit }, tJour: { value: T.jour } },
    vertexShader: `varying vec2 vUv; varying vec3 vN, vP; void main(){ vUv=uv; vN=normalize(mat3(modelMatrix)*normal); vec4 w=modelMatrix*vec4(position,1.); vP=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
    fragmentShader: `uniform sampler2D tNuit, tJour; uniform vec3 soleil, camPos; uniform float gainNuit, detail; varying vec2 vUv; varying vec3 vN, vP;
      float h21(vec2 p){ p=fract(p*vec2(233.34,851.73)); p+=dot(p,p+23.45); return fract(p.x*p.y); }
      float points(vec2 uv, float k){ vec2 g=uv*vec2(2.,1.)*k, i=floor(g), f=fract(g); float h=h21(i); vec2 c=vec2(h21(i+3.1),h21(i+7.7))*.7+.15;
        return smoothstep(.28,.0,length(f-c))*step(.45,h)*(.5+h); }
      void main(){
        vec3 N=normalize(vN); float mu=dot(N,soleil);
        vec3 jour=texture2D(tJour,vUv).rgb, nuit=texture2D(tNuit,vUv).rgb;
        float j=smoothstep(-.06,.32,mu), n=1.-smoothstep(-.18,.06,mu);
        vec3 lum=max(nuit-vec3(.006,.007,.02),0.)*vec3(1.25,.82,.48)*gainNuit;
        float d=points(vUv,2048.)+.6*points(vUv+.37,4096.);
        lum*=mix(1.,.35+2.2*d,detail);
        vec3 base=vec3(.004,.006,.016)+nuit*.25;
        vec3 col=jour*j*vec3(1.25,1.15,1.)*1.1 + (lum+base)*n;
        float bord=pow(clamp(1.-abs(mu)*3.2,0.,1.),2.);
        col+=vec3(1.,.38,.08)*bord*.22*(.3+j);
        vec3 Vd=normalize(camPos-vP); float fr=pow(clamp(1.-dot(N,Vd),0.,1.),4.);
        col+=vec3(.25,.5,1.)*fr*.25*j + vec3(.05,.09,.22)*fr*.15;
        gl_FragColor=vec4(col,1.);
      }`,
  }));
  g.add(sol);
  const nuages = new THREE.Mesh(new THREE.SphereGeometry(1.0045, 256, 128), new THREE.ShaderMaterial({
    uniforms: { ...U, tNuages: { value: T.nuages }, tNuit: { value: T.nuit } }, transparent: true, depthWrite: false,
    vertexShader: `varying vec2 vUv; varying vec3 vN; void main(){ vUv=uv; vN=normalize(mat3(modelMatrix)*normal); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform sampler2D tNuages, tNuit; uniform vec3 soleil; uniform float temps; varying vec2 vUv; varying vec3 vN;
      void main(){ vec2 uv=vUv+vec2(temps*.0012,0.); float a=smoothstep(.12,.85,texture2D(tNuages,uv).r);
        float mu=dot(normalize(vN),soleil); float j=smoothstep(-.12,.3,mu);
        vec3 ville=texture2D(tNuit,vUv).rgb;
        vec3 col=vec3(1.05,1.,.95)*j*1.15 + vec3(.012,.016,.03)*(1.-j) + ville*vec3(1.,.62,.32)*1.4*(1.-j);
        col+=vec3(1.,.45,.12)*pow(clamp(1.-abs(mu)*4.,0.,1.),2.)*.4;
        gl_FragColor=vec4(col,a*.92); }`,
  }));
  g.add(nuages);
  const atmo = new THREE.Mesh(new THREE.SphereGeometry(1.028, 192, 96), new THREE.ShaderMaterial({
    uniforms: U, transparent: true, depthWrite: false, side: THREE.BackSide, blending: THREE.AdditiveBlending,
    vertexShader: `varying vec3 vN, vP; void main(){ vN=normalize(mat3(modelMatrix)*normal); vec4 w=modelMatrix*vec4(position,1.); vP=w.xyz; gl_Position=projectionMatrix*viewMatrix*w; }`,
    fragmentShader: `uniform vec3 soleil, camPos; varying vec3 vN, vP;
      void main(){ vec3 N=-normalize(vN); vec3 Vd=normalize(vP-camPos);
        // distance du rayon de vue au centre : épaisseur d'atmosphère traversée
        float b=dot(camPos,Vd); vec3 pp=camPos-b*Vd; float r=length(pp);
        float e=smoothstep(1.028,1.0,r)*smoothstep(.992,1.003,r);
        float s=dot(normalize(pp),soleil);
        vec3 c=mix(vec3(.16,.38,1.),vec3(1.,.55,.16),smoothstep(.6,.99,s))*smoothstep(-.12,.4,s)+vec3(.03,.06,.16)*.35;
        c+=vec3(1.,.7,.32)*pow(max(dot(Vd,soleil),0.),40.)*1.2;
        gl_FragColor=vec4(c*e*1.1,1.); }`,
  }));
  g.add(atmo);
  // région d'Orléans en haute définition (pour la fin de la chute)
  const cote = 73 / RT;
  const patch = new THREE.Mesh(new THREE.PlaneGeometry(cote, cote), new THREE.ShaderMaterial({
    uniforms: { tex: { value: T.region }, alpha: { value: 0 } }, transparent: true, depthWrite: false,
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform sampler2D tex; uniform float alpha; varying vec2 vUv;
      void main(){ vec2 q=abs(vUv-.5)*2.; float m=smoothstep(1.,.55,max(q.x,q.y)); gl_FragColor=vec4(texture2D(tex,vUv).rgb*1.6,m*alpha); }`,
  }));
  patch.position.copy(O).multiplyScalar(1.00002);
  patch.quaternion.setFromRotationMatrix(new THREE.Matrix4().makeBasis(EST, NORD, O));
  g.add(patch);
  return { g, U, nuages, patch };
}

function creerEtoiles(sc) {
  const r = M.rng(5), n = 14000, pos = new Float32Array(n * 3), col = new Float32Array(n * 3), tai = new Float32Array(n), ph = new Float32Array(n);
  const axe = new THREE.Vector3(.35, .8, -.48).normalize(), v = new THREE.Vector3();
  for (let i = 0; i < n; i++) {
    v.set(r() * 2 - 1, r() * 2 - 1, r() * 2 - 1).normalize();
    if (i < n * .45) { const d = v.dot(axe); v.addScaledVector(axe, -d * .85).normalize(); }   // bande de la Voie lactée
    pos.set(v.toArray().map(c => c * 900), i * 3);
    const t = r(); const c = t < .15 ? [.7, .8, 1] : t < .85 ? [1, .97, .92] : [1, .82, .6];
    const b = .25 + r() ** 6 * 4; col.set(c.map(x => x * b), i * 3); tai[i] = .8 + r() ** 4 * 3.2; ph[i] = r() * 6.28;
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('couleur', new THREE.BufferAttribute(col, 3));
  g.setAttribute('taille', new THREE.BufferAttribute(tai, 1)); g.setAttribute('phase', new THREE.BufferAttribute(ph, 1));
  const m = new THREE.ShaderMaterial({
    uniforms: { temps: { value: 0 }, dpr: { value: window.devicePixelRatio }, alpha: { value: 1 } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: `attribute vec3 couleur; attribute float taille, phase; uniform float temps, dpr; varying vec3 vC;
      void main(){ vC=couleur*(.75+.25*sin(temps*2.3+phase)); vec4 mv=modelViewMatrix*vec4(position,1.); gl_Position=projectionMatrix*mv; gl_PointSize=taille*dpr; }`,
    fragmentShader: `uniform float alpha; varying vec3 vC; void main(){ float d=length(gl_PointCoord-.5)*2.; float a=smoothstep(1.,0.,d); gl_FragColor=vec4(vC*a*a*alpha,1.); }`,
  });
  const pts = new THREE.Points(g, m); pts.frustumCulled = false; sc.add(pts);
  // nébuleuse très discrète (calculée une fois dans une texture équirectangulaire)
  const rtNeb = new THREE.WebGLRenderTarget(2048, 1024, { type: THREE.HalfFloatType });
  const qNeb = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ uniforms: { axe: { value: axe } }, depthTest: false,
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position.xy,0.,1.); }`,
    fragmentShader: BRUIT + `uniform vec3 axe; varying vec2 vUv;
      void main(){ float lo=(vUv.x-.5)*6.2831853, la=(vUv.y-.5)*3.1415927; vec3 vD=vec3(cos(la)*cos(lo), sin(la), -cos(la)*sin(lo));
        float da=dot(vD,axe)*3.2; float b=exp(-da*da); float n=fbm(vD*3.5); float m=smoothstep(.45,.95,n)*b;
        vec3 c=mix(vec3(.05,.03,.12),vec3(.25,.12,.05),fbm(vD*2.+5.))*m*.6 + vec3(.02,.025,.05)*b*.5; gl_FragColor=vec4(c,1.); }` }));
  const sNeb = new THREE.Scene(); sNeb.add(qNeb); const cNeb = new THREE.Camera();
  M.renderer.setRenderTarget(rtNeb); M.renderer.render(sNeb, cNeb); M.renderer.setRenderTarget(null);
  const neb = new THREE.Mesh(new THREE.SphereGeometry(950, 64, 32), new THREE.ShaderMaterial({
    side: THREE.BackSide, depthWrite: false, uniforms: { tex: { value: rtNeb.texture }, alpha: { value: 1 } },
    vertexShader: `varying vec3 vD; void main(){ vD=normalize(position); gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform sampler2D tex; uniform float alpha; varying vec3 vD;
      void main(){ vec3 d=normalize(vD); vec2 uv=vec2(atan(-d.z,d.x)/6.2831853+.5, asin(clamp(d.y,-1.,1.))/3.1415927+.5); gl_FragColor=vec4(texture2D(tex,uv).rgb*alpha,1.); }`,
  }));
  neb.userData.toujours = true;
  sc.add(neb);
  return { pts, m, neb };
}

function creerLogo(T, sc, env) {
  const g = new THREE.Group(); sc.add(g);
  const or = new THREE.MeshStandardMaterial({ color: 0xffc436, metalness: 1, roughness: .2, envMap: env, envMapIntensity: 1.6 });
  const orSombre = new THREE.MeshStandardMaterial({ color: 0x3a2a08, metalness: .9, roughness: .35, envMap: env, envMapIntensity: 1 });
  const face = new THREE.Mesh(new THREE.CircleGeometry(1, 160), new THREE.MeshStandardMaterial({ map: T.logo, emissive: 0xffffff, emissiveMap: T.logo, emissiveIntensity: .2, metalness: .05, roughness: .38, envMap: env, envMapIntensity: .5 }));
  face.position.z = .071; g.add(face);
  const dos = new THREE.Mesh(new THREE.CircleGeometry(1.02, 160), orSombre); dos.rotation.y = Math.PI; dos.position.z = -.071; g.add(dos);
  const tranche = new THREE.Mesh(new THREE.CylinderGeometry(1.04, 1.04, .142, 160, 1, true), or); tranche.rotation.x = Math.PI / 2; g.add(tranche);
  const anneau = new THREE.Mesh(new THREE.TorusGeometry(1.02, .045, 32, 200), or); anneau.position.z = .07; g.add(anneau);
  const anneau2 = anneau.clone(); anneau2.position.z = -.07; g.add(anneau2);
  // reflet qui balaie la face
  const reflet = new THREE.Mesh(new THREE.CircleGeometry(1, 128), new THREE.ShaderMaterial({
    uniforms: { k: { value: -1 }, alpha: { value: 1 } }, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `uniform float k, alpha; varying vec2 vUv; void main(){ float x=(vUv.x+vUv.y)*.5; float dx=(x-k)*9.; float b=exp(-dx*dx); gl_FragColor=vec4(vec3(1.,.93,.75)*b*.85*alpha,1.); }`,
  }));
  reflet.position.z = .073; g.add(reflet);
  // aura
  const aura = new THREE.Sprite(new THREE.SpriteMaterial({ map: T.haloDoux, color: new THREE.Color(1.0, .62, .12), transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, opacity: .3 }));
  aura.scale.set(3.6, 3.6, 1); aura.position.z = -.2; g.add(aura);
  // onde de choc (dans le plan du logo) et éclairs d'énergie (rubans régénérés à chaque image, de façon déterministe)
  const onde = new THREE.Mesh(new THREE.RingGeometry(1, 1.07, 160), new THREE.MeshBasicMaterial({ color: new THREE.Color(1.9, 1.3, .38), transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
  onde.position.z = .1; g.add(onde);
  const NB = 8, SEG = 16, pos = new Float32Array(NB * (SEG + 1) * 2 * 3), idx = [];
  for (let b = 0; b < NB; b++) for (let j = 0; j < SEG; j++) { const o = b * (SEG + 1) * 2 + j * 2; idx.push(o, o + 1, o + 2, o + 1, o + 3, o + 2); }
  const eg = new THREE.BufferGeometry(); eg.setAttribute('position', new THREE.BufferAttribute(pos, 3)); eg.setIndex(idx);
  const eclairs = new THREE.Mesh(eg, new THREE.MeshBasicMaterial({ color: new THREE.Color(2.3, 1.7, .65), transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide }));
  eclairs.position.z = .12; eclairs.frustumCulled = false; g.add(eclairs);
  eclairs.maj = (graine, n) => {
    const r = M.rng(graine); pos.fill(0);
    for (let b = 0; b < Math.min(n, NB); b++) {
      const a0 = r() * 6.283, a1 = a0 + (r() - .5) * .9, r1 = 1.45 + r() * 1.1, pts = [];
      for (let j = 0; j <= SEG; j++) {
        const s = j / SEG, rr = mix(1.04, r1, s), aa = mix(a0, a1, s), dev = (r() - .5) * .34 * Math.sin(Math.PI * s);
        pts.push([Math.cos(aa) * rr - Math.sin(aa) * dev, Math.sin(aa) * rr + Math.cos(aa) * dev]);
      }
      for (let j = 0; j <= SEG; j++) {
        const pa = pts[Math.max(0, j - 1)], pb = pts[Math.min(SEG, j + 1)], dx = pb[0] - pa[0], dy = pb[1] - pa[1], L = Math.hypot(dx, dy) || 1;
        const w = .032 * (1 - .75 * j / SEG), nx = -dy / L * w, ny = dx / L * w, o = (b * (SEG + 1) * 2 + j * 2) * 3;
        pos.set([pts[j][0] + nx, pts[j][1] + ny, 0, pts[j][0] - nx, pts[j][1] - ny, 0], o);
      }
    }
    eg.attributes.position.needsUpdate = true;
  };
  return { g, reflet, aura, face, onde, eclairs };
}

function creerSoleil(T, sc) {
  const g = new THREE.Group(); sc.add(g);
  const mk = (map, col, sx, sy, test = true) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map, color: col, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, depthTest: test })); s.scale.set(sx, sy, 1); g.add(s); return s; };
  const coeur = mk(T.halo, new THREE.Color(16, 12, 7), 1.1, 1.1);
  const halo = mk(T.haloDoux, new THREE.Color(1.4, .85, .3), 9, 9);
  const trait = mk(T.halo, new THREE.Color(1.3, .9, .45), 70, .35, false);
  return { g, coeur, halo, trait };
}

export function creerEspace(mode) {
  const intro = mode === 'intro';
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(F(36, 52), M.ASP, .00005, 3000);
  const dom = M.h('div', 'calque', document.getElementById('ui'));
  let terre, etoiles, logo, soleil, txt = [], bloc, contacts, credit, pmrem;
  const S = new THREE.Vector3(), S0 = new THREE.Vector3(), S1 = new THREE.Vector3();   // direction du soleil (caché -> levé)
  let LOGO0 = null;

  // --- caméra : position de départ (au-dessus de l'Atlantique, regard vers l'est) ---
  const C0 = O.clone().addScaledVector(EST, -.78).addScaledVector(NORD, -.12).normalize().multiplyScalar(intro ? 1.8 : 1.62);
  const VISEE0 = O.clone().multiplyScalar(.98).addScaledVector(EST, 1.05).addScaledVector(NORD, .32);
  function poseFinal(u, cam) {
    const k = E.out4(p(u, 0, 2.2));
    const pos = O.clone().addScaledVector(EST, mix(-.05, -.55, k)).addScaledVector(NORD, mix(-.02, -.22, k)).normalize().multiplyScalar(mix(1.03, 1.62, k));
    cam.position.copy(pos); cam.up.copy(O);
    cam.lookAt(O.clone().multiplyScalar(.98).addScaledVector(EST, mix(.1, 1.05, k)).addScaledVector(NORD, mix(.02, .3, k)));
  }
  function poseIntro(t, cam) {
    const k = E.io2(p(t, 0, 5.2));
    const pos = C0.clone().multiplyScalar(mix(1.03, .985, k)).addScaledVector(NORD, mix(-.04, .03, k));
    cam.position.copy(pos); cam.up.copy(O).addScaledVector(NORD, .25).normalize();
    cam.lookAt(VISEE0.clone().addScaledVector(O, mix(F(.2, .14), F(.17, .11), k)));
  }

  async function init() {
    const T = await textures();
    pmrem = new THREE.PMREMGenerator(M.renderer);
    const { RoomEnvironment } = await import('three/addons/environments/RoomEnvironment.js');
    const env = pmrem.fromScene(new RoomEnvironment(), .04).texture;
    etoiles = creerEtoiles(scene); terre = creerTerre(T, scene); logo = creerLogo(T, scene, env); soleil = creerSoleil(T, scene);
    scene.add(new THREE.AmbientLight(0xffffff, .15));
    const lum = new THREE.DirectionalLight(0xffd9a0, 2.2); scene.add(lum); scene.userData.lum = lum;
    // soleil : placé dans l'image (x écran), juste derrière le limbe
    placerSoleil(intro ? F(.76, .78) : F(.24, .22), intro ? 1.2 : 1.6);
    terre.U.soleil.value.copy(S);
    soleil.g.position.copy(S).multiplyScalar(60);
    lum.position.copy(S).multiplyScalar(10);
    // textes
    const lignes = intro ? CFG.intro : CFG.final;
    const tailles = intro ? F([58, 74, 40], [58, 84, 50]) : F([52, 80, 60], [56, 92, 62]);
    if (!intro) { const voile = M.h('div', 'abs', dom); M.css(voile, { left: 0, right: 0, bottom: 0, height: F('58%', '62%'), background: 'linear-gradient(rgba(0,0,0,0),rgba(0,0,0,.55) 45%,rgba(0,0,0,.72))' }); dom.voile = voile; }
    bloc = M.h('div', 'abs bloc', dom); M.css(bloc, { left: F('110px', '30px'), right: F('110px', '30px') });
    lignes.forEach((l, i) => {
      const e = M.ligne(bloc, l, 'm9i ombre');
      M.css(e, { fontSize: tailles[i] + 'px', letterSpacing: '.01em' });
      txt.push(e);
    });
    if (!intro) {
      contacts = M.h('div', 'abs', dom);
      M.css(contacts, { left: 0, right: 0, display: 'flex', justifyContent: 'center', gap: F('34px', '22px'), flexDirection: F('row', 'column'), alignItems: 'center' });
      contacts.items = [
        M.h('div', 'pastille', contacts, `<i class="ic-tel"></i><div><small>COMMANDEZ AU</small>${CFG.coordonnees.telephone}</div>`),
        M.h('div', 'pastille', contacts, `<i class="ic-snap"></i><div><small>SNAPCHAT</small>${CFG.coordonnees.snapchat}</div>`),
      ];
      credit = M.h('div', 'abs hud', dom, CFG.credits); M.css(credit, { right: '18px', bottom: '12px', fontSize: '11px', opacity: .35, letterSpacing: '.08em' });
    }
    const st = M.h('style', '', document.head);
    st.textContent = `.pastille{display:flex;align-items:center;gap:16px;padding:12px 30px 12px 12px;border-radius:60px;background:rgba(10,10,12,.72);border:2px solid rgba(255,210,26,.85);box-shadow:0 0 40px rgba(255,190,0,.35),inset 0 0 22px rgba(255,200,0,.12);font:900 ${F(46, 50)}px Mont;color:#fff;white-space:nowrap;letter-spacing:.02em}
      .pastille small{display:block;font:700 ${F(17, 19)}px Raj;letter-spacing:.24em;color:var(--j);line-height:1.1}
      .pastille i{display:block;width:${F(66, 72)}px;height:${F(66, 72)}px;border-radius:50%;background-color:var(--j);background-position:center;background-size:58%;background-repeat:no-repeat;box-shadow:0 0 24px rgba(255,200,0,.7)}
      .pastille i.ic-tel{background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath fill='%23111' d='M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25 11.4 11.4 0 0 0 3.6.57 1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1z'/%3E%3C/svg%3E")}
      .pastille i.ic-snap{background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Cpath fill='%23111' d='M12 2.2c2.9 0 5.1 2.2 5.1 5.2v2.3c.5.2 1.1.1 1.6-.1.6-.2 1.1.6.6 1-.6.5-1.5.8-2.1 1 .6 1.8 2 3.1 3.7 3.7.5.2.4.9-.1 1-1 .3-1.9.3-2.2.9-.2.4-.2.9-.6 1-.6.1-1.4-.3-2.5.1-1 .4-1.9 1.5-3.4 1.5s-2.4-1.1-3.4-1.5c-1.1-.4-1.9 0-2.5-.1-.4-.1-.4-.6-.6-1-.3-.6-1.2-.6-2.2-.9-.5-.1-.6-.8-.1-1 1.7-.6 3.1-1.9 3.7-3.7-.6-.2-1.5-.5-2.1-1-.5-.4 0-1.2.6-1 .5.2 1.1.3 1.6.1V7.4c0-3 2.2-5.2 5.1-5.2z'/%3E%3C/svg%3E")}`;
  }

  function placerSoleil(sx, tRef) {
    const cam = camera.clone();
    if (intro) poseIntro(tRef, cam); else poseFinal(tRef, cam);
    cam.updateMatrixWorld(); cam.updateProjectionMatrix();
    const rayon = sy => new THREE.Vector3(sx * 2 - 1, sy, .5).unproject(cam).sub(cam.position).normalize();
    const dmin = d => { const b = cam.position.dot(d); return cam.position.clone().addScaledVector(d, -b).length(); };
    let lo = -1, hi = 1;
    for (let i = 0; i < 40; i++) { const m = (lo + hi) / 2; if (dmin(rayon(m)) < 1.0) lo = m; else hi = m; }
    S0.copy(rayon(lo - .02)); S1.copy(rayon(lo + .018)); S.copy(S1);
  }
  function pointEcran(cam, xN, yN, d) {
    const th = Math.tan(THREE.MathUtils.degToRad(cam.fov / 2));
    const f = new THREE.Vector3(0, 0, -1).applyQuaternion(cam.quaternion), u = new THREE.Vector3(0, 1, 0).applyQuaternion(cam.quaternion), r = new THREE.Vector3(1, 0, 0).applyQuaternion(cam.quaternion);
    return cam.position.clone().addScaledVector(f, d).addScaledVector(u, d * th * yN).addScaledVector(r, d * th * cam.aspect * xN);
  }
  // ---- mise à jour ----
  const tmp = new THREE.Vector3(), q0 = new THREE.Quaternion(), q1 = new THREE.Quaternion();
  function visibiliteSoleil(cam) {
    const dC = cam.position.length(), aE = Math.asin(Math.min(1, 1.012 / dC));
    const g = Math.acos(clamp(S.dot(tmp.copy(cam.position).multiplyScalar(-1 / dC)), -1, 1));
    return clamp((g - aE + .004) / .03);
  }

  function updateIntro(t) {
    const T0 = 4.85, T1 = 6.9;                       // la chute
    poseIntro(Math.min(t, T0), camera);
    let zoom = 0, flash = 0, noir = 0;
    if (t > T0) {
      const u = p(t, T0, T1), e = E.in3(u);
      q0.copy(camera.quaternion); const posA = camera.position.clone();
      // pose d'arrivée : au-dessus d'Orléans, regard vers le bas, légèrement incliné vers le nord
      const alt = Math.exp(mix(Math.log(posA.length() - 1), Math.log(9 / RT), E.in2(u)));
      const dir = posA.clone().normalize().lerp(O, E.io3(p(u, 0, .85))).normalize();
      camera.position.copy(dir).multiplyScalar(1 + alt);
      const cible = O.clone().addScaledVector(NORD, alt * .35);
      const m = new THREE.Matrix4().lookAt(camera.position, cible, NORD); q1.setFromRotationMatrix(m);
      camera.quaternion.copy(q0).slerp(q1, E.io3(p(u, .05, .8)));
      // tonneau pendant la chute (jusqu'à ~30°, puis retour) + tremblement qui augmente avec la vitesse
      camera.rotateZ(Math.sin(Math.PI * E.io2(p(u, .05, .95))) * .52);
      const tr = .007 * E.in2(u); camera.rotateX(Math.sin(t * 61) * tr); camera.rotateY(Math.cos(t * 53) * tr);
      zoom = E.in2(p(u, .35, 1)) * .55;
      terre.patch.material.uniforms.alpha.value = p(u, .55, .85);
      terre.U.detail.value = p(u, .2, .7);
    } else { terre.patch.material.uniforms.alpha.value = 0; terre.U.detail.value = 0; }
    // logo : surgit de la profondeur, flotte, puis la caméra le traverse
    const lk = p(t, 1.09, 1.8), le = E.out4(lk);                 // le logo jaillit sur l'accent de l'intro du morceau (1,19 s)
    { const d = t - 1.3, o = logo.onde;
      if (d >= 0 && d < .9) { o.scale.setScalar(1 + E.out3(d / .9) * 4.5); o.material.opacity = (1 - d / .9) ** 1.4; } else o.material.opacity = 0;
      const im = Math.floor(t * 15), I = d >= 0 && d < .6 ? Math.exp(-3 * d) : 0;
      if (I > 0) logo.eclairs.maj(im * 131 + 5, 6);
      logo.eclairs.material.opacity = I * (M.rng(im * 7 + 1)() > .25 ? 1 : .25); }
    if (!LOGO0) { const c = camera.clone(); poseIntro(2.4, c); c.updateMatrixWorld(); LOGO0 = { p: pointEcran(c, 0, F(.42, .45), F(2.25, 2.9)), f: new THREE.Vector3(0, 0, -1).applyQuaternion(c.quaternion) }; }
    logo.g.position.copy(LOGO0.p).addScaledVector(LOGO0.f, (1 - le) * 6);
    logo.g.quaternion.copy(camera.quaternion);
    logo.g.rotateY((1 - le) * -2.6 + Math.sin(t * .9) * .1 * le); logo.g.rotateX(Math.sin(t * .7 + 1) * .04 * le);
    const sc = F(.36, .4) * (lk > 0 ? mix(.25, 1, le) : 0);
    logo.g.scale.setScalar(sc);
    logo.g.visible = lk > 0;
    logo.reflet.material.uniforms.k.value = mix(-.3, 1.3, p(t, 2.1, 3.1)) + (t > 3.6 ? mix(-.3, 1.3, p(t, 3.9, 4.7)) : 0);
    logo.aura.material.opacity = .22 * le * (1 + .15 * Math.sin(t * 3));
    // soleil
    const lever = E.out3(p(t, .55, 2.3));
    S.copy(S0).lerp(S1, lever).normalize(); terre.U.soleil.value.copy(S); soleil.g.position.copy(S).multiplyScalar(60);
    const vis = visibiliteSoleil(camera);
    soleil.coeur.material.opacity = vis; soleil.halo.material.opacity = (.35 + .65 * vis) * lever;
    soleil.trait.material.opacity = vis * lever * .9;
    // étoiles
    etoiles.m.uniforms.temps.value = t; etoiles.m.uniforms.alpha.value = p(t, 0, .8) * (1 - p(t, 5.6, 6.4));
    terre.U.temps.value = t; terre.U.camPos.value.copy(camera.position);
    // textes
    M.css(bloc, { top: F(.545, .5) * M.H + 'px' });
    txt.forEach((e, i) => {
      M.lettresMontent(e, t, 1.75 + i * .78, .55, .018);
      const k = p(t, 4.55 + i * .06, 4.95 + i * .06);
      e.style.opacity = 1 - k; e.style.filter = k > 0 ? `blur(${k * 12}px)` : '';
    });
    noir = 1 - E.out2(p(t, 0, .7));
    flash = impulsionDouce(t, 1.2, .55) * .5;
    // fondu vers les nuages (couleur nuit bleutée) en fin de chute
    const nuage = p(t, 6.45, 6.9);
    return { bloom: .55 + .5 * impulsionDouce(t, 1.2, .8), rayon: .55, seuil: .8, zoom, zx: .5, zy: .5, flash: flash + E.in2(nuage) * 1.4, flashCol: 0x2a3550, noir, ca: .0008 + zoom * .004, vign: .7 };
  }

  function updateFinal(t) {
    const t0 = tb(40), u = t - t0;
    // remontée : on sort des nuages puis la Terre s'éloigne
    poseFinal(u, camera);
    const zoom = (1 - E.out3(p(u, 0, .9))) * .7;
    terre.patch.material.uniforms.alpha.value = 1 - p(u, .1, .7); terre.U.detail.value = 1 - p(u, 0, .6);
    // logo : claque sur le temps 42
    const tl = tb(41) - t0, lk = p(u, tl - .25, tl + .35), le = E.back(lk);      // le logo claque sur le coup du temps 41
    const fwd = tmp.set(0, 0, -1).applyQuaternion(camera.quaternion);
    const haut = new THREE.Vector3(0, 1, 0).applyQuaternion(camera.quaternion);
    logo.g.position.copy(camera.position).addScaledVector(fwd, F(2.6, 3.2)).addScaledVector(haut, F(.43, .75));
    logo.g.quaternion.copy(camera.quaternion); logo.g.rotateY((1 - E.out3(lk)) * 3.4 + Math.sin(u * .8) * .08);
    logo.g.scale.setScalar(lk > 0 ? F(.3, .36) * mix(2.4, 1, E.out3(lk)) : 0); logo.g.visible = lk > 0;
    logo.reflet.material.uniforms.k.value = mix(-.3, 1.3, p(u, tl + .3, tl + 1.2));
    logo.aura.material.opacity = .25 * clamp(lk * 2) * (1 + .2 * M.impulsion(u, tl, 5) + .25 * M.impulsion(u, tb(45) - t0, 5) + .25 * M.impulsion(u, tb(49) - t0, 5));
    { const d = u - tl, o = logo.onde;                                              // onde de choc du logo
      if (d >= 0 && d < .9) { o.scale.setScalar(1 + E.out3(d / .9) * 4.5); o.material.opacity = (1 - d / .9) ** 1.4; } else o.material.opacity = 0; }
    { let n = 0, I = 0; const im = Math.floor(t * 15);                              // éclairs : salve au coup du logo, puis sur les coups 45 et 49
      const d0 = u - tl; if (d0 >= 0 && d0 < .75) { n = 8; I = Math.exp(-2.6 * d0); }
      for (const k of [45, 49]) { const d = t - tb(k); if (d >= 0 && d < .3) { n = Math.max(n, 4); I = Math.max(I, Math.exp(-6 * d)); } }
      const clignote = M.rng(im * 7 + 3)() > .25 ? 1 : .25;
      if (n) logo.eclairs.maj(im * 131 + 17, n);
      logo.eclairs.material.opacity = n ? I * clignote : 0; }
    const vis = visibiliteSoleil(camera);
    soleil.coeur.material.opacity = vis; soleil.halo.material.opacity = .4 + .6 * vis; soleil.trait.material.opacity = vis * .9;
    etoiles.m.uniforms.temps.value = t; etoiles.m.uniforms.alpha.value = p(u, .3, 1.2);
    terre.U.temps.value = t; terre.U.camPos.value.copy(camera.position);
    dom.voile.style.opacity = p(u, tl, tl + 1);
    M.css(bloc, { top: F(.55, .5) * M.H + 'px' });
    txt.forEach((e, i) => {
      M.lettresMontent(e, u, tb(42.5 + i * .75) - t0, .45, .014);
    });
    M.css(contacts, { top: F(.845, .785) * M.H + 'px' });
    contacts.items.forEach((e, i) => { const q = p(u, tb(44.5 + i * .5) - t0, tb(44.5 + i * .5) - t0 + .4); e.style.opacity = clamp(q * 3); e.style.transform = `translateY(${(1 - E.back(q)) * 40}px) scale(${mix(.7, 1, E.back(q))})`; });
    credit.style.opacity = .35 * p(u, 1, 2);
    const nuage = 1 - p(u, 0, .45);
    return { bloom: .6 + .3 * M.impulsion(u, tl, 7), rayon: .55, seuil: .8, zoom, flash: E.in2(nuage) * 1.4 + M.impulsion(u, tl, 12) * .15, flashCol: u < .5 ? 0x2a3550 : 0xffd27a, ca: .0008 + zoom * .004, vign: .7 };
  }
  function impulsionDouce(t, t0, d) { return t < t0 ? 0 : Math.exp(-(t - t0) / d * 3) * clamp((t - t0) / .06); }

  return { id: mode, t0: intro ? 0 : tb(40), t1: intro ? 6.9 : M.DUREE, scene, camera, dom, init, update: intro ? updateIntro : updateFinal };
}
