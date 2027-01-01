"""Vectorise le lettrage des affiches et du logo BURTOS -> assets/lettrage/lettres.json
Chaque glyphe : contours (courbes de Bézier) en unités « hauteur de capitale = 1 », origine en bas à gauche.
Usage : python3 outils/lettrage.py <dossier sources (affiches/ + logo/)>"""
import sys, os, re, json, subprocess, tempfile
import numpy as np, cv2
from PIL import Image
from scipy import ndimage
SRC = sys.argv[1]; R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SUR = 8                                                       # suréchantillonnage avant vectorisation

def masque_blanc(nom, boite):
    im = Image.open(f'{SRC}/affiches/{nom}.png').convert('RGB').crop(boite)
    b = np.asarray(im)[..., 2].astype(np.float32)              # canal bleu : blanc = 255, jaune et noir = 0
    g = cv2.resize(b, None, fx=SUR, fy=SUR, interpolation=cv2.INTER_CUBIC)
    return cv2.GaussianBlur(g, (0, 0), SUR * .35) > 128

def masque_cerne(nom, boite):                                  # lettres remplies en dégradé, cernées de noir (LE MAC-10)
    im = np.asarray(Image.open(f'{SRC}/affiches/{nom}.png').convert('RGB').crop(boite)).astype(np.float32).max(-1)
    g = cv2.GaussianBlur(cv2.resize(im, None, fx=SUR, fy=SUR, interpolation=cv2.INTER_CUBIC), (0, 0), SUR * .35)
    clair = g > 118; lab, n = ndimage.label(clair)
    bord = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]])))
    return np.isin(lab, [i for i in range(1, n + 1) if i not in bord])

def vectoriser(m):
    """masque booléen -> liste de sous-chemins [[x0,y0],[c1x,c1y,c2x,c2y,x,y]|[x,y]...] (y vers le haut, pixels)"""
    h, w = m.shape
    with tempfile.TemporaryDirectory() as d:
        Image.fromarray(np.where(m, 0, 255).astype(np.uint8)).convert('1').save(f'{d}/m.pbm')
        subprocess.run(['potrace', '-s', '-a', '1.1', '-O', '0.6', '-t', '60', '--flat', f'{d}/m.pbm', '-o', f'{d}/m.svg'], check=True)
        svg = open(f'{d}/m.svg').read()
    tr = re.search(r'translate\(([-\d.]+),([-\d.]+)\) scale\(([-\d.]+),([-\d.]+)\)', svg); ty, sx, sy = float(tr[2]), float(tr[3]), float(tr[4])
    out = []
    for dd in re.findall(r' d="([^"]+)"', svg):
        jet = re.findall(r'[MmLlCcZz]|-?\d+(?:\.\d+)?', dd); i = 0; cmd = None; x = y = x0 = y0 = 0; cur = None
        while i < len(jet):
            if re.match(r'[A-Za-z]', jet[i]): cmd = jet[i]; i += 1
            if cmd in 'Zz':
                x, y = x0, y0; continue
            n = {'m': 2, 'l': 2, 'c': 6}[cmd.lower()]; v = list(map(float, jet[i:i + n])); i += n
            if cmd.islower(): v = [a + (x if k % 2 == 0 else y) for k, a in enumerate(v)]
            x, y = v[-2], v[-1]
            if cmd in 'Mm': x0, y0 = x, y; cur = [v]; out.append(cur); cmd = 'l' if cmd == 'm' else 'L'
            else: cur.append(v)
    return [[[(a * sx if k % 2 == 0 else a * -sy + (h - ty)) for k, a in enumerate(s)] for s in c] for c in out]

GL = {}; APERCU = []
def garder(nom, m, x0, ybas, cap, remplace=False):
    """m : masque complet du glyphe ; x0 : bord gauche ; ybas : ligne de base (pixels image) ; cap : hauteur de capitale"""
    if nom in GL and not remplace: return
    ys, xs = np.where(m); h = m.shape[0]
    ch = vectoriser(m); f = lambda s: [round((a - x0) / cap if k % 2 == 0 else (a - (h - ybas)) / cap, 4) for k, a in enumerate(s)]
    GL[nom] = {'l': round((xs.max() + 1 - x0) / cap, 4), 'c': [[f(s) for s in c] for c in ch]}

def lettres(nom, boite, lignes, cerne=False):
    """découpe une zone de l'affiche en lettres ; lignes = [(y0, y1, 'TEXTE SANS ESPACES')] en pixels de la zone"""
    M = (masque_cerne if cerne else masque_blanc)(nom, boite)
    for y0, y1, texte in lignes:
        L = M.copy(); L[:y0 * SUR] = 0; L[y1 * SUR:] = 0
        lab, n = ndimage.label(L); obj = ndimage.find_objects(lab); comp = []
        for i, o in enumerate(obj, 1):
            aire = (lab[o] == i).sum() / SUR ** 2
            if aire > 30: comp.append([o[1].start, o[1].stop, o[0].start, o[0].stop, [i], aire])
        comp.sort(); print(nom, texte, len(texte), 'lettres,', len(comp), 'morceaux', [(round(c[0] / SUR), round((c[1] - c[0]) / SUR), round((c[3] - c[2]) / SUR)) for c in comp])
        yield lab, comp, texte

if __name__ == '__main__':
    B = {'le-big-states': ((150, 1070, 710, 1170), [(0, 100, 'LEBIGSTATES')], 0), 'le-spicy': ((215, 1015, 650, 1135), [(0, 120, 'LESPICY')], 0),
         'le-montagnard': ((135, 1055, 730, 1165), [(0, 110, 'LEMONTAGNARD')], 0), 'poulet-merguez': ((70, 985, 780, 1100), [(0, 115, 'POULETMERGUEZ')], 0),
         'steak-tenders': ((185, 925, 680, 1200), [(0, 140, 'VIANDE'), (140, 275, 'TENDERS')], 0), 'steak-poulet': ((120, 930, 745, 1175), [(0, 138, 'VIANDEHACHEE'), (138, 245, 'POULETCURRY')], 0),
         'cordon-bleu-tenders': ((130, 935, 735, 1165), [(0, 112, 'CORDON-BLEU'), (112, 230, 'TENDERS')], 0), 'le-mac-10': ((240, 1110, 610, 1225), [(0, 115, 'LEMAC-10')], 1)}
    # glyphes retenus : affiche -> {lettre: (ligne, indice de la lettre)} ; les lettres qui se touchent (MON, OU, DON) sont prises ailleurs
    CHOIX = {'steak-tenders': {'V': (0, 0), 'I': (0, 1), 'A': (0, 2), 'N': (0, 3), 'D': (0, 4), 'E': (0, 5), 'T': (1, 0), 'R': (1, 5), 'S': (1, 6)},
             'cordon-bleu-tenders': {'C': (0, 0), '-': (0, 3), 'B': (0, 4), 'L': (0, 5), 'U': (0, 7)}, 'le-spicy': {'P': (0, 3), 'Y': (0, 6)},
             'poulet-merguez': {'O': (0, 1), 'M': (0, 6), 'G': (0, 9), 'Z': (0, 12)}, 'steak-poulet': {'H': (0, 6), 'É': (0, (10, 11))}, 'le-mac-10': {'1': (0, 6), '0': (0, 7)}}
    for nom, (b, l, c) in B.items():
        for k, (lab, comp, texte) in enumerate(lettres(nom, b, l, c)):
            hs = sorted(q[3] - q[2] for q in comp); cap = hs[int(len(hs) * .6)]; bas = sorted(q[3] for q in comp)[len(comp) // 2]
            for g, (li, ix) in CHOIX.get(nom, {}).items():
                if li != k: continue
                ix = ix if isinstance(ix, tuple) else (ix,); m = np.isin(lab, [j for q in ix for j in comp[q][4]])
                garder(g, m, min(comp[q][0] for q in ix), bas, cap)
    # logo : « BUR-TOS » (lettres noires cernées de jaune) et « LIVRAISON DE NUIT » (lettres blanches), lune comprise
    lo = np.asarray(Image.open(f'{SRC}/logo/logo-original.png').convert('RGBA')).astype(np.float32); print('logo', lo.shape)
    LOGO = {}
    def zone(nom, m, cap, x0, ybas):
        ch = vectoriser(m); f = lambda s: [round((a - x0) / cap if k % 2 == 0 else (a - (m.shape[0] - ybas)) / cap, 4) for k, a in enumerate(s)]
        LOGO[nom] = [[f(s) for s in c] for c in ch]
    y0, y1, x0, x1 = 880, 1480, 400, 1980; z = lo[y0:y1, x0:x1]; s2 = 3
    noir = cv2.GaussianBlur(cv2.resize(z[..., :3].max(-1), None, fx=s2, fy=s2, interpolation=cv2.INTER_CUBIC), (0, 0), 1.2) < 70
    lab, n = ndimage.label(noir); obj = ndimage.find_objects(lab)
    comp = sorted([(o[1].start, o[1].stop, o[0].start, o[0].stop, i) for i, o in enumerate(obj, 1) if (lab[o] == i).sum() > 2500])
    print('noir', [(round(a / s2 + x0), round(c / s2 + y0), round((b - a) / s2), round((d - c) / s2)) for a, b, c, d, i in comp])
    blanc = cv2.GaussianBlur(cv2.resize(z[..., 2], None, fx=s2, fy=s2, interpolation=cv2.INTER_CUBIC), (0, 0), 1.2) > 190
    FACES = {'B': (438, 207), 'U': (648, 223), 'R': (882, 205), '-': (1101, 98), 'T': (1215, 207), 'O': (1424, 228), 'S': (1654, 219)}
    cap, bas = 290 * s2, (1224 - y0) * s2
    for g, (gx, gl) in FACES.items():
        i = [c[4] for c in comp if abs(c[0] / s2 + x0 - gx) < 3 and abs((c[1] - c[0]) / s2 - gl) < 4]; assert len(i) == 1, (g, i)
        zone(g, lab == i[0], cap, (438 - x0) * s2, bas)
    lb, n = ndimage.label(blanc); gros = [i for i, o in enumerate(ndimage.find_objects(lb), 1) if (lb[o] == i).sum() > 2500 and o[0].start > (1140 - y0) * s2]
    zone('LIVRAISON', np.isin(lb, gros), cap, (438 - x0) * s2, bas)
    dehors = ndimage.binary_fill_holes(blanc | noir); lune = [c[4] for c in comp if abs(c[0] / s2 + x0 - 529) < 3][0]
    zone('CERNE', lab == lune, cap, (438 - x0) * s2, bas)                       # lune + cerne noir de « LIVRAISON »
    for nx, nom in ((1325, 'CERNE_DE'), (1526, 'CERNE_NUIT')): zone(nom, lab == [c[4] for c in comp if abs(c[0] / s2 + x0 - nx) < 3][0], cap, (438 - x0) * s2, bas)
    print('logo :', {k: len(v) for k, v in LOGO.items()})
    json.dump({'glyphes': GL, 'logo': LOGO}, open(os.path.join(R, 'assets/lettrage/lettres.json'), 'w'), separators=(',', ':'), ensure_ascii=False)
    print(len(GL), 'glyphes', ''.join(GL), os.path.getsize(os.path.join(R, 'assets/lettrage/lettres.json')) // 1024, 'Ko')
