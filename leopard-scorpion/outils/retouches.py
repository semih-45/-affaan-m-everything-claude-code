"""Petites retouches des dessins.   python retouches.py <retouche> ...
  assis <dessin brut> <dessin corrigé> : comble le blanc entre la cuisse et le pied du léopard assis (avant preparer.py)
  trou <dessin préparé> <x> <y> : rend transparente la petite zone blanche fermée qui contient ce point (fractions)
  nuit : éclaircit les ombres du décor de nuit, pour qu'il reste lisible sur un téléphone (après preparer.py)
  bouche : donne au scorpion qui crie exactement les couleurs du scorpion bouche fermée (après preparer.py)
  guerir : fait la patte guérie à partir de la patte blessée, avec une petite cicatrice claire (après preparer.py)
  ombre : sépare l'ombre du scorpion du dessin h6_nocebo (mur sans ombre, calque de l'ombre, découpe de l'homme et de la table) pour qu'elle grandisse (après preparer.py)
  paume : le dessin h7b_paume a un doigt de trop ; réunit les deux bouts de l'annulaire en un seul (après preparer.py)"""
import sys, os, numpy as np, cv2
PREP = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dessins', 'prepares')
def assis(entree, sortie):
    im = cv2.imread(entree); h, w = im.shape[:2]; m = np.zeros((h + 2, w + 2), np.uint8)
    cv2.floodFill(im.copy(), m, (207, 842), 0, (40,) * 3, (40,) * 3, 4 | (255 << 8) | cv2.FLOODFILL_MASK_ONLY | cv2.FLOODFILL_FIXED_RANGE); z = cv2.dilate(m[1:-1, 1:-1], np.ones((3, 3), np.uint8), iterations=2)
    a = cv2.GaussianBlur(z.astype(np.float32) / 255, (0, 0), .8)[..., None]; f = im.astype(np.float32); cv2.imwrite(sortie, (f * (1 - a) + a * np.minimum(f, np.array([112, 132, 198], np.float32))).astype(np.uint8))
def bouche():
    lire = lambda n: cv2.imread(next(f for f in (f'{PREP}/{n}.png', f'{PREP}/{n}.webp') if os.path.exists(f)), cv2.IMREAD_UNCHANGED).astype(np.float32) / 255
    cri, base = lire('sco_cri'), lire('sco_ferme'); h, w = min(cri.shape[0], base.shape[0]), min(cri.shape[1], base.shape[1]); cri, base = cri[:h, :w], base[:h, :w]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); x /= w; y /= h; face = np.clip((1 - np.hypot((x - .325) / .100, (y - .560) / .200)) * 6, 0, 1); face = cv2.GaussianBlur(face, (0, 0), 5)[..., None]    # la zone du visage
    pose = (cri[..., 3] > .99) & (base[..., 3] > .99) & (face[..., 0] < .01) & (np.abs(cri[..., :3] - base[..., :3]).max(2) < .16); A = np.c_[cri[..., :3][pose], np.ones(pose.sum())]; M = np.linalg.lstsq(A, base[..., :3][pose], rcond=None)[0]
    c = np.clip(np.dstack([cri[..., :3], np.ones((h, w), np.float32)]) @ M.astype(np.float32), 0, 1); vif = np.clip((cri[..., :3].max(2) - .48) / .10, 0, 1)[..., None]; c = c * (1 - vif) + cri[..., :3] * vif                                     # les yeux, les dents et la langue gardent leurs couleurs
    out = base.copy(); out[..., :3] = base[..., :3] * (1 - face) + c * face; out[..., 3:] = base[..., 3:] * (1 - face) + cri[..., 3:] * face; cv2.imwrite(f'{PREP}/sco_cri.png', (out * 255 + .5).astype(np.uint8)); print('écart moyen avant', np.abs(cri[..., :3] - base[..., :3])[pose].mean().round(4), 'après', np.abs(c - base[..., :3])[pose].mean().round(4))
def nuit():
    f = f'{PREP}/dec_lac_nuit.jpg'; im = cv2.imread(f).astype(np.float32) / 255; h = im.shape[0]; y = np.clip((np.arange(h) / h - .55) / .15, 0, 1)[:, None, None]
    im = im ** (.86 - .16 * y) * (1 + .10 * y); cv2.imwrite(f, (np.clip(im, 0, 1) * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
def trou(nom, x, y):
    f = f'{PREP}/{nom}.png'; im = cv2.imread(f, cv2.IMREAD_UNCHANGED); h, w = im.shape[:2]; m = np.zeros((h + 2, w + 2), np.uint8)
    cv2.floodFill(im[..., :3].copy(), m, (int(float(x) * w), int(float(y) * h)), 0, (30,) * 3, (30,) * 3, 4 | (255 << 8) | cv2.FLOODFILL_MASK_ONLY | cv2.FLOODFILL_FIXED_RANGE); m = m[1:-1, 1:-1]; print(nom, 'trou de', int((m > 0).sum()), 'pixels')
    a = cv2.GaussianBlur(cv2.dilate(m, np.ones((5, 5), np.uint8)).astype(np.float32) / 255, (0, 0), 1.0); im[..., 3] = (im[..., 3] * (1 - a)).astype(np.uint8)
    b = cv2.dilate(m, np.ones((9, 9), np.uint8)) > 0; gris = im[..., :3].min(2) > 60; im[..., :3][b & gris] = (52, 22, 44)     # le bord garde la couleur du trait, sans liseré blanc
    cv2.imwrite(f, im)
def guerir():
    import shutil
    im = cv2.imread(f'{PREP}/patte_plaie.jpg').astype(np.float32); m = np.zeros(im.shape[:2], np.uint8); L = lambda pts, e: cv2.polylines(m, [np.array(pts, np.int32)], False, 255, e, cv2.LINE_AA)
    L([(642, 1385), (700, 1350)], 18); L([(723, 1290), (722, 1316), (710, 1336)], 18); L([(700, 1335), (727, 1358)], 46); L([(735, 1345), (756, 1348)], 24); L([(730, 1352), (780, 1382), (806, 1412), (842, 1441)], 24); L([(778, 1352), (806, 1412)], 16); L([(812, 1420), (822, 1450), (828, 1478)], 14)
    b = m > 0; y0, y1, x0, x1 = 1240, 1510, 590, 890; z = im[y0:y1, x0:x1].copy(); k = b[y0:y1, x0:x1]; z[k] = cv2.inpaint(z.astype(np.uint8), k.astype(np.uint8) * 255, 5, cv2.INPAINT_TELEA).astype(np.float32)[k]
    for _ in range(3000): v = cv2.blur(z, (3, 3)); z[k] = v[k]                                             # le pelage se prolonge en douceur sous l'ancienne plaie
    a = cv2.GaussianBlur(cv2.dilate(m, np.ones((3, 3), np.uint8)).astype(np.float32) / 255, (0, 0), 1.5)[y0:y1, x0:x1, None]; im[y0:y1, x0:x1] = im[y0:y1, x0:x1] * (1 - a) + z * a
    def trait(pts, e, c, f, fl):
        n = np.zeros(im.shape[:2], np.uint8); cv2.polylines(n, [np.array(pts, np.int32)], False, 255, e, cv2.LINE_AA); n = cv2.GaussianBlur(n, (0, 0), fl).astype(np.float32)[..., None] / 255 * f; im[:] = im * (1 - n) + n * np.array(c, np.float32)
    C = [(674, 1371), (700, 1352), (725, 1343), (755, 1321)]; trait([(x + 1, y + 4) for x, y in C], 7, (92, 132, 196), .55, 1.6); trait(C, 6, (196, 226, 252), .95, 1.0)
    for x, y in ((691, 1359), (714, 1347), (737, 1334)): trait([(x - 8, y - 16), (x + 8, y + 16)], 5, (196, 226, 252), .85, .9)
    cv2.imwrite(f'{PREP}/patte_guerie.jpg', np.clip(im + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95]); shutil.copyfile(f'{PREP}/patte_plaie.prof.png', f'{PREP}/patte_guerie.prof.png')
def ombre():
    im = cv2.imread(f'{PREP}/h6_nocebo.jpg'); h, w = im.shape[:2]; s = cv2.resize(im, (w // 2, h // 2), interpolation=cv2.INTER_AREA); H2, W2 = s.shape[:2]; P = cv2.resize(cv2.imread(f'{PREP}/h6_nocebo.prof.png', 0), (W2, H2)).astype(np.float32) / 255
    Z = [(.10, .235), (.56, .235), (.56, .405), (.468, .405), (.468, .50), (.50, .53), (.56, .56), (.56, .67), (.385, .67), (.385, .66), (.345, .60), (.26, .60), (.23, .57), (.165, .53), (.10, .53)]; z = np.zeros((H2, W2), np.uint8); cv2.fillPoly(z, [np.array([(x * W2, y * H2) for x, y in Z], np.int32)], 1)
    gros = lambda m, t: np.isin(*(lambda n, lab, st, _: (lab, [i for i in range(1, n) if st[i, 4] > t]))(*cv2.connectedComponentsWithStats(m))).astype(np.uint8); G = lambda x, e: cv2.GaussianBlur(x.astype(np.float32) * 255, (0, 0), e)
    d = np.full((H2, W2), cv2.GC_PR_BGD, np.uint8); d[P > .14] = cv2.GC_PR_FGD; d[P > .27] = cv2.GC_FGD; d[P < .045] = cv2.GC_BGD; d[(z > 0) & (P < .20)] = cv2.GC_BGD; cv2.grabCut(s, d, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
    o = cv2.morphologyEx(gros(np.isin(d, (cv2.GC_FGD, cv2.GC_PR_FGD)).astype(np.uint8), 1500), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8))                                       # l'homme, la table et la bougie
    L = s.astype(np.float32).mean(2) / 255; f = np.where(cv2.dilate(o, np.ones((17, 17), np.uint8)) > 0, 0, L).astype(np.float32); f = cv2.resize(f, (W2 // 4, H2 // 4), interpolation=cv2.INTER_NEAREST); f = cv2.GaussianBlur(cv2.morphologyEx(f, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))), (0, 0), 5); f = cv2.resize(f, (W2, H2)); r = np.clip((f - L) / np.maximum(f, .02), 0, 1)
    m = gros(cv2.morphologyEx(((r > .17) & (z > 0) & (o == 0)).astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), 500)
    k = 8; g = cv2.dilate(m, np.ones((27, 27), np.uint8)); g[int(.583 * H2):int(.6035 * H2), int(.232 * W2):int(.302 * W2)] = 1; g = g * (1 - o); plus = m.copy(); plus[int(.586 * H2):int(.6005 * H2), int(.238 * W2):int(.296 * W2)] = 1; b = cv2.resize(g * 255, (W2 // k * 2, H2 // k * 2), interpolation=cv2.INTER_AREA) > 20; q = cv2.resize(s, (b.shape[1], b.shape[0]), interpolation=cv2.INTER_AREA).astype(np.float32); q[b] = q[~b].mean(0); fix = cv2.resize(cv2.dilate(o, np.ones((9, 9), np.uint8)) * 255, (b.shape[1], b.shape[0]), interpolation=cv2.INTER_AREA) > 20
    c = ~fix; p = np.where(fix[..., None], 0, q)
    for _ in range(4000): v = cv2.blur(p, (3, 3)) / np.maximum(cv2.blur(c.astype(np.float32), (3, 3)), .11)[..., None]; p[b & c] = v[b & c]          # le mur se prolonge sous l'ombre, sans prendre la couleur de l'homme
    q[b & c] = p[b & c]; q = cv2.resize(q, (w, h), interpolation=cv2.INTER_CUBIC); a = cv2.GaussianBlur(cv2.resize(cv2.dilate(plus, np.ones((15, 15), np.uint8)) * (1 - o) * 255, (w, h)).astype(np.float32) / 255, (0, 0), 4)[..., None]; cv2.imwrite(f'{PREP}/h6_mur.jpg', np.clip(im * (1 - a) + q * a + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95])
    cv2.imwrite(f'{PREP}/h6_calques.png', np.dstack([G(m, 1.6), G(o, 1.0), np.zeros((H2, W2), np.float32)]).astype(np.uint8)); print('ombre', int(m.sum()), 'px ; premier plan', int(o.sum()), 'px')
def courbe(pts, n=24):
    """courbe lisse passant par les points (Catmull-Rom)"""
    P = np.array([pts[0], *pts, pts[-1]], np.float64); t = np.linspace(0, 1, n, endpoint=False)[:, None]; return np.concatenate([.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(P, P[1:], P[2:], P[3:])] + [P[-1:]])
def paume():
    f = f'{PREP}/h7b_paume.jpg'; im = cv2.imread(f).astype(np.float32); h, w = im.shape[:2]; k = 4; X0, Y0, X1, Y1 = 1180, 1050, 1480, 1400; z = im[Y0:Y1, X0:X1].copy(); L = lambda pts: np.round((np.array(pts) - (X0, Y0)) * k * 16).astype(np.int32)
    def masque(pts, flou=.8): m = np.zeros(((Y1 - Y0) * k, (X1 - X0) * k), np.uint8); cv2.fillPoly(m, [L(pts)], 255, cv2.LINE_8, 4); return cv2.GaussianBlur(cv2.resize(m, (X1 - X0, Y1 - Y0), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, (0, 0), flou)[..., None]
    def trait(pts, e0, flou=.6):
        c = courbe(pts); d = np.gradient(c, axis=0); d /= np.maximum(np.hypot(*d.T)[:, None], 1e-6); e = np.interp(np.linspace(0, 1, len(c)), np.linspace(0, 1, len(e0)), e0) / 2; nrm = np.stack([-d[:, 1], d[:, 0]], 1) * e[:, None]; return masque(np.concatenate([c + nrm, (c - nrm)[::-1]]), flou)
    coul = lambda x, y, r=5: np.median(im[y - r:y + r, x - r:x + r].reshape(-1, 3), 0); haut, bas, ombre, noir = coul(1306, 1160), coul(1330, 1262), coul(1398, 1238, 3), np.array([18, 12, 22], np.float32)
    bord = courbe([(1322, 1097), (1346, 1095), (1373, 1102), (1395, 1121), (1409, 1148), (1416, 1180), (1417, 1212), (1415.5, 1238)]); dedans = [(1256, 1311), (1254, 1290), (1262, 1258), (1284, 1212), (1306, 1176), (1322, 1140), (1326, 1104)]
    y = np.mgrid[Y0:Y1, X0:X1][0].astype(np.float32)[..., None]; q = np.clip((y - 1160) / 110, 0, 1); clair = haut * (1 - q) + bas * q
    m = masque(np.concatenate([dedans, bord, [(1392, 1226), (1366, 1262), (1336, 1296), (1318, 1316), (1300, 1328), (1276, 1318)]])); z = z * (1 - m) + clair * m
    m = masque(np.concatenate([courbe([(1390, 1232), (1396, 1196), (1392, 1160), (1378, 1128), (1356, 1103)]), bord[24:]]), 1.1); z = z * (1 - m) + ombre * m
    m = trait([(1306, 1102), (1322, 1096.5), (1346, 1094.5), (1373, 1102), (1395, 1121), (1409, 1148), (1416, 1180), (1417, 1212), (1415.5, 1238), (1411.5, 1256)], (7, 9.5, 11.5, 11.5, 11.5, 11, 9.5)); z = z * (1 - m) + noir * m
    m = trait([(1236, 1257), (1262, 1277), (1290, 1310), (1312, 1344)], (.8, 3, 3.6, 3.6, 3, 1)); z = z * (1 - m) + noir * m; im[Y0:Y1, X0:X1] = z; cv2.imwrite(f, np.clip(im + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 95]); print('paume : cinq doigts')
if __name__ == '__main__': globals()[sys.argv[1]](*sys.argv[2:])
