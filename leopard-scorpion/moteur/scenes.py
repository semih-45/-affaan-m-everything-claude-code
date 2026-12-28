"""Les scènes. Chacune est une fonction (t) -> image flottante RGB ; t est le temps de la vidéo en secondes."""
import math, json, os
import numpy as np, cv2
from base import *
from objets import *
from reperes import T, d, f, mot, DUREE
from objets import _np, _reduit, _avec_ombre
import reglages as Z
from paupieres import fermer
from ombres import mur_ombre
from scorpion import scorpion, place as sur_marges, entre_poses, onduler, MARGE, LIGNE, ARMEE, FRAPPE

# ------------------------------------------------------------------ outils communs
def secousse(t, t0, force=22, dur=.45, fr=17):
    p = entre(t, t0, t0 + dur)
    if p <= 0 or p >= 1: return 0.0, 0.0
    a = force * (1 - p) ** 2; return a * bruit(t, fr, 1), a * bruit(t, fr, 2)
def tremble(t, a=1.0, fr=11): return a * bruit(t, fr, 5)
HEURE = {'jour': ((1, 1, 1), (0, 0, 0)), 'soir': ((1.0, .79, .82), (.025, 0, .03)), 'nuit': ((.40, .47, .84), (.012, .012, .045))}
AUBE = [('jour', .52), ('soir', .48)]                             # le petit matin : entre le jour et le soir
def teinte(mel): return tuple(sum(p * HEURE[h][0][i] for h, p in mel) for i in range(3)), tuple(sum(p * HEURE[h][1][i] for h, p in mel) for i in range(3))

def vent(t, noms):
    """petites torsions qui font vivre un décor (arbre, roseaux…)"""
    out = []
    for i, (cx, cy, rx, ry, vx, vy, a, v) in enumerate(noms): out.append((cx, cy, rx, ry, vx, vy, a * math.sin(t * v + i * 1.9) + a * .4 * math.sin(t * v * 2.3 + i), 0, 0))
    return out
def cam(cx, z, decor='dec_lac_jour', sol=1410, ysol=None, **k):
    """caméra dont le sol (ysol, en fraction du décor) tombe toujours à la hauteur sol de l'écran"""
    h, w = fond(decor).shape[:2]; ysol = Z.SOL if ysol is None else ysol; return Vue((h, w), cx, ysol - (sol - H / 2) / (h * max(W / w, H / h) * z), z, **k)
def lac(t, vue, mel, decor='dec_lac', relief=.0, nuages=None):
    """décor du lac à l'heure voulue ; mel : [(heure, poids), ...]"""
    mel = [(h, p) for h, p in mel if p > .004]; ts = vent(t, Z.VENT[decor]) + [(.5, .18, 1.2, .28, .5, .18, 0, .0045 * (t % 12) if nuages is None else nuages, 0)]; f_ = None   # le vent, et les nuages qui glissent
    for h, p in mel:
        im = voir25(f'{decor}_{h}', vue, relief, torsions=ts); f_ = en_f(im) * p if f_ is None else f_ + en_f(im) * p
    return f_
def reflets(f_, t, vue, zone, coul=(1, 1, 1), n=26, force=.5, graine=8):
    """scintillement sur l'eau"""
    r = np.random.default_rng(graine)
    for i in range(n):
        x, y = r.uniform(zone[0], zone[2]) * vue.w, r.uniform(zone[1], zone[3]) * vue.h; px, py = vue.pt(x, y); ph, v = r.uniform(0, 6.28), r.uniform(1.2, 2.8); a = max(0, math.sin(t * v + ph)) ** 3 * force
        l = r.uniform(18, 46) * vue.z
        if a > .02: lueur(f_, px + 8 * math.sin(t * .9 + ph), py, l, coul, a, 1.6, ry=l * .13)
    return f_

def bete(f_, vue, nom, x, y, larg, mel, t, alpha=1.0, souffle=.010, rythme=3.4, torsions=(), rot=0.0, miroir=False, ex=1.0, ey=1.0, cis=0.0, ombre_f=.42, dx=0.0, lum=1.0, queue=None, onde=.30):
    """pose un animal au sol avec respiration et ombre ; renvoie la fonction (u, v) du dessin -> écran
    larg : largeur en fraction du décor (None : même échelle pour toutes les poses du léopard)
    queue, onde : pose et balancement de la queue du scorpion"""
    I = Z.BETES[nom]; spr = perso(nom); larg = larg or Z.LEO_E * spr.shape[1] * I.get('ech', 1); mu, aj = teinte(mel); mu = tuple(c * lum for c in mu); s = math.sin(2 * math.pi * t / rythme); m = lambda u, v: (u, v); l2 = larg
    if nom.startswith('sco'):
        ech = min(1.0, round(larg * vue.w * vue.base * 2.3 / spr.shape[1], 2)); spr = scorpion(nom, queue, ech, onde, t); m = sur_marges; l2 = larg * (1 + MARGE[0] + MARGE[2])
    ts = list(torsions) + [(cx, cy, rx, ry, vx, vy, a * math.sin(t * v + ph) + a * .35 * math.sin(t * v * 2.1 + ph), 0, 0) for cx, cy, rx, ry, vx, vy, a, v, ph in I.get('vie', ())]
    if ts: spr = tordre(spr, ts)
    M = mat_perso(spr, vue, x, y, l2, m(*I.get('ancre', (.5, .985))), rot, miroir, 1.0, ex, ey * (1 + souffle * s), cis); M[0, 2] += dx
    def pt(u, v): (h, w), (u, v) = spr.shape[:2], m(u, v); return M[0, 0] * u * w + M[0, 1] * v * h + M[0, 2], M[1, 0] * u * w + M[1, 1] * v * h + M[1, 2]
    if ombre_f > 0: px, py = pt(*I.get('ombre', (.5, .97))); l = larg * vue.w * vue.e * I.get('ombre_l', .52); ombre(f_, px, py, l, l * I.get('ombre_h', .15), ombre_f * alpha)
    poser(f_, spr, M, alpha, mu, aj); return pt
def plaie(f_, pt, nom, t, force=1.0, r=95):
    """la piqûre : rougeur qui palpite, sur la patte de l'animal"""
    x, y = pt(*Z.BETES[nom]['patte']); return rougeur(f_, x, y, r, t, force)
def rougeur(f_, x, y, r, t, force=1.0):
    p = force * (.78 + .22 * math.sin(t * 5.2)); lueur(f_, x, y, r * 2.4, (1, .18, .12), .42 * p, 1.8); tache(f_, x, y, r * 1.25, (.93, .10, .10), .62 * p, 1.1); tache(f_, x, y, r * .34, (.58, .0, .06), .80 * p, .7); return x, y

def bulle(f_, im, pointe, x, y, p, rot=0.0, e=1.0, alpha=1.0):
    """affiche une bulle dont la pointe est en (x, y) ; p : apparition 0..1"""
    if p <= 0 or alpha <= 0: return f_
    k = mix(.25, 1, ressort(p, 1.9)) * e; h, w = im.shape[:2]; c, n = math.cos(rot) * k, math.sin(rot) * k; px, py = pointe
    return poser(f_, im, np.array([[c, -n, x - c * px + n * py], [n, c, y - n * px - c * py]], np.float32), alpha * borne(p * 3), cubique=False)

def noirceur(f_, a): f_ *= 1 - a; return f_
def fini(f_, vig=.7, haut=.30, coul=(.07, .03, .12)): vignette(f_, vig, coul); return assombrir_haut(f_, haut)

def contre_jour(f_, vue, force=.42):
    """lumière chaude derrière le scorpion : au crépuscule, il se détache du sol sombre"""
    x, y = vue.pt((Z.SCO_X + .02) * vue.w, (Z.SCO_Y - .045) * vue.h); lueur(f_, x, y, 330 * vue.z, (1, .50, .22), force, 1.5, ry=200 * vue.z); return f_

# ------------------------------------------------------------------ 1. l'accroche
def accroche(t):
    p = entre(t, 0, T['jour1']); mel = [('soir', 1)]; z = mix(1.75, 1.25, sortie(entre(t, 0, .9))) + .07 * p; sx, sy = secousse(t, T['phrase1'], 16, .4)
    vue = cam(mix(.49, .505, p), z, 'dec_lac_soir', dx=sx, dy=sy); f_ = lac(t, vue, mel); reflets(f_, t, vue, Z.EAU, (1, .8, .6), force=.45)
    pt = bete(f_, vue, 'leo_mort', Z.LEO_X - .03, Z.SOL, None, mel, t, souffle=0, lum=1.04); plaie(f_, pt, 'leo_mort', t, .35)
    contre_jour(f_, vue); bete(f_, vue, 'sco_marche', Z.SCO_X + .015, Z.SCO_Y, Z.SCO_L * 1.10, mel, t, rythme=1.6, souffle=.02, lum=1.55)
    feuilles(f_, t, 5, 2, (206, 128, 74), .9, teinte=(1, .8, .82))
    # la goutte de venin, barrée ; puis la phrase
    b, c, q = bulle_pensee(200, 168, 1); bx, by = pt(.80, .40); by -= 40; bx += 60; q1 = entre(t, T['bulle1'], T['bulle1'] + .32); s = 1 - entre(t, T['phrase1'] - .16, T['phrase1'])
    y0 = by + 9 * math.sin(t * 2.4)
    if s > 0:
        bulle(f_, b, q, bx, y0, q1, .02 * math.sin(t * 2), s if s < 1 else 1)
        k = ressort(q1) * s; cx, cy = bx + (c[0] - q[0]) * k, y0 + (c[1] - q[1]) * k; poser_centre(f_, goutte(150), cx, cy - 4, k * (1 + .05 * math.sin(t * 6)), alpha=borne(q1 * 2))
        if t > T['croix']: poser_centre(f_, croix(entre(t, T['croix'], T['croix'] + .34)), cx, cy, 1.05 * k)
    q2 = entre(t, T['phrase1'], T['phrase1'] + .30)
    if q2 > 0:
        im, tip = bulle_parole('« … »', 118, 1, True, (255, 236, 232), (150, 22, 40)); k = 1 + .035 * math.sin(t * 13); lueur(f_, bx - 60, y0 - 250, 460, (1, .25, .2), .42 * q2, 2); bulle(f_, im, tip, bx + 6 * bruit(t, 22), y0 - 14 + 6 * bruit(t, 22, 3), q2, .018 * bruit(t, 16), k)
    return fini(f_, .85, .42)

# ------------------------------------------------------------------ 2. fier, puis trois jours en accéléré
def fier(t):
    a, b = T['jours'], T['mort0']; p = entre(t, T['jour1'], a); u = entre(t, a, b)
    k = u * 3; nu = sum(entre(k, n + .28, n + .68) * (1 - entre(k, n + .80, n + 1.20) if n < 2 else 1) for n in range(3)); mel = [('soir' if k > 1.74 else 'jour', 1 - nu), ('nuit', nu)]      # trois fois : jour, puis nuit
    mel = [m for m in mel if m[1] > 0]
    sx, sy = secousse(t, b, 20, .5); vue = cam(.50 - .06 * doux(u), 1.27 + .05 * doux(p) + .24 * doux(u) + .04 * entre(t, b, T['retour']), dx=sx, dy=sy)
    f_ = lac(t, vue, mel, nuages=.0045 * (t % 12) + .10 * u); reflets(f_, t, vue, Z.EAU, force=.5)
    if u > 0:                                                                  # le soleil et la lune défilent, jamais ensemble
        for n in range(3):
            v = (k - n + .10) / .60
            if 0 < v < 1 and n < 2: soleil(f_, mix(-90, W + 90, v), 500 - 270 * math.sin(math.pi * v), 1 - nu, .92)              # le soir a déjà son soleil, à l'horizon
            v = (k - n - .44) / (.60 if n < 2 else 1.12)
            if 0 < v < 1: lune(f_, mix(-90, W + 90, v), 470 - 280 * math.sin(math.pi * v), .95 * nu, .8)
        etoiles(f_, t * 3, nu)
    e1, e2 = rampe(u, .30, .42), rampe(u, .84, .97)
    if e1 < 1: bete(f_, vue, 'leo_debout', Z.LEO_X, Z.SOL, None, mel, t, 1 - e1 if e1 > 0 else 1)
    if 0 < e1 and e2 < 1: bete(f_, vue, 'leo_faible', Z.LEO_X, Z.SOL, None, mel, t, min(e1, 1 - e2), dx=tremble(t, 3, 16))
    if e2 > 0: bete(f_, vue, 'leo_mort', Z.LEO_X - .03, Z.SOL, None, mel, t, e2, souffle=0)
    if u < 1:
        par = .5 + .5 * math.sin(t * 17) if p < 1 and T['jour1'] + .5 < t < a else 0
        bete(f_, vue, 'sco_cri' if par > .5 else 'sco_ferme', Z.SCO_X, Z.SCO_Y, Z.SCO_L, mel, t, 1 - rampe(u, .1, .25), rythme=1.3, souffle=.025)
    if 0 < u:                                                                  # compteur de jours
        n = min(2, int(u * 3)); v = (u * 3) % 1 if u < 1 else 1; al = 1 - entre(t, b + .1, b + .4); e = mix(1.5, 1, sortie(borne(v * 3))); lettres(f_, f'JOUR {n + 1}', W / 2, 660, 120, (255, 246, 224), e, 0, al * borne(v * 6), 'titre', 9)
    lueur(f_, W * .7, 300, 600, (1, .95, .75), .20 * (1 - nu) * (1 - u), 2); noirceur(f_, .12 * doux(entre(t, b, b + .5))); return fini(f_, .6 + .3 * u, .24)

# ------------------------------------------------------------------ 3. la piqûre
def piqure(t):
    a, b = T['retour'], T['pique']; mel = [('jour', 1)]; sx, sy = secousse(t, b, 34, .55); p = entre(t, a, b)
    z = mix(1.36, 2.10, doux(entre(t, a + .1, b - .05))) - .52 * doux(entre(t, b + .45, b + 1.3)); cx = mix(.47, .62, doux(entre(t, a + .1, b))) - .16 * doux(entre(t, b + .45, b + 1.3))
    vue = cam(cx, z, sol=mix(1410, 1330, doux(p)), dx=sx, dy=sy); f_ = lac(t, vue, mel); reflets(f_, t, vue, Z.EAU, force=.5); lueur(f_, W * .75, 260, 620, (1, .95, .75), .2, 2)
    reveil = float(t >= b + .07)                                      # le changement de pose est caché par l'éclair
    if reveil < 1:
        pt = bete(f_, vue, 'leo_dort', Z.LEO_X, Z.SOL, None, mel, t, souffle=.022, rythme=2.6); x, y = pt(.80, .30)
        for i in range(3):                                                     # zzz
            v = ((t - a) * .62 + i / 3) % 1; al = cloche(v, 0, 1, .22) * (1 - entre(t, b - .1, b)); lettres(f_, 'Z', x + 40 + 90 * v + 14 * math.sin(v * 9), y - 60 - 210 * v, 84, (255, 255, 255), .45 + .75 * v, .2 * math.sin(v * 6), al, 'titre', 7)
    if reveil > 0:
        sa = ressort(entre(t, b + .07, b + .42), 2.6); saut = math.sin(math.pi * entre(t, b + .07, b + .34)); pt = bete(f_, vue, 'leo_alerte', Z.LEO_X - .012 * sa, Z.SOL - .022 * saut, None, mel, t, souffle=.012, ey=mix(.80, 1, sa), ombre_f=.42 - .2 * saut)
        plaie(f_, pt, 'leo_alerte', t, sortie(entre(t, b + .1, b + .4)))
    # le scorpion : il approche, arme sa queue, frappe, s'enfuit
    mar, fuite = doux(entre(t, a + .15, b - .50)), entree(entre(t, b + .50, b + 1.9)); x = mix(1.12, Z.PIQUE_X, mar) + fuite * .60; elan, coup, repos = sortie(entre(t, b - .52, b - .14)), entre(t, b - .11, b) ** 2, doux(entre(t, b + .16, b + .46))
    pose = entre_poses(entre_poses(entre_poses(LIGNE, ARMEE, elan), FRAPPE, coup), LIGNE, repos); court = mar < .99 or fuite > 0; av = -.016 * coup * (1 - repos)
    bete(f_, vue, 'sco_marche' if t < b - .5 else 'sco_cri', x + av, Z.SCO_Y, Z.PIQUE_L, mel, t, souffle=.0, miroir=fuite > 0, queue=pose, onde=.30 * (1 - elan) + .30 * repos, rot=(.05 * math.sin(t * 40) if fuite > 0 else .022 * math.sin(t * 34)) * court + .05 * elan * (1 - coup) - .04 * coup * (1 - repos), ey=1 + .035 * abs(math.sin(t * 29)) * court)
    if t >= b - .02:
        ix, iy = pt(*Z.BETES['leo_alerte' if reveil > .5 else 'leo_dort']['patte']); eclats(f_, ix, iy, t - b, 18, 50, 330, (1, .32, .26), .5, 11); g = max(0, 1 - (t - b) / .22); lueur(f_, ix, iy, 700, (1, .75, .7), .8 * g, 1.5); f_ += .30 * g ** 2 * np.array([1, .8, .78], np.float32)
    return fini(f_, .62, .24)

# ------------------------------------------------------------------ 4. le cri du scorpion
_env = None
def voix_forte(t):
    """volume de la voix à l'instant t (0..1), pour ouvrir la bouche au bon moment"""
    global _env
    if _env is None:
        _env = np.asarray(json.load(open(os.path.join(ICI, 'son', 'volume.json'))), np.float32)
    i = int(t * 100); return float(_env[i]) if 0 <= i < len(_env) else 0.0
def cri(t):
    a, b = T['cri0'], T['rire0']; p = entre(t, a, b); sx, sy = secousse(t, T['troisjours'], 30, .5); s2 = secousse(t, a + .05, 24, .4); v = voix_forte(t); sx += s2[0] + 7 * v * bruit(t, 24, 8); sy += s2[1] + 7 * v * bruit(t, 24, 9)
    z = mix(1.75, 1.16, sortie(entre(t, a, a + .30))) + .13 * p + .10 * sortie(entre(t, T['troisjours'], T['troisjours'] + .2)); vue = Vue(fond('dec_sol').shape, .5, .55, z, dx=sx, dy=sy)
    f_ = en_f(voir(fond('dec_sol'), vue, 2.5)); f_ = teinter(f_, mix(1, .80, p) * np.array([.92, .78, 1.0]), 1.0, 1.05); lignes_vitesse(f_, W / 2, 1160, t, .30 + .25 * v, (.10, .02, .16), .62)
    ouv = v > .16; nom = 'sco_cri' if ouv else 'sco_ferme'; e = 1 + .035 * v; mel = [('jour', 1)]
    k_ = entre(t, T['troisjours'], T['troisjours'] + .16) * (1 - .55 * doux(entre(t, T['troisjours'] + .3, b))); pose = onduler(entre_poses(LIGNE, ARMEE, .35 * k_ + .10 * bruit(t, 3, 2)), .26, t); pt = bete(f_, vue, nom, .50, Z.CRI_Y, .70, mel, t, souffle=.008, rythme=.8, rot=-.03 + .02 * bruit(t, 9, 4), ex=e, ey=e, lum=1.10, ombre_f=.5, queue=pose, onde=0); x, y = pt(*pose[-1]); lueur(f_, x, y, 330, (.35, 1, .28), .50 + .28 * math.sin(t * 9), 2.0); lueur(f_, x, y, 70, (.8, 1, .7), .8, 1.4)
    for i in range(4):                                                          # gouttes de venin
        q = ((t - a) * 1.15 + i / 4) % 1; poser_centre(f_, goutte(150), x - 24 + 20 * math.sin(i * 2.1), y + 26 + 300 * q * q, .24 * borne(q * 5), alpha=1 - entre(q, .7, 1))
    return fini(f_, 1.0, .46, (.10, .02, .16))

# ------------------------------------------------------------------ 5. le rire
def rire(t):
    a, b = T['rire0'], T['nuit0']; mel = [('jour', 1)]; o = math.cos(2 * math.pi * 2.86 * (t - a - Z.RIRES[0][4])); g = rampe(t, a + .22, a + .5); vue = cam(.42, 1.52 + .12 * entre(t, a, b), dy=4 * o * g)
    f_ = lac(t, vue, mel); reflets(f_, t, vue, Z.EAU, force=.5); lueur(f_, W * .7, 260, 620, (1, .95, .75), .22, 2); fu = entre(t, a, a + 1.5)
    if fu < 1: bete(f_, vue, 'sco_marche', Z.SCO_X + .06 + .4 * entree(fu), Z.SCO_Y, Z.SCO_L, mel, t, souffle=0, miroir=True, rot=.05 * math.sin(t * 38))
    m = (.5 - .5 * o) * g; pt = bete(f_, vue, 'leo_rit', Z.LEO_X, Z.SOL, None, mel, t, souffle=0, ey=1 + .016 * o * g, torsions=[(*Z.TETE['leo_rit'], -.05 * o * g, 0, -.012 * abs(o) * g), (*Z.MACHOIRE, -.21 * m, 0, -.033 * m)]); plaie(f_, pt, 'leo_rit', t, .28)
    for i, (x, y, s, r, tt) in enumerate(Z.RIRES):
        q = entre(t, a + tt - .04, a + tt + .16)
        if q > 0: lettres(f_, 'HA !', x, y - 34 * entre(t, a + tt, a + tt + 1.6), s, (255, 214, 92), mix(.3, 1, ressort(q, 2.6)), r + .05 * math.sin(t * 9 + i), 1 - entre(t, a + tt + 1.3, a + tt + 1.65))
    return fini(f_, .5, .22)

# ------------------------------------------------------------------ 6. la nuit, la phrase revient
def nuit(t):
    a, b = T['nuit0'], T['matin0']; n = doux(entre(t, a, a + .95)); mel = [('jour', 1 - n), ('nuit', n)]; p = entre(t, a, b); m = rampe(t, T['mal'], T['mal'] + .4)
    ba = sum(max(0, 1 - abs(t - c - .06) / .16) for c in T['coeur']); vue = cam(.42 + .05 * m, 1.50 + .08 * p + .16 * doux(entre(t, T['mal'], b)) + .012 * ba)
    f_ = lac(t, vue, mel); etoiles(f_, t, n * .95); reflets(f_, t, vue, Z.EAU, (.7, .8, 1), force=.35 * n + .4 * (1 - n))
    constellation(f_, 585, 520, 500, doux(entre(t, T['constel'], T['constel'] + 1.6)), t, n * (1 - .35 * m))
    e = rampe(t, a + .45, a + .85); 
    if e < 1: bete(f_, vue, 'leo_alerte', Z.LEO_X, Z.SOL, None, mel, t, 1 - e if e > 0 else 1)
    if e > 0: pt = bete(f_, vue, 'leo_inquiet', Z.LEO_X, Z.SOL, None, mel, t, e, lum=1.12, souffle=.014, rythme=2.2, dx=tremble(t, 2.2, 13) * m); plaie(f_, pt, 'leo_inquiet', t, .25 + m * (.75 + .5 * ba), 78 + 34 * ba * m)
    for i, (txt, x, y, u, tail) in enumerate((('« trois jours… »', 275, 700, .15, 60), ('« trois jours… »', 335, 850, 1.10, 53), ('« trois jours… »', 265, 985, 2.10, 46))):  # l'écho de la phrase
        q = t - T['constel'] - u
        if 0 < q < 2.4: al = cloche(q, 0, 2.4, .6) * .85 * n; lettres(f_, txt, x + 26 * math.sin(t * .9 + i * 2), y - 34 * q, tail, (176, 255, 150), .92 + .06 * q, .05 * math.sin(t * 1.1 + i), al, 'conte', 3, (16, 40, 26))
    f_ = f_ * (1 - .10 * m * (1 - ba)); return fini(f_, .85 + .15 * m, .30 * n + .2, (.03, .02, .10))

# ------------------------------------------------------------------ 7. le matin, obsédé par sa plaie
def matin(t):
    a, b = T['matin0'], T['cerf0']; p = entre(t, a, b); mel = [('jour', .52 + .40 * p), ('soir', .48 - .40 * p)]; vue = cam(.42, 1.46 + .24 * doux(p)); f_ = lac(t, vue, mel); reflets(f_, t, vue, Z.EAU, (1, .9, .8), force=.5)
    rayons_lumiere(f_, *pti(vue, *Z.SOLEIL), t, .32, (1, .84, .58)); pt = bete(f_, vue, 'leo_assis', Z.LEO_X + .02, Z.SOL, .385, mel, t, souffle=.008); x, y = plaie(f_, pt, 'leo_assis', t, .95, 78)
    g = np.hypot((_XX - x) / 620, (_YY - y) / 620); g = cv2.resize(np.clip(g - .55, 0, 1).astype(np.float32), (W, H))[..., None] * .50 * doux(p); f_ *= 1 - g; f_ += g * np.array([.10, .04, .14], np.float32)   # tout le reste s'efface
    poussieres(f_, t, 22, force=.4); return fini(f_, .55, .24)
_YY, _XX = np.mgrid[0:H:8, 0:W:8].astype(np.float32)

# ------------------------------------------------------------------ 8. la proie passe
def proie(t):
    a, b = T['cerf0'], T['jour3']; p = entre(t, a, b); mel = [('jour', 1)]; vue = cam(.46, 1.34 + .18 * doux(entre(t, T['sablier'] - .3, b))); f_ = lac(t, vue, mel); reflets(f_, t, vue, Z.EAU, force=.5); lueur(f_, W * .75, 260, 620, (1, .95, .75), .2, 2)
    q = entre(t, a, T['cerf1']); x = mix(-.42, 1.40, q); pas = 2 * math.pi * (t - a) * 1.75
    pt = bete(f_, vue, 'leo_las', Z.LEO_X, Z.SOL - .004, None, mel, t, souffle=.012, rythme=3.6); plaie(f_, pt, 'leo_las', t, .8)
    if q < 1:
        j = [(cx, cy, rx, ry, vx, vy, s_ * .155 * math.sin(pas + ph), 0, 0) for cx, cy, rx, ry, vx, vy, s_, ph in Z.PATTES_CERF]; j.append((*Z.TETE['cerf'], .035 * math.sin(pas * 1.0), 0, 0))
        bete(f_, vue, 'cerf', x, Z.SOL + .050 - .004 * abs(math.sin(pas)), .56, mel, t, souffle=0, torsions=j, rot=.008 * math.sin(pas))
    s = T['sablier']; q2 = entre(t, s, s + .32); al = 1 - entre(t, d('10') - .02, d('10') + .16)
    if q2 > 0 and al > 0:
        im, c, tip = bulle_pensee(190, 165, -1); hx, hy = pt(.74, .28); hx += 34; hy -= 58 + 8 * math.sin(t * 2.2); bulle(f_, im, tip, hx, hy, q2, 0, 1, al); k = ressort(q2); poser_centre(f_, sablier(entre(t, s + .2, s + 2.8), 200), hx + (c[0] - tip[0]) * k, hy + (c[1] - tip[1]) * k, k, .10 * math.sin(t * 2.6), al)
    f_ = teinter(f_, (1, 1, 1), 1 - .30 * entre(t, d('10') - .1, b)); return fini(f_, .6, .24)

# ------------------------------------------------------------------ 9. le lac à un pas
def soif(t):
    a, b = T['jour3'], T['nuit3']; p = entre(t, a, b); mel = [('soir', 1)]; q = doux(entre(t, mot('11', 'lac') - .25, mot('11', 'pas') + .45)); vue = cam(mix(.33, .47, q), 1.42 + .10 * p + .16 * q, 'dec_rive_soir', 1290, Z.RIVE_SOL)
    f_ = en_f(voir25('dec_rive_soir', vue, 0, torsions=vent(t, Z.VENT['dec_rive']) + [(.62, .30, 1.2, .34, .5, .3, 0, .0030 * (t - a), 0)])); reflet_leopard(f_, vue, t); reflets(f_, t, vue, Z.EAU_RIVE, (1, .85, .6), 46, .8)
    pt = bete(f_, vue, 'leo_faible', Z.RIVE_X, Z.RIVE_SOL, Z.RIVE_L, mel, t, souffle=.012, rythme=1.9, dx=tremble(t, 3.0, 15), cis=.006 * bruit(t, 13, 3), lum=.98, rot=.012 * math.sin(t * 1.4), ombre_f=.5); plaie(f_, pt, 'leo_faible', t, .7, 66)
    poussieres(f_, t, 18, (1, .75, .5), .4); n = doux(entre(t, b - .55, b)); f_ = f_ * (1 - .25 * n); return fini(f_, .85, .34)
def reflet_leopard(f_, vue, t):
    """le léopard à l'envers dans l'eau, avec de petites vagues"""
    s = perso('leo_faible'); h, w = s.shape[:2]; o = np.zeros_like(f_); M = mat_perso(s, vue, Z.RIVE_X, Z.RIVE_SOL + .012, Z.RIVE_L, Z.BETES['leo_faible']['ancre'], ey=-.92); poser(o, s, M, .34, (.80, .52, .72), cubique=False)
    y = np.arange(H, dtype=np.float32); d_ = (5 * np.sin(y * .11 + t * 3.1) + 3 * np.sin(y * .23 - t * 4.3)); X, Y = np.meshgrid(np.arange(W, dtype=np.float32), y); o = cv2.remap(o, X + d_[:, None], Y, cv2.INTER_LINEAR)
    a = np.zeros((H, W), np.uint8); cv2.fillPoly(a, [np.array([vue.pt(x * vue.w, y_ * vue.h) for x, y_ in Z.RIVE_EAU], np.int32)], 255); a = cv2.GaussianBlur(a, (0, 0), 3).astype(np.float32)[..., None] / 255; c = np.clip(o.max(2, keepdims=True) * 3, 0, .34) * a; f_ *= 1 - c; f_ += o * a; return f_

# ------------------------------------------------------------------ 10. la dernière nuit
def derniere(t):
    a, b = T['nuit3'], T['retour_sco']; p = entre(t, a, T['noir']); y = T['yeux']; vue = Vue(fond('leo_visage').shape, *Z.VISAGE_C, 1.06 + .16 * p)
    q = max(.50 * cloche(t, a + .55, a + 1.15, .25), doux(entre(t, y, y + 1.05))); vie = 1 - doux(entre(t, y + .6, y + 1.7)); r = math.sin((t - a) * 2.3) * vie                       # un battement lourd, puis les yeux se ferment ; le souffle s'arrête
    ts = [(.30, .62, .46, .24, .30, .74, 0, 0, -.0045 * r), (.54, .47, .38, .25, .42, .64, .030 * doux(entre(t, y, y + 1.4)) + .004 * r, 0, .004 * doux(entre(t, y, y + 1.4)))]
    f_ = en_f(voir25('leo_visage', vue, .25, torsions=ts, image=fermer(q, entre(t, y + .85, T['noir'] + .15)))); etoiles(f_, t, .55, 0, 700); u = entre(t, a + .7, a + 1.25)
    if 0 < u < 1:                                                               # une étoile file
        for k in range(14): v = u - k * .018; lueur(f_, mix(900, 240, v), mix(230, 520, v), 14 - k * .7, (1, 1, 1), max(0, cloche(u, 0, 1, .2)) * (1 - k / 14), 1.6) if v > 0 else None
    n = doux(entre(t, T['noir'] - .55, T['noir'] + .25)); f_ = f_ * (1 - n); return fini(f_, 1.0, .34 * (1 - n), (.02, .01, .07))

# ------------------------------------------------------------------ 11. le scorpion revient, le mensonge
@functools.lru_cache(maxsize=32)
def menteur(n):
    """le scorpion qui ment : son nez pousse le long de son axe (n : 0 à 24)"""
    s = perso('sco_menteur'); h, w = s.shape[:2]; o = cv2.resize(perso('sco_marche'), (w, h), interpolation=cv2.INTER_AREA); (x0, y0), (x1, y1) = Z.NEZ; y, x = np.mgrid[0:h, 0:w].astype(np.float32); x -= x0 * w; y -= y0 * h
    ax, ay = (x1 - x0) * w, (y1 - y0) * h; l = math.hypot(ax, ay); a, b = (x * ax + y * ay) / l, (y * ax - x * ay) / l                    # a : le long du nez, b : en travers
    m = np.clip((a - l * n / 24) / 5, 0, 1) * np.clip(((Z.NEZ_L - (Z.NEZ_L - .012) * np.clip(a / l, 0, 1)) * w - np.abs(b)) / 5, 0, 1); m = cv2.GaussianBlur(m, (0, 0), 1.5)[..., None]
    r = np.clip((a + 4) / 26, 0, 1) * np.clip((l - a) / 4, 0, 1) * np.clip(((.030 - .026 * np.clip(a / l, 0, 1)) * w - np.abs(b)) / 3 + .5, 0, 1); r = cv2.GaussianBlur(r, (0, 0), 1.2)[..., None]; k = np.array([2.5, 1.35, 1.35, 1], np.float32)   # le nez en rose, pour qu'il se voie
    s = s * (1 - r) + np.minimum(s * k, s[..., 3:]) * r; return s * (1 - m) + o * m
def dans_bulle(im, spr, x, y, e):
    """dessine spr dans la bulle im, découpé par son contour ; (x, y) : où tombe le coin haut gauche du dessin"""
    m = ((im[..., :3].min(2) > .86) & (im[..., 3] > .99)).astype(np.uint8); n, l, st, _ = cv2.connectedComponentsWithStats(m); m = cv2.erode((l == 1 + st[1:, 4].argmax()).astype(np.uint8), np.ones((3, 3), np.uint8)); m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), .8)[..., None]
    c = cv2.warpAffine(spr, np.array([[e, 0, x], [0, e, y]], np.float32), (im.shape[1], im.shape[0]), flags=cv2.INTER_AREA) * m; return im * (1 - c[..., 3:]) + c
def retour(t):
    a, b = T['retour_sco'], T['plaie']; p = entre(t, a, b); mel = AUBE; su = T['surpris']; sx, sy = secousse(t, su, 12, .3); vue = cam(.49 + .02 * doux(p), 1.28 + .10 * doux(entre(t, a, su + .4)), dx=sx, dy=sy)
    f_ = lac(t, vue, mel); reflets(f_, t, vue, Z.EAU, (1, .85, .75), force=.5); rayons_lumiere(f_, *pti(vue, *Z.SOLEIL), t, .30, (1, .80, .60)); pt = bete(f_, vue, 'leo_mort', Z.LEO_X - .03, Z.SOL, None, mel, t, souffle=0)
    q = doux(entre(t, a + .2, su - .15)); x = mix(1.10, Z.SCO_X + .015, q)
    if t < su: bete(f_, vue, 'sco_marche', x, Z.SCO_Y, Z.SCO_L, mel, t, souffle=0, rot=.03 * math.sin(t * 34) * (q < .99), ey=1 + .03 * abs(math.sin(t * 27)))
    else:
        ps = bete(f_, vue, 'sco_surpris', x, Z.SCO_Y, Z.SCO_L * 1.05, mel, t, souffle=.012, rythme=1.1, ey=mix(.8, 1, ressort(entre(t, su, su + .3), 3)), dx=tremble(t, 2.2, 18), queue=entre_poses(LIGNE, ARMEE, .45 * ressort(entre(t, su, su + .3), 2.5)), onde=.12); hx, hy = ps(.33, .36)
        for i in (0, 1):
            e = entre(t, su + i * .10, su + i * .10 + .2)
            if e > 0: lettres(f_, '!', hx - 30 + 58 * i, hy - 70 - 8 * abs(math.sin(t * 7 + i)), 128, (255, 206, 74), mix(.2, 1, ressort(e, 3)), .12 * (i * 2 - 1), 1 - entre(t, T['menti'], T['menti'] + .2), 'titre', 8)
    # bulle 1 : le menteur au long nez ; bulle 2 : le léopard, une goutte ridicule
    bx, by = W * .70, vue.pt(0, (Z.SOL - .155) * vue.h)[1]; m = T['menti']; v = T['bulle_venin']; al1 = 1 - entre(t, v - .16, v - .02)
    if t > m and al1 > 0:
        q = entre(t, m, m + .3); im, c, tip = bulle_pensee(290, 212, 1); z = menteur(round(24 * sortie(entre(t, T['nez'], T['nez'] + .55)))); e = 760 / z.shape[1]; im = dans_bulle(im, cv2.resize(z, None, fx=e, fy=e, interpolation=cv2.INTER_AREA), c[0] - .255 * 760, c[1] - .600 * e * z.shape[0], 1); bulle(f_, im, tip, bx, by + 7 * math.sin(t * 2.3), q, .012 * math.sin(t * 5), 1, al1)
    if t > v:
        q = entre(t, v, v + .3); im, c, tip = bulle_pensee(300, 215, 1); yb = by + 7 * math.sin(t * 2.3); bulle(f_, im, tip, bx, yb, q); k = ressort(q); cx, cy = bx + (c[0] - tip[0]) * k, yb + (c[1] - tip[1]) * k; l = perso('leo_debout'); g = T['ploc']; reb = .05 * math.sin(entre(t, g, g + .25) * math.pi)
        poser_centre(f_, l, cx - 26, cy + 12, 420 / l.shape[1] * k * (1 + reb * .4), 0, borne(q * 2), 420 / l.shape[1] * k * (1 - reb)); u = entre(t, v + .25, g); xg, yg = cx + mix(190, 60, u), cy - 150 + 128 * entree(u)
        if t < g: poser_centre(f_, goutte(150), xg, yg, .30 * k * borne(q * 2), .3)
        else:
            w = entre(t, g, g + .45)
            for i in range(7): an = -math.pi * (.12 + .76 * i / 6); r = 16 + 92 * sortie(w); poser_centre(f_, goutte(150), cx + 60 + math.cos(an) * r, cy - 22 + math.sin(an) * r * .8 + 60 * w * w, .10 * (1 - w), alpha=1 - w)
    return fini(f_, .62, .26)

# ------------------------------------------------------------------ 12. la plaie refermée
def gueri(t):
    a, b = T['plaie'], T['verite']; p = entre(t, a, b); g = T['gueri']; q = doux(entre(t, g - .1, g + .55)); vue = Vue(fond('patte_plaie').shape, *Z.PATTE_C, 1.24 + .26 * doux(p)); f_ = en_f(voir25('patte_plaie', vue, .3)) * (1 - q) if q < 1 else 0
    if q > 0: f_ = f_ + en_f(voir25('patte_guerie', vue, .3)) * q
    x, y = vue.pt(Z.PATTE_P[0] * vue.w, Z.PATTE_P[1] * vue.h); rougeur(f_, x, y, 250, t, 1.0 * (1 - q)); lueur(f_, x, y, 420, (1, .90, .55), .60 * cloche(t, g - .05, g + 1.0, .3), 2)
    etincelles(f_, x, y, t - g, 26, 300); poussieres(f_, t, 20, force=.4); return fini(f_, .7, .30)
def etincelles(f_, x, y, t, n=24, r=280, coul=(1, .92, .62), dur=1.3, graine=6):
    if not 0 < t < dur + .4: return f_
    g = np.random.default_rng(graine)
    for i in range(n):
        a, m, ret, s = g.uniform(0, 6.28), g.uniform(.25, 1), g.uniform(0, .35), g.uniform(10, 26); q = entre(t, ret, ret + dur * .8)
        if 0 < q < 1: px, py = x + math.cos(a) * r * m * sortie(q), y + math.sin(a) * r * m * sortie(q) - 70 * q; k = math.sin(math.pi * q); lueur(f_, px, py, s * 2.2, coul, k, 1.9); lueur(f_, px, py, s * 3.6, (1, 1, .9), k * .8, 1.2, ry=2.2); lueur(f_, px, py, 2.2, (1, 1, .9), k * .8, 1.2, ry=s * 3.6)
    return f_

# ------------------------------------------------------------------ 13. la vérité : la phrase s'envole en poussière
_txt = None
def _phrase():
    global _txt
    if _txt is None:
        L = ('« Mon venin', 'te tuera… »'); ims = [mot_img(x, 'conte', 128, (190, 255, 160), 4, (14, 46, 26), .5, 6, 14)[0] for x in L]; w = max(i.shape[1] for i in ims); h = 150; can = np.zeros((h * 2 + 80, w, 4), np.float32)
        for k, i in enumerate(ims): x0 = (w - i.shape[1]) // 2; z = can[k * h:k * h + i.shape[0], x0:x0 + i.shape[1]]; z *= 1 - i[:z.shape[0], :, 3:]; z += i[:z.shape[0]]
        g = np.random.default_rng(9); n1 = cv2.resize(g.uniform(0, 1, (can.shape[0] // 5, w // 5)).astype(np.float32), (w, can.shape[0]), interpolation=cv2.INTER_CUBIC); _txt = can, n1
    return _txt
def verite(t):
    a, b = T['verite'], T['toi']; p = entre(t, a, b); mel = [('soir', 1)]; e = T['envol']; vue = cam(.485, mix(1.62, 1.20, doux(p)), 'dec_lac_soir'); f_ = lac(t, vue, mel); reflets(f_, t, vue, Z.EAU, (1, .8, .6), force=.45)
    pt = bete(f_, vue, 'leo_mort', Z.LEO_X - .03, Z.SOL, None, mel, t, souffle=0, lum=1.05); contre_jour(f_, vue); bete(f_, vue, 'sco_ferme', Z.SCO_X, Z.SCO_Y, Z.SCO_L, mel, t, rythme=2, lum=1.5); can, n1 = _phrase(); q = entre(t, mot('16', 'seule') - .15, mot('16', 'seule') + .45)
    if q > 0:
        u = entre(t, e, e + .85); h, w = can.shape[:2]; X = np.linspace(0, 1, w, dtype=np.float32)[None]; s = can
        if u > 0: s = can * np.clip((n1 * .55 + X * .45 + .02 - u * 1.12) * 9, 0, 1)[..., None]
        cx, cy = W / 2 + 12 * math.sin(t * .8), 860 - 14 * math.sin(t * 1.1); lueur(f_, cx, cy, 560, (.30, .95, .28), .26 * q * (1 - u), 2.2); poser_centre(f_, s, cx + 40 * u * u, cy - 26 * u, mix(.9, 1, sortie(q)) * (1 + .02 * math.sin(t * 6)), 0, q)
        if u > 0:
            g = np.random.default_rng(5)
            for i in range(120):
                x0, y0, v, ph = g.uniform(-.48, .48), g.uniform(-.42, .42), g.uniform(.6, 1.5), g.uniform(0, 6.28); dq = entre(t, e + (x0 + .5) * .55, e + (x0 + .5) * .55 + .9)
                if 0 < dq < 1: lueur(f_, cx + x0 * w + 330 * v * dq ** 1.3, cy + y0 * h * .75 - 190 * v * dq + 24 * math.sin(ph + 6 * dq), 11 * (1 - dq) + 5, (.66, 1, .52), (1 - dq) * .95, 1.4)
    n = doux(entre(t, b - .25, b)); f_ = f_ * (1 - .5 * n); return fini(f_, .85, .36)

# ================================================================== LA PARTIE HUMAINE
def plan(nom, t, a, b, c0, c1, z0, z1, relief=.35, torsions=(), flou=0, sec=(0, 0), courbe=doux):
    """plan illustré avec relief, de (c0, z0) à (c1, z1)"""
    p = courbe(entre(t, a, b)); vue = Vue(fond(nom).shape, mix(c0[0], c1[0], p), mix(c0[1], c1[1], p), mix(z0, z1, p), dx=sec[0], dy=sec[1]); return en_f(voir25(nom, vue, relief, px=.010 * (p - .5), torsions=torsions, flou=flou)), vue
def pti(vue, x, y): return vue.pt(x * vue.w, y * vue.h)
def balance(t, tab): return [(cx, cy, rx, ry, vx, vy, a * math.sin(t * v + ph), dx * math.sin(t * v + ph), dy * math.sin(t * v + ph)) for cx, cy, rx, ry, vx, vy, a, dx, dy, v, ph in tab]

def ettoi(t):
    a, b = T['toi'], T['reve']; f_, vue = plan('h1_trio', t, a, b, *Z.TRIO, .42, torsions=balance(t, Z.VIE['h1_trio']) + [(x, y - .06, .13, .24, x, y + .20, .030 * math.exp(-5 * (t - u)) * math.sin(20 * (t - u)), 0, 0) for (x, y), u in zip(Z.COEURS, T['dards']) if t > u]); poussieres(f_, t, 26, force=.45)
    for i, (x, y) in enumerate(Z.COEURS):
        q = t - T['dards'][i]
        if q > 0: px, py = pti(vue, x, y); eclats(f_, px, py, q, 12, 20, 170, (.62, 1, .42), .45, 8, 3 + i); k = ressort(borne(q / .3), 2); lueur(f_, px, py, 190 * k, (.35, 1, .25), .62 + .2 * math.sin(t * 6 + i), 1.9); dard(f_, px, py, .60 * vue.z / Z.TRIO[3] * k, -.95 + .10 * math.exp(-4 * q) * math.sin(26 * q))
    s = sum(max(0, 1 - (t - x) / .12) for x in T['dards'] if t > x); f_ *= 1 - .10 * min(1, s); return fini(f_, .75, .34)
@functools.lru_cache(maxsize=1)
def _aiguillon():
    """le bout de la queue du scorpion, découpé dans son dessin ; renvoie (image, pointe du dard)"""
    s = perso('sco_ferme'); h, w = s.shape[:2]; m = np.zeros((h, w), np.uint8); cv2.fillPoly(m, [np.array([(x * w, y * h) for x, y in ((.64, -.01), (1.0, -.01), (1.0, .213), (.932, .262), (.893, .248), (.855, .172), (.80, .20), (.64, .20))], np.int32)], 255)
    s = s * cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 1.2)[..., None]; x0, x1, y1 = int(.64 * w), int(.985 * w), int(.28 * h); s = cv2.resize(s[:y1, x0:x1], None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA); return s, ((.664 * w - x0) / 2, .131 * h / 2)
def dard(f_, x, y, e, rot=0.0):
    """l'aiguillon planté dans la poitrine, pointe en (x, y)"""
    s, (px, py) = _aiguillon(); c, n = math.cos(rot) * e, math.sin(rot) * e; return poser(f_, s, np.array([[c, -n, x - c * px + n * py], [n, c, y - n * px - c * py]], np.float32))

def reve(t):
    a, b = T['reve'], T['marchand']; f_, vue = plan('h2a_reve', t, a, b, *Z.REVE, .4, torsions=balance(t, Z.VIE['h2a_reve'])); rayons_lumiere(f_, W * .8, 60, t, .28); q = entre(t, a + .12, a + .42)
    if q > 0:                                                                   # le rêve de boulangerie dans une bulle
        im, c, tip = bulle_pensee(288, 180, -1); x, y = pti(vue, *Z.REVE_TETE); y += 8 * math.sin(t * 2.2); bulle(f_, im, tip, x, y, q); k = ressort(q); cx, cy = x + (c[0] - tip[0]) * k, y + (c[1] - tip[1]) * k; m = medaillon('h8a_boulangerie', Z.MEDAILLON, 440, 268); poser_centre(f_, m, cx, cy, k * (1 + .012 * math.sin(t * 3)), 0, borne(q * 2)); etincelles(f_, cx, cy, t - a - .3, 16, 330)
    return fini(f_, .55, .20)
@functools.lru_cache(maxsize=4)
def medaillon(nom, cad, w, h):
    im = fond(nom); H0, W0 = im.shape[:2]; x0, y0, x1, y1 = int(cad[0] * W0), int(cad[1] * H0), int(cad[2] * W0), int(cad[3] * H0); z = cv2.resize(im[y0:y1, x0:x1], (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); r = ((xx - w / 2) / (w / 2)) ** 4 + ((yy - h / 2) / (h / 2)) ** 4; a = np.clip((1 - r) * 9, 0, 1)[..., None]; z = z * 1.04 + .02; return np.dstack([np.clip(z, 0, 1) * a, a])

def marchand(t):
    a, b = T['marchand'], T['depart']; sx, sy = secousse(t, a + .05, 18, .4); s2 = secousse(t, d('19') + .1, 12, .4); f_, vue = plan('h2b_marchand', t, a, b, *Z.MARCHAND, .45, torsions=balance(t, Z.VIE['h2b_marchand']), sec=(sx + s2[0], sy + s2[1])); 
    for i, c in enumerate(Z.DARDS): lueur(f_, *pti(vue, *c), 250, (.30, 1, .35), .42 + .20 * math.sin(t * 7 + i * 1.7), 2)                    # les pointes qui luisent
    q = entre(t, d('19') - .01, d('19') + .27)
    if q > 0: im, tip = bulle_parole("Tu n’y arriveras|jamais !", 70, 1); x, y = pti(vue, *Z.MARCHAND_B); bulle(f_, im, tip, x, y, q, .012 * math.sin(t * 5), 1 + .02 * voix_forte(t))
    return fini(f_, .85, .22)
def depart(t):
    a, b = T['depart'], T['place']; f_, vue = plan('h2c_part', t, a, b, *Z.DEPART, .25, torsions=balance(t, Z.VIE['h2c_part'])); f_ = teinter(f_, (.94, .96, 1.04), .86); feuilles(f_, t, 4, 7, (170, 120, 90), .7); return fini(f_, .9, .36)
def place(t):
    a, b = T['place'], T['silence']; f_, vue = plan('h3a_place', t, a, b, *Z.PLACE, .4, torsions=balance(t, Z.VIE['h3a_place']))
    for i, (x, y, r, tt) in enumerate(Z.HAHA):
        q = entre(t, a + tt, a + tt + .2)
        if q > 0: px, py = pti(vue, x, y); lettres(f_, 'HA !', px, py - 22 * (t - a - tt), 92, (255, 226, 130), mix(.3, 1, ressort(q, 2.6)), r + .06 * math.sin(t * 12 + i), 1 - entre(t, a + tt + .9, a + tt + 1.2))
    return fini(f_, .6, .24)
def silence(t):
    a, b = T['silence'], T['age']; f_, vue = plan('h3b_silence', t, a, b, *Z.SILENCE, .5, torsions=balance(t, Z.VIE['h3b_silence'])); f_ = teinter(f_, (.93, .95, 1.05), .80); g = larme()
    for i, c in enumerate(Z.LARMES):                                             # les larmes qui coulent
        for j in range(2): v = ((t - a) * .85 + i * .45 + j * .5) % 1; x, y = pti(vue, *c); poser_centre(f_, g, x + (-10 if i == 0 else 8) * v, y + 18 + 190 * v * v, .34 * borne(v * 5), 0, .95 * (1 - entre(v, .62, .86)))
    return fini(f_, 1.0, .40)
def age(t):
    a, b = T['age'], T['etagere']; f_, vue = plan('h4a_age', t, a, b, *Z.AGE, .16, torsions=balance(t, Z.VIE['h4a_age'])); poussieres(f_, t, 16, force=.4); q = entre(t, T['age_bulle'], T['age_bulle'] + .28)
    if q > 0: im, tip = bulle_parole("À ton âge,|c’est trop tard !", 68, 1); x, y = pti(vue, *Z.AGE_B); bulle(f_, im, tip, x, y, q, .012 * math.sin(t * 5), 1 + .02 * voix_forte(t))
    return fini(f_, .7, .20)
def etagere(t):
    a, b = T['etagere'], T['cafe']; f_, vue = plan('h4b_etagere', t, a, b, *Z.ETAGERE, .35, torsions=balance(t, Z.VIE['h4b_etagere'])); poussieres(f_, t, 40, (1, .9, .7), .65, 4, 10, 6, (120, 300, 960, 1300)); f_ = teinter(f_, (.96, .95, 1.0), .9); return fini(f_, .95, .34)
def vapeur(f_, vue, pts, t, k=1.0):
    for i, (x, y) in enumerate(pts):
        px, py = pti(vue, x, y)
        for j in range(5): v = ((t * .55 + j / 5 + i * .3) % 1); lueur(f_, px + 16 * math.sin(v * 7 + i), py - 120 * v, 22 + 26 * v, (1, 1, 1), .30 * k * math.sin(math.pi * v), 1.6)
    return f_
def cafe(t):
    a, b = T['cafe'], T['sac']; f_, vue = plan('h5a_cafe', t, a, b, *Z.CAFE, .4, torsions=balance(t, Z.VIE['h5a_cafe'])); vapeur(f_, vue, Z.VAPEUR, t); return fini(f_, .55, .28)
def sac(t):
    a, b = T['sac'], T['nocebo']; pas = (t - a - .35) / .62; ch = math.exp(-((pas % 1) * 5)) if pas > 0 else 0; f_, vue = plan('h5b_sac', t, a, b, *Z.SAC, .35, torsions=balance(t, Z.VIE['h5b_sac']), sec=(0, 9 * ch)); x, y = pti(vue, *Z.SAC_T); q = entre(t, a + .15, a + .5)
    y += 5 * math.sin(t * 5.07); lueur(f_, x, y, 330, (.30, .95, .28), .24 * q, 2.0)
    for k, l in enumerate(("« Tu n’y", "arriveras", "jamais ! »")): im, *_ = mot_img(l, 'conte', 76, (190, 255, 160), 5, (14, 46, 26), .5, 5, 12); e = Z.SAC_E * vue.z / Z.SAC[2]; poser_centre(f_, im, x - math.sin(Z.SAC_R) * (k - 1) * 84 * e, y + math.cos(Z.SAC_R) * (k - 1) * 84 * e, e * mix(1.25, 1, sortie(q)), Z.SAC_R + .012 * math.sin(t * 5.07), q)
    for i, c in enumerate(Z.SUEUR): v = ((t - a) * 1.15 + i * .5) % 1; px, py = pti(vue, *c); poser_centre(f_, larme(), px + (-12 + 60 * i) * v, py + 230 * v * v - 40 * v, .40 * borne(v * 6), 0, 1 - entre(v, .6, .9))                                  # la sueur
    return fini(f_, .85, .34)

def nocebo(t):
    a, b = T['nocebo'], T['espoir']; o = doux(entre(t, T['ombre'], b - .45)); fl = .5 + .5 * bruit(t, 9, 3); im, yeux, k0 = mur_ombre(t, o, fl); p = doux(entre(t, a, b)); c0, c1, z0, z1 = Z.NOCEBO
    vue = Vue(im.shape, mix(c0[0], c1[0], p), mix(c0[1], c1[1], p), mix(z0, z1, p)); f_ = en_f(voir25('h6_nocebo', vue, .15, px=.010 * (p - .5), torsions=balance(t, Z.VIE['h6_nocebo']) + [(.70, .42, .24, .24, .72, .72, .007 * o * math.sin(t * 25), 0, 0)], image=im)); f_ *= .92 + .06 * fl      # l'ombre grandit, l'homme tremble
    x, y = pti(vue, *Z.BOUGIE); lueur(f_, x, y, 420 + 40 * fl, (1, .70, .32), .42 + .12 * fl, 2); lueur(f_, x, y, 90, (1, .92, .70), .7, 1.5); m0 = mot('25', 'elle', 1); e = entre(t, m0 - .05, m0 + .30)
    if e > 0:                                                                   # les yeux de l'ombre s'allument
        for i, c in enumerate(yeux):
            x, y = pti(vue, *c); k = sortie(e) * (.92 + .08 * math.sin(t * 9)); lueur(f_, x, y, 150, (.35, 1, .25), .50 * k, 2); m = np.zeros((80, 80, 4), np.float32); cv2.ellipse(m, (40, 40), (19, max(1, int(12 * k))), 26 if i == 0 else -26, 0, 360, (1, .92, .22, 1), -1, cv2.LINE_AA); cv2.ellipse(m, (43 - 6 * i, 41), (4, max(1, int(9 * k))), 0, 0, 360, (.10, .03, .12, 1), -1, cv2.LINE_AA); poser_centre(f_, m, x, y, .72 * k0, 0, borne(e * 3))
    q = entre(t, T['titre'], T['titre'] + .30); u = entre(t, T['ombre'] - .16, T['ombre'] + .02)
    if q > 0 and u < 1: y = Z.TITRE_Y; al = borne(q * 2.5) * (1 - u); f_ *= 1 - .42 * al; lueur(f_, W / 2, y + 30, 620, (.25, .85, .25), .30 * al, 2); lettres(f_, "L’EFFET", W / 2, y - 112, 92, (255, 246, 226), mix(1.25, 1, sortie(q)), 0, al, 'titre', 8); lettres(f_, 'NOCEBO', W / 2, y + 34, 196, (190, 255, 160), mix(1.45, 1, sortie(q)) * (1 + .010 * math.sin(t * 9)), 0, al, 'titre', 11)
    return fini(f_, 1.05, .30, (.03, .01, .07))

def espoir(t):
    a, b = T['espoir'], T['paume']; sx, sy = secousse(t, a + .28, 16, .4); f_, vue = plan('h7a_colline', t, a, b, *Z.ESPOIR, .3, torsions=balance(t, Z.VIE['h7a_colline']), sec=(sx, sy)); rayons_lumiere(f_, *pti(vue, *Z.ASTRE), t, .34 + .10 * entre(t, a, b)); q = t - a - .28
    if 0 < q < .9:
        for i in range(24): x, y = pti(vue, *Z.SAC_POSE[i // 12]); r = 60 + 210 * sortie(q / .9); an = math.pi * (1 + i % 12 / 11); lueur(f_, x + math.cos(an) * r, y + math.sin(an) * r * .35, 46, (.95, .82, .62), .42 * (1 - q / .9), 1.4)
    x, y = pti(vue, *Z.SAC_MOTS); u = entre(t, a + 1.05, a + 1.95); al = entre(t, a + .10, a + .40) * (1 - doux(u))                        # la phrase du sac s'évapore
    for k, l in enumerate(("« Tu n’y", "arriveras", "jamais ! »")): im, *_ = mot_img(l, 'conte', 76, (190, 255, 160), 5, (14, 46, 26), .5, 5, 12); poser_centre(f_, im, x - .10 * (k - 1) * 48, y + (k - 1) * 48 - 46 * u, .56 * (1 + .12 * u), .10, al)
    if u > 0:
        g = np.random.default_rng(14)
        for i in range(54):
            r0, v, ph = g.uniform(0, .75), g.uniform(.7, 1.4), g.uniform(0, 6.28); dq = entre(t, a + 1.0 + r0, a + 1.9 + r0)
            if 0 < dq < 1: lueur(f_, x + g.uniform(-115, 115) + 30 * math.sin(ph + 5 * dq) + 60 * dq, y + g.uniform(-70, 70) - 420 * v * dq, 12 * (1 - dq) + 5, (.55, 1, .42), (1 - dq) * .9, 1.4)
            else: g.uniform(-115, 115); g.uniform(-70, 70)
    x, y = pti(vue, *Z.MAIN); rougeur(f_, x, y, 44, t, .95 * entre(t, a + .3, a + .6)); poussieres(f_, t, 26, (1, .9, .6), .55); return fini(f_, .5, .26)
def paume(t):
    a, b = T['paume'], T['boulangerie']; g = T['paume_ok']; f_, vue = plan('h7b_paume', t, a, b, *Z.PAUME, .35, torsions=balance(t, Z.VIE['h7b_paume'])); x, y = pti(vue, *Z.PAUME_P); q = doux(entre(t, g - .15, g + .4))
    rougeur(f_, x, y, 150, t, .85 * (1 - q)); piqure_vive(f_, x, y, 1 - q, Z.PLAIE_E * vue.z, Z.PLAIE_R)                                  # la piqûre, puis sa cicatrice
    lueur(f_, x, y, 620, (1, .90, .55), .55 * rampe(t, g - .1, g + .5), 2.0); etincelles(f_, x, y, t - g, 36, 420); rayons_lumiere(f_, *pti(vue, *Z.ASTRE_P), t, .16 + .12 * q); poussieres(f_, t, 24, (1, .92, .65), .6)
    f_ += .55 * entree(entre(t, b - .28, b)) * np.array([1, .95, .82], np.float32); return fini(f_, .5, .24)
def _eclat(f_, t, a): f_ += .55 * (1 - entre(t, a, a + .30)) ** 2 * np.array([1, .95, .82], np.float32); return f_
def boulangerie(t):
    a, b = T['boulangerie'], T['chante']; f_, vue = plan('h8a_boulangerie', t, a, b + .3, *Z.BOUL, .4, torsions=balance(t, Z.VIE['h8a_boulangerie']), courbe=sortie); x, y = pti(vue, *Z.FOUR); lueur(f_, x, y, 260, (1, .62, .25), .34 + .08 * bruit(t, 7), 2); vapeur(f_, vue, Z.PAIN, t, .8); rayons_lumiere(f_, W * .55, 40, t, .22); poussieres(f_, t, 26, force=.5); return fini(_eclat(f_, t, a), .45, .05)
def chante(t):
    a, b = T['chante'], T['voilier']; f_, vue = plan('h8b_chante', t, a, b + .3, *Z.CHANTE, .14, torsions=balance(t, Z.VIE['h8b_chante']), courbe=sortie); rayons_lumiere(f_, *pti(vue, *Z.VOIX_P), t, .30, (1, .82, .5)); poussieres(f_, t, 34, (1, .85, .5), .7); confettis(f_, t, a); return fini(_eclat(f_, t, a), .55, .05)
def confettis(f_, t, a, n=64):
    """petits papiers qui tournent en tombant (bords lissés, position au seizième de pixel)"""
    g = np.random.default_rng(12); C = np.array([(255, 200, 72), (238, 96, 88), (120, 206, 190), (255, 250, 236), (176, 132, 226)], np.float32) / 255; R = 24
    for i in range(n):
        x, y, v, ph, s, vr = g.uniform(-20, W + 20), g.uniform(-900, 900), g.uniform(260, 430), g.uniform(0, 6.28), g.uniform(12, 22), g.uniform(-3, 3); yy = y + v * (t - a) + 80; xx = x + 34 * math.sin(t * 2.2 + ph)
        if not (-R < yy < H + R and -R < xx < W + R): continue
        k = math.cos(t * 6 + ph); u, w = s * .55, s * .36 * abs(k) + .8; r = ph + vr * t; c, n_ = math.cos(r), math.sin(r); ix, iy = math.floor(xx), math.floor(yy)
        q = np.array([[(dx * u * c - dy * w * n_ + xx - ix + R) * 16, (dx * u * n_ + dy * w * c + yy - iy + R) * 16] for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))], np.int32); m = np.zeros((2 * R, 2 * R), np.uint8); cv2.fillConvexPoly(m, q, 255, cv2.LINE_AA, 4)
        x0, y0, x1, y1 = max(0, ix - R), max(0, iy - R), min(W, ix + R), min(H, iy + R)
        if x1 <= x0 or y1 <= y0: continue
        al = (m[y0 - iy + R:y1 - iy + R, x0 - ix + R:x1 - ix + R].astype(np.float32) / 255 * .95)[..., None]; z = f_[y0:y1, x0:x1]; z *= 1 - al; z += al * C[i % 5] * (.80 + .20 * k)
def mer(f_, t, vue):
    for z, n in zip(Z.EAU_MER, (40, 14, 10)): reflets(f_, t, vue, z, (1, .9, .65), n, .8)
def voilier(t):
    a, b = T['voilier'], T['fin_carte']; f_, vue = plan('h8c_voilier', t, a, b + .5, *Z.VOILIER, .4, torsions=balance(t, Z.VIE['h8c_voilier']), courbe=sortie); mer(f_, t, vue); rayons_lumiere(f_, *pti(vue, *Z.SOLEIL_MER), t, .14); return fini(_eclat(f_, t, a), .45, .05)
def fin(t):
    a = T['fin_carte']; p = entre(t, a, DUREE); f_, vue = plan('h8c_voilier', t, a - 1.6, DUREE, *Z.VOILIER_FIN, .4, torsions=balance(t, Z.VIE['h8c_voilier'])); mer(f_, t, vue); rayons_lumiere(f_, *pti(vue, *Z.SOLEIL_MER), t, .14)
    q = doux(entre(t, a, a + .5)); g = cv2.GaussianBlur(f_, (0, 0), 9) if q > .02 else f_; f_ = f_ * (1 - q) + g * q; f_ *= 1 - .20 * q
    e = entre(t, a + .12, a + .50)
    if e > 0:
        k = mix(.86, 1, ressort(e, 1.3)); al = borne(e * 2.2)
        for l, y, s, c in (("Et toi,", 600, 92, (255, 246, 226)), ("quelle phrase", 716, 116, (255, 206, 92)), ("vas-tu laisser", 842, 104, (255, 255, 255)), ("derrière toi ?", 966, 116, (255, 206, 92))): lettres(f_, l, W / 2, y, s, c, k, 0, al, 'titre', 9)
    e = entre(t, a + .75, a + 1.08)
    if e > 0: c = entre(t, T['clic'], T['clic'] + .22); s = 1 - .08 * math.sin(math.pi * c); im = bouton(t > T['clic'] + .10); poser_centre(f_, im, W / 2, 1210, mix(.5, 1, ressort(e, 1.8)) * s * (1 + .012 * math.sin(t * 5)), 0, borne(e * 2)); im2, *_ = mot_img("pour d’autres histoires", 'gras', 44, (255, 250, 238), 5, PRUNE, .5, 4, 8); poser_centre(f_, im2, W / 2, 1332, 1, 0, entre(t, a + .95, a + 1.25)); eclats(f_, W / 2, 1210, t - T['clic'] - .08, 18, 240, 420, (1, .86, .45), .5, 9)
    f_ *= 1 - doux(entre(t, DUREE - .45, DUREE - .02)); return fini(f_, .7, .10)
@functools.lru_cache(maxsize=2)
def bouton(fait):
    k = 2; txt = 'Abonne-toi'; p = police('noir', 66 * k); w, h = int(p.getlength(txt)) + 150 * k, 138 * k; m = 40 * k; im = Image.new('RGBA', (w + 2 * m, h + 2 * m), (0, 0, 0, 0)); D = ImageDraw.Draw(im); c = (52, 168, 96) if fait else (226, 52, 58)
    D.rounded_rectangle((m, m, m + w, m + h), h // 2, fill=c + (255,), outline=(255, 250, 240, 255), width=6 * k); D.text((m + w / 2, m + h / 2 - 2 * k), txt, font=p, fill=(255, 255, 255, 255), anchor='mm'); return _reduit(_np(_avec_ombre(im)))

# ------------------------------------------------------------------ enchaînement : (début, scène, transition d'entrée, durée)
SCENES = [(0, accroche, 'net', 0), (T['jour1'], fier, 'fondu', .30), (T['retour'], piqure, 'flash', .34), (T['cri0'], cri, 'zoom', .22), (T['rire0'], rire, 'zoom', .24), (T['nuit0'], nuit, 'net', 0), (T['matin0'], matin, 'fondu', .40), (T['cerf0'], proie, 'fondu', .30), (T['jour3'], soif, 'fondu', .45), (T['nuit3'], derniere, 'fondu', .50),
          (T['retour_sco'], retour, 'noir', .70), (T['plaie'], gueri, 'zoom', .26), (T['verite'], verite, 'fondu', .40), (T['toi'], ettoi, 'noir', .36), (T['reve'], reve, 'glisse', .30), (T['marchand'], marchand, 'glisse', .24), (T['depart'], depart, 'fondu', .30), (T['place'], place, 'glisse', .28), (T['silence'], silence, 'fondu', .28),
          (T['age'], age, 'glisse', .28), (T['etagere'], etagere, 'fondu', .28), (T['cafe'], cafe, 'glisse', .28), (T['sac'], sac, 'fondu', .24), (T['nocebo'], nocebo, 'noir', .44), (T['espoir'], espoir, 'flash', .42), (T['paume'], paume, 'fondu', .34), (T['boulangerie'], boulangerie, 'fondu', .16), (T['chante'], chante, 'fondu', .16), (T['voilier'], voilier, 'fondu', .16), (T['fin_carte'], fin, 'fondu', .30)]
