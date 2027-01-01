"""Assemble des images en une planche légendée : python3 outils/mosaique.py sortie.jpg colonnes largeur img1 img2 ..."""
import sys, os
from PIL import Image, ImageDraw, ImageFont
out, cols, lw = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); fs = sys.argv[4:]; V = []
f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', max(12, lw // 20)) if os.path.exists('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf') else ImageFont.load_default()
for p in fs:
    im = Image.open(p).convert('RGB'); im = im.resize((lw, round(lw * im.height / im.width)), Image.LANCZOS); d = ImageDraw.Draw(im); d.text((6, 4), os.path.splitext(os.path.basename(p))[0], fill=(255, 230, 0), font=f, stroke_width=2, stroke_fill=(0, 0, 0)); V.append(im)
h = max(v.height for v in V); S = Image.new('RGB', (cols * lw, -(-len(V) // cols) * h))
for i, v in enumerate(V): S.paste(v, (i % cols * lw, i // cols * h))
S.save(out, quality=88); print(out, S.size)
