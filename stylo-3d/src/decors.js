/* Décors en diorama posés sur le fond crème : piédestal du stylo, salle de séminaire, diner rétro, studio final. */
import { THREE, argile, mesh, boiteRonde, sphere, ombreContact, texTexte, rng } from './moteur.js';
import { Personnage } from './personnage.js';
import { chaise, plante } from './objets.js';

export const POS = { stylo: new THREE.Vector3(-8.5, 0, 9), seminaire: new THREE.Vector3(0, 0, 0), diner: new THREE.Vector3(10, 0, 0), vide: new THREE.Vector3(20, 0, 0), final: new THREE.Vector3(30, 0, 0) };
const EP = .1;   // épaisseur des sols de diorama

/* ---------- distribution ---------- */
export const DISTRIB = {
  vendeur: { tenue: 'chemise', cravate: 0x2fbf8f, ceinture: 0x5a3a24, coiffure: 'raie', haut: 0xfbf8f2, bas: 0x34405a, iris: 0x4a6a8a, graine: 1 },
  ami: { tenue: 'blouson', haut: 0x3f74d8, coiffure: 'boucles', peau: 0xa8714c, cheveux: 0x1e1510, bas: 0xc9b48f, chaussures: 0xf1ebe0, semelle: 0xdedad2, poignets: 0x23407e, iris: 0x3a2414, graine: 2 },
  sceptique: { tenue: 'pull', haut: 0x8fae8b, coiffure: 'degarni', peau: 0xdca27a, cheveux: 0x9a948c, bas: 0x4a4038, lunettes: 0x3a2a20, graine: 3 },
  rousse: { tenue: 'pull', haut: 0xe0a33a, coiffure: 'chignon', peau: 0xf1c3a0, cheveux: 0xa9502b, bas: 0x6d5a4b, feminin: true, iris: 0x5d7a4a, graine: 4 },
  brune: { tenue: 'pull', haut: 0xb46a8c, coiffure: 'long', peau: 0xc98d68, cheveux: 0x2a1a14, bas: 0x3d3a48, feminin: true, graine: 5 },
  barbu: { tenue: 'pull', haut: 0xd9764e, coiffure: 'court', peau: 0xe7b892, cheveux: 0x5b3a22, bas: 0x2f3a4f, graine: 6 },
};

function sol(lx, lz, mat) { const s = mesh(boiteRonde(lx, EP, lz, .04), mat); s.position.y = -EP / 2; return s; }
function mur(lx, ly, lz, mat) { return mesh(boiteRonde(lx, ly, lz, .035), mat); }

/* texture de damier pour le sol du diner */
function texDamier(n = 8, a = '#f3ece0', b = '#2b2a2e') {
  const c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d'), s = 512 / n;
  for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) { g.fillStyle = (i + j) % 2 ? b : a; g.fillRect(i * s, j * s, s, s); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 8; return t;
}
/* diapositive projetée dans la salle de séminaire */
function texDiapo() {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 600; const g = c.getContext('2d');
  g.fillStyle = '#fbf7f0'; g.fillRect(0, 0, 1024, 600);
  g.fillStyle = '#1f2a33'; g.font = '900 64px Mont'; g.fillText('TECHNIQUES', 70, 120); g.fillText('DE VENTE', 70, 190);
  g.fillStyle = '#3EE6B0'; g.fillRect(70, 215, 120, 12);
  const h = [120, 180, 150, 240, 300];
  h.forEach((v, i) => { g.fillStyle = i === 4 ? '#3EE6B0' : '#c9bfb2'; g.beginPath(); g.roundRect(560 + i * 82, 520 - v, 56, v, 10); g.fill(); });
  g.fillStyle = '#8a8178'; g.font = '700 30px Mont'; ['ÉCOUTER', 'QUESTIONNER', 'CONCLURE'].forEach((s, i) => { g.fillText('•  ' + s, 76, 300 + i * 60); });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t;
}
/* enseigne néon (texte lumineux sur canvas, avec halo) */
function texNeon(texte, couleur, taille = 150, l = 1024, h = 300) {
  const c = document.createElement('canvas'); c.width = l; c.height = h; const g = c.getContext('2d');
  g.font = `900 ${taille}px Mont`; g.textAlign = 'center'; g.textBaseline = 'middle';
  g.letterSpacing = '14px';
  for (const [b, a] of [[60, .5], [30, .8], [12, 1]]) { g.shadowColor = couleur; g.shadowBlur = b; g.strokeStyle = couleur; g.globalAlpha = a; g.lineWidth = 16; g.lineJoin = 'round'; g.strokeText(texte, l / 2, h / 2); }
  g.shadowBlur = 0; g.globalAlpha = 1; g.strokeStyle = '#fff6fb'; g.lineWidth = 6; g.strokeText(texte, l / 2, h / 2);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

export function creerDecors(scene) {
  const D = {};

  /* ===== 1. piédestal du stylo ===== */
  {
    const g = new THREE.Group(); g.position.copy(POS.stylo); scene.add(g);
    const ped = mesh(new THREE.CylinderGeometry(.42, .46, .86, 64), argile(0xf6efe4, { relief: .6 })); ped.position.y = .43; g.add(ped);
    const bord = mesh(new THREE.TorusGeometry(.43, .03, 12, 64), argile(0xeadfce)); bord.rotation.x = Math.PI / 2; bord.position.y = .86; g.add(bord);
    const socle = mesh(new THREE.CylinderGeometry(.54, .56, .08, 64), argile(0xeadfce)); socle.position.y = .04; g.add(socle);
    D.stylo = { g };
  }

  /* ===== 2. salle de séminaire ===== */
  {
    const g = new THREE.Group(); g.position.copy(POS.seminaire); g.position.y = EP; scene.add(g);
    const moquette = argile(0x6f8fa6, { rep: 6, relief: 1.4 }), murM = argile(0xeedfc9), lambris = argile(0xd9c2a3), bois = argile(0xb98a5e, { rep: 3 });
    g.add(sol(7, 6.6, moquette));
    const fond = mur(7, 3.2, .16, murM); fond.position.set(0, 1.6, -3.22); g.add(fond);
    const bande = mur(7.02, .9, .2, lambris); bande.position.set(0, .45, -3.2); g.add(bande);
    const cote = mur(.16, 3.2, 6.6, murM); cote.position.set(-3.42, 1.6, 0); g.add(cote);
    const bande2 = mur(.2, .9, 6.62, lambris); bande2.position.set(-3.4, .45, 0); g.add(bande2);
    // fenêtre sur le mur de gauche
    const fen = mur(.1, 1.3, 1.6, argile(0xf8f3ea)); fen.position.set(-3.32, 1.75, .9); g.add(fen);
    const ciel = new THREE.Mesh(new THREE.PlaneGeometry(1.4, 1.1), new THREE.MeshBasicMaterial({ color: 0xbfe1f2, toneMapped: false })); ciel.rotation.y = Math.PI / 2; ciel.position.set(-3.26, 1.75, .9); g.add(ciel);
    const croix = mur(.04, 1.1, .05, argile(0xf8f3ea)); croix.position.set(-3.24, 1.75, .9); g.add(croix);
    // estrade, écran, pupitre
    const estrade = mesh(boiteRonde(4.4, .22, 1.5, .04), bois); estrade.position.set(.3, .11, -2.35); g.add(estrade);
    const cadre = mesh(boiteRonde(2.9, 1.75, .08, .04), argile(0x3a3634, { rugo: .5 })); cadre.position.set(.4, 2.05, -3.08); g.add(cadre);
    const diapo = new THREE.Mesh(new THREE.PlaneGeometry(2.75, 1.6), new THREE.MeshStandardMaterial({ map: texDiapo(), roughness: .8, emissive: 0xffffff, emissiveMap: null, emissiveIntensity: 0 }));
    diapo.material.emissive = new THREE.Color(0x000000); diapo.position.set(.4, 2.05, -3.035); g.add(diapo);
    const pupitre = mesh(boiteRonde(.6, 1.05, .45, .04), bois); pupitre.position.set(1.85, .22 + .525, -2.2); g.add(pupitre);
    const haut = mesh(boiteRonde(.7, .06, .52, .02), argile(0x9c6f48)); haut.position.set(1.85, .22 + 1.07, -2.17); haut.rotation.x = .2; g.add(haut);
    const p1 = plante(1.2); p1.position.set(-2.9, 0, -2.7); p1.scale.setScalar(1.6); g.add(p1);
    const p2 = plante(1); p2.position.set(2.9, .22, -2.7); p2.scale.setScalar(1.3); g.add(p2);
    // public : deux rangées de chaises
    const couleursChaises = [0xe07a4f, 0xe07a4f, 0xe07a4f, 0xe07a4f];
    const places = [];
    for (const [rz, rx0] of [[.45, 0], [1.6, .25]]) for (let i = 0; i < 4; i++) {
      const c = chaise(couleursChaises[i]); c.position.set(-1.65 + i * 1.08 + rx0, 0, rz); c.rotation.y = Math.PI; g.add(c); places.push(c.position.clone());
    }
    const P = (o, i) => { const pe = new Personnage(o); g.add(pe.root); pe.place = places[i]; return pe; };
    D.seminaire = {
      g, places,
      vendeur: (() => { const v = new Personnage(DISTRIB.vendeur); g.add(v.root); return v; })(),
      sceptique: P(DISTRIB.sceptique, 2),       // celui à qui il tend le stylo (1er rang)
      public: [P(DISTRIB.rousse, 1), P(DISTRIB.barbu, 0), P(DISTRIB.brune, 4), P({ ...DISTRIB.barbu, haut: 0x6c8fb3, coiffure: 'boucles', peau: 0x8c5a3c, cheveux: 0x161010, graine: 9 }, 5), P({ ...DISTRIB.rousse, haut: 0x9b8cc4, coiffure: 'court', feminin: false, cheveux: 0xc9a46a, peau: 0xf0c6a6, graine: 10 }, 6)],
    };
  }

  /* ===== 3. diner rétro ===== */
  {
    const g = new THREE.Group(); g.position.copy(POS.diner); g.position.y = EP; scene.add(g);
    const dam = texDamier(10); dam.repeat.set(1, 1);
    const solM = new THREE.MeshStandardMaterial({ map: dam, roughness: .55, metalness: 0, envMapIntensity: .6 });
    g.add(sol(5.6, 5, solM));
    const creme = argile(0xf4e6cf), rouge = argile(0xd2463f, { rugo: .55 }), chrome = new THREE.MeshStandardMaterial({ color: 0xe8e8ea, metalness: 1, roughness: .2, envMapIntensity: 1.2 });
    const fond = mur(5.6, 3.1, .16, creme); fond.position.set(0, 1.55, -1.72); g.add(fond);
    const bas = mur(5.62, 1.05, .2, argile(0x4fa597)); bas.position.set(0, .525, -1.7); g.add(bas);
    const liseré = mur(5.64, .06, .24, chrome); liseré.position.set(0, 1.07, -1.68); g.add(liseré);
    const cote = mur(.16, 3.1, 2.4, creme); cote.position.set(-2.72, 1.55, -.52); g.add(cote);
    const cote2 = mur(.2, 1.05, 2.42, argile(0x4fa597)); cote2.position.set(-2.7, .525, -.52); g.add(cote2);
    // fenêtre derrière la table + store
    const cadre = mur(1.5, 1.05, .1, chrome); cadre.position.set(0, 1.72, -1.62); g.add(cadre);
    const ciel = new THREE.Mesh(new THREE.PlaneGeometry(1.36, .92), new THREE.MeshBasicMaterial({ map: (() => { const c = document.createElement('canvas'); c.width = 64; c.height = 128; const x = c.getContext('2d'); const gr = x.createLinearGradient(0, 0, 0, 128); gr.addColorStop(0, '#9fd2ee'); gr.addColorStop(1, '#ffe2c2'); x.fillStyle = gr; x.fillRect(0, 0, 64, 128); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t; })(), toneMapped: false }));
    ciel.position.set(0, 1.72, -1.555); g.add(ciel);
    for (let i = 0; i < 5; i++) { const l = mur(1.34, .03, .02, argile(0xfaf6ef, { relief: 0 })); l.position.set(0, 2.12 - i * .045, -1.54); g.add(l); }
    // néons doux
    const neon = new THREE.Mesh(new THREE.PlaneGeometry(1.9, .56), new THREE.MeshBasicMaterial({ map: texNeon('DINER', '#ff6fae'), transparent: true, depthWrite: false, toneMapped: false }));
    neon.position.set(0, 2.62, -1.62); g.add(neon);
    const neon2 = new THREE.Mesh(new THREE.PlaneGeometry(1.1, .5), new THREE.MeshBasicMaterial({ map: texNeon('CAFÉ', '#66f0c8', 130, 1024, 400), transparent: true, depthWrite: false, toneMapped: false }));
    neon2.position.set(-2.62, 2.2, -.45); neon2.rotation.y = Math.PI / 2; g.add(neon2);
    // halo rose sur le mur
    const halo = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 1.4), new THREE.MeshBasicMaterial({ map: (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'); const gr = x.createRadialGradient(64, 64, 0, 64, 64, 64); gr.addColorStop(0, 'rgba(255,120,180,.35)'); gr.addColorStop(1, 'rgba(255,120,180,0)'); x.fillStyle = gr; x.fillRect(0, 0, 128, 128); const t = new THREE.CanvasTexture(c); return t; })(), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, toneMapped: false }));
    halo.position.set(0, 2.6, -1.63); g.add(halo);
    // banquettes rouges face à face + table
    for (const s of [-1, 1]) {
      const assise = mesh(boiteRonde(.62, .2, 1.5, .08), rouge); assise.position.set(s * .9, .38, -.82); g.add(assise);
      const dos = mesh(boiteRonde(.2, .95, 1.5, .09), rouge); dos.position.set(s * 1.2, .82, -.82); dos.rotation.z = s * .08; g.add(dos);
      for (let i = 0; i < 4; i++) { const cap = mesh(new THREE.CylinderGeometry(.012, .012, .8, 8), argile(0xa8322d)); cap.position.set(s * 1.1, .82, -1.45 + i * .42); cap.rotation.z = s * .08; g.add(cap); }
      const pied = mesh(boiteRonde(.6, .28, 1.48, .03), argile(0x8f2a26)); pied.position.set(s * .9, .14, -.82); g.add(pied);
    }
    const plateau = mesh(boiteRonde(.86, .06, 1.25, .04), argile(0xf7f1e6, { rugo: .4 })); plateau.position.set(0, .76, -.92); g.add(plateau);
    const bordT = mesh(boiteRonde(.9, .035, 1.29, .017), chrome); bordT.position.set(0, .735, -.92); g.add(bordT);
    const piedT = mesh(new THREE.CylinderGeometry(.05, .05, .72, 16), chrome); piedT.position.set(0, .37, -.92); g.add(piedT);
    const baseT = mesh(new THREE.CylinderGeometry(.24, .26, .03, 32), chrome); baseT.position.set(0, .015, -.92); g.add(baseT);
    // accessoires : distributeur de serviettes, sauces, tasses
    const distrib = new THREE.Group(); distrib.position.set(.05, .79, -1.38); g.add(distrib);
    distrib.add(Object.assign(mesh(boiteRonde(.2, .14, .1, .02), chrome), {}));
    const serv = mesh(boiteRonde(.14, .1, .08, .01), argile(0xffffff)); serv.position.y = .03; distrib.add(serv);
    const sauce = (c, x) => { const b = new THREE.Group(); b.position.set(x, .79, -1.36); const corps = mesh(new THREE.CylinderGeometry(.03, .034, .16, 16), argile(c, { rugo: .45 })); corps.position.y = .08; b.add(corps); const bec = mesh(new THREE.ConeGeometry(.02, .05, 12), argile(c, { rugo: .45 })); bec.position.y = .185; b.add(bec); g.add(b); };
    sauce(0xd8362f, -.22); sauce(0xf0c23a, -.3);
    const tasse = (x, z) => { const t = new THREE.Group(); t.position.set(x, .79, z); const c = mesh(new THREE.CylinderGeometry(.045, .036, .08, 20), argile(0xfdfbf6, { rugo: .35 })); c.position.y = .04; t.add(c); const cafe = mesh(new THREE.CylinderGeometry(.04, .04, .005, 20), argile(0x5a3420, { rugo: .2 })); cafe.position.y = .077; t.add(cafe); const anse = mesh(new THREE.TorusGeometry(.022, .007, 8, 16), argile(0xfdfbf6)); anse.position.set(.05, .045, 0); t.add(anse); const sc = mesh(new THREE.CylinderGeometry(.07, .065, .012, 24), argile(0xfdfbf6)); t.add(sc); g.add(t); };
    tasse(-.27, -.6); tasse(.27, -.75);
    const pl = plante(1.1); pl.position.set(2.3, 0, -1.3); pl.scale.setScalar(1.5); g.add(pl);
    D.diner = {
      g, table: new THREE.Vector3(0, .79, -.92), distrib,
      vendeur: (() => { const v = new Personnage(DISTRIB.vendeur); g.add(v.root); return v; })(),
      ami: (() => { const v = new Personnage(DISTRIB.ami); g.add(v.root); return v; })(),
    };
  }

  /* ===== 6. studio final ===== */
  {
    const g = new THREE.Group(); g.position.copy(POS.final); scene.add(g);
    D.final = { g, persos: ['sceptique', 'vendeur', 'ami', 'rousse'].map(n => { const v = new Personnage(DISTRIB[n]); g.add(v.root); return v; }) };
  }
  return D;
}
