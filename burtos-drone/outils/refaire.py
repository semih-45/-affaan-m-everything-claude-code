"""Supprime les images de certains temps musicaux pour les recalculer : python3 outils/refaire.py dossier k1:k2 [k3:k4 ...]
   (ensuite : node outils/rendu.js, qui ne recalcule que les images absentes)"""
import sys, os
D, B = 8.669, 60 / 97.469; d = sys.argv[1]; n = 0
for a in sys.argv[2:]:
    k1, k2 = map(float, a.split(':'))
    for f in range(1036):
        k = (f / 30 - D) / B
        if k1 <= k <= k2 and os.path.exists(p := f'{d}/{f:05d}.jpg'): os.remove(p); n += 1
print(n, 'images supprimées')
