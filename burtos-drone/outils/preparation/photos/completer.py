# Complète la partie cachée de chaque étage (ce que l'étage du dessus masquait sur la photo), dans le même style photo.
# Seule la zone cachée est créée ; tout ce qui est visible sur l'affiche reste la photo d'origine.
import os; ICI=os.path.dirname(os.path.abspath(__file__)); AT=os.environ.get('ATELIER','/tmp/atelier'); DEPOT=os.path.abspath(ICI+'/../../../..')      # dossier de travail, racine du dépôt
import sys, json, time, os, numpy as np, cv2, torch
sys.path.insert(0, ICI)
from PIL import Image
from couches import MOD
from fabriquer import B, etaler
torch.set_num_threads(4)
_p = {}
def pipe():
    if 'p' not in _p:
        from diffusers import StableDiffusionInpaintPipeline, LCMScheduler, UNet2DConditionModel, AutoencoderKL, DDIMScheduler
        from transformers import CLIPTextModel, CLIPTokenizer
        m = MOD + 'sd'; d = torch.float32
        u = UNet2DConditionModel.from_pretrained(m, subfolder='unet', variant='fp16', torch_dtype=d); v = AutoencoderKL.from_pretrained(m, subfolder='vae', variant='fp16', torch_dtype=d)
        t = CLIPTextModel.from_pretrained(m, subfolder='text_encoder', variant='fp16', torch_dtype=d); k = CLIPTokenizer.from_pretrained(m, subfolder='tokenizer')
        p = StableDiffusionInpaintPipeline(vae=v, text_encoder=t, tokenizer=k, unet=u, scheduler=DDIMScheduler.from_pretrained(m, subfolder='scheduler'), safety_checker=None, feature_extractor=None, requires_safety_checker=False)
        p.scheduler = LCMScheduler.from_config(p.scheduler.config); p.load_lora_weights(MOD + 'lcm-lora.safetensors'); p.fuse_lora(); p.set_progress_bar_config(disable=True); _p['p'] = p
    return _p['p']
def agr():
    if 'a' not in _p:
        from agrandir import charger
        _p['a'] = charger(MOD + 'nomos2plksr.safetensors')
    return _p['a']

def ellipse(H, W, e, k, ox):
    cx, cy, rx, ry = e[:4]; ang = e[4] if len(e) > 4 else 0
    z = np.zeros((H, W), np.uint8); cv2.ellipse(z, (int((cx - ox) * k), int(cy * k)), (int(rx * k), int(ry * k)), ang, 0, 360, 1, -1); return z
# forme complète de chaque étage : ellipse (centre x, y, demi-axes, angle) relevée sur les vues ; 'trou' = intérieur d'un anneau ; 'coque' = enveloppe convexe
K = {'le-big-states': (2320 / 1700, 0), 'le-spicy': (2.332, 0), 'le-montagnard': (2.508, 823.2), 'le-mac-10': (2.7005, 1732)}
FORMES = {
  'le-big-states': {'steak1': dict(e=(855, 664, 575, 122)), 'steak2': dict(e=(866, 886, 594, 112)), 'bacon': dict(e=(850, 1185, 600, 165)),
     'ring1': dict(e=(652, 1368, 354, 163, -20), trou=(622, 1345, 140, 58, -22)), 'ring2': dict(e=(1063, 1420, 350, 152, 17), trou=(1085, 1400, 142, 50, 15)), 'pain_bas': dict(e=(855, 1690, 612, 205))},
  'le-spicy': {'sauce': dict(e=(412, 380, 275, 56)), 'jal2': dict(e=(345, 474, 66, 38)), 'jal4': dict(e=(497, 493, 56, 42)), 'bacon': dict(coque=1), 'steak1': dict(e=(418, 768, 294, 84)), 'steak2': dict(e=(420, 880, 298, 76)), 'pain_bas': dict(e=(419, 965, 287, 62))},
  'le-montagnard': {'sauce': dict(e=(1278, 400, 330, 74, -5)), 'galette': dict(e=(1280, 530, 335, 92, -4)), 'steak1': dict(e=(1285, 690, 338, 102, -7)), 'steak2': dict(e=(1290, 835, 345, 98, -6)), 'pain_bas': dict(e=(1302, 925, 335, 88, -6))},
  'le-mac-10': {'pain_haut': dict(coque=1), 'poulet': dict(coque=1), 'steak1': dict(e=(2158, 640, 312, 112, -8)), 'steak2': dict(e=(2172, 790, 308, 98, -8)), 'pain_bas': dict(e=(2175, 915, 305, 92, -9))}}
TXT = {'steak': 'melted cheddar cheese slice covering the top of a grilled beef patty, glossy smooth yellow cheese, professional food photography, studio light, dark background',
  'bacon': 'crispy fried bacon strips, glossy red and white streaks, professional food photography, studio light, dark background', 'ring': 'one golden fried onion ring, crispy breaded crust, professional food photography, studio light, dark background',
  'pain_bas': 'toasted brioche burger bun bottom half, golden grilled surface, professional food photography, studio light, dark background', 'pain_haut': 'toasted underside of a brioche burger bun, golden brown grilled crumb, professional food photography',
  'sauce': 'creamy beige burger sauce with herbs and pepper, glossy, professional food photography, dark background', 'jal': 'slice of green jalapeno pepper with seeds, professional food photography, dark background',
  'galette': 'crispy golden hash brown potato patty, professional food photography, dark background', 'poulet': 'slice of smoked chicken breast, smooth pale pink meat, professional food photography, dark background'}
def phrase(c): return next(v for k, v in TXT.items() if c.startswith(k))

@torch.inference_mode()
def completer(nom, c, graine=3, pas=8, force=.86, texte=None):
    t0 = time.time(); k, ox = K[nom]; d = B[nom]; W, H = Image.open(d['src']).size; x0, y0, x1, y1 = json.load(open(f'couches/{nom}/{c}.json')); r = np.asarray(Image.open(f'couches/{nom}/{c}.png'))
    rgb = np.zeros((H, W, 3), np.uint8); a = np.zeros((H, W), np.float32); rgb[y0:y1, x0:x1] = r[..., :3]; a[y0:y1, x0:x1] = r[..., 3] / 255.
    i = d['ordre'].index(c); dessus = np.zeros((H, W), np.uint8)
    for o in d['ordre'][:i]:
        q = f"masques/{d['pre']}{o}.png"
        if os.path.exists(q): dessus |= (np.asarray(Image.open(q)) > 127).astype(np.uint8)
    F = FORMES[nom][c]; vis = (a > .5).astype(np.uint8)
    if 'coque' in F:
        cs, _ = cv2.findContours(vis, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); S = np.zeros_like(vis); cv2.fillConvexPoly(S, cv2.convexHull(np.concatenate(cs)), 1)
    else:
        S = ellipse(H, W, F['e'], k, ox)
        if 'trou' in F: S &= 1 - ellipse(H, W, F['trou'], k, ox)
    S &= cv2.dilate(dessus, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
    if 'trou' not in F and 'coque' not in F:                                    # on ne prolonge que vers l'arrière (au-dessus de la partie visible)
        bas = np.zeros(W, int);
        for x in range(W):
            y = np.flatnonzero(vis[:, x]); bas[x] = y[-1] if len(y) else 0
        S &= (np.arange(H)[:, None] <= bas[None]).astype(np.uint8) | (bas[None] == 0).astype(np.uint8)
    cache = cv2.dilate(S & (1 - vis), np.ones((13, 13))) & cv2.dilate(dessus, np.ones((25, 25))); haut = np.full(W, H)          # seule la zone cachée par l'étage du dessus est créée
    S = cv2.morphologyEx(S | vis, cv2.MORPH_CLOSE, np.ones((9, 9))); neuf = S & (1 - vis) & cache; n_, lab, st, _ = cv2.connectedComponentsWithStats(neuf, 8)
    for j in range(1, n_):
        if st[j, 4] < 500: neuf[lab == j] = 0
    S = vis | neuf
    if 'trou' not in F and 'coque' not in F:
        cs, _ = cv2.findContours(S, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); z = np.zeros_like(S); cv2.drawContours(z, cs, -1, 1, -1); trous = z & (1 - S); neuf |= trous; S |= trous
    if neuf.sum() < 400: print(nom, c, 'rien à compléter'); return
    # plan de travail : l'étage seul sur un fond sombre uni
    ys, xs = np.nonzero(S); mg = 60; X0, Y0, X1, Y1 = max(0, xs.min() - mg), max(0, ys.min() - mg), min(W, xs.max() + mg), min(H, ys.max() + mg); w, h = X1 - X0, Y1 - Y0
    LW = 768 if w >= h else int(round(768 * w / h / 8)) * 8; LH = max(384, int(round(LW * h / w / 8)) * 8);
    if LH == 384 and LW * h / w < 384: ajout = int(384 * w / LW - h); Y0 = max(0, Y0 - ajout // 2); Y1 = min(H, Y0 + h + ajout); h = Y1 - Y0
    fond = np.array([22, 17, 14], np.float32); base = rgb[Y0:Y1, X0:X1] * a[Y0:Y1, X0:X1, None] + fond * (1 - a[Y0:Y1, X0:X1, None])
    m = cv2.dilate(neuf, np.ones((9, 9)))[Y0:Y1, X0:X1] & (1 - cv2.erode(vis, np.ones((9, 9)))[Y0:Y1, X0:X1])
    # amorce : couleur moyenne de l'étage dans la zone à créer (évite que le modèle y peigne du fond)
    ini = cv2.inpaint(cv2.resize(base.astype(np.uint8), (LW // 2, LH // 2), interpolation=cv2.INTER_AREA), cv2.resize(m, (LW // 2, LH // 2), interpolation=cv2.INTER_NEAREST) | (cv2.resize(1 - S[Y0:Y1, X0:X1], (LW // 2, LH // 2), interpolation=cv2.INTER_NEAREST)), 7, cv2.INPAINT_TELEA)
    ini = cv2.resize(ini, (w, h), interpolation=cv2.INTER_CUBIC); zone = (S[Y0:Y1, X0:X1] > 0) & (m > 0); base2 = base.copy(); base2[zone] = ini[zone]
    im = Image.fromarray(cv2.resize(base2.astype(np.uint8), (LW, LH), interpolation=cv2.INTER_AREA)); mk = Image.fromarray((cv2.resize(m.astype(np.float32), (LW, LH), interpolation=cv2.INTER_AREA) > .3).astype(np.uint8) * 255)
    o = pipe()(prompt=texte or phrase(c), image=im, mask_image=mk, height=LH, width=LW, num_inference_steps=pas, guidance_scale=1.0, strength=force, generator=torch.Generator().manual_seed(graine)).images[0]
    from agrandir import agrandir
    hd = np.asarray(agrandir(agr(), o, tuile=224, bord=16).resize((w, h), Image.LANCZOS)).astype(np.float32)
    # raccord : couleur moyenne ajustée au bord visible, puis fondu de quelques pixels
    bande = (cv2.dilate(neuf, np.ones((41, 41)))[Y0:Y1, X0:X1] > 0) & (cv2.erode(vis, np.ones((5, 5)))[Y0:Y1, X0:X1] > 0)
    if bande.sum() > 500: dc = rgb[Y0:Y1, X0:X1][bande].astype(np.float32).mean(0) - hd[bande].mean(0); hd = hd + dc * .8
    lv = (rgb[Y0:Y1, X0:X1] @ np.array([.3, .59, .11])).astype(np.float32); lg = (hd.clip(0, 255) @ np.array([.3, .59, .11])).astype(np.float32); nz, vz = neuf[Y0:Y1, X0:X1] > 0, cv2.erode(vis, np.ones((3, 3)))[Y0:Y1, X0:X1] > 0; rr = np.full(w, np.nan, np.float32)
    for x in range(w):
        y = np.flatnonzero(nz[:, x])
        if len(y) < 6: continue
        yb = y[-1]; v = lv[yb + 3:yb + 18, x][vz[yb + 3:yb + 18, x]]; g = lg[max(0, yb - 16):yb - 1, x][nz[max(0, yb - 16):yb - 1, x]]
        if len(v) > 6 and len(g) > 3: rr[x] = (v.mean() + 6) / (g.mean() + 6)
    ok = np.isfinite(rr)
    if ok.sum() > 20:
        rr = np.interp(np.arange(w), np.flatnonzero(ok), rr[ok]).clip(.28, 1.3).astype(np.float32); rr = cv2.GaussianBlur(rr[None], (0, 0), 22)[0]; hd = hd * np.where(nz, rr[None], 1)[..., None]
    f = cv2.GaussianBlur(cv2.erode(vis, np.ones((7, 7))).astype(np.float32), (0, 0), 2.5)[Y0:Y1, X0:X1, None]; prof = rgb.astype(np.float32).copy(); prof[Y0:Y1, X0:X1] = rgb[Y0:Y1, X0:X1] * f + hd * (1 - f)
    # ombre portée de l'étage du dessus sur la zone cachée, plus forte vers le fond
    dist = cv2.distanceTransform(neuf, cv2.DIST_L2, 5); om = 1 - .3 * np.clip(dist / (80 * k / 1.3647), 0, 1); prof *= cv2.GaussianBlur(om.astype(np.float32), (0, 0), 6)[..., None]
    Sf = cv2.GaussianBlur(cv2.erode(S, np.ones((3, 3))).astype(np.float32), (0, 0), 1.6); af = np.where(cv2.dilate(neuf, np.ones((5, 5))) > 0, np.maximum(a, Sf), a); af = np.where(af < .02, 0, af)
    ys, xs = np.nonzero(af > 0); x0, y0, x1, y1 = max(0, xs.min() - 6), max(0, ys.min() - 6), min(W, xs.max() + 7), min(H, ys.max() + 7); so = f'complets/{nom}'; os.makedirs(so, exist_ok=True)
    Image.fromarray(etaler(np.dstack([prof.clip(0, 255).astype(np.uint8), (af * 255).round().astype(np.uint8)])[y0:y1, x0:x1]), 'RGBA').save(f'{so}/{c}.png'); json.dump([int(x0), int(y0), int(x1), int(y1)], open(f'{so}/{c}.json', 'w'))
    print(nom, c, (LW, LH), f'{100 * neuf.sum() / S.sum():.0f}% créé', f'{time.time() - t0:.0f}s', flush=True)
if __name__ == '__main__':
    for arg in sys.argv[1:]:
        nom, _, cl = arg.partition(':')
        for c in (cl.split(',') if cl else FORMES[nom]): completer(nom, c)
