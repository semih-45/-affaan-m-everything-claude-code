/* SCÈNE TÉLÉPHONE — smartphone haut de gamme modélisé en 3D (titane, verre, bloc photo), écran iMessage (mode sombre)
   animé : le client écrit, BURTOS répond, le client partage sa position (place publique d'Orléans). */
import * as M from '../moteur.js';
const { THREE, V, F, p, mix, E, clamp, CFG, tb } = M;

const T0 = tb(16), T1 = tb(28);
// déroulé : le téléphone arrive de dos (gravure lisible), se retourne et se pose sur le temps 18 ; le client tape
// son message et l'envoie sur le temps 19 ; BURTOS écrit… puis répond sur le temps 21 ; position partagée sur le temps 25
const RETOURNE = tb(17.3), POSE = tb(18), ENVOI = tb(19), ECRIT = tb(19.5), REPONSE = tb(21), POSITION = tb(25);
// gravure laser au dos (cm) : texte, hauteur de son centre, zone gravée (largeur, hauteur), hauteur des capitales
const GRAVURE = { texte: 'C’est pas de l’IA hehehe', y: -1.2, l: 6.8, h: 1.2, cap: .36, pxcm: 240 };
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
// Textures de la gravure : couleur (verre dépoli, plus clair), rugosité (G) et vernis (R : le laser enlève la couche
// brillante), relief (normales des bords du creux). Elles ne couvrent que la zone gravée : en ClampToEdge, leur bord
// (dos intact) s'étend à tout le dos. Les UV de ShapeGeometry sont les coordonnées en cm.
async function gravure() {
  const G = GRAVURE, w = Math.round(G.l * G.pxcm), h = Math.round(G.h * G.pxcm);
  const toile = () => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };
  let taille = Math.round(G.cap / .727 * G.pxcm);                              // capitales d'Inter : 0,727 em
  await document.fonts.load(`500 ${taille}px Inter`);
  const m = toile(), gm = m.getContext('2d', { willReadFrequently: true });
  gm.fillStyle = '#000'; gm.fillRect(0, 0, w, h);
  gm.letterSpacing = '3px'; gm.textAlign = 'center'; gm.fillStyle = '#fff'; gm.font = `500 ${taille}px Inter`;
  const lt = gm.measureText(G.texte).width, lmax = w - .4 * G.pxcm;            // le texte tient dans la zone (2 mm de marge)
  if (lt > lmax) { taille = Math.floor(taille * lmax / lt); gm.font = `500 ${taille}px Inter`; }
  gm.fillText(G.texte, w / 2, (h + taille * .727) / 2);
  const b = toile(), gb = b.getContext('2d', { willReadFrequently: true }); gb.filter = 'blur(2.5px)'; gb.drawImage(m, 0, 0);
  const A = gm.getImageData(0, 0, w, h).data, Hd = gb.getImageData(0, 0, w, h).data;
  const iC = new ImageData(w, h), iR = new ImageData(w, h), iN = new ImageData(w, h);
  const fond = [36, 34, 31], grave = [118, 113, 106], prof = 3.5;
  const hh = (x, y) => Hd[(Math.min(h - 1, Math.max(0, y)) * w + Math.min(w - 1, Math.max(0, x))) * 4] / 255;
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const i = (y * w + x) * 4, a = A[i] / 255;
    for (let c = 0; c < 3; c++) iC.data[i + c] = Math.round(fond[c] + (grave[c] - fond[c]) * a);
    iR.data[i] = Math.round(255 * (1 - a)); iR.data[i + 1] = Math.round(255 * (.55 + .37 * a));
    // creux de profondeur prof·hh : n = (-dH/du, -dH/dv, 1) avec H = -prof·hh, v vers le haut (y de la toile vers le bas)
    const nx = (hh(x + 1, y) - hh(x - 1, y)) / 2 * prof, ny = -(hh(x, y + 1) - hh(x, y - 1)) / 2 * prof, l = Math.hypot(nx, ny, 1);
    iN.data[i] = Math.round((nx / l * .5 + .5) * 255); iN.data[i + 1] = Math.round((ny / l * .5 + .5) * 255); iN.data[i + 2] = Math.round((1 / l * .5 + .5) * 255);
    iC.data[i + 3] = iR.data[i + 3] = iN.data[i + 3] = 255;
  }
  const tex = (img, srgb) => {
    const c = toile(); c.getContext('2d').putImageData(img, 0, 0);
    const t = new THREE.CanvasTexture(c); if (srgb) t.colorSpace = THREE.SRGBColorSpace;
    t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.anisotropy = 8;
    t.repeat.set(1 / G.l, 1 / G.h); t.offset.set(.5, -(G.y - G.h / 2) / G.h);
    return t;
  };
  return { couleur: tex(iC, true), rugVernis: tex(iR), relief: tex(iN) };
}

export function creerTelephone() {
  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(F(26, 34), M.ASP, .5, 500);
  const dom = M.h('div', 'calque', document.getElementById('ui'));
  const tel = new THREE.Group(); scene.add(tel);
  let ecranTex, ctx, logoImg, avatar, carteImg, bokeh = [], legendes = [];
  // lumière de présentation du dos : un reflet doux glisse sur le verre (et la gravure) pendant que le téléphone tourne
  const lumDos = new THREE.PointLight(0xfff1e0, 0, 0, 2); scene.add(lumDos);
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
    // dos : verre givré gravé au laser + plateau photo
    const gr = await gravure();
    const dosM = new THREE.MeshPhysicalMaterial({ color: 0xffffff, map: gr.couleur, metalness: .1, roughness: 1, roughnessMap: gr.rugVernis, clearcoat: .4, clearcoatMap: gr.rugVernis, clearcoatRoughness: .5, normalMap: gr.relief });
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
    avatar = document.createElement('canvas'); avatar.width = avatar.height = 368;           // logo réduit pour l'avatar du contact
    { const ga = avatar.getContext('2d'); ga.imageSmoothingQuality = 'high'; ga.drawImage(logoImg, 0, 0, 368, 368); }
    carteImg = await dessinerCarte();
    // ---- légendes latérales (format horizontal) ----
    if (!V) {
      const l1 = M.ligne(dom, 'COMMANDEZ EN', 'abs m9i ombre'), l2 = M.ligne(dom, '*QUELQUES* *MESSAGES*', 'abs m9i ombre');
      const r1 = M.ligne(dom, 'BURTOS', 'abs m9i ombre'), r2 = M.ligne(dom, "S'OCCUPE *DU* *RESTE*", 'abs m9i ombre');
      [[l1, 300, 58], [l2, 372, 64], [r1, 640, 58], [r2, 712, 64]].forEach(([e, y, fs], i) => { M.css(e, { top: y + 'px', fontSize: fs + 'px', width: '640px', justifyContent: i < 2 ? 'flex-start' : 'flex-end', left: i < 2 ? '90px' : 'auto', right: i < 2 ? 'auto' : '90px' }); legendes.push(e); });
    }
  }
  function chargerImg(src) { return new Promise(ok => { const i = new Image(); i.onload = () => ok(i); i.src = src; }); }

  // carte de la position partagée (style Plans, mode sombre) : rues réelles du centre d'Orléans
  async function dessinerCarte() {
    const d = await fetch('assets/geo/ville.json').then(r => r.json());
    const c = document.createElement('canvas'); c.width = 1040; c.height = 620; const g = c.getContext('2d');
    const S = 1.05, cx = c.width / 2, cy = c.height / 2 + 40, X = x => cx + x * S, Y = y => cy - y * S;
    g.fillStyle = 'rgb(51,52,55)'; g.fillRect(0, 0, c.width, c.height);          // teintes compensées (voir couleurs iOS plus bas)
    g.fillStyle = 'rgb(46,56,72)';
    d.eau.forEach(e => { g.beginPath(); for (let i = 0; i < e.length; i += 2) g[i ? 'lineTo' : 'moveTo'](X(e[i]), Y(e[i + 1])); g.closePath(); g.fill(); });
    g.fillStyle = 'rgb(57,58,62)';
    d.batiments.forEach(b => { if (Math.abs(b[1]) > 600 || Math.abs(b[2]) > 400) return; g.beginPath(); for (let i = 1; i < b.length; i += 2) g[i > 1 ? 'lineTo' : 'moveTo'](X(b[i]), Y(b[i + 1])); g.closePath(); g.fill(); });
    [5, 4, 3, 2, 1].forEach(imp => {
      g.strokeStyle = imp <= 2 ? 'rgb(104,92,66)' : imp === 3 ? 'rgb(78,79,84)' : 'rgb(66,67,71)'; g.lineWidth = imp <= 2 ? 9 : imp === 3 ? 7 : imp === 4 ? 5 : 3.2; g.lineCap = g.lineJoin = 'round';
      d.rues.forEach(r => { if (r[0] !== imp) return; g.beginPath(); for (let i = 1; i < r.length; i += 2) g[i > 1 ? 'lineTo' : 'moveTo'](X(r[i]), Y(r[i + 1])); g.stroke(); });
    });
    // épingle rouge façon Plans sur la place du Martroi
    const px = X(0), py = Y(0);
    g.fillStyle = 'rgba(0,0,0,.4)'; g.beginPath(); g.ellipse(px, py + 2, 17, 6, 0, 0, 7); g.fill();
    g.beginPath(); g.moveTo(px, py);
    g.bezierCurveTo(px - 10, py - 20, px - 34, py - 38, px - 34, py - 64); g.arc(px, py - 64, 34, Math.PI, 0);
    g.bezierCurveTo(px + 34, py - 38, px + 10, py - 20, px, py); g.closePath();
    g.fillStyle = '#FF3B30'; g.fill(); g.strokeStyle = '#fff'; g.lineWidth = 5; g.lineJoin = 'round'; g.stroke();
    g.fillStyle = '#fff'; g.beginPath(); g.arc(px, py - 64, 12, 0, 7); g.fill();
    return c;
  }

  // ---------- écran de messagerie au style iMessage (mode sombre) ----------
  // tailles relevées sur une capture d'iPhone : l'écran fait 1320 px de large (@3x), comme un vrai écran
  const POL = (poids, taille) => `${poids} ${taille}px Inter, "Noto Color Emoji", sans-serif`;
  const TXT = POL(400, 50), LH = 60, PADX = 44, RB = 58, MARGE = 48, BMAX = 900, ECART = 31;
  // couleurs iOS pré-compensées : l'étalonnage final (contraste, ACES) écrase les gris sombres et sature les bleus ;
  // ces valeurs (mesurées sur une mire rendue en 3D) redonnent à l'image les teintes d'un vrai écran d'iPhone
  // (#262628 des bulles grises, #8D8D92 des petits textes, bleu iMessage #5398F7 → #4190F7)
  const GRIS = 'rgb(53,53,54)', GRIS_TXT = 'rgb(104,104,108)', GRIS_PH = 'rgb(82,82,83)', BLEU = 'rgb(72,108,255)';
  const VERRE = 'rgb(53,53,54)', CHAMP = 'rgb(50,50,51)';
  // queue des bulles : de (62,0) à (0,-62), relatif au coin bas-gauche de la bulle
  const QUEUE = [[52, 8, 40, 18, 29, 20.5], [25, 21.5, 23.5, 18, 26, 15], [31, 6, 33, -4, 28, -9], [18, -17, 0, -35, 0, -62]];
  const ios = s => s.replace(/'/g, '’').replace(/ ([!?;:])/g, '\u202F$1');     // apostrophe typographique, espace fine insécable
  function cheminBulle(g, x, y, w, h, cote) {          // cote : 'g' message reçu (queue à gauche), 'd' message envoyé
    const r = Math.min(RB, h / 2), b = y + h, X = x + w;
    g.beginPath(); g.moveTo(x + r, y); g.lineTo(X - r, y); g.arcTo(X, y, X, y + r, r);
    if (cote === 'd') {
      g.lineTo(X, b - 62);
      for (let i = QUEUE.length - 1; i >= 0; i--) {     // la même queue, en miroir et parcourue à l'envers
        const c = QUEUE[i], fin = i > 0 ? QUEUE[i - 1].slice(4) : [62, 0];
        g.bezierCurveTo(X - c[2], b + c[3], X - c[0], b + c[1], X - fin[0], b + fin[1]);
      }
    } else { g.lineTo(X, b - r); g.arcTo(X, b, X - r, b, r); }
    if (cote === 'g') { g.lineTo(x + 62, b); QUEUE.forEach(c => g.bezierCurveTo(x + c[0], b + c[1], x + c[2], b + c[3], x + c[4], b + c[5])); }
    else { g.lineTo(x + r, b); g.arcTo(x, b, x, b - r, r); }
    g.lineTo(x, y + r); g.arcTo(x, y, x + r, y, r); g.closePath();
  }
  function verre(g, x, y, w, h, r, fond) {            // bouton « verre » d'iOS : fond sombre et liseré lumineux
    g.fillStyle = fond || VERRE; g.beginPath(); g.roundRect(x, y, w, h, r); g.fill();
    const l = g.createLinearGradient(0, y, 0, y + h);
    l.addColorStop(0, 'rgba(255,255,255,.30)'); l.addColorStop(.3, 'rgba(255,255,255,.07)'); l.addColorStop(.72, 'rgba(255,255,255,.04)'); l.addColorStop(1, 'rgba(255,255,255,.20)');
    g.strokeStyle = l; g.lineWidth = 2.6; g.beginPath(); g.roundRect(x + 1.3, y + 1.3, w - 2.6, h - 2.6, r - 1.3); g.stroke();
  }
  function lignesTexte(g, texte, largeur) {
    const mots = texte.split(' '), lignes = []; let l = '';
    mots.forEach(m => { const essai = l ? l + ' ' + m : m; if (g.measureText(essai).width > largeur && l) { lignes.push(l); l = m; } else l = essai; });
    if (l) lignes.push(l); return lignes;
  }
  let degradeBleu, ligneTapee = null;
  function dessiner(t) {
    const g = ctx || (ctx = C.getContext('2d'));
    const W = EW, H = EH;
    if (!degradeBleu) { degradeBleu = g.createLinearGradient(0, 0, 0, H); degradeBleu.addColorStop(0, 'rgb(76,113,255)'); degradeBleu.addColorStop(1, 'rgb(68,105,255)'); }
    g.globalAlpha = 1; g.textBaseline = 'alphabetic'; g.textAlign = 'left'; g.lineCap = g.lineJoin = 'round';
    g.fillStyle = '#000'; g.fillRect(0, 0, W, H);

    // ---- barre d'état ----
    g.fillStyle = '#fff'; g.font = POL(600, 54); g.textAlign = 'center'; g.fillText(CFG.contact.heure, 268, 116); g.textAlign = 'left';
    [19, 26, 33, 40].forEach((hb, i) => { g.beginPath(); g.roundRect(W - 375 + i * 17, 119 - hb, 10.5, hb, 5); g.fill(); });
    const wx = W - 260, wy = 117, ang = -Math.PI / 2;
    g.beginPath(); g.moveTo(wx, wy); g.arc(wx, wy, 14, ang - .7, ang + .7); g.closePath(); g.fill();
    g.strokeStyle = '#fff'; g.lineWidth = 3; g.stroke(); g.lineWidth = 8;
    [23, 36].forEach(rr => { g.beginPath(); g.arc(wx, wy, rr, ang - .68, ang + .68); g.stroke(); });
    const bx = W - 207;
    g.fillStyle = 'rgba(255,255,255,.38)'; g.beginPath(); g.roundRect(bx, 76, 79, 41, 12.5); g.fill();
    g.save(); g.clip(); g.fillStyle = '#fff'; g.fillRect(bx, 76, 79 * .86, 41); g.restore();
    g.fillStyle = 'rgba(255,255,255,.4)'; g.beginPath(); g.ellipse(bx + 81, 96.5, 5.5, 7.5, 0, -Math.PI / 2, Math.PI / 2); g.fill();

    // ---- en-tête : retour, avatar BURTOS, nom, appel vidéo ----
    verre(g, 48, 187, 237, 129, 64.5);
    g.strokeStyle = '#fff'; g.lineWidth = 7; g.beginPath(); g.moveTo(117, 226); g.lineTo(90, 252); g.lineTo(117, 278); g.stroke();
    g.fillStyle = '#fff'; g.beginPath(); g.roundRect(151, 224, 82, 56, 28); g.fill();
    g.fillStyle = '#000'; g.font = POL(600, 38); g.textAlign = 'center'; g.fillText('12', 192, 266); g.textAlign = 'left';
    const ax = W / 2, ay = 276;
    g.save(); g.beginPath(); g.arc(ax, ay, 90, 0, 7); g.clip(); g.drawImage(avatar, ax - 92, ay - 92, 184, 184); g.restore();
    g.font = POL(700, 50); const nom = CFG.contact.nom, pw = g.measureText(nom).width + 100, pl = ax - pw / 2;
    verre(g, pl, 352, pw, 88, 44);
    g.fillStyle = '#fff'; g.fillText(nom, pl + 41, 414);
    g.strokeStyle = GRIS_TXT; g.lineWidth = 4.5; const chx = pl + pw - 38;
    g.beginPath(); g.moveTo(chx - 5, 384); g.lineTo(chx + 4, 396); g.lineTo(chx - 5, 408); g.stroke();
    const vx = W - 113, vy = 252;
    verre(g, vx - 64, vy - 64, 128, 128, 64);
    g.strokeStyle = '#fff'; g.lineWidth = 5;
    g.beginPath(); g.roundRect(vx - 38, vy - 23, 56, 46, 10); g.stroke();
    g.beginPath(); g.moveTo(vx + 21, vy - 10); g.lineTo(vx + 38, vy - 19); g.lineTo(vx + 38, vy + 19); g.lineTo(vx + 21, vy + 10); g.closePath(); g.stroke();

    // ---- conversation ----
    g.fillStyle = GRIS_TXT; g.font = POL(500, 34); g.textAlign = 'center';
    g.fillText('iMessage', W / 2, 500); g.fillText('Aujourd’hui 23:46', W / 2, 544); g.textAlign = 'left';
    let y = 576;
    const conv = CFG.conversation;
    const apparitions = [ENVOI, REPONSE, POSITION];        // messages calés sur les coups de la musique
    conv.forEach((m, i) => {
      const a = apparitions[i]; if (t < a) return;
      const client = m.de === 'client', suivant = apparitions[i + 1];
      const k = E.back(p(t, a, a + .32)), al = clamp(p(t, a, a + .12) * 1.5), glisse = client ? (1 - E.out3(p(t, a, a + .3))) * 90 : 0;
      let w, h, lignes;
      if (m.position) { w = 860; h = 512 + 158; }
      else { g.font = TXT; lignes = lignesTexte(g, ios(m.texte), BMAX - 2 * PADX); w = Math.max(...lignes.map(l => g.measureText(l).width)) + 2 * PADX; h = 120 + (lignes.length - 1) * LH; }
      const x = client ? W - MARGE - w : MARGE, px = client ? x + w : x, py = y + h;
      g.save(); g.globalAlpha = al; g.translate(px, py + glisse); g.scale(k, k); g.translate(-px, -py);
      if (m.position) {                                    // position partagée : aperçu Plans + légende
        cheminBulle(g, x, y, w, h, 'd'); g.fillStyle = GRIS; g.fill();
        g.save(); g.clip(); g.drawImage(carteImg, x, y, w, 512); g.restore();
        g.fillStyle = 'rgba(255,255,255,.07)'; g.fillRect(x, y + 512, w, 2);
        g.fillStyle = '#fff'; g.font = POL(600, 44); g.fillText(m.position.titre, x + PADX, y + 512 + 68);
        g.fillStyle = GRIS_TXT; g.font = POL(400, 38); g.fillText(m.position.lieu, x + PADX, y + 512 + 119);
        posCarte = { x, y, w, h: 512 };
      } else {
        cheminBulle(g, x, y, w, h, client ? 'd' : 'g'); g.fillStyle = client ? degradeBleu : GRIS; g.fill();
        g.fillStyle = '#fff'; g.font = TXT; lignes.forEach((l, j) => g.fillText(l, x + PADX, y + 79 + j * LH));
      }
      g.restore();
      y += h;
      if (client) {                                        // « Distribué » sous le dernier message envoyé
        const v = E.io2(p(t, a + .18, a + .4)) * (suivant ? 1 - E.io2(p(t, suivant, suivant + .25)) : 1);
        if (v > 0) { g.globalAlpha = v; g.fillStyle = GRIS_TXT; g.font = POL(600, 34); g.textAlign = 'right'; g.fillText('Distribué', W - MARGE - 62, y + 49); g.textAlign = 'left'; g.globalAlpha = 1; }
        y += 52 * v;
      }
      y += ECART;
    });
    if (t >= ECRIT && t < REPONSE) {                       // BURTOS est en train d'écrire…
      const a = ECRIT, x = MARGE + 6, w = 165, h = 112;
      const k = E.back(p(t, a, a + .3)), al = clamp(p(t, a, a + .1) * 1.5);
      g.save(); g.globalAlpha = al; g.translate(MARGE, y + h); g.scale(k, k); g.translate(-MARGE, -(y + h));
      g.fillStyle = GRIS;
      g.beginPath(); g.arc(MARGE + 2, y + h + 17, 8.5, 0, 7); g.fill();
      g.beginPath(); g.arc(MARGE + 17, y + h - 3, 17, 0, 7); g.fill();
      g.beginPath(); g.roundRect(x, y, w, h, h / 2); g.fill();
      for (let i = 0; i < 3; i++) {
        const v = .5 + .5 * Math.sin((t - a) * 7.5 - i * 1.05);
        g.fillStyle = `rgba(122,122,126,${.3 + .7 * v})`; g.beginPath(); g.arc(x + w / 2 + (i - 1) * 35, y + h / 2, 12.5, 0, 7); g.fill();
      }
      g.restore();
    }

    // ---- barre de saisie : bouton +, champ « iMessage » ----
    const yb = H - 145, x0 = 240, x1 = W - 84, largSaisie = x1 - x0 - 52 - 112;
    const tape = [...ios(conv[0].texte)], ta = POSE, tz = ENVOI - .08, n = tape.length;
    const saisie = t >= ta && t < ENVOI ? tape.slice(0, Math.ceil(n * p(t, ta, tz))).join('') : '';
    g.font = TXT;
    if (ligneTapee === null) {                              // instant où le texte tapé passe à la ligne
      ligneTapee = Infinity;
      for (let c = 1; c <= n; c++) if (lignesTexte(g, tape.slice(0, c).join(''), largSaisie).length > 1) { ligneTapee = ta + (c - 1) / n * (tz - ta); break; }
    }
    const grand = t < ENVOI ? E.out3(p(t, ligneTapee, ligneTapee + .12)) : 1 - E.out3(p(t, ENVOI, ENVOI + .15));
    const hf = 120 + LH * grand, fb = yb + 60, ft = fb - hf;
    const appui = Math.sin(Math.PI * p(t, tb(24.3), tb(24.3) + .3)), cp = Math.round(50 + 40 * appui);
    g.save(); g.translate(144, yb); g.scale(1 - .1 * appui, 1 - .1 * appui);
    verre(g, -60, -60, 120, 120, 60, `rgba(${cp},${cp},${cp + 2},.98)`);
    g.strokeStyle = '#fff'; g.lineWidth = 5.5; g.beginPath(); g.moveTo(-22, 0); g.lineTo(22, 0); g.moveTo(0, -22); g.lineTo(0, 22); g.stroke();
    g.restore();
    verre(g, x0, ft, x1 - x0, hf, 60, CHAMP);
    if (saisie) {
      const lg = lignesTexte(g, saisie, largSaisie);
      g.fillStyle = '#fff'; lg.forEach((l, j) => g.fillText(l, x0 + 52, ft + 77 + j * LH));
      g.fillStyle = BLEU; g.fillRect(x0 + 52 + g.measureText(lg[lg.length - 1]).width + 5, ft + 31 + (lg.length - 1) * LH, 5, 60);
      const ap = 1 - .14 * Math.sin(Math.PI * p(t, ENVOI - .16, ENVOI));
      g.save(); g.translate(x1 - 52, fb - 60); g.scale(ap, ap);
      g.fillStyle = BLEU; g.beginPath(); g.arc(0, 0, 40, 0, 7); g.fill();
      g.strokeStyle = '#fff'; g.lineWidth = 6.5; g.beginPath(); g.moveTo(0, 19); g.lineTo(0, -19); g.moveTo(-16, -3); g.lineTo(0, -19); g.lineTo(16, -3); g.stroke();
      g.restore();
    } else {
      g.fillStyle = GRIS_PH; g.fillText('iMessage', x0 + 52, yb + 17);
      g.strokeStyle = 'rgb(90,90,93)'; g.lineWidth = 5.5;
      [13, 27, 41, 27, 13].forEach((hb, i) => { const xx = x1 - 64 + (i - 2) * 12; g.beginPath(); g.moveTo(xx, yb - hb / 2); g.lineTo(xx, yb + hb / 2); g.stroke(); });
    }
    g.fillStyle = 'rgba(255,255,255,.7)'; g.beginPath(); g.roundRect(W / 2 - 200, H - 37, 400, 15, 7.5); g.fill();   // barre d'accueil
    ecranTex.needsUpdate = true;
  }
  let posCarte = null;

  // ---------- animation ----------
  function update(t) {
    dessiner(t);
    const u = t - T0;
    // entrée : le téléphone monte en montrant son dos (presque de face : la gravure se lit), puis se retourne
    // et se pose face caméra sur le coup du temps 18
    const dosV = E.out3(p(t, T0, RETOURNE)), k = E.io3(p(t, RETOURNE, POSE));
    const ry = mix(mix(Math.PI * 1.12, Math.PI * .985, dosV), 0, k) + Math.sin(u * .9) * .07 * k;
    tel.rotation.set(mix(mix(.42, .12, dosV), -.04, k) + Math.sin(u * .7) * .03, ry, mix(mix(-.3, -.06, dosV), .02, k) + Math.sin(u * .6) * .015);
    tel.position.set(0, mix(-24, 0, E.out3(p(t, T0, POSE))), 0);
    lumDos.position.set(7, tel.position.y + 6, 13); lumDos.intensity = 420 * (1 - E.io2(clamp(k / .4)));   // éteinte avant que l'écran ne passe face caméra
    // caméra : plan d'ensemble à l'entrée, puis gros plan qui suit les messages, puis plongée dans la carte
    tel.updateMatrixWorld();
    const fin = E.in3(p(t, tb(26), T1));
    const yl = mix(mix(mix(F(3.2, 2.2), F(1.2, .8), E.io2(p(t, tb(20.4), tb(21.4)))), F(-2.2, -1.6), E.io2(p(t, tb(24.4), tb(25.4)))), 0, 0);
    const proche = E.io3(p(t, tb(18.4), tb(19.4)));
    // léger travelling avant sur le dos gravé, rendu pendant le retournement (cadrage d'origine une fois posé)
    const avance = F(3, 3) * (E.io2(p(t, T0, RETOURNE)) - E.io2(p(t, RETOURNE, POSE)));
    const dist = mix(F(41, 37) - avance, F(24, 27), proche);
    const cible = tel.localToWorld(new THREE.Vector3(0, mix(0, yl, proche), PD / 2));
    let cx = cible.x, cy = cible.y, cz = cible.z + dist;
    if (posCarte && fin > 0) {
      const mx = (posCarte.x + posCarte.w / 2) / EW - .5, my = .5 - (posCarte.y + posCarte.h / 2) / EH;
      const pc = tel.localToWorld(new THREE.Vector3(mx * (PW - 2 * BORD), my * (PH - 2 * BORD), PD / 2));
      cx = mix(cx, pc.x, fin); cy = mix(cy, pc.y, fin); cz = mix(cz, pc.z + 1.1, fin);
      camera.position.set(cx, cy, cz); camera.lookAt(mix(cible.x, pc.x, fin), mix(cible.y, pc.y, fin), pc.z);
    } else { camera.position.set(cx, cy, cz); camera.lookAt(cible); }
    bokeh.forEach((s, i) => { s.position.x = s.userData.x + Math.sin(t * .3 + s.userData.ph) * 2 - u * 1.2; s.position.y = s.userData.y + Math.cos(t * .25 + s.userData.ph) * 1.5; });
    legendes.forEach((e, i) => { const a = i < 2 ? ENVOI : REPONSE, kk = p(t, a + i % 2 * .12, a + i % 2 * .12 + .45); M.lettresMontent(e, t, a + i % 2 * .12, .4, .018); e.style.opacity = 1 - p(t, tb(26), tb(26.8)); });
    const entree = 1 - p(t, T0, T0 + .22);
    return { bloom: .35, rayon: .4, seuil: .95, flash: E.in2(entree) * .55 + E.in3(p(t, tb(27.2), T1)) * 1.1, flashCol: 0xffc640, zoom: fin * .35 + E.in2(entree) * .3, ca: .0007, vign: .75 };
  }
  return { id: 'telephone', t0: T0, t1: T1, scene, camera, dom, init, update };
}
