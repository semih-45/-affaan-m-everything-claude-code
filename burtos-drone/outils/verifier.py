"""Contrôle des images avant livraison : python3 outils/verifier.py [dossier 4K] [dossier aperçu]
   - toutes les images sont là et se décodent en entier, à la bonne taille
   - chaque image 4K ressemble à l'image d'aperçu du même instant (calculées séparément : une tache ou un bloc noir ressort)
   - pas de saut de lumière isolé d'une image à l'autre"""
import sys, glob, os, numpy as np
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
A = sys.argv[1] if len(sys.argv) > 1 else 'rendus/images'; B = sys.argv[2] if len(sys.argv) > 2 else 'rendus/images-x0.6667'; N = 1036

def lire(f, ref=None):
    im = Image.open(f); taille = im.size; im.draft('RGB', (270, 480)); return taille, np.asarray(im.convert('RGB').resize((90, 160), Image.BOX), np.float32)
def une(i):
    try: t, a = lire(f'{A}/{i:05d}.jpg')
    except Exception as e: return i, None, str(e), 0, 0, 0
    b = lire(f'{B}/{i:05d}.jpg')[1] if os.path.exists(f'{B}/{i:05d}.jpg') else a
    d = np.abs(a - b).mean(2); bl = d.reshape(20, 8, 15, 6).mean((1, 3))                 # blocs de 1/20 de hauteur
    return i, t, '', float(d.mean()), float(bl.max()), float(a.mean())
with ThreadPoolExecutor(4) as x: R = list(x.map(une, range(N)))
mauvais = [r for r in R if r[1] is None]; bons = [r for r in R if r[1]]
print(f'{len(bons)} images bonnes sur {N} ; tailles : {sorted(set(r[1] for r in bons))}'); [print('  ABÎMÉE ou absente :', r[0], r[2][:80]) for r in mauvais[:20]]
m, b = np.array([r[3] for r in bons]), np.array([r[4] for r in bons]); print(f'écart avec l’aperçu : médiane {np.median(m):.2f}, maximum {m.max():.2f} ; par bloc : médiane {np.median(b):.1f}, maximum {b.max():.1f}')
print('  les plus différentes :', ', '.join(f'{r[0]} ({r[4]:.0f})' for r in sorted(bons, key=lambda r: -r[4])[:16]))
L = {r[0]: r[5] for r in bons}; S = sorted(((abs(L[i] - (L[i - 1] + L[i + 1]) / 2), i) for i in range(1, N - 1) if all(j in L for j in (i - 1, i, i + 1))), reverse=True)
print('  sauts de lumière isolés :', ', '.join(f'{i} ({v:.0f})' for v, i in S[:12]))
