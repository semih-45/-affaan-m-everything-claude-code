"""« nocebo » sonnait presque « nozébo » : le s de « ça », dit juste avant par la même voix, remplace la consonne trop douce.
Usage : python consonne.py <prise d'origine> <prise corrigée>"""
import sys, numpy as np, soundfile as sf
x, r = sf.read(sys.argv[1]); x = x if x.ndim == 1 else x.mean(1); c = lambda t: int(t * r)
def coller(a, b, n):                                             # fondu croisé de n échantillons entre a et b
    p = np.linspace(0, np.pi / 2, n); return np.concatenate([a[:-n], a[-n:] * np.cos(p) + b[:n] * np.sin(p), b[n:]])
s = x[c(.646):c(.742)]; n = c(.010); y = coller(coller(x[:c(1.248)], s, n), x[c(1.294):], n)
d = len(y) - len(x); z = c(1.72); y = coller(y[:z], y[z + d - n:], n)[:len(x)]   # la petite pause qui suit absorbe l'allongement
print('allongement', round(d / r, 3), 's ; durée', len(x) / r, '->', len(y) / r); sf.write(sys.argv[2], y, r, subtype='PCM_16')
