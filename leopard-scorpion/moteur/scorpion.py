"""Le scorpion articulé : la queue du dessin est découpée puis pliée le long d'une courbe. Elle ondule, se dresse ou frappe."""
import math, functools
import numpy as np, cv2
from base import *

# en fraction du dessin : la ligne du milieu de la queue (de l'attache au dard) et la zone à découper ; le premier anneau reste sur le corps
LIGNE = np.array([(.884, .487), (.930, .432), (.951, .307), (.921, .187), (.860, .090), (.749, .097), (.660, .134)])
ZONE = [(.858, .4215), (.868, .429), (.880, .440), (.890, .455), (.900, .478), (.905, .500), (.907, .520), (.9065, .540), (.903, .550), (.915, .600), (1.01, .600), (1.01, -.01), (.600, -.01), (.600, .250), (.700, .300), (.830, .385)]
ROTULE, TRAIT = .0500, .0080                                      # l'articulation : un disque caché sous le premier anneau ; épaisseur du trait
FRAPPE = np.array([(.884, .487), (.950, .300), (.860, .060), (.590, -.070), (.310, .000), (.140, .250), (.070, .560)])          # au-dessus du dos et de la tête, jusque devant les pinces
ARMEE = np.array([(.884, .487), (.965, .440), (1.050, .320), (1.080, .170), (1.030, .040), (.930, -.020), (.850, .030)])        # l'élan, en arrière
MARGE = (.22, .24, .16, .04)                                     # place autour du dessin : gauche, haut, droite, bas
N = 96

def _lisse(P, n=420):
    """courbe de Catmull-Rom qui passe par les points"""
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); out = []; m = len(P) - 1
    for u in np.linspace(0, m, n): i = min(int(u), m - 1); v = u - i; a, b, c, d = Q[i:i + 4]; out.append(.5 * (2 * b + (c - a) * v + (2 * a - 5 * b + 4 * c - d) * v * v + (3 * b - a - 3 * c + d) * v ** 3))
    return np.array(out)
def _abscisse(C): return np.concatenate([[0], np.cumsum(np.hypot(*np.diff(C, axis=0).T))])
def _a(C, S, s): return np.stack([np.interp(s, S, C[:, 0]), np.interp(s, S, C[:, 1])], 1)

@functools.lru_cache(maxsize=16)
def _pieces(nom, ech):
    """corps et queue séparés, posés dans une image plus grande"""
    spr = perso(nom); spr = cv2.resize(spr, None, fx=ech, fy=ech, interpolation=cv2.INTER_AREA) if ech < 1 else spr; h, w = spr.shape[:2]; g, t, d, b = (int(w * MARGE[0]), int(h * MARGE[1]), int(w * MARGE[2]), int(h * MARGE[3]))
    m = np.zeros((h * 2, w * 2), np.uint8); cv2.fillPoly(m, [np.array([(x * w * 2, y * h * 2) for x, y in ZONE], np.int32)], 255); m = (cv2.resize(m, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255)[..., None]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); r = np.hypot(x - LIGNE[0][0] * w, y - LIGNE[0][1] * h); D = lambda q: np.clip(q * w - r + .5, 0, 1)[..., None]; coul = spr[int(.475 * h):int(.490 * h), int(.918 * w):int(.930 * w), :3].mean((0, 1))
    rot = np.dstack([D(ROTULE - TRAIT) * coul, D(ROTULE)]); q = spr * m; q = q + rot * (1 - q[..., 3:]); c = spr * (1 - m)
    G = lambda im: cv2.copyMakeBorder(im, t, b, g, d, cv2.BORDER_CONSTANT, value=0); return G(c), G(q), (w, h, g, t)

def onduler(P, onde, t, ratio=.742):
    """balancement : chaque anneau tourne un peu plus que le précédent, avec du retard ; ratio : hauteur / largeur du dessin"""
    if not onde: return P
    P = P * (1, ratio)
    for i in range(2, len(P)): a = onde * .42 * math.sin(t * 2.6 - i * .55); c, s = math.cos(a), math.sin(a); v = P[i:] - P[i - 1]; P[i:] = P[i - 1] + np.stack([c * v[:, 0] - s * v[:, 1], s * v[:, 0] + c * v[:, 1]], 1)
    return P / (1, ratio)
def scorpion(nom, pose=None, ech=.6, onde=0.0, t=0.0):
    """renvoie le dessin du scorpion avec sa queue dans la pose voulue (points en fraction du dessin) ; onde : ampleur du balancement"""
    corps, queue, (w, h, g, m) = _pieces(nom, ech); K, O = np.array([w, h], np.float64), np.array([g, m], np.float64); src = _lisse(LIGNE * K + O); P = onduler(LIGNE if pose is None else pose, onde, t, h / w) * K
    dst = _lisse(P + O); Ss, Sd = _abscisse(src), _abscisse(dst); Ls, Ld = Ss[-1], Sd[-1]; bout, pied = .33 * Ls, .06 * Ls    # l'attache et le dard gardent leur forme, le reste s'étire
    sd = np.linspace(0, Ld, N); Cd = _a(dst, Sd, sd); Td = np.gradient(Cd, axis=0); Td /= np.hypot(*Td.T)[:, None]; dT = np.gradient(Td, axis=0) / (Ld / (N - 1)); courb = -dT[:, 0] * Td[:, 1] + dT[:, 1] * Td[:, 0]
    Ts = np.gradient(src, Ss, axis=0); Ts /= np.hypot(*Ts.T)[:, None]; H0, W0 = corps.shape[:2]; gx, gy = grille(8, H0, W0); X, Y = gx.ravel(), gy.ravel(); R = .075 * w
    f, u = X[:, None] - Cd[:, 0].astype(np.float32), Y[:, None] - Cd[:, 1].astype(np.float32); j = (f * f + u * u).argmin(1); i = np.arange(len(j)); dx, dy = f[i, j], u[i, j]
    n = -dx * Td[j, 1] + dy * Td[j, 0]; a = sd[j] + (dx * Td[j, 0] + dy * Td[j, 1]) / np.maximum(1 - courb[j] * n, .25)                    # a : distance le long de la queue, n : écart à la ligne du milieu
    z = np.where(a < 0, a, np.where(a > Ld, Ls + a - Ld, np.interp(a, [0, pied, max(Ld - bout, pied + 1), Ld], [0, pied, Ls - bout, Ls]))); y = np.clip(z, 0, Ls); tx, ty = np.interp(y, Ss, Ts[:, 0]), np.interp(y, Ss, Ts[:, 1])
    sx = np.interp(y, Ss, src[:, 0]) + (z - y) * tx - n * ty; sy = np.interp(y, Ss, src[:, 1]) + (z - y) * ty + n * tx; v = (np.abs(n) < R) & (z > -R) & (z < Ls + R * .7); E = lambda q: etendre(q.reshape(gx.shape).astype(np.float32), 8, H0, W0)
    q = cv2.remap(queue, E(sx), E(sy), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0) * np.clip(E(v) * 4 - 3, 0, 1)[..., None]
    k = np.clip((E(np.clip(z / Ls, -1, 2)) - .05) / .07, 0, 1)[..., None]                                                      # l'attache passe sous le corps, le reste de la queue par-dessus
    f = corps + q * (1 - corps[..., 3:]); q = q * k; return f * (1 - q[..., 3:]) + q
def place(u, v):
    """point du dessin d'origine -> point du dessin agrandi par les marges (fractions)"""
    g, t, d, b = MARGE; return (u + g) / (1 + g + d), (v + t) / (1 + t + b)
def entre_poses(a, b, p): return a + (b - a) * p
