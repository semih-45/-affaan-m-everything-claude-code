"""Les yeux du léopard qui se ferment pour de vrai : paupières et larme peintes sur le gros plan (dessin leo_visage)."""
import functools, math
import numpy as np, cv2
from base import fond, mix, borne

# pour chaque œil, en pixels du dessin : bord du haut quand il est ouvert, trait quand il est fermé
YEUX = [([(700, 1208), (722, 1206), (740, 1203), (760, 1194), (800, 1183), (840, 1174), (856, 1174), (870, 1180), (885, 1204), (900, 1234), (918, 1262)],
         [(700, 1211), (722, 1219), (740, 1229), (765, 1244), (790, 1253), (815, 1258), (845, 1258), (870, 1256), (890, 1258), (905, 1263), (918, 1268)]),
        ([(1072, 1168), (1080, 1155), (1090, 1147), (1105, 1140), (1125, 1133), (1145, 1130), (1160, 1129)],
         [(1072, 1190), (1080, 1207), (1090, 1214), (1105, 1213), (1120, 1206), (1135, 1193), (1148, 1172), (1160, 1141)])]
LARME = [(782, 1272), (779, 1310), (768, 1365), (752, 1420), (742, 1480)]                     # le chemin de la larme sur la joue
TRAIT = np.array([22, 16, 24], np.float32)
K = 2                                                                                         # finesse du dessin des paupières

@functools.lru_cache(maxsize=1)
def _yeux():
    im = fond('leo_visage'); out = []
    for haut, bas in YEUX:
        x0, x1 = haut[0][0], haut[-1][0]; y0, y1 = int(min(p[1] for p in haut)) - 26, int(max(p[1] for p in bas)) + 24; xs = np.arange((x1 - x0) * K + 1) / K + x0
        lis = lambda pts, s=5: np.convolve(np.pad(np.interp(xs, *zip(*pts)), s * K, 'edge'), np.hanning(2 * s * K + 3)[1:-1] / np.hanning(2 * s * K + 3)[1:-1].sum(), 'valid')
        U, C = lis(haut), lis(bas); C = np.maximum(C, U + 1); c = im[np.clip(U - 9, 0, None).astype(int), xs.astype(int)].astype(np.float32)[None]; c = cv2.GaussianBlur(c, (0, 0), 9 * K, sigmaY=.1)[0]
        out.append((x0, x1, y0, y1, xs, U, C, c))
    return out
def fermer(q, larme=0.0):
    """le gros plan avec les paupières baissées de q (0 : ouvertes, 1 : fermées) et la larme avancée de 0 à 1"""
    if q <= .004: return fond('leo_visage')
    im = fond('leo_visage').copy()
    for x0, x1, y0, y1, xs, U, C, c in _yeux():
        ep = mix(9.0, 5.6, q); E = U + (C - ep - U) * q; g = 6; z = im[y0:y1, x0 - g:x1 + 1 + g]; w = x1 - x0 + 1; y = (np.arange((y1 - y0) * K) / K + y0)[:, None]
        a = np.clip((y - U + 2.5) * K, 0, 1) * np.clip((E + ep * .6 - y) * K, 0, 1); v = np.clip((y - U) / np.maximum(C - U, 8), 0, 1); peau = c[None] * (1.03 - .20 * v[..., None] ** 1.6)
        m = np.zeros(((y1 - y0) * K, (w + 2 * g) * K), np.uint8); n = len(xs); P = np.stack([(xs - x0 + g) * K, (E + ep - y0) * K], 1); s = np.linspace(0, 1, n)
        for i in range(0, n - 3, 3): e = ep * K * 2 * (.30 + .70 * math.sin(math.pi * min(1, .10 + .86 * s[i])) ** .55); cv2.line(m, tuple(int(k * 8) for k in P[i]), tuple(int(k * 8) for k in P[i + 3]), 255, max(1, int(round(e))), cv2.LINE_AA, 3)
        R = lambda q_: cv2.resize(q_.astype(np.float32), (z.shape[1], z.shape[0]), interpolation=cv2.INTER_AREA); A = np.zeros(m.shape, np.float32); B = np.zeros(m.shape + (3,), np.float32); A[:, g * K:g * K + n] = a[:, :A.shape[1] - g * K]; B[:, g * K:g * K + n] = peau[:, :A.shape[1] - g * K] * A[:, g * K:g * K + n, None]
        t = R(m)[..., None] / 255; f = z * (1 - R(A)[..., None]) + R(B); z[:] = np.clip(f * (1 - t) + TRAIT * t + .5, 0, 255).astype(np.uint8)
    if larme > 0:
        p = np.array(LARME, np.float32); s = np.linspace(0, 1, len(p)); k = lambda u: (float(np.interp(u, s, p[:, 0])), float(np.interp(u, s, p[:, 1]))); x0, y0 = 690, 1240; z = im[y0:y0 + 300, x0:x0 + 150].astype(np.float32); Y, X = np.mgrid[0:300, 0:150].astype(np.float32); X += x0; Y += y0
        fin = 1 - borne((larme - .82) / .18); xl = np.interp(Y, p[:, 1], p[:, 0]); tr = np.clip(4.2 - np.abs(X - xl), 0, 1) * np.clip((Y - p[0, 1]) / 14, 0, 1) * np.clip((k(larme)[1] - Y) / 10, 0, 1) * .34 * fin; z += tr[..., None] * (np.array([206, 232, 255], np.float32) - z)
        x, y = k(larme); r = 12.5 * min(1, larme * 7) ** .6; dy = (Y - y) / r; lar = r * np.where(dy < 0, np.clip(1 + dy / 2.1, 0, 1) ** .85, np.sqrt(np.clip(1 - dy ** 2, 0, 1))); d = lar - np.abs(X - x); bord = np.clip(d + 2.6, 0, 1) * (dy > -2.25) * (dy < 1.2) * fin; coeur = np.clip(d, 0, 1) * fin
        z += bord[..., None] * (np.array([44, 66, 112], np.float32) - z); z += coeur[..., None] * (np.dstack([np.full_like(X, 150) + 40 * dy, np.full_like(X, 205) + 22 * dy, np.full_like(X, 250)]) - z); h = np.clip(1.4 - np.hypot(X - x + r * .34, (Y - y + r * .10) * .8) / (r * .24), 0, 1) * fin; z += h[..., None] * (255 - z); im[y0:y0 + 300, x0:x0 + 150] = np.clip(z + .5, 0, 255).astype(np.uint8)
    return im
