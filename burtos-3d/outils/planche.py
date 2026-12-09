"""Planche contact des aperçus : python3 outils/planche.py h|v sortie.jpg [colonnes] [largeur]"""
import sys, glob, os
from PIL import Image
fmt = sys.argv[1]; out = sys.argv[2]; cols = int(sys.argv[3]) if len(sys.argv) > 3 else 3; lw = int(sys.argv[4]) if len(sys.argv) > 4 else 640
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
fs = sorted(glob.glob(os.path.join(R, f'rendus/apercu/{fmt}-*.jpg')), key=lambda f: float(os.path.basename(f)[2:-4]))
ims = [Image.open(f) for f in fs]
w = lw; h = int(w * ims[0].height / ims[0].width)
S = Image.new('RGB', (cols * w, ((len(ims) + cols - 1) // cols) * h))
for i, im in enumerate(ims): S.paste(im.resize((w, h)), ((i % cols) * w, (i // cols) * h))
S.save(out, quality=85); print(len(ims), 'images', S.size)
