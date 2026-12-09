/* SCÈNE TÉLÉPHONE — smartphone haut de gamme modélisé en 3D (titane, verre, bloc photo), écran de messagerie
   animé : le client écrit, BURTOS répond, le client partage sa position (place publique d'Orléans). */
import * as M from '../moteur.js';
const { THREE, V, F, p, mix, E, clamp, CFG, tb } = M;

const T0 = tb(16), T1 = tb(28);
// dimensions (1 unité = 1 cm)
const PW = 7.76, PH = 16.3, PD = .83, PR = 1.28, BORD = .135;
const EW = 1320, EH = Math.round(EW * (PH - 2 * BORD) / (PW - 2 * BORD));     // écran (px)

function forme(w, h, r, n = 4.6, pts = 18) {        // rectangle aux coins « squircle »
  const s = new THREE.Shape(), coin = (cx, cy, a0) => {
    for (let i = 0; i <= pts; i++) { const a = a0 + i / pts * Math.PI / 2, c = Math.cos(a), sn = Math.sin(a);
      const x = cx + r * Math.sign(c) * Math.abs(c) ** (2 / n), y = cy + r * Math.sign(sn) * Math.abs(sn) ** (2 / n);
      if (i === 0 && a0 === 0) s.moveTo(x, y); else s.lineTo(x, y); }
  };
  const x = w / 2 - r, y = h / 2 - r;
  coin(x, y, 0); coin(-x, y, Math.PI / 2); coin(-x, -y, Math.PI); coin(x, -y, Math.PI * 1.5); s.closePath();
  return s;
}
function uvNormalises(g) {
  g.computeBoundingBox(); const b = g.boundingBox, uv = g.attributes.uv, pos = g.attributes.position;
  for (let i = 0; i < uv.count; i++) uv.setXY(i, (pos.getX(i) - b.min.x) / (b.max.x - b.min.x), (pos.getY(i) - b.min.y) / (b.max.y - b.min.y));
  uv.needsUpdate = true; return g;
}

export function creerTelephone() {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(F(26, 34), M.ASP, .5, 500);
  const dom = M.h('div', 'calque', document.getElementById('ui'));
  const tel = new THREE.Group(); scene.add(tel);
  let ecranTex, ctx, logoImg, carteImg, bokeh = [], legendes = [];
  const C = document.createElement('canvas'); C.width = EW; C.height = EH;

  async function init() {
    scene.background = new THREE.Color(0x030305);
    // ---- studio (reflets) ----
    const studio = new THREE.Scene();
    const panneau = (w, h, col, pos, rot) => { const m = new THREE.Mesh(new THREE.PlaneGeometry(w, h), new THREE.MeshBasicMaterial({ color: col, side: THREE.DoubleSide })); m.position.set(...pos); m.rotation.set(...rot); studio.add(m); };
    studio.background = new THREE.Color(0x020203);
    panneau(30, 14, new THREE.Color(3.2, 3.1, 2.9), [0, 14, 4], [Math.PI / 2, 0, 0]);
    panneau(3, 30, new THREE.Color(4.5, 2.9, .5), [-14, 2, 2], [0, Math.PI / 2, 0]);
    panneau(2.2, 30, new THREE.Color(2.4, 2.5, 2.7), [14, 2, -3], [0, -Math.PI / 2, 0]);
    panneau(22, 1.2, new THREE.Color(3, 2, .4), [0, -6, -12], [0, 0, 0]);
    panneau(10, 10, new THREE.Color(.7, .7, .75), [8, 6, 16], [0, Math.PI * .8, 0]);
    const pm = new THREE.PMREMGenerator(M.renderer); scene.environment = pm.fromScene(studio, .02).texture;
    scene.add(new THREE.AmbientLight(0xffffff, .05));
    const cle = new THREE.DirectionalLight(0xfff2dd, 2.0); cle.position.set(-6, 9, 10); scene.add(cle);
    const contre = new THREE.DirectionalLight(0xffb020, 3.0); contre.position.set(9, 3, -8); scene.add(contre);

    // ---- corps ----
    const titane = new THREE.MeshPhysicalMaterial({ color: 0x77736d, metalness: 1, roughness: .24, envMapIntensity: 1.6, anisotropy: .6, clearcoat: .3, clearcoatRoughness: .2 });
    const corps = new THREE.Mesh(new THREE.ExtrudeGeometry(forme(PW - .12, PH - .12, PR - .06), { depth: PD - .12, bevelEnabled: true, bevelThickness: .06, bevelSize: .06, bevelSegments: 8, curveSegments: 24 }), titane);
    corps.geometry.translate(0, 0, -(PD - .12) / 2); tel.add(corps);
    // face avant : verre noir + écran
    const verreNoir = new THREE.MeshPhysicalMaterial({ color: 0x010101, metalness: 0, roughness: .06, clearcoat: 1, clearcoatRoughness: .02 });
    const face = new THREE.Mesh(new THREE.ShapeGeometry(forme(PW - .1, PH - .1, PR - .05), 24), verreNoir); face.position.z = PD / 2 + .004; tel.add(face);
    const texE = new THREE.CanvasTexture(C); texE.colorSpace = THREE.SRGBColorSpace; texE.anisotropy = 8; ecranTex = texE;
    const ecran = new THREE.Mesh(uvNormalises(new THREE.ShapeGeometry(forme(PW - 2 * BORD, PH - 2 * BORD, PR - BORD + .02), 24)), new THREE.MeshBasicMaterial({ map: texE, color: new THREE.Color(1.32, 1.32, 1.32), toneMapped: false }));
    ecran.position.z = PD / 2 + .006; tel.add(ecran);
    const reflet = new THREE.Mesh(new THREE.ShapeGeometry(forme(PW - .1, PH - .1, PR - .05), 24), new THREE.MeshPhysicalMaterial({ color: 0x000000, roughness: .03, metalness: 0, clearcoat: 1, clearcoatRoughness: .01, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, envMapIntensity: .55 }));
    reflet.position.z = PD / 2 + .009; tel.add(reflet);
    // dos : verre givré + plateau photo
    const dosM = new THREE.MeshPhysicalMaterial({ color: 0x24221f, metalness: .1, roughness: .55, clearcoat: .4, clearcoatRoughness: .5 });
    const dos = new THREE.Mesh(new THREE.ShapeGeometry(forme(PW - .1, PH - .1, PR - .05), 24), dosM); dos.position.z = -PD / 2 - .004; dos.rotation.y = Math.PI; tel.add(dos);
    const plateau = new THREE.Mesh(new THREE.ExtrudeGeometry(forme(PW - .5, 3.3, 1.0), { depth: .12, bevelEnabled: true, bevelThickness: .04, bevelSize: .04, bevelSegments: 5 }), titane);
    plateau.position.set(0, PH / 2 - 2.05, -PD / 2 - .17); tel.add(plateau);
    const lentille = (x, y) => {
      const g = new THREE.Group(); g.position.set(x, y, -PD / 2 - .2); g.rotation.x = Math.PI / 2; tel.add(g);
      const bague = new THREE.Mesh(new THREE.CylinderGeometry(.66, .68, .22, 64), titane); bague.position.y = -.11; g.add(bague);
      const noir = new THREE.Mesh(new THREE.CylinderGeometry(.56, .56, .24, 64), new THREE.MeshPhysicalMaterial({ color: 0x020202, roughness: .1, clearcoat: 1 })); noir.position.y = -.12; g.add(noir);
      const verre = new THREE.Mesh(new THREE.SphereGeometry(.42, 48, 24, 0, Math.PI * 2, 0, Math.PI / 2.6), new THREE.MeshPhysicalMaterial({ color: 0x05070c, roughness: .02, metalness: .2, clearcoat: 1, iridescence: 1, iridescenceIOR: 1.9, iridescenceThicknessRange: [220, 520] }));
      verre.position.y = -.38; verre.rotation.x = Math.PI; g.add(verre);
    };
    lentille(-2.35, PH / 2 - 1.25); lentille(-2.35, PH / 2 - 2.85); lentille(-.85, PH / 2 - 2.05);
    const flash = new THREE.Mesh(new THREE.CircleGeometry(.24, 32), new THREE.MeshStandardMaterial({ color: 0xfff0c8, roughness: .3, emissive: 0x332200 })); flash.position.set(1.0, PH / 2 - 1.45, -PD / 2 - .215); flash.rotation.y = Math.PI; tel.add(flash);
    const capteur = new THREE.Mesh(new THREE.CircleGeometry(.2, 32), verreNoir); capteur.position.set(1.0, PH / 2 - 2.65, -PD / 2 - .215); capteur.rotation.y = Math.PI; tel.add(capteur);
    // boutons latéraux
    const bouton = (x, y, h) => { const b = new THREE.Mesh(new THREE.BoxGeometry(.12, h, .32), titane); b.position.set(x, y, 0); tel.add(b); };
    bouton(-PW / 2 - .03, 4.6, .9); bouton(-PW / 2 - .03, 3.0, 1.55); bouton(-PW / 2 - .03, 1.15, 1.55); bouton(PW / 2 + .03, 2.6, 2.3); bouton(PW / 2 + .02, -1.9, 1.5);

    // ---- bokeh de la ville (arrière-plan) ----
    const halo = M.texHalo(128, .9), r = M.rng(13);
    for (let i = 0; i < 70; i++) {
      const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: halo, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, color: new THREE.Color().setHSL(.07 + r() * .06, .85, .45 + r() * .2), opacity: .04 + r() * .12 }));
      const z = -30 - r() * 60; s.position.set((r() - .5) * 120, (r() - .5) * 70, z); const sz = 2 + r() * 6; s.scale.set(sz, sz, 1); s.userData = { ph: r() * 6.28, x: s.position.x, y: s.position.y };
      bokeh.push(s); scene.add(s);
    }
    // ---- images pour l'écran ----
    logoImg = await chargerImg(CFG.marque.logo);
    carteImg = await dessinerCarte();
    // ---- légendes latérales (format horizontal) ----
    if (!V) {
      const l1 = M.ligne(dom, 'COMMANDEZ EN', 'abs m9i ombre'), l2 = M.ligne(dom, '*QUELQUES* *MESSAGES*', 'abs m9i ombre');
      const r1 = M.ligne(dom, 'BURTOS', 'abs m9i ombre'), r2 = M.ligne(dom, "S'OCCUPE *DU* *RESTE*", 'abs m9i ombre');
      [[l1, 300, 58], [l2, 372, 64], [r1, 640, 58], [r2, 712, 64]].forEach(([e, y, fs], i) => { M.css(e, { top: y + 'px', fontSize: fs + 'px', width: '640px', justifyContent: i < 2 ? 'flex-start' : 'flex-end', left: i < 2 ? '90px' : 'auto', right: i < 2 ? 'auto' : '90px' }); legendes.push(e); });
    }
  }
  function chargerImg(src) { return new Promise(ok => { const i = new Image(); i.onload = () => ok(i); i.src = src; }); }

  // carte de la position partagée (style sombre) : rues réelles du centre d'Orléans
  async function dessinerCarte() {
    const d = await fetch('assets/geo/ville.json').then(r => r.json());
    const c = document.createElement('canvas'); c.width = 1040; c.height = 620; const g = c.getContext('2d');
    const S = 1.05, cx = c.width / 2, cy = c.height / 2 + 40, X = x => cx + x * S, Y = y => cy - y * S;
    g.fillStyle = '#1b1e25'; g.fillRect(0, 0, c.width, c.height);
    g.fillStyle = '#1e3550';
    d.eau.forEach(e => { g.beginPath(); for (let i = 0; i < e.length; i += 2) g[i ? 'lineTo' : 'moveTo'](X(e[i]), Y(e[i + 1])); g.closePath(); g.fill(); });
    g.fillStyle = '#23272f';
    d.batiments.forEach(b => { if (Math.abs(b[1]) > 600 || Math.abs(b[2]) > 400) return; g.beginPath(); for (let i = 1; i < b.length; i += 2) g[i > 1 ? 'lineTo' : 'moveTo'](X(b[i]), Y(b[i + 1])); g.closePath(); g.fill(); });
    [5, 4, 3, 2, 1].forEach(imp => {
      g.strokeStyle = imp <= 2 ? '#8a7440' : imp === 3 ? '#5c6170' : '#3d424e'; g.lineWidth = imp <= 2 ? 9 : imp === 3 ? 7 : imp === 4 ? 5 : 3.2; g.lineCap = g.lineJoin = 'round';
      d.rues.forEach(r => { if (r[0] !== imp) return; g.beginPath(); for (let i = 1; i < r.length; i += 2) g[i > 1 ? 'lineTo' : 'moveTo'](X(r[i]), Y(r[i + 1])); g.stroke(); });
    });
    // repère : place du Martroi
    const px = X(0), py = Y(0);
    const gr = g.createRadialGradient(px, py, 0, px, py, 90); gr.addColorStop(0, 'rgba(255,210,26,.45)'); gr.addColorStop(1, 'rgba(255,210,26,0)'); g.fillStyle = gr; g.beginPath(); g.arc(px, py, 90, 0, 7); g.fill();
    g.fillStyle = '#FFD21A'; g.beginPath(); g.moveTo(px, py); g.bezierCurveTo(px - 34, py - 46, px - 34, py - 92, px, py - 92); g.bezierCurveTo(px + 34, py - 92, px + 34, py - 46, px, py); g.fill();
    g.fillStyle = '#111'; g.beginPath(); g.arc(px, py - 62, 13, 0, 7); g.fill();
    return c;
  }

  // ---------- dessin de l'écran de messagerie ----------
  function bulle(g, x, y, w, h, r, coul, queue) {
    g.fillStyle = coul; g.beginPath(); g.moveTo(x + r, y); g.lineTo(x + w - r, y); g.quadraticCurveTo(x + w, y, x + w, y + r);
    g.lineTo(x + w, y + h - (queue === 'd' ? 10 : r)); g.quadraticCurveTo(x + w, y + h, x + w - (queue === 'd' ? 10 : r), y + h);
    g.lineTo(x + (queue === 'g' ? 10 : r), y + h); g.quadraticCurveTo(x, y + h, x, y + h - (queue === 'g' ? 10 : r)); g.lineTo(x, y + r); g.quadraticCurveTo(x, y, x + r, y); g.fill();
  }
  function lignesTexte(g, texte, largeur) {
    const mots = texte.split(' '), lignes = []; let l = '';
    mots.forEach(m => { const essai = l ? l + ' ' + m : m; if (g.measureText(essai).width > largeur && l) { lignes.push(l); l = m; } else l = essai; });
    if (l) lignes.push(l); return lignes;
  }
  const FONT = '600 64px Mont, "Noto Color Emoji", sans-serif', HAUT_L = 84;
  function dessiner(t) {
    const g = ctx || (ctx = C.getContext('2d'));
    const W = EW, H = EH;
    // fond
    const fd = g.createLinearGradient(0, 0, 0, H); fd.addColorStop(0, '#121216'); fd.addColorStop(1, '#09090b'); g.fillStyle = fd; g.fillRect(0, 0, W, H);
    g.globalAlpha = .045; g.fillStyle = '#FFD21A'; for (let y = 420; y < H - 250; y += 64) for (let x = (y / 64 % 2) * 32 + 20; x < W; x += 64) g.fillRect(x, y, 4, 4); g.globalAlpha = 1;
    // barre d'état + îlot
    g.fillStyle = '#fff'; g.font = '700 50px Mont'; g.textBaseline = 'middle'; g.fillText(CFG.contact.heure, 92, 82);
    g.fillStyle = '#000'; bulle(g, W / 2 - 190, 32, 380, 108, 54, '#000');
    for (let i = 0; i < 4; i++) { g.fillStyle = '#fff'; g.fillRect(W - 330 + i * 22, 98 - 12 - i * 9, 14, 12 + i * 9); }
    g.font = '700 40px Mont'; g.fillText('5G', W - 232, 84);
    g.strokeStyle = 'rgba(255,255,255,.55)'; g.lineWidth = 4; g.beginPath(); g.roundRect(W - 160, 64, 84, 40, 12); g.stroke(); g.fillStyle = '#FFD21A'; g.beginPath(); g.roundRect(W - 154, 70, 58, 28, 7); g.fill(); g.fillStyle = 'rgba(255,255,255,.55)'; g.fillRect(W - 72, 76, 6, 16);
    // en-tête
    g.fillStyle = 'rgba(255,255,255,.04)'; g.fillRect(0, 170, W, 210);
    g.fillStyle = '#FFD21A'; g.font = '700 80px Mont'; g.fillText('‹', 56, 270);
    g.save(); g.beginPath(); g.arc(230, 275, 70, 0, 7); g.clip(); g.drawImage(logoImg, 160, 205, 140, 140); g.restore();
    g.strokeStyle = '#FFD21A'; g.lineWidth = 5; g.beginPath(); g.arc(230, 275, 72, 0, 7); g.stroke();
    g.fillStyle = '#fff'; g.font = '900 70px Mont'; g.fillText(CFG.contact.nom, 330, 246);
    g.fillStyle = '#3ddc84'; g.beginPath(); g.arc(344, 312, 11, 0, 7); g.fill();
    g.fillStyle = 'rgba(255,255,255,.66)'; g.font = '600 42px Mont'; g.fillText(CFG.contact.statut, 368, 316);
    g.strokeStyle = '#FFD21A'; g.lineWidth = 6; g.beginPath(); g.arc(W - 120, 272, 34, -.9, 2.5); g.stroke();
    g.fillStyle = 'rgba(255,255,255,.08)'; g.fillRect(0, 380, W, 2);
    // puce de date
    g.font = '700 32px Raj'; g.fillStyle = 'rgba(255,255,255,.08)'; bulle(g, W / 2 - 170, 420, 340, 58, 29, 'rgba(255,255,255,.08)'); g.fillStyle = 'rgba(255,255,255,.6)'; g.textAlign = 'center'; g.fillText("AUJOURD'HUI · 23:46", W / 2, 451); g.textAlign = 'left';
    // messages
    let y = 530;
    const conv = CFG.conversation;
    const apparitions = [tb(18), tb(21), tb(25)];          // messages calés sur les coups de la musique
    const ecritBurtos = t >= tb(19) && t < tb(21);
    conv.forEach((m, i) => {
      const a = apparitions[i]; if (t < a) return;
      const k = E.back(p(t, a, a + .32)), al = clamp(p(t, a, a + .12) * 1.5);
      g.save(); g.globalAlpha = al;
      if (m.position) {
        const w = 900, h = 540 + 180, x = W - 50 - w;
        g.translate(x + w, y + h); g.scale(k, k); g.translate(-(x + w), -(y + h));
        bulle(g, x, y, w, h, 46, '#2b2b33', 'd');
        g.save(); g.beginPath(); g.roundRect(x + 14, y + 14, w - 28, 526, 38); g.clip(); g.drawImage(carteImg, x + 14, y + 14, w - 28, 526); g.restore();
        g.fillStyle = '#fff'; g.font = '800 56px Mont, "Noto Color Emoji"'; g.fillText('📍 ' + m.position.titre, x + 40, y + 610);
        g.fillStyle = 'rgba(255,255,255,.72)'; g.font = '600 48px Mont'; g.fillText(m.position.lieu, x + 40, y + 676);
        posCarte = { x: x + 14, y: y + 14, w: w - 28, h: 526 };
        y += h + 40;
      } else {
        g.font = FONT; const larg = W * .78, lignes = lignesTexte(g, m.texte, larg - 96);
        const tw = Math.max(...lignes.map(l => g.measureText(l).width)) + 96, th = lignes.length * HAUT_L + 64;
        const client = m.de === 'client', x = client ? W - 60 - tw : 60;
        g.translate(client ? x + tw : x, y + th); g.scale(k, k); g.translate(-(client ? x + tw : x), -(y + th));
        bulle(g, x, y, tw, th, 52, client ? '#30303a' : '#FFD21A', client ? 'd' : 'g');
        g.fillStyle = client ? '#fff' : '#121212'; lignes.forEach((l, j) => g.fillText(l, x + 48, y + 32 + HAUT_L / 2 + j * HAUT_L + 2));
        y += th + 18;
        g.font = '600 36px Mont'; g.fillStyle = 'rgba(255,255,255,.45)'; g.textAlign = client ? 'right' : 'left';
        g.fillText(client ? (t > a + .5 ? '23:47 · Vu ✓✓' : '23:47 ✓') : '23:47', client ? W - 70 : 70, y + 14); g.textAlign = 'left';
        y += 64;
      }
      g.restore();
    });
    if (ecritBurtos) {                                 // BURTOS écrit…
      g.globalAlpha = clamp(p(t, tb(19), tb(19) + .1)); bulle(g, 60, y, 240, 120, 58, '#FFD21A', 'g');
      for (let i = 0; i < 3; i++) { g.fillStyle = '#121212'; g.beginPath(); g.arc(122 + i * 58, y + 60 - Math.max(0, Math.sin(t * 13 - i * .9)) * 14, 14, 0, 7); g.fill(); }
      g.globalAlpha = 1;
    }
    // barre de saisie
    const yb = H - 190; g.fillStyle = 'rgba(255,255,255,.06)'; g.fillRect(0, yb - 30, W, 220);
    bulle(g, 50, yb, W - 230, 112, 56, '#1f1f25');
    let saisie = '';
    const tape = conv[0].texte, ta = tb(17), tz = tb(18) - .08;
    if (t >= ta && t < tb(18)) saisie = [...tape].slice(0, Math.ceil([...tape].length * p(t, ta, tz))).join('');
    g.font = '600 52px Mont, "Noto Color Emoji"';
    if (saisie) { g.fillStyle = '#fff'; const vis = saisie.length > 24 ? '…' + saisie.slice(-24) : saisie; g.fillText(vis, 100, yb + 58); if ((t * 2.5 | 0) % 2 === 0) { g.fillStyle = '#FFD21A'; g.fillRect(100 + g.measureText(vis).width + 6, yb + 30, 5, 56); } }
    else { g.fillStyle = 'rgba(255,255,255,.38)'; g.fillText('Message…', 100, yb + 58); }
    const pulse = M.impulsion(t, tb(18), 8) + M.impulsion(t, tb(25), 8);
    g.fillStyle = '#FFD21A'; g.beginPath(); g.arc(W - 110, yb + 56, 56 * (1 + pulse * .25), 0, 7); g.fill();
    g.fillStyle = '#111'; g.beginPath(); g.moveTo(W - 132, yb + 32); g.lineTo(W - 80, yb + 56); g.lineTo(W - 132, yb + 80); g.lineTo(W - 122, yb + 56); g.closePath(); g.fill();
    ecranTex.needsUpdate = true;
  }
  let posCarte = null;

  // ---------- animation ----------
  function update(t) {
    dessiner(t);
    const u = t - T0;
    // entrée : le téléphone monte en tournant (dos visible), ralenti, puis se pose face caméra
    const k = E.out4(p(t, T0, tb(17)));                    // le téléphone se pose sur le coup du temps 17
    const ry = mix(Math.PI * 1.15, 0, E.io3(p(t, T0, tb(17)))) + Math.sin(u * .9) * .07 * k;
    tel.rotation.set(mix(.5, -.04, k) + Math.sin(u * .7) * .03, ry, mix(-.35, .02, k) + Math.sin(u * .6) * .015);
    tel.position.set(0, mix(-24, 0, k), 0);
    // caméra : plan d'ensemble à l'entrée, puis gros plan qui suit les messages, puis plongée dans la carte
    tel.updateMatrixWorld();
    const fin = E.in3(p(t, tb(26), T1));
    const yl = mix(mix(mix(F(3.2, 2.2), F(1.2, .8), E.io2(p(t, tb(20.4), tb(21.4)))), F(-2.2, -1.6), E.io2(p(t, tb(24.4), tb(25.4)))), 0, 0);
    const proche = E.io3(p(t, tb(17.4), tb(18.4)));
    const dist = mix(F(41, 37), F(24, 27), proche);
    const cible = tel.localToWorld(new THREE.Vector3(0, mix(0, yl, proche), PD / 2));
    let cx = cible.x, cy = cible.y, cz = cible.z + dist;
    if (posCarte && fin > 0) {
      const mx = (posCarte.x + posCarte.w / 2) / EW - .5, my = .5 - (posCarte.y + posCarte.h / 2) / EH;
      const pc = tel.localToWorld(new THREE.Vector3(mx * (PW - 2 * BORD), my * (PH - 2 * BORD), PD / 2));
      cx = mix(cx, pc.x, fin); cy = mix(cy, pc.y, fin); cz = mix(cz, pc.z + 1.1, fin);
      camera.position.set(cx, cy, cz); camera.lookAt(mix(cible.x, pc.x, fin), mix(cible.y, pc.y, fin), pc.z);
    } else { camera.position.set(cx, cy, cz); camera.lookAt(cible); }
    bokeh.forEach((s, i) => { s.position.x = s.userData.x + Math.sin(t * .3 + s.userData.ph) * 2 - u * 1.2; s.position.y = s.userData.y + Math.cos(t * .25 + s.userData.ph) * 1.5; });
    legendes.forEach((e, i) => { const a = i < 2 ? tb(18) : tb(21), kk = p(t, a + i % 2 * .12, a + i % 2 * .12 + .45); M.lettresMontent(e, t, a + i % 2 * .12, .4, .018); e.style.opacity = 1 - p(t, tb(26), tb(26.8)); });
    const entree = 1 - p(t, T0, T0 + .22);
    return { bloom: .35, rayon: .4, seuil: .95, flash: E.in2(entree) * .55 + E.in3(p(t, tb(27.2), T1)) * 1.1, flashCol: 0xffc640, zoom: fin * .35 + E.in2(entree) * .3, ca: .0007, vign: .75 };
  }
  return { id: 'telephone', t0: T0, t1: T1, scene, camera, dom, init, update };
}
