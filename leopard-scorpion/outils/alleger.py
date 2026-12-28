"""Allège les dessins pour le dépôt : les originaux et les personnages en WebP, les décors en JPEG 92.
Usage : python alleger.py <dossier des dessins bruts>   (seuls les dessins utilisés par la vidéo sont gardés)"""
import sys, os, glob
import cv2
BRUT = sys.argv[1]; D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dessins'); O = os.path.join(D, 'originaux'); P = os.path.join(D, 'prepares'); os.makedirs(O, exist_ok=True); av = ap = 0
for f in sorted(glob.glob(P + '/*')):
    nom, ext = os.path.splitext(os.path.basename(f))
    if nom.endswith('.prof') or nom == 'h6_calques': continue
    b = os.path.join(BRUT, nom + '.png'); im = cv2.imread(f, cv2.IMREAD_UNCHANGED); av += os.path.getsize(f)
    if ext == '.png': g = f[:-4] + '.webp'; assert cv2.imwrite(g, im, [cv2.IMWRITE_WEBP_QUALITY, 94]); os.remove(f)
    elif ext == '.jpg': g = f; assert cv2.imwrite(g, im, [cv2.IMWRITE_JPEG_QUALITY, 92])
    else: g = f
    ap += os.path.getsize(g)
    if os.path.exists(b): cv2.imwrite(f'{O}/{nom}.webp', cv2.imread(b), [cv2.IMWRITE_WEBP_QUALITY, 93])
    else: print('dessin brut absent :', nom)
print(f'dessins préparés : {av / 1e6:.1f} -> {ap / 1e6:.1f} Mo ; originaux : {sum(map(os.path.getsize, glob.glob(O + "/*"))) / 1e6:.1f} Mo')
