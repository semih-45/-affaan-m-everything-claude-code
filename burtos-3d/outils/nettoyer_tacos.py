"""Efface les flèches blanches des affiches de tacos (détourage BiRefNet) puis exporte les produits finaux.
Usage : python3 outils/nettoyer_tacos.py  ->  assets/produits/<nom>.png"""
import os, glob
import numpy as np, cv2
from PIL import Image
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SRC = os.path.join(R, 'donnees/detourage'); OUT = os.path.join(R, 'assets/produits'); os.makedirs(OUT, exist_ok=True)
TACOS = ['poulet-merguez', 'steak-poulet', 'cordon-bleu-tenders', 'steak-tenders']
def k(r): return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
for f in sorted(glob.glob(os.path.join(SRC, '*-birefnet-general.png'))):
    nom = os.path.basename(f).replace('-birefnet-general.png', '')
    im = np.array(Image.open(f).convert('RGBA')); rgb = im[..., :3].copy(); a = im[..., 3].copy()
    if nom in TACOS:
        mn = rgb.min(-1).astype(int); mx = rgb.max(-1).astype(int)
        blanc = ((mn >= 226) & (mx - mn <= 22)).astype(np.uint8)
        fin = blanc & (1 - cv2.morphologyEx(blanc, cv2.MORPH_OPEN, k(4)))      # structures fines seulement
        n, lab, st, _ = cv2.connectedComponentsWithStats(fin, 8)
        graines = np.zeros_like(fin)
        for i in range(1, n):
            w, h, ar = st[i, 2], st[i, 3], st[i, 4]
            if ar >= 40 and max(w, h) >= 24: graines[lab == i] = 1          # longues lignes = flèches
        # pointes de flèche : taches blanches touchant une ligne
        n2, lab2, st2, _ = cv2.connectedComponentsWithStats(blanc, 8)
        touche = np.unique(lab2[cv2.dilate(graines, k(2)) > 0])
        for i in touche:
            if i and st2[i, 4] < 1500: graines[lab2 == i] = 1
        # lignes claires et fines sur la galette (flèches semi-transparentes) et pointes isolées
        L = rgb.astype(np.float32).mean(-1)
        th = L - cv2.morphologyEx(L, cv2.MORPH_OPEN, k(4))
        clair = ((th > 16) & ((mx - mn) < 70) & (a > 0)).astype(np.uint8)
        n3, lab3, st3, _ = cv2.connectedComponentsWithStats(clair, 8)
        for i in range(1, n3):
            w, h, ar = st3[i, 2], st3[i, 3], st3[i, 4]
            pur = blanc[lab3 == i].mean()
            if (max(w, h) >= 30 and ar >= 30 and ar / (w * h) < 0.35) or (ar >= 20 and pur > 0.5 and ar / (w * h) < 0.45 and max(w, h) >= 9):
                graines[lab3 == i] = 1
        # bords anti-crénelés des flèches (presque blancs) au voisinage
        presque = ((mn >= 185) & (mx - mn <= 45)).astype(np.uint8)
        fleche = cv2.dilate(graines, k(2)) | (presque & cv2.dilate(graines, k(6)))
        fleche = cv2.dilate(fleche, k(2))
        corps = cv2.morphologyEx((a > 128).astype(np.uint8), cv2.MORPH_OPEN, k(8))
        corps = cv2.dilate(corps, k(3)).astype(np.float32)
        corps = cv2.GaussianBlur(corps, (0, 0), 1.2)
        rgb = cv2.inpaint(rgb, fleche * 255, 9, cv2.INPAINT_TELEA)
        a = (a.astype(np.float32) * np.clip(corps, 0, 1)).astype(np.uint8)
        # supprime les petits restes isolés hors du corps
        n, lab, st, _ = cv2.connectedComponentsWithStats((a > 40).astype(np.uint8), 8)
        garde = np.zeros(n, bool); garde[np.argmax(st[1:, 4]) + 1] = True
        for i in range(1, n):
            if st[i, 4] > 4000: garde[i] = True
        a = (a * garde[lab]).astype(np.uint8)
    # marge transparente + recadrage serré
    ys, xs = np.where(a > 8); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    out = np.dstack([rgb, a])[max(0, y0 - 6):y1 + 7, max(0, x0 - 6):x1 + 7]
    Image.fromarray(out).save(os.path.join(OUT, nom + '.png'))
    print(nom, out.shape[1], 'x', out.shape[0])
