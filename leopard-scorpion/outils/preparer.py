"""Prépare les dessins pour l'animation : agrandit x2 (Real-ESRGAN, version animation), détoure les personnages, calcule la profondeur.
Usage : python preparer.py <dossier des dessins> <dossier des modèles> nom1 nom2 ...   (perso:nom pour détourer)"""
import sys, os, time, numpy as np, cv2, torch
from spandrel import ModelLoader
torch.set_grad_enabled(False); torch.set_num_threads(4)
SRC, MOD = sys.argv[1], sys.argv[2]; noms = sys.argv[3:]
DST = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dessins', 'prepares'); os.makedirs(DST, exist_ok=True)
sr = ModelLoader().load_from_file(MOD + '/esrgan/realesr-animevideov3.pth').model.eval().to(torch.bfloat16)

def agrandir(im, tuile=448, bord=16):
    """x4 par tuiles puis réduction à x2 : traits nets, sans escalier"""
    h, w = im.shape[:2]; out = np.zeros((h * 2, w * 2, 3), np.float32)
    x = torch.from_numpy(cv2.cvtColor(im, cv2.COLOR_BGR2RGB).astype(np.float32) / 255).permute(2, 0, 1)[None]
    x = torch.nn.functional.pad(x, (bord,) * 4, mode='reflect')
    for y in range(0, h, tuile):
        for c in range(0, w, tuile):
            hh, ww = min(tuile, h - y), min(tuile, w - c)
            r = sr(x[:, :, y:y + hh + 2 * bord, c:c + ww + 2 * bord].to(torch.bfloat16)).float()[0].permute(1, 2, 0).numpy()
            r = r[bord * 4:(bord + hh) * 4, bord * 4:(bord + ww) * 4]
            out[y * 2:(y + hh) * 2, c * 2:(c + ww) * 2] = cv2.resize(r, (ww * 2, hh * 2), interpolation=cv2.INTER_AREA)
    return np.clip(out, 0, 1)

TROU = 9000                                                     # aire minimale d'un vrai trou (les taches blanches du pelage sont plus petites)
def detourer(im):
    """fond blanc -> transparent ; le contour sombre du dessin donne un bord propre"""
    mn = im.min(2); h, w = mn.shape; blanc = (mn > .93).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(blanc, connectivity=4)
    bords = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    dehors = np.isin(lab, list(bords))
    for i in range(1, n):                                        # grands trous fermés parfaitement blancs (entre les pattes, la queue…)
        if i in bords or st[i, 4] < 700: continue
        z = lab == i; vide = st[i, 4] > TROU and mn[z].mean() > .985 and mn[z].std() < .012
        print('   zone blanche fermée', tuple(st[i, :4]), 'aire', st[i, 4], '-> trou' if vide else '-> gardée')
        if vide: dehors |= z
    dehors = dehors.astype(np.uint8)
    bande = (cv2.dilate(dehors, np.ones((9, 9), np.uint8)) > 0) & (dehors == 0)
    fonce = cv2.erode(mn, np.ones((11, 11), np.uint8)); a = np.where(dehors > 0, 0, 1).astype(np.float32)
    b = np.clip((1 - mn) / np.maximum(1 - fonce, .25), 0, 1); a[bande] = b[bande]
    a = np.clip((a - .06) / .9, 0, 1)
    # retire les poussières
    n, lab, st, _ = cv2.connectedComponentsWithStats((a > .3).astype(np.uint8), connectivity=8)
    if n > 2:
        g = 1 + int(np.argmax(st[1:, 4]))
        for i in range(1, n):
            if i != g and st[i, 4] < st[g, 4] * .002: a[lab == i] = 0
    rgb = np.where(a[..., None] > .02, np.clip((im - (1 - a[..., None])) / np.maximum(a[..., None], .02), 0, 1), 0)
    ys, xs = np.where(a > .05); y0, y1, x0, x1 = max(0, ys.min() - 6), min(h, ys.max() + 7), max(0, xs.min() - 6), min(w, xs.max() + 7)
    return np.dstack([rgb, a])[y0:y1, x0:x1]

prof = None
def profondeur(im, nom):
    global prof
    if prof is None:
        from transformers import AutoImageProcessor, AutoModelForDepthEstimation
        prof = (AutoImageProcessor.from_pretrained(MOD + '/prof'), AutoModelForDepthEstimation.from_pretrained(MOD + '/prof').eval())
    p, m = prof; x = p(images=(im * 255).astype(np.uint8), return_tensors='pt'); d = m(**x).predicted_depth[0].numpy()
    lo, hi = np.percentile(d, 1), np.percentile(d, 99); d = np.clip((d - lo) / (hi - lo), 0, 1).astype(np.float32)
    d = cv2.resize(d, (384, 384 * im.shape[0] // im.shape[1])); d = cv2.GaussianBlur(cv2.dilate(d, np.ones((7, 7))), (0, 0), 4)
    cv2.imwrite(f'{DST}/{nom}.prof.png', (d * 255).astype(np.uint8))

for n in noms:
    t = time.time(); perso = n.startswith('perso:'); n = n.split(':')[-1]
    f = f'{SRC}/{n}.png'; im = cv2.imread(f if os.path.exists(f) else f'{SRC}/{n}.webp'); g = agrandir(im)
    if perso:
        c = detourer(g); cv2.imwrite(f'{DST}/{n}.png', cv2.cvtColor((c * 255 + .5).astype(np.uint8), cv2.COLOR_RGBA2BGRA)); info = c.shape[:2]
    else:
        cv2.imwrite(f'{DST}/{n}.jpg', cv2.cvtColor((g * 255 + .5).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95]); profondeur(g, n); info = g.shape[:2]
    print(n, info, round(time.time() - t, 1), 's', flush=True)
