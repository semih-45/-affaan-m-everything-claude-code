"""L'ombre du scorpion qui grandit sur le mur (scène du nocebo). Les calques viennent de : outils/retouches.py ombre."""
import functools, math, os
import numpy as np, cv2
from base import PREP, fond, tordre, mix

ANCRE = (.305, .640)                                             # l'ombre grandit depuis le petit scorpion posé sur la table
YEUX = [(.3075, .408), (.3425, .408)]                             # ses yeux, sur l'ombre de départ
@functools.lru_cache(maxsize=1)
def _calques():
    c = cv2.imread(os.path.join(PREP, 'h6_calques.png')).astype(np.float32) / 255; h, w = c.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    return fond('h6_mur'), c[..., 0].copy(), c[..., 1].copy(), np.exp(-((x / w - .36) / .46) ** 2 - ((y / h - .36) / .30) ** 2)
def mur_ombre(t, o, vacille=.5):
    """le dessin avec l'ombre agrandie de o (0 à 1) ; renvoie (image, place des yeux, taille)"""
    mur, om, devant, lum = _calques(); h, w = om.shape; s = math.sin
    m = tordre(om, [(.235, .30, .14, .14, .275, .415, .075 * s(t * 2.4), 0, 0), (.425, .30, .14, .14, .375, .415, -.075 * s(t * 2.4 + .5), 0, 0), (.17, .47, .11, .10, .26, .45, .07 * s(t * 3.3), 0, 0), (.47, .54, .11, .13, .38, .46, .06 * s(t * 2.9 + 1), 0, 0), (.27, .56, .07, .08, .31, .51, .06 * s(t * 3.1 + 2), 0, 0)])
    e = mix(1, 1.58, o) * (1 + .010 * s(t * 2.2)); r = .018 * s(t * 1.3); ax, ay = ANCRE[0] * w, ANCRE[1] * h; c, n = math.cos(r) * e, math.sin(r) * e; dx = .050 * o * w
    M = np.array([[c, -n, ax - c * ax + n * ay + dx], [n, c, ay - n * ax - c * ay]], np.float32); m = cv2.warpAffine(m, M, (w, h), flags=cv2.INTER_LINEAR) * (1 - devant)
    g = 1 + ((.22 + .50 * o + .10 * vacille) * lum * (1 - .75 * devant))[..., None] * np.array([1.0, .74, .46], np.float32); g *= 1 - (mix(.50, .90, o) * m)[..., None] * np.array([1.0, 1.0, .86], np.float32)
    G = cv2.resize(g.astype(np.float32), (mur.shape[1], mur.shape[0]), interpolation=cv2.INTER_LINEAR); im = cv2.multiply(mur, G, dtype=cv2.CV_8U)
    return im, [((M[0, 0] * x * w + M[0, 1] * y * h + M[0, 2]) / w, (M[1, 0] * x * w + M[1, 1] * y * h + M[1, 2]) / h) for x, y in YEUX], e
