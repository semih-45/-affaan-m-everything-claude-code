#!/usr/bin/env python3
"""Planche contact : python3 outils/planche.py sortie.jpg image1.jpg image2.jpg ... (légende = nom du fichier)"""
import sys
from PIL import Image, ImageDraw, ImageFont
out, fs = sys.argv[1], sys.argv[2:]
ims = [Image.open(f).convert('RGB') for f in fs]
w = 360; hh = int(w * 16 / 9); n = len(ims); cols = min(n, 6); rows = (n + cols - 1) // cols
P = Image.new('RGB', (cols * w, rows * (hh + 28)), (30, 30, 30)); d = ImageDraw.Draw(P)
try: font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 18)
except Exception: font = None
for i, (im, f) in enumerate(zip(ims, fs)):
    x, y = (i % cols) * w, (i // cols) * (hh + 28)
    P.paste(im.resize((w, hh)), (x, y + 28)); d.text((x + 6, y + 4), f.split('/')[-1].replace('.jpg', ''), fill=(255, 255, 255), font=font)
P.save(out, quality=86)
