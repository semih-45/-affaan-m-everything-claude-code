"""Détoure les produits (fond jaune des affiches) avec BiRefNet (licence MIT) via rembg.
Usage : python3 outils/detourer.py [modele] [produit]  (un processus par produit : le modèle est gourmand en mémoire)   -> assets/produits/<nom>.png (RGBA)"""
import os, sys, json
from PIL import Image
from rembg import new_session, remove
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
# zone de l'affiche contenant le produit (x0, y0, x1, y1) en pixels source
CADRES = {
    'le-burtos': (110, 110, 740, 1050), 'le-mac-10': (140, 300, 710, 1070), 'le-big-states': (140, 300, 720, 1045),
    'le-spicy': (190, 300, 670, 965), 'le-montagnard': (140, 300, 710, 1015),
    'poulet-merguez': (80, 420, 800, 840), 'steak-poulet': (50, 400, 860, 860), 'cordon-bleu-tenders': (80, 390, 810, 870), 'steak-tenders': (70, 410, 790, 840),
}
modele = sys.argv[1] if len(sys.argv) > 1 else 'birefnet-general'
seul = sys.argv[2] if len(sys.argv) > 2 else None   # un seul produit par processus (mémoire)
sess = new_session(modele)
os.makedirs(os.path.join(R, 'donnees/detourage'), exist_ok=True)
for nom, cadre in CADRES.items():
    if seul and nom != seul: continue
    if os.path.exists(os.path.join(R, f'donnees/detourage/{nom}-{modele}.png')): continue
    im = Image.open(os.path.join(R, f'sources/affiches/{nom}.png')).convert('RGB').crop(cadre)
    out = remove(im, session=sess, post_process_mask=False)
    out.save(os.path.join(R, f'donnees/detourage/{nom}-{modele}.png'))
    print(nom, out.size, flush=True)
print('FINI')
