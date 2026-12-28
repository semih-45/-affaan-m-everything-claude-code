"""Objets animés dessinés par le code : bulles, sablier, goutte, étoiles, constellation, particules, lettres."""
import math, functools
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter
from base import *

PRUNE = (43, 22, 64); CREME = (255, 250, 240); OR = (255, 200, 72); VERT = (126, 224, 92); ROUGE = (226, 52, 58)

def _np(im):
    a = np.asarray(im.convert('RGBA')).astype(np.float32) / 255; a = a.copy(); a[..., :3] *= a[..., 3:]; return a
def _reduit(im, k=2): h, w = im.shape[:2]; return cv2.resize(im, (w // k, h // k), interpolation=cv2.INTER_AREA)

def _avec_ombre(im, dy=16, flou=18, force=.38):
    a = im.getchannel('A'); o = Image.new('L', im.size, 0); o.paste(a, (0, dy)); o = o.filter(ImageFilter.GaussianBlur(flou)).point(lambda v: int(v * force))
    f = Image.new('RGBA', im.size, (24, 8, 40, 0)); f.putalpha(o); return Image.alpha_composite(f, im)

@functools.lru_cache(maxsize=32)
def bulle_parole(texte, taille=62, queue=-1, piquante=False, couleur=CREME, encre=PRUNE):
    """Bulle de dialogue. texte : lignes séparées par |. queue : -1 pointe en bas à gauche, 1 à droite. Renvoie (image, pointe)."""
    k = 2; p = police('conte', taille * k); L = texte.split('|'); a, d = p.getmetrics(); hl = int((a + d) * .98)
    lw = [p.getlength(x) for x in L]; tw, th = max(lw), hl * len(L); px, py = 46 * k, 30 * k; m = 60 * k
    w, h = int(tw + 2 * px), int(th + 2 * py); m += int(.30 * w) if piquante else 0; im = Image.new('RGBA', (w + 2 * m, h + 2 * m + 60 * k), (0, 0, 0, 0)); D = ImageDraw.Draw(im); e = 6 * k
    x0, y0, x1, y1 = m, m, m + w, m + h; cx = x0 + w * (.27 if queue < 0 else .73); tip = (cx + queue * 46 * k, y1 + 62 * k); PLEIN, TRAIT = couleur + (255,), encre + (255,)
    if piquante:                                                 # bulle de cri : étoile, la pointe est une branche plus longue
        n = 22; pts = []; vise = math.atan2(tip[1] - (y0 + y1) / 2, tip[0] - (x0 + x1) / 2)
        for i in range(n * 2):
            an = i * math.pi / n; r = 1.0 if i % 2 else 1.17 + .05 * math.sin(i * 7.3); q = ((x0 + x1) / 2 + math.cos(an) * w * .60 * r, (y0 + y1) / 2 + math.sin(an) * h * .68 * r); pts.append(q)
        j = min((i for i in range(0, n * 2, 2)), key=lambda i: abs(math.atan2(math.sin(i * math.pi / n - vise), math.cos(i * math.pi / n - vise)))); tip = ((x0 + x1) / 2 + (pts[j][0] - (x0 + x1) / 2) * 1.5, (y0 + y1) / 2 + (pts[j][1] - (y0 + y1) / 2) * 1.62); pts[j] = tip
        D.polygon(pts, fill=PLEIN); D.line(pts + pts[:2], fill=TRAIT, width=e, joint='curve')
    else:
        r = min(h // 2, 58 * k); D.rounded_rectangle((x0, y0, x1, y1), r, fill=PLEIN, outline=TRAIT, width=e); q = [(cx - 28 * k, y1 - e), tip, (cx + 28 * k, y1 - e)]
        D.polygon(q, fill=PLEIN); D.line(q, fill=TRAIT, width=e, joint='curve'); D.polygon([(q[0][0] + e * .7, q[0][1] - e), (q[2][0] - e * .7, q[2][1] - e), (q[2][0] - e * .9, q[2][1] + e * .4), (q[0][0] + e * .9, q[0][1] + e * .4)], fill=PLEIN)
    for i, x in enumerate(L): D.text(((x0 + x1) / 2 - lw[i] / 2, y0 + py + i * hl - 2 * k), x, font=p, fill=encre + (255,))
    im = _reduit(_np(_avec_ombre(im))); return im, (tip[0] / k, tip[1] / k)

@functools.lru_cache(maxsize=8)
def bulle_pensee(rx=210, ry=170, queue=-1, couleur=CREME):
    """Nuage de pensée vide ; renvoie (image, centre, pointe)."""
    k = 2; m = 40; w, h = 2 * rx + 2 * m, 2 * ry + 2 * m + 120; im = Image.new('RGBA', (w * k, h * k), (0, 0, 0, 0)); D = ImageDraw.Draw(im); e = 6; cx, cy = m + rx, m + ry
    bosses = [(cx + math.cos(a) * rx * .74, cy + math.sin(a) * ry * .72, (.40 + .05 * math.sin(i * 2.4)) * min(rx, ry)) for i, a in enumerate(np.linspace(0, 2 * math.pi, 11)[:-1])]
    ronds = [(cx + queue * rx * .42, cy + ry * 1.10, 22), (cx + queue * rx * .62, cy + ry * 1.10 + 46, 13)]
    for dr, c in ((0, PRUNE), (-e, couleur)):
        for x, y, r in bosses + ronds: D.ellipse([(x - r - dr) * k, (y - r - dr) * k, (x + r + dr) * k, (y + r + dr) * k] if dr == 0 else [(x - r + e) * k, (y - r + e) * k, (x + r - e) * k, (y + r - e) * k], fill=c + (255,))
        D.ellipse([(cx - rx * .8) * k, (cy - ry * .8) * k, (cx + rx * .8) * k, (cy + ry * .8) * k], fill=couleur + (255,)) if dr else None
    return _reduit(_np(_avec_ombre(im))), (cx, cy), (ronds[1][0], ronds[1][1] + 14)

@functools.lru_cache(maxsize=4)
def goutte(t=150):
    k = 3; n = t * k; im = Image.new('RGBA', (n, int(n * 1.35)), (0, 0, 0, 0)); D = ImageDraw.Draw(im); cx, cy, r = n / 2, n * .86, n * .36
    pts = [(cx, n * .05)] + [(cx + math.cos(a) * r, cy + math.sin(a) * r) for a in np.linspace(-.52, math.pi + .52, 60)]
    D.polygon(pts, fill=(96, 200, 72, 255)); D.line(pts + pts[:2], fill=PRUNE + (255,), width=6 * k, joint='curve')
    D.ellipse((cx - r * .62, cy - r * .25, cx - r * .22, cy + r * .45), fill=(206, 250, 170, 230)); return _reduit(_np(im), k)
@functools.lru_cache(maxsize=1)
def larme():
    """la même goutte, couleur de larme"""
    g = goutte(60); a = g[..., 3:]; v = np.clip((g[..., :3].max(2, keepdims=True) / np.maximum(a, .02) - .30) / .40, 0, 1); c = np.array([.20, .24, .40], np.float32) * (1 - v) + np.array([.86, .93, 1.0], np.float32) * v; return np.dstack([c * a, a]).astype(np.float32)

@functools.lru_cache(maxsize=24)
def _plaie(q):
    """piqûre en étoile, comme celle de la patte : trois entailles fines autour d'un point rouge"""
    o, k, n = q / 20, 3, 260 * 3; im = Image.new('RGBA', (n, n), (90, 24, 40, 0)); D = ImageDraw.Draw(im); m = n / 2; L = np.linspace(0, 1, 30); P, R = (62, 22, 46, 255), (184, 24, 48, 255); l = .45 + .55 * o; lignes = ((-98, 62, 26, 5.5), (158, 88, -14, 5.5), (24, 112, 22, 8.5), (72, 44, 10, 4.5))
    for plus, c in ((3.4, P), (0, R)):
        for an, long, fl, w in lignes:
            u = math.radians(an); X, Y = np.cos(u) * long * l * L - np.sin(u) * fl * L * L, np.sin(u) * long * l * L + np.cos(u) * fl * L * L; dx, dy = np.gradient(X), np.gradient(Y); d = np.maximum(np.hypot(dx, dy), 1e-6); e = w * o * (1 - L) ** .8 + plus * (1 - L) ** .35
            D.polygon([(m + (x + s_ * y_) * k, m + (y - s_ * x_) * k) for s_, r in ((1, range(30)), (-1, range(29, -1, -1))) for x, y, x_, y_ in [(X[i], Y[i], dx[i] / d[i] * e[i], dy[i] / d[i] * e[i]) for i in r]], fill=c)
    r = 11 * o * k; pt = lambda r_: [(m + r_ * f * math.cos(a), m + r_ * f * math.sin(a)) for a, f in ((-1.7, 1.05), (-.5, 1.2), (.5, 1), (1.5, 1.15), (2.6, 1.1), (3.6, 1))]
    D.polygon(pt(r + 9), fill=P); D.polygon(pt(r), fill=(214, 40, 60, 255)); D.ellipse((m - r * .55, m - r * .60, m - r * .02, m - r * .18), fill=(250, 140, 140, 255)); return _reduit(_np(im), k)
def piqure_vive(f, x, y, o, e=1.0, rot=0.0):
    """petite plaie de piqûre ; o : ouverture, de 1 (vive) à 0 (refermée)"""
    q = int(round(borne(o) * 20)); return poser_centre(f, _plaie(q), x, y, e, rot, alpha=borne(o * 3)) if q else f

def croix(p, t=250, ep=30):
    """croix rouge tracée au pinceau, p : avancement 0..1"""
    k = 2; n = t * k; im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); D = ImageDraw.Draw(im); m = ep * k
    for i, (a, b) in enumerate((((m, m), (n - m, n - m)), ((n - m, m), (m, n - m)))):
        q = sortie(borne(p * 2 - i))
        if q <= 0: continue
        f = (a[0] + (b[0] - a[0]) * q, a[1] + (b[1] - a[1]) * q)
        for c, w in ((PRUNE, ep * k + 12), (ROUGE, ep * k)):
            D.line([a, f], fill=c + (255,), width=w)
            for z in (a, f): D.ellipse((z[0] - w / 2, z[1] - w / 2, z[0] + w / 2, z[1] + w / 2), fill=c + (255,))
    return _reduit(_np(im))

def sablier(p, t=190):
    """sablier vectoriel ; p : part de sable déjà tombée"""
    k = 2; w, h = int(t * .72) * k, t * k; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); D = ImageDraw.Draw(im); e = 5 * k; b = 20 * k
    BOIS, SABLE, VERRE = (142, 88, 62), (246, 186, 74), (222, 240, 246); cx, cy = w / 2, h / 2; l = w * .36
    def forme(s, y0, y1): return [(cx - l * s, y0), (cx + l * s, y0), (cx + 5 * k, cy), (cx - 5 * k, cy)] if y0 < cy else [(cx - 5 * k, cy), (cx + 5 * k, cy), (cx + l * s, y1), (cx - l * s, y1)]
    haut, bas = forme(1, b, cy), forme(1, cy + 1, h - b)
    for q in (haut, bas): D.polygon(q, fill=VERRE + (255,))
    yh = mix(b + 14 * k, cy - 6 * k, p); lh = l * (cy - yh) / (cy - b); D.polygon([(cx - lh, yh), (cx + lh, yh), (cx + 3 * k, cy), (cx - 3 * k, cy)], fill=SABLE + (255,))
    yb = mix(h - b, cy + 30 * k, p * .8); lb = l * .96; D.polygon([(cx - lb, h - b), (cx + lb, h - b), (cx + lb * .55, (yb + h - b) / 2), (cx, yb), (cx - lb * .55, (yb + h - b) / 2)], fill=SABLE + (255,))
    if p < .98: D.line([(cx, cy), (cx, h - b)], fill=SABLE + (255,), width=3 * k)
    for q in (haut, bas): D.line(q + q[:1], fill=PRUNE + (255,), width=e, joint='curve')
    for y in (b - 16 * k, h - b - 0 * k): D.rounded_rectangle((e, y, w - e, y + 16 * k), 6 * k, fill=BOIS + (255,), outline=PRUNE + (255,), width=e - 2)
    return _reduit(_np(im))

# ------------------------------------------------------------- ciel
_r = np.random.default_rng(4)
_ET = np.stack([_r.uniform(0, W, 170), _r.uniform(0, 900, 170), _r.uniform(.8, 2.6, 170), _r.uniform(0, 6.28, 170), _r.uniform(.6, 2.2, 170)], 1)
def etoiles(f, t, force=1.0, dy=0.0, ymax=880):
    if force <= .01: return f
    for x, y, r, ph, v in _ET:
        yy = y + dy
        if yy > ymax or yy < 0: continue
        a = force * (.45 + .55 * math.sin(t * v + ph)) * borne((ymax - yy) / 260)
        if a > .03: lueur(f, x, yy, r * 5, (.85, .9, 1), a, 2.6)
    return f

# scorpion dessiné par les étoiles (tracé inventé : pinces, corps, queue, dard)
SCORPION = np.array([(.02, .30), (.10, .16), (.20, .22), (.10, .62), (.18, .74), (.27, .66), (.32, .44), (.42, .46), (.53, .50), (.64, .52), (.75, .46), (.83, .34), (.85, .19), (.78, .06), (.67, .03), (.60, .10)])
LIENS = [(0, 1), (1, 2), (2, 6), (3, 4), (4, 5), (5, 6), (6, 7), (7, 8), (8, 9), (9, 10), (10, 11), (11, 12), (12, 13), (13, 14), (14, 15)]
def constellation(f, x, y, l, p, t, force=1.0):
    """p : tracé 0..1 ; (x, y) coin haut gauche ; l : largeur"""
    if force <= .01: return f
    P = SCORPION * l + (x, y); n = len(LIENS); c = f[max(0, int(y - 60)):int(y + l * .9), :]; can = np.zeros((H, W), np.uint8)
    for i, (a, b) in enumerate(LIENS):
        q = borne(p * n - i)
        if q > 0: e = P[a] + (P[b] - P[a]) * q; cv2.line(can, tuple((P[a] * 16).astype(int)), tuple((e * 16).astype(int)), 255, 2, cv2.LINE_AA, 4)
    can = cv2.GaussianBlur(can, (0, 0), 1.1).astype(np.float32) / 255
    f += can[..., None] * np.array([.62, .95, .55], np.float32) * .62 * force
    for i, (a, b) in enumerate(P):
        q = borne(p * n - i + 1); s = 1 + .25 * math.sin(t * 3 + i)
        if q > 0: lueur(f, a, b, 26 * s, (.75, 1, .7), q * force * .9, 2.2); lueur(f, a, b, 9, (1, 1, 1), q * force, 1.2)
    q = borne(p * n - 14)
    if q > 0: lueur(f, P[-1][0], P[-1][1], 90, (.35, 1, .25), q * force * (.6 + .3 * math.sin(t * 5)), 2)
    return f

@functools.lru_cache(maxsize=2)
def _lune(n=150):
    k = 3; im = Image.new('RGBA', (n * k, n * k), (0, 0, 0, 0)); a = Image.new('L', im.size, 0); D = ImageDraw.Draw(a); D.ellipse((9, 9, n * k - 9, n * k - 9), fill=255); D.ellipse((n * k * .30, -n * k * .06, n * k * 1.24, n * k * .88), fill=0)
    im.paste((255, 246, 214, 255), (0, 0), a); return _reduit(_np(im), k)
def lune(f, x, y, a=1.0, e=1.0): lueur(f, x, y, 330 * e, (.55, .62, .95), .55 * a, 2.0); return poser_centre(f, _lune(), x, y, e, alpha=a)
@functools.lru_cache(maxsize=4)
def _astre(coeur, bord, n=150):
    k = 3; im = Image.new('RGBA', (n * k, n * k), bord + (0,)); D = ImageDraw.Draw(im); m = n * k / 2
    for i in range(24): r = (m - 9) * (1 - i / 34); q = i / 23; D.ellipse((m - r, m - r, m + r, m + r), fill=tuple(int(u + (v - u) * q ** .8) for u, v in zip(bord, coeur)) + (255,))
    return _reduit(_np(im), k)
def soleil(f, x, y, a=1.0, e=1.0):
    """soleil doré, peint et non additionné : il reste coloré sur un ciel clair"""
    lueur(f, x, y, 430 * e, (1, .84, .36), .60 * a, 2.2); tache(f, x, y, 150 * e, (1, .92, .58), .60 * a, 1.5); return poser_centre(f, _astre((255, 246, 176), (255, 206, 72)), x, y, e, alpha=a)

# ------------------------------------------------------------- particules
def poussieres(f, t, n=34, coul=(1, .93, .75), force=.55, graine=1, vy=-14, vx=9, zone=(0, 0, W, H), taille=(5, 16)):
    r = np.random.default_rng(graine); x0, y0, x1, y1 = zone
    for i in range(n):
        x, y, s, ph, v = r.uniform(0, 1), r.uniform(0, 1), r.uniform(*taille), r.uniform(0, 6.28), r.uniform(.5, 1.5)
        xx = x0 + ((x * (x1 - x0) + vx * v * t + 22 * math.sin(t * .7 * v + ph)) % (x1 - x0)); yy = y0 + ((y * (y1 - y0) + vy * v * t) % (y1 - y0))
        a = force * (.55 + .45 * math.sin(t * 1.6 * v + ph)); b = min(1, (yy - y0) / 120, (y1 - yy) / 120); lueur(f, xx, yy, s, coul, max(0, a * b), 1.7)
    return f

@functools.lru_cache(maxsize=4)
def _feuille(c=(214, 150, 60)):
    k = 4; im = Image.new('RGBA', (46 * k, 24 * k), (0, 0, 0, 0)); D = ImageDraw.Draw(im); P = [(3 * k + 40 * k * u, 12 * k - 9 * k * math.sin(math.pi * u)) for u in np.linspace(0, 1, 24)] + [(3 * k + 40 * k * u, 12 * k + 9 * k * math.sin(math.pi * u)) for u in np.linspace(1, 0, 24)]
    D.polygon(P, fill=c + (255,)); D.line(P + P[:1], fill=PRUNE + (255,), width=2 * k); D.line([(3 * k, 12 * k), (43 * k, 12 * k)], fill=PRUNE + (150,), width=k); return _reduit(_np(im), k)
def feuilles(f, t, n=5, graine=2, coul=(214, 150, 60), force=1.0, teinte=None):
    r = np.random.default_rng(graine)
    for i in range(n):
        x, ph, v, d, e = r.uniform(-.1, 1.0), r.uniform(0, 6.28), r.uniform(90, 170), r.uniform(0, 1), r.uniform(.8, 1.5); y = (d * 2300 + v * t) % 2300 - 150
        xx = x * W + 70 * math.sin(t * 1.1 + ph) + 30 * t; xx = (xx + 100) % (W + 200) - 100
        c = abs(math.cos(t * 1.7 + ph)) * .8 + .2; s = _feuille(coul); h, w = s.shape[:2]; a = math.sin(t * 1.3 + ph) * .8; co, si = math.cos(a) * e, math.sin(a) * e
        poser(f, s, np.array([[co, -si * c, xx], [si, co * c, y]], np.float32), force, teinte=teinte, cubique=False)
    return f

def eclats(f, x, y, t, n=16, r0=40, r1=260, coul=(1, .9, .5), dur=.7, ep=7, graine=3):
    """traits d'impact qui partent d'un point ; t : temps depuis l'impact"""
    if not 0 <= t < dur: return f
    p = t / dur; rg = np.random.default_rng(graine); can = np.zeros((H // 2, W // 2), np.uint8)
    for i in range(n):
        a = 2 * math.pi * i / n + rg.uniform(-.12, .12); m = rg.uniform(.7, 1.15); a0 = mix(r0, r1 * m, sortie(p)); a1 = mix(r0, r1 * m, sortie(p * 1.8))
        cv2.line(can, (int((x + math.cos(a) * a0) * 8), int((y + math.sin(a) * a0) * 8)), (int((x + math.cos(a) * a1) * 8), int((y + math.sin(a) * a1) * 8)), 255, max(1, int(ep * (1 - p) / 2 + 1)), cv2.LINE_AA, 4)
    g = cv2.resize(can, (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32)[..., None] / 255 * (1 - p) ** .5; f *= 1 - g; f += g * np.asarray(coul, np.float32); return f

@functools.lru_cache(maxsize=4)
def _rayons(n=40, graine=5):
    y, x = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32); return x, y
def lignes_vitesse(f, cx, cy, t, force=.5, coul=(1, 1, 1), trou=.55):
    """lignes de tension vers le centre (cri)"""
    x, y = _rayons(); a = np.arctan2(y * 4 - cy, x * 4 - cx); r = np.hypot((x * 4 - cx) / W, (y * 4 - cy) / H * 1.3)
    k = int(t * 14); g = np.sin(a * 47 + k * 1.7) * np.sin(a * 23 - k * 2.3) + .5 * np.sin(a * 91 + k); g = np.clip(g - .55, 0, 1) * np.clip((r - trou * .62) * 3, 0, 1)
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * force; f *= 1 - g; f += g * np.asarray(coul, np.float32); return f

def lettres(f, txt, x, y, taille, coul, e=1.0, rot=0.0, alpha=1.0, nom='main', contour=8, encre=PRUNE):
    im, *_ = mot_img(txt, nom, taille, coul, contour, encre, .45, 8, 12); return poser_centre(f, im, x, y, e, rot, alpha)

def rayons_lumiere(f, x, y, t, force=.35, coul=(1, .86, .55), n=11, ouv=1.0):
    """grands rayons de lumière qui tournent doucement"""
    gx, gy = _rayons(); a = np.arctan2(gy * 4 - y, gx * 4 - x); r = np.hypot(gx * 4 - x, gy * 4 - y) / H
    g = (.5 + .5 * np.sin(a * n + t * .35)) * (.6 + .4 * np.sin(a * (n * 2 + 1) - t * .5)); g = np.clip(g - .25, 0, 1) * np.clip(1.15 - r * 1.1 / ouv, 0, 1) ** 1.3
    g = cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR)[..., None] * force * np.asarray(coul, np.float32); f += g * (1 - np.clip(f, 0, 1)); return f
