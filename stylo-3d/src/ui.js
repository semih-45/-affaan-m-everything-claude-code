/* Calques d'interface (DOM au-dessus de la 3D) : sous-titres mot par mot, carte « besoin / urgence »,
   titre « L'URGENCE », typographie animée, emplacement du logo. Tout est piloté par le temps t. */
import { h, css, clamp, p, E, mix, pop, CFG } from './moteur.js';

const ui = document.getElementById('ui');
const FL = '<svg viewBox="0 0 40 48" class="fleche"><path d="M20 4 L36 22 H26 V44 H14 V22 H4 Z" fill="currentColor" stroke="#16202a" stroke-width="4" stroke-linejoin="round"/></svg>';

/* ---------- sous-titres ---------- */
const st = h('div', 'st', ui);
const phrases = CFG.soustitres.map(ph => {
  const el = h('div', 'phrase', st);
  const mots = ph.mots.map(([m, t]) => ({ el: h('span', 'mot', el, m), t }));
  return { el, mots, t0: ph.mots[0][1], fin: ph.fin };
});
function sousTitres(t) {
  for (const ph of phrases) {
    const vis = t >= ph.t0 - .02 && t < ph.fin + .18;
    ph.el.style.display = vis ? 'block' : 'none'; if (!vis) continue;
    const sortie = p(t, ph.fin, ph.fin + .18);
    ph.el.style.opacity = 1 - sortie; ph.el.style.transform = `translateY(${sortie * 18}px) scale(${1 - sortie * .06})`;
    let actif = -1; ph.mots.forEach((m, i) => { if (t >= m.t) actif = i; });
    ph.mots.forEach((m, i) => {
      const k = p(t, m.t, m.t + .32);
      m.el.style.visibility = t >= m.t ? 'visible' : 'hidden';
      m.el.style.transform = `translateY(${(1 - E.out3(k)) * 26}px) scale(${mix(.55, 1, E.elast(k)) * (i === actif ? 1.06 : 1)})`;
      m.el.classList.toggle('actif', i === actif && t < ph.fin);
    });
  }
}

/* ---------- carte « besoin / urgence » ---------- */
const carte = h('div', 'carte', ui, `
  <div class="entete"><span class="pastille"></span><span>INTÉRÊT DU CLIENT</span></div>
  <svg class="graphe" viewBox="0 0 760 340">
    <defs><linearGradient id="dg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3EE6B0" stop-opacity=".45"/><stop offset="1" stop-color="#3EE6B0" stop-opacity="0"/></linearGradient>
    <clipPath id="cp"><rect id="cpr" x="0" y="0" width="0" height="340"/></clipPath></defs>
    <g stroke="#ece6dc" stroke-width="3">${[60, 140, 220, 300].map(y => `<line x1="20" x2="740" y1="${y}" y2="${y}"/>`).join('')}</g>
    <g clip-path="url(#cp)"><path class="aire" d="M20 300 C 160 296, 250 288, 340 262 S 520 180, 590 120 S 690 40, 740 30 L740 300 Z" fill="url(#dg)"/></g>
    <path class="courbe" d="M20 300 C 160 296, 250 288, 340 262 S 520 180, 590 120 S 690 40, 740 30" fill="none" stroke="#3EE6B0" stroke-width="12" stroke-linecap="round"/>
    <circle class="point" cx="740" cy="30" r="16" fill="#3EE6B0" stroke="#fff" stroke-width="6"/>
  </svg>
  <div class="puces">
    <div class="puce" id="p1"><span>BESOIN</span>${FL}</div>
    <div class="puce" id="p2"><span>URGENCE</span>${FL}</div>
  </div>`);
const courbe = carte.querySelector('.courbe'), cpr = carte.querySelector('#cpr'), point = carte.querySelector('.point');
const puces = [carte.querySelector('#p1'), carte.querySelector('#p2')];
const titre = h('div', 'titre', ui);
const lettres = [...'L’URGENCE'].map(c => h('span', 'lt', titre, c));
const souligne = h('div', 'souligne', ui, '<svg viewBox="0 0 700 60"><path d="M10 40 C 180 10, 420 8, 690 30" fill="none" stroke="#3EE6B0" stroke-width="16" stroke-linecap="round"/></svg>');
const pathS = souligne.querySelector('path');
function carteUrgence(t) {
  const T = CFG.temps.urgence;
  const vis = t >= T.carte - .05 && t < T.sortie + .5;
  carte.style.display = titre.style.display = souligne.style.display = vis ? 'block' : 'none'; if (!vis) return;
  const sortie = E.in3(p(t, T.sortie, T.sortie + .45));
  const k = p(t, T.carte, T.carte + .7), haut = E.io3(p(t, T.titre - .25, T.titre + .3));
  carte.style.opacity = clamp(k * 3) * (1 - sortie);
  carte.style.transform = `translate(-50%, ${(1 - E.backDoux(k)) * 240 - haut * 40 - sortie * 260}px) scale(${mix(.86, 1, E.backDoux(k)) * (1 - haut * .08)})`;
  const L = courbe.getTotalLength(), d = E.io2(p(t, T.courbe, T.courbe + 1.7));
  courbe.style.strokeDasharray = L; courbe.style.strokeDashoffset = L * (1 - d);
  cpr.setAttribute('width', 760 * d);
  const pt = courbe.getPointAtLength(L * d); point.setAttribute('cx', pt.x); point.setAttribute('cy', pt.y);
  point.setAttribute('r', 16 * pop(t, T.courbe + .1, .4) * (1 + .18 * Math.max(0, Math.sin((t - T.courbe) * 7))));
  puces.forEach((el, i) => {
    const t0 = T.puces[i], s = pop(t, t0, .5);
    el.style.opacity = clamp(s * 2); el.style.transform = `scale(${s})`;
    const f = el.querySelector('.fleche'); f.style.transform = `translateY(${-14 * Math.abs(Math.sin((t - t0) * 6)) * clamp((t - t0) * 2)}px)`;
  });
  // titre écrit lettre par lettre
  titre.style.opacity = 1 - sortie; titre.style.transform = `translate(-50%, ${-sortie * 200}px)`;
  lettres.forEach((el, i) => {
    const t0 = T.titre + i * .075, s = pop(t, t0, .45);
    el.style.opacity = clamp(s * 3); el.style.transform = `translateY(${(1 - E.out3(p(t, t0, t0 + .3))) * 60}px) scale(${s}) rotate(${(1 - E.out3(p(t, t0, t0 + .4))) * (i % 2 ? 12 : -12)}deg)`;
  });
  const lS = pathS.getTotalLength(), dS = E.io2(p(t, T.souligne, T.souligne + .45));
  pathS.style.strokeDasharray = lS; pathS.style.strokeDashoffset = lS * (1 - dS);
  souligne.style.opacity = 1 - sortie; souligne.style.transform = `translate(-50%, ${-sortie * 200}px)`;
}

/* ---------- typographie animée ---------- */
const typo = h('div', 'typo', ui);
const blocs = CFG.typo.map(b => {
  const el = h('div', 'bloc', typo);
  const lignes = b.lignes.map(li => { const l = h('div', 'tl', el); return li.map(([m, t, cls]) => ({ el: h('span', 'tm ' + (cls || ''), l, m), t })); });
  const barre = b.barre ? h('div', 'barre', el) : null;
  return { el, lignes, b, barre };
});
function typographie(t) {
  for (const { el, lignes, b, barre } of blocs) {
    const vis = t >= b.debut - .05 && t < b.fin + .4;
    el.style.display = vis ? 'flex' : 'none'; if (!vis) continue;
    const s = E.in3(p(t, b.fin, b.fin + .38));
    const tous = lignes.flat(); let actif = -1; tous.forEach((m, i) => { if (t >= m.t) actif = i; });
    tous.forEach((m, i) => {
      const k = p(t, m.t, m.t + .4);
      m.el.style.visibility = t >= m.t ? 'visible' : 'hidden';
      m.el.style.opacity = 1 - s;
      m.el.style.transform = `translateY(${(1 - E.out4(k)) * 70 - s * (120 + i * 30)}px) scale(${E.elast(k) * (i === actif && t < b.fin - .3 ? 1.04 : 1)})`;
      m.el.classList.toggle('actif', (i === actif && t < b.fin - .3) || m.el.classList.contains('fort'));
    });
    if (barre) {
      const [t0, ligne] = b.barre, cible = lignes[ligne];
      const rb = el.getBoundingClientRect(), r0 = cible[0].el.parentNode.getBoundingClientRect();
      const g = r0.left - rb.left + cible[0].el.offsetLeft, dd = r0.left - rb.left + cible[cible.length - 1].el.offsetLeft + cible[cible.length - 1].el.offsetWidth;
      const k = E.io3(p(t, t0, t0 + .35));
      css(barre, { left: (g - 18) + 'px', top: (r0.top - rb.top + r0.height * .5) + 'px', width: ((dd - g + 36) * k) + 'px', opacity: 1 - s, display: k > 0 ? 'block' : 'none' });
    }
  }
}

/* ---------- logo final ---------- */
const logo = h('div', 'logo', ui, '<div class="cadre"><div class="lg">VOTRE<br>LOGO</div></div>');
function logoFinal(t) {
  const t0 = CFG.temps.logo, s = pop(t, t0, .6);
  logo.style.display = t >= t0 - .05 ? 'block' : 'none';
  logo.style.opacity = clamp(s * 2); logo.style.transform = `translate(-50%, -50%) scale(${s * (1 + .015 * Math.sin((t - t0) * 3))})`;
}

/* ---------- vignettage doux ---------- */
h('div', 'vignette', ui);

export function majUI(t) { sousTitres(t); carteUrgence(t); typographie(t); logoFinal(t); }
