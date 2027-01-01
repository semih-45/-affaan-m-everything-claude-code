/* BURTOS DRONE — affichage du pilote : commande en cours, altitude, vitesse, compte à rebours (calque HTML, toujours net) */
import * as M from './moteur.js';
const { h, css, clamp, E, mix, p } = M;
const COCHE = '<svg viewBox="0 0 24 24"><path d="M5 12.6l4.6 4.6L19.4 7.2" fill="none" stroke="#111" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round" pathLength="1"/></svg>';
const nombre = (v, n) => String(Math.round(v)).padStart(n, '0');
export function creerHUD(parent) {
  const av = h('div', 'helices', parent), ph = [0, 1, 2].map(i => { const m = h('img', '', av); m.src = `assets/ville/helices-${i}.webp`; return m; }), r = h('div', 'pilote', parent);
  const coins = [[0, 0], [1, 0], [1, 1], [0, 1]].map(([x, y]) => css(h('i', 'coin', r), { [x ? 'right' : 'left']: '58px', [y ? 'bottom' : 'top']: y ? '300px' : '330px', transform: `scale(${x ? -1 : 1},${y ? -1 : 1})` }));
  const rec = h('div', 'rec', r, '<u></u><span>REC</span><b></b>'), recT = rec.querySelector('b'), recP = rec.querySelector('u');
  const echelle = (cote, titre, unite) => { const e = h('div', 'echelle ' + cote, r, `<em>${titre}</em><div class="fen"><div class="grad"></div></div><div class="val"><b></b><s>${unite}</s></div>`); const g = e.querySelector('.grad'); for (let i = -14; i <= 14; i++) css(h('i', i % 5 ? '' : 'gr', g), { top: 50 + i * 3.6 + '%' }); return { e, g, v: e.querySelector('b') }; };
  const alt = echelle('dr', 'ALTITUDE', 'M'), vit = echelle('ga', 'VITESSE', 'KM/H');
  const visee = h('div', 'visee', r, '<i></i><i></i><u></u>');
  const pas = h('div', 'pas', r, '<b></b>'), pasB = pas.querySelector('b'), anneau = h('div', 'anneau', r, '<svg viewBox="0 0 200 200"><circle cx="100" cy="100" r="92" class="f"/><circle cx="100" cy="100" r="92" class="p" pathLength="1"/></svg><b></b>'), anC = anneau.querySelector('.p'), anB = anneau.querySelector('b');
  const carte = h('div', 'carte', r, `<div class="tete"><img src="assets/logo/pastille.webp"><div><b>NOUVELLE COMMANDE</b><span>Orléans · livraison de nuit</span></div><u>23:47</u></div><div class="lignes"><div class="li"><i>${COCHE}</i><b>1 BURGER</b></div><div class="li"><i>${COCHE}</i><b>1 TACOS</b></div></div>`);
  const puce = h('div', 'puce', r, ['1 BURGER', '1 TACOS'].map(x => `<div class="li"><i>${COCHE}</i><b>${x}</b></div>`).join(''));
  const li = [...carte.querySelectorAll('.li'), ...puce.querySelectorAll('.li')], ck = li.map(e => e.querySelector('i')), tr = ck.map(e => e.querySelector('path'));
  const cadre = h('div', 'cadre', r, '<i></i><i></i><i></i><i></i><b></b>'), cadB = cadre.querySelector('b');
  return { r, pret: Promise.all(ph.map(m => m.decode())), maj(t, s) {
    const H = s.helices || { a: 0 }, n = ((Math.floor(t * 90 + 1e-4) % 3) + 3) % 3; css(av, { opacity: H.a, transform: `translate(${(H.dx || 0).toFixed(2)}px,${(H.dy || 0).toFixed(2)}px) rotate(${(H.rz || 0).toFixed(4)}rad) scale(${(H.s || 1).toFixed(4)})`, filter: H.lum && Math.abs(H.lum - 1) > .01 ? `brightness(${H.lum.toFixed(3)})` : 'none' }); ph.forEach((m, i) => { m.style.visibility = i === n ? 'visible' : 'hidden'; });
    r.style.opacity = s.a ?? 1;
    const dz = s.dehors || 0;                       // 0 = en place, 1 = écarté hors de l'image (pendant la plongée)
    coins.forEach((c, i) => { c.style.opacity = clamp(s.coins ?? 1) * (1 - dz); c.style.margin = `${-70 * dz}px`; });
    css(rec, { opacity: (s.rec ?? 1) }); recP.style.opacity = (t * 1.6) % 1 < .55 ? 1 : .15; const f = Math.floor(t * 30 + 1e-6); recT.textContent = `00:${nombre(Math.floor(f / 30), 2)}:${nombre(f % 30, 2)}`;
    css(alt.e, { opacity: s.jauges ?? 1, transform: `translateX(${(1 - (s.jauges ?? 1)) * 60 + dz * 30}px)` }); alt.v.textContent = nombre(s.alt, 3); alt.g.style.transform = `translateY(${(((s.alt * 2.2) % 18 + 18) % 18).toFixed(2)}%)`;
    css(vit.e, { opacity: s.jauges ?? 1, transform: `translateX(${-(1 - (s.jauges ?? 1)) * 60 - dz * 30}px)` }); vit.v.textContent = nombre(s.vit, 3); vit.g.style.transform = `translateY(${(((s.vit * 2.2) % 18 + 18) % 18).toFixed(2)}%)`;
    css(visee, { opacity: s.visee ?? 1, transform: `translate(-50%,-50%) rotate(${(s.roulis || 0).toFixed(3)}rad) scale(${(s.viseeS ?? 1).toFixed(3)})` });
    // carte de commande : k = arrivée, puis elle se range en haut en pastille (rang 0..1)
    const k = s.carte ?? 0, rg = s.rang ?? 0; carte.style.display = k > .001 && rg < .999 ? 'block' : 'none'; puce.style.display = rg > .35 ? 'flex' : 'none';
    css(carte, { opacity: clamp(k * 2) * (1 - p(rg, .45, .8)), transform: `translate(-50%,0) translateY(${(mix(1270, 150, E.in2(rg)) + (1 - k) * 240).toFixed(1)}px) scale(${mix(1, .5, rg).toFixed(4)})` }); css(puce, { opacity: p(rg, .5, .9) * (s.carteA ?? 1), transform: `translate(-50%,0) scale(${(mix(1.25, 1, E.out3(p(rg, .5, 1))) * (1 + (s.carteP || 0))).toFixed(4)})` });
    li.forEach((e, j) => { const i = j % 2, a = j > 1 ? 1 : clamp((s.li || [1, 1])[i]), c = clamp((s.coche || [0, 0])[i]); css(e, { opacity: a, transform: `translateY(${((1 - E.out3(a)) * 26).toFixed(1)}px) scale(${(1 + .12 * Math.sin(Math.PI * c)).toFixed(3)})` }); ck[j].style.background = c > 0 ? '#FFC400' : 'rgba(255,255,255,.10)'; ck[j].style.borderColor = c > 0 ? '#FFC400' : 'rgba(255,255,255,.75)'; tr[j].style.strokeDasharray = '1'; tr[j].style.strokeDashoffset = 1 - E.out2(c); tr[j].style.opacity = c > 0 ? 1 : 0; });
    const an = s.compte; anneau.style.display = an ? 'block' : 'none'; if (an) { anB.textContent = an.n; css(anneau, { opacity: an.a, transform: `translate(-50%,-50%) scale(${an.s.toFixed(4)})` }); css(anB, { transform: `scale(${an.sb.toFixed(4)})` }); anC.style.strokeDasharray = '1'; anC.style.strokeDashoffset = an.v; }
    const mo = s.mot; pas.style.display = mo ? 'block' : 'none'; if (mo) { pasB.textContent = mo.t; css(pas, { opacity: mo.a, top: mo.y + 'px', transform: `translate(-50%,-50%) scale(${(mo.s ?? 1).toFixed(4)})` }); }
    const q = s.cadre; cadre.style.display = q ? 'block' : 'none'; if (q) { css(cadre, { left: q.x + 'px', top: q.y + 'px', width: q.w + 'px', height: q.h + 'px', opacity: q.a }); cadB.textContent = q.t || ''; cadB.style.opacity = q.ta ?? 1; }
  } };
}
