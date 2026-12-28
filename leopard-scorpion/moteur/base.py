"""Outils de base du moteur : images, caméra, profondeur, déformations, lumière, texte.
Toute image de la vidéo est une fonction pure du temps : image(t) -> tableau RGB 1080x1920."""
import os, math, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

cv2.setNumThreads(1)
W, H, IPS = 1080, 1920, 60
ICI = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
PREP = os.path.join(ICI, 'dessins', 'prepares')

# ---------------------------------------------------------------- courbes
def borne(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def mix(a, b, p): return a + (b - a) * p
def doux(p): p = borne(p); return p * p * (3 - 2 * p)
def entre(t, a, b): return borne((t - a) / (b - a)) if b > a else float(t >= a)
def rampe(t, a, b): return doux(entre(t, a, b))
def sortie(p): p = borne(p); return 1 - (1 - p) ** 3
def entree(p): p = borne(p); return p ** 3
def cloche(t, a, b, m=.25):
    """0 -> 1 -> 0 entre a et b, montée et descente de durée m."""
    return min(rampe(t, a, a + m), 1 - rampe(t, b - m, b))
def ressort(p, reb=1.7):
    """apparition avec petit rebond (0 -> 1)"""
    p = borne(p); q = p - 1; return 1 + (reb + 1) * q ** 3 + reb * q ** 2
def bruit(t, f=1.0, g=0):
    """bruit lisse et déterministe dans [-1, 1]"""
    x = t * f + g * 17.31; i = math.floor(x); u = x - i
    h = lambda n: (math.sin(n * 127.1 + g * 311.7) * 43758.5453) % 1 * 2 - 1
    return mix(h(i), h(i + 1), u * u * (3 - 2 * u))

# ---------------------------------------------------------------- images
@functools.lru_cache(maxsize=64)
def fond(nom):
    """décor opaque (uint8 RGB)"""
    im = cv2.imread(os.path.join(PREP, nom + '.jpg'), cv2.IMREAD_COLOR)
    assert im is not None, nom
    return cv2.cvtColor(im, cv2.COLOR_BGR2RGB)

@functools.lru_cache(maxsize=64)
def profondeur(nom):
    """carte de profondeur 0 (loin) .. 1 (près), lissée, en petite taille"""
    f = os.path.join(PREP, nom + '.prof.png'); d = cv2.imread(f, cv2.IMREAD_GRAYSCALE)
    assert d is not None, f
    return d.astype(np.float32) / 255

@functools.lru_cache(maxsize=96)
def perso(nom):
    """personnage détouré, alpha prémultiplié (float32 RGBA)"""
    f = os.path.join(PREP, nom + '.png'); f = f if os.path.exists(f) else f[:-4] + '.webp'; im = cv2.imread(f, cv2.IMREAD_UNCHANGED)
    assert im is not None, nom
    im = cv2.cvtColor(im, cv2.COLOR_BGRA2RGBA).astype(np.float32) / 255
    im[..., :3] *= im[..., 3:]
    return im

# ---------------------------------------------------------------- caméra sur un décor
class Vue:
    """Cadre sur un décor : centre (cx, cy) en fraction de l'image, zoom z (1 = image entière en hauteur)."""
    def __init__(s, forme, cx=.5, cy=.5, z=1.0, rot=0.0, dx=0.0, dy=0.0):
        h, w = forme[:2]; s.w, s.h = w, h
        s.base = max(W / w, H / h); s.e = s.base * z
        mx, my = W / 2 / s.e, H / 2 / s.e                      # marges pour ne jamais voir les bords
        s.x = borne(cx * w, mx, w - mx) if 2 * mx <= w else w / 2
        s.y = borne(cy * h, my, h - my) if 2 * my <= h else h / 2
        s.rot, s.dx, s.dy, s.z = rot, dx, dy, z
    def mat(s, par=1.0, zref=1.0):
        """matrice décor -> écran ; par : parallaxe (1 = plan du décor, >1 = plus près)"""
        e = s.base * (zref + (s.z - zref) * par) if par != 1 else s.e
        x = s.w / 2 + (s.x - s.w / 2) * par; y = s.h / 2 + (s.y - s.h / 2) * par
        c, n = math.cos(s.rot) * e, math.sin(s.rot) * e
        return np.array([[c, -n, W / 2 + s.dx - c * x + n * y], [n, c, H / 2 + s.dy - n * x - c * y]], np.float32)
    def pt(s, x, y, par=1.0):
        m = s.mat(par); return m[0, 0] * x + m[0, 1] * y + m[0, 2], m[1, 0] * x + m[1, 1] * y + m[1, 2]

def voir(img, vue, flou=0):
    out = cv2.warpAffine(img, vue.mat(), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    if flou > .3: out = cv2.GaussianBlur(out, (0, 0), flou)
    return out

# ---------------------------------------------------------------- 2,5D : zoom selon la profondeur + petites torsions
_g = 6                                                          # pas de la grille de calcul des déplacements
def grille(g, h, w):
    """points de la grille, placés pour que etendre retombe exactement sur les pixels"""
    y, x = np.mgrid[-1:h // g + 2, -1:w // g + 2].astype(np.float32); return x * g + (g - 1) / 2, y * g + (g - 1) / 2
def etendre(a, g, h, w): return cv2.resize(a, None, fx=g, fy=g, interpolation=cv2.INTER_LINEAR)[g:g + h, g:g + w]
def _plier(sx, sy, w, h, torsions):
    """torsions : (cx, cy, rx, ry, pivot_x, pivot_y, angle, dx, dy) en fraction de l'image ; effet nul au bord de l'ellipse"""
    for cx, cy, rx, ry, vx, vy, a, dx, dy in torsions:
        q = np.clip(1 - ((sx / w - cx) / rx) ** 2 - ((sy / h - cy) / ry) ** 2, 0, 1); q = q * q * (3 - 2 * q)
        ox, oy = sx - vx * w, sy - vy * h; ca, sa = math.cos(-a), math.sin(-a)
        sx, sy = sx + q * ((ca * ox - sa * oy) - ox - dx * w), sy + q * ((sa * ox + ca * oy) - oy - dy * h)
    return sx, sy
_gx, _gy = grille(_g, H, W)
def voir25(nom, vue, relief=.10, px=0.0, py=0.0, torsions=(), flou=0, image=None):
    """Décor illustré vu avec du relief : ce qui est près bouge plus que ce qui est loin."""
    img = fond(nom) if image is None else image; inv = cv2.invertAffineTransform(vue.mat())
    sx = inv[0, 0] * _gx + inv[0, 1] * _gy + inv[0, 2]; sy = inv[1, 0] * _gx + inv[1, 1] * _gy + inv[1, 2]
    if relief or px or py:
        prof = profondeur(nom); d = cv2.remap(prof, sx * prof.shape[1] / vue.w, sy * prof.shape[0] / vue.h, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
        f = 1 / (1 + relief * d * (vue.z - 1)); sx = vue.x + (sx - vue.x) * f - px * d * vue.w; sy = vue.y + (sy - vue.y) * f - py * d * vue.h
    sx, sy = _plier(sx, sy, vue.w, vue.h, torsions)
    out = cv2.remap(img, etendre(sx, _g, H, W), etendre(sy, _g, H, W), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return cv2.GaussianBlur(out, (0, 0), flou) if flou > .3 else out

# ---------------------------------------------------------------- composition
def en_f(img): return img.astype(np.float32) / 255 if img.dtype == np.uint8 else img
def en_u8(f): return cv2.convertScaleAbs(np.clip(f, 0, 1), alpha=255)

def poser(f, spr, M, alpha=1.0, teinte=None, ajout=None, additif=False, flou=0, cubique=True):
    """Pose un personnage (RGBA prémultiplié) sur l'image flottante f avec la matrice sprite -> écran M."""
    if alpha <= .003: return f
    h, w = spr.shape[:2]
    c = M @ np.array([[0, w, 0, w], [0, 0, h, h], [1, 1, 1, 1]], np.float32)
    x0, y0 = max(0, int(math.floor(c[0].min())) - 1), max(0, int(math.floor(c[1].min())) - 1)
    x1, y1 = min(W, int(math.ceil(c[0].max())) + 1), min(H, int(math.ceil(c[1].max())) + 1)
    if x1 <= x0 or y1 <= y0: return f
    N = M.copy(); N[0, 2] -= x0; N[1, 2] -= y0
    s = cv2.warpAffine(spr, N, (x1 - x0, y1 - y0), flags=cv2.INTER_CUBIC if cubique else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    if cubique: s = np.clip(s, 0, 1)
    if flou > .3: s = cv2.GaussianBlur(s, (0, 0), flou)
    if alpha < 1: s = s * alpha
    z = f[y0:y1, x0:x1]; rgb = s[..., :3]
    if teinte is not None: rgb = rgb * np.asarray(teinte, np.float32)
    if ajout is not None: rgb = rgb + s[..., 3:] * np.asarray(ajout, np.float32)
    if additif: z += rgb
    else: z *= 1 - s[..., 3:]; z += rgb
    return f

def mat_perso(spr, vue, x, y, larg, ancre=(.5, 1.0), rot=0.0, miroir=False, par=1.0, ex=1.0, ey=1.0, cis=0.0):
    """Matrice d'un personnage posé au point (x, y) du décor (fraction), de largeur larg (fraction du décor).
    ancre : point d'appui dans le dessin ; ex, ey : étirement autour de l'appui ; cis : cisaillement."""
    h, w = spr.shape[:2]; e = larg * vue.w / w; ax, ay = ancre[0] * w, ancre[1] * h
    A = np.array([[(-e if miroir else e) * ex, 0, 0], [0, e * ey, 0], [0, 0, 1]], np.float64)
    T = np.array([[1, 0, -ax], [0, 1, -ay], [0, 0, 1]], np.float64)
    S = np.array([[1, cis, 0], [0, 1, 0], [0, 0, 1]], np.float64)
    c, n = math.cos(rot), math.sin(rot); R = np.array([[c, -n, x * vue.w], [n, c, y * vue.h], [0, 0, 1]], np.float64)
    V = np.vstack([vue.mat(par), [0, 0, 1]]).astype(np.float64)
    return (V @ R @ S @ A @ T)[:2].astype(np.float32)

def tordre(spr, torsions):
    """Déforme un personnage (mêmes torsions que _plier, en fraction du dessin)"""
    h, w = spr.shape[:2]; g = 8; x, y = grille(g, h, w); x, y = _plier(x, y, w, h, torsions)
    return cv2.remap(spr, etendre(x, g, h, w), etendre(y, g, h, w), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)

# ---------------------------------------------------------------- lumière
@functools.lru_cache(maxsize=32)
def halo(n=256, dur=2.0):
    y, x = np.mgrid[0:n, 0:n].astype(np.float32); r = np.hypot(x - (n - 1) / 2, y - (n - 1) / 2) / (n / 2)
    return np.clip(1 - r, 0, 1) ** dur
def lueur(f, x, y, r, coul, force=1.0, dur=2.0, ry=None):
    """ajoute une lumière ronde (écran) en pixels d'écran"""
    if force <= .003: return f
    ry = ry or r; x0, x1, y0, y1 = int(x - r), int(x + r), int(y - ry), int(y + ry)
    if x1 <= 0 or y1 <= 0 or x0 >= W or y0 >= H or x1 - x0 < 2 or y1 - y0 < 2: return f
    g = cv2.resize(halo(256, dur), (x1 - x0, y1 - y0)); a, b, c, d = max(0, x0), min(W, x1), max(0, y0), min(H, y1)
    g = g[c - y0:d - y0, a - x0:b - x0, None] * np.asarray(coul, np.float32) * force
    z = f[c:d, a:b]; z += g * (1 - np.clip(z, 0, 1)); return f
def tache(f, x, y, r, coul, force=.6, dur=1.4):
    """colore une zone ronde (mélange, contrairement à lueur qui éclaire)"""
    if force <= .003: return f
    x0, x1, y0, y1 = int(x - r), int(x + r), int(y - r), int(y + r); a, b, c, d = max(0, x0), min(W, x1), max(0, y0), min(H, y1)
    if b <= a or d <= c or x1 - x0 < 2: return f
    g = cv2.resize(halo(256, dur), (x1 - x0, y1 - y0))[c - y0:d - y0, a - x0:b - x0, None] * min(force, 1); z = f[c:d, a:b]; z *= 1 - g; z += g * np.asarray(coul, np.float32); return f
def ombre(f, x, y, rx, ry, force=.4, coul=(.10, .05, .14)):
    """ombre de contact au sol"""
    x0, x1, y0, y1 = int(x - rx), int(x + rx), int(y - ry), int(y + ry)
    if x1 <= 0 or y1 <= 0 or x0 >= W or y0 >= H or x1 - x0 < 2 or y1 - y0 < 2: return f
    g = cv2.resize(halo(256, 1.1), (x1 - x0, y1 - y0)); a, b, c, d = max(0, x0), min(W, x1), max(0, y0), min(H, y1)
    g = np.clip(g[c - y0:d - y0, a - x0:b - x0, None] * 1.5, 0, 1) * force
    z = f[c:d, a:b]; z *= 1 - g; z += g * np.asarray(coul, np.float32); return f

_vy, _vx = np.mgrid[0:H:4, 0:W:4].astype(np.float32)
_vr = np.hypot((_vx - W / 2) / (W * .72), (_vy - H * .52) / (H * .62))
_vig = cv2.resize(np.clip(_vr - .55, 0, 1) ** 1.6, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
_haut = np.clip(1 - np.arange(H, dtype=np.float32) / 760, 0, 1)[:, None, None] ** 1.3
def vignette(f, force=.75, coul=(.07, .03, .12)):
    a = np.clip(_vig * force, 0, .92); f *= 1 - a; f += a * np.asarray(coul, np.float32); return f
def assombrir_haut(f, force=.35, coul=(.07, .04, .13)):
    """léger dégradé en haut pour que les sous-titres restent lisibles"""
    a = _haut * force; f *= 1 - a; f += a * np.asarray(coul, np.float32); return f
def teinter(f, mult=(1, 1, 1), sat=1.0, contraste=1.0, plus=(0, 0, 0)):
    if sat != 1:
        g = (f @ np.array([.299, .587, .114], np.float32))[..., None]; f = g + (f - g) * sat
    f = f * np.asarray(mult, np.float32) + np.asarray(plus, np.float32)
    if contraste != 1: f = (f - .5) * contraste + .5
    return f

# ---------------------------------------------------------------- texte
POL = {'titre': 'fraunces-latin-900-normal', 'conte': 'fraunces-latin-700-italic', 'serif': 'fraunces-latin-700-normal',
       'sous': 'montserrat-latin-800-normal', 'noir': 'montserrat-latin-900-normal', 'gras': 'montserrat-latin-700-normal', 'main': 'caveat-brush-latin-400-normal'}
@functools.lru_cache(maxsize=64)
def police(nom, t): return ImageFont.truetype(os.path.join(ICI, 'polices', POL[nom] + '.ttf'), t)

@functools.lru_cache(maxsize=1024)
def mot_img(txt, nom, taille, coul, contour=0, coul_c=(40, 20, 60), ombre_f=0.0, ombre_y=5, ombre_b=9):
    """Texte en image RGBA prémultipliée, dessinée 2x plus grande puis réduite ; renvoie (image, marge)."""
    k = 2; p = police(nom, taille * k); m = int((contour + ombre_b * 2 + 10) * k)
    a, d = p.getmetrics(); larg = int(math.ceil(p.getlength(txt))); w, h = larg + 2 * m, a + d + 2 * m
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    if ombre_f:
        o = Image.new('L', (w, h), 0); ImageDraw.Draw(o).text((m, m + ombre_y * k), txt, font=p, fill=255, stroke_width=contour * k)
        o = o.filter(ImageFilter.GaussianBlur(ombre_b * k / 2)).point(lambda v: int(min(255, v * ombre_f)))
        im = Image.composite(Image.new('RGBA', (w, h), (18, 8, 30, 255)), im, o); im.putalpha(o)
    ov = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(ov).text((m, m), txt, font=p, fill=tuple(coul) + (255,), stroke_width=contour * k, stroke_fill=tuple(coul_c) + (255,))
    im = Image.alpha_composite(im, ov); im = np.asarray(im).astype(np.float32) / 255; im = im.copy(); im[..., :3] *= im[..., 3:]
    im = cv2.resize(im, (w // k, h // k), interpolation=cv2.INTER_AREA); return im, m / k, larg / k, (a + d) / k

def poser_centre(f, im, cx, cy, e=1.0, rot=0.0, alpha=1.0, ey=None):
    """pose une image RGBA centrée en (cx, cy) pixels d'écran"""
    h, w = im.shape[:2]; ey = ey or e; c, n = math.cos(rot), math.sin(rot)
    M = np.array([[c * e, -n * ey, cx - c * e * w / 2 + n * ey * h / 2], [n * e, c * ey, cy - n * e * w / 2 - c * ey * h / 2]], np.float32)
    return poser(f, im, M, alpha, cubique=False)
