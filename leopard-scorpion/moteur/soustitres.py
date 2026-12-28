"""Sous-titres mot par mot, calés sur la voix (son/montage.json)."""
import json, os, re, math
from base import *
from objets import PRUNE, OR
M = json.load(open(os.path.join(ICI, 'son', 'montage.json')))
P = {p['id']: p for p in M['phrases']}
DUREE = M['duree']
def d(i): return P[i]['debut']
def f(i): return P[i]['fin']
def mot(i, texte, n=0):
    """instant où commence un mot (recherche par morceau de mot)"""
    c = [m for m in P[i]['mots'] if texte.lower() in m['mot'].lower()]; assert c, (i, texte, [m['mot'] for m in P[i]['mots']]); return c[n]['debut']

ST = {'normal': dict(nom='sous', t=80, c=(255, 255, 255), k=OR, ec=25, ct=8), 'cri': dict(nom='noir', t=88, c=(214, 255, 168), k=(255, 92, 74), ec=28, ct=10), 'pensee': dict(nom='conte', t=80, c=(255, 246, 226), k=(255, 150, 130), ec=24, ct=8)}
MAXL = 900; YC = 400
SANS = {('25', 1)}                                               # « l'effet nocebo » s'affiche en grand titre, sans sous-titre
def _prepare():
    out = []
    for p in M['phrases']:
        if p['style'] == 'bulle': continue
        s = ST[p['style']]; groupes = []
        for m in p['mots']:
            if not groupes or m['groupe'] != groupes[-1][0]: groupes.append((m['groupe'], []))
            groupes[-1][1].append(m)
        for gi, (g, mots) in enumerate(groupes):
            if (p['id'], g) in SANS: out.append(dict(style=p['style'], deb=mots[0]['debut'], fin=mots[-1]['fin'], pos=[], id=p['id'])); continue
            pol = police(s['nom'], s['t'] * 2); larg = [pol.getlength(m['mot']) / 2 for m in mots]; L = [[]]; w = 0
            for m, l in zip(mots, larg):
                if L[-1] and w + s['ec'] + l > MAXL: L.append([]); w = 0
                w += (s['ec'] if L[-1] else 0) + l; L[-1].append((m, l))
            h = s['t'] * 1.12; y0 = -(len(L) - 1) * h / 2; pos = []
            for li, ligne in enumerate(L):
                tot = sum(l for _, l in ligne) + s['ec'] * (len(ligne) - 1); x = -tot / 2
                for m, l in ligne: pos.append((m, x + l / 2, y0 + li * h, l if len(ligne) > 1 else 0)); x += l + s['ec']
            out.append(dict(style=p['style'], deb=mots[0]['debut'], fin=mots[-1]['fin'], pos=pos, id=p['id']))
    for a, b in zip(out, out[1:]): a['sort'] = min(a['fin'] + .55, b['deb'] - .13)
    out[-1]['sort'] = out[-1]['fin'] + .9
    for b in M['phrases']:                                       # le sous-titre s'efface avant qu'une bulle de dialogue s'ouvre
        for a in out: a['sort'] = min(a['sort'], b['debut'] - .06) if b['style'] == 'bulle' and a['deb'] < b['debut'] else a['sort']
    return out
G = _prepare()
DECAL = {}                                                       # id de phrase -> décalage vertical (px)

def dessiner(img, t):
    for g in G:
        if not g['deb'] - .1 <= t <= g['sort'] + .14: continue
        s = ST[g['style']]; a0 = 1 - entre(t, g['sort'], g['sort'] + .08); yc = YC + DECAL.get(g['id'], 0)
        for m, x, y, l in g['pos']:
            q = entre(t, m['debut'] - .05, m['debut'] + .13)
            if q <= 0: continue
            e = mix(.62, 1, ressort(q, 2.2)); actif = cloche(t, m['debut'] - .02, m['fin'] + .10, .08); e *= 1 + .05 * actif; dx = dy = r = 0
            if g['style'] == 'cri': dx, dy, r = 5 * bruit(t, 26, x), 5 * bruit(t, 24, x + 3), .02 * bruit(t, 18, x + 5); e *= 1 + .06 * actif
            if l: e = min(e, 1 + .85 * s['ec'] / l)                                # un mot long gonfle moins : il ne touche jamais son voisin
            im, *_ = mot_img(m['mot'], s['nom'], s['t'], s['k'] if m['cle'] else s['c'], s['ct'], PRUNE, .55, 6, 12)
            poser_centre(img, im, W / 2 + x + dx, yc + y + dy + 16 * (1 - q), e, r, a0 * borne(q * 2.2))
    return img
