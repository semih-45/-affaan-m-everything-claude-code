"""Repère les images 4K contenant des taches de halo (pixels invalides étalés par le bloom) en comparant
chaque image 4K (réduite) à l'aperçu basse résolution correspondant, qui n'a pas ce défaut.
Usage : python3 outils/detecter_taches.py h|v   -> liste des numéros d'images suspectes"""
import sys, os, glob
import numpy as np
from PIL import Image
from scipy import ndimage
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
f = sys.argv[1]
hd = os.path.join(R, f'rendus/images-{f}'); bd = os.path.join(R, f'rendus/images-{f}-x0.5')
susp = []
for p in sorted(glob.glob(os.path.join(hd, '*.jpg'))):
    n = os.path.basename(p); q = os.path.join(bd, n)
    if not os.path.exists(q): continue
    a = np.asarray(Image.open(p).convert('L').resize(Image.open(q).size, Image.BILINEAR), np.float32)
    b = np.asarray(Image.open(q).convert('L'), np.float32)
    m = (a > 215) & (a - b > 55)
    m = ndimage.binary_opening(m, iterations=2)
    lab, k = ndimage.label(m)
    if k:
        tailles = ndimage.sum(m, lab, range(1, k + 1))
        gros = (tailles > 250).sum()
        if gros: susp.append((int(n[:5]), int(gros), int(tailles.max())))
print(len(susp), 'images suspectes')
for s in susp: print(*s)
