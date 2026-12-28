"""Bruitages fabriqués par calcul (aucun son emprunté), calés sur la voix et les scènes."""
import os, json, math, sys
import numpy as np, soundfile as sf
from scipy import signal
ICI = os.path.dirname(os.path.abspath(__file__)); SR = 48000
sys.path.insert(0, os.path.join(ICI, '..', 'moteur')); from reperes import *            # instants partagés avec l'image
rng = np.random.default_rng(12); N = int(DUREE * SR); sec = np.zeros((N, 2)); mouille = np.zeros((N, 2))
def t_(l): return np.arange(int(l * SR)) / SR
def bruit(l): return rng.standard_normal(int(l * SR))
def filt(x, k, f, o=2): return signal.sosfilt(signal.butter(o, f, k, fs=SR, output='sos'), x)
def env(x, a=.005, r=.05):
    x = x.copy(); na, nr = max(1, int(a * SR)), max(1, int(r * SR)); x[:na] *= np.linspace(0, 1, na); x[-nr:] *= np.linspace(1, 0, nr) ** 1.5; return x
def poser(t, x, g=1.0, pan=0.0, rev=.0):
    i = int(t * SR); 
    if i < 0: x = x[-i:]; i = 0
    if i >= N: return
    x = x[:N - i]; l, r = math.cos((pan + 1) * math.pi / 4) * 1.414 * g, math.sin((pan + 1) * math.pi / 4) * 1.414 * g
    st = np.stack([x * l, x * r], 1) if x.ndim == 1 else x * g; sec[i:i + len(x)] += st
    if rev: mouille[i:i + len(x)] += st * rev
def balaie(l, f0, f1, amp=None, q=1.0):
    """bruit filtré dont la fréquence glisse (souffle, passage)"""
    n = int(l * SR); x = rng.standard_normal(n); y = np.zeros(n); b = 1024; w = np.hanning(2 * b); X = np.zeros(n + 2 * b)
    fr = np.fft.rfftfreq(2 * b, 1 / SR)
    for i in range(0, n, b):
        u = i / n; f = f0 * (f1 / f0) ** u; s = np.concatenate([x[i:i + 2 * b], np.zeros(max(0, 2 * b - len(x[i:i + 2 * b])))]); g = np.exp(-(np.log2(np.maximum(fr, 20) / f) / q) ** 2); X[i:i + 2 * b] += np.fft.irfft(np.fft.rfft(s * w) * g)
    y = X[:n]; e = np.sin(np.pi * np.linspace(0, 1, n)) ** 1.5 if amp is None else np.interp(np.linspace(0, 1, n), *zip(*amp)); y = y * e; return y / (np.abs(y).max() + 1e-9)
def ton(l, f, tau, h=(1,), g=(1,)): t = t_(l); return sum(b * np.sin(2 * np.pi * f * a * t) * np.exp(-t / (tau / a ** .5)) for a, b in zip(h, g))
def glisse(l, f0, f1, tau=None, c=1.0): t = t_(l); f = f0 * (f1 / f0) ** ((t / l) ** c); x = np.sin(2 * np.pi * np.cumsum(f) / SR); return x * (np.exp(-t / tau) if tau else 1)
def boum(g=1.0): t = t_(1.3); f = 38 + 75 * np.exp(-t / .05); return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .34) + .25 * filt(bruit(1.3), 'low', 300) * np.exp(-t / .07)) * g
def pop(f=420): return env(glisse(.11, f, f * 2.1, .035), .002, .03)
def coeur(g=1.0):
    def b(f, tau, l=.28): t = t_(l); return np.sin(2 * np.pi * np.cumsum(f + 40 * np.exp(-t / .02)) / SR) * np.exp(-t / tau)
    x = np.zeros(int(.62 * SR)); a, c = b(52, .085), b(46, .075); x[:len(a)] += a; i = int(.23 * SR); x[i:i + len(c)] += c * .72; return x * g
def cristal(t0, notes, pas, g, rev=.8):
    for i, h in enumerate(notes): f = 440 * 2 ** ((h - 69) / 12); poser(t0 + i * pas, env(ton(1.1, f, .30, (1, 2.76, 5.4), (1, .35, .12)), .002, .2), g * (1 - .03 * i), -.4 + .8 * (i % 5) / 4, rev)
def pas_sol(g=1.0, f=170): return env(filt(bruit(.13), 'low', f * 3) * np.exp(-t_(.13) / .025) * 3 + ton(.13, f * .55, .03), .002, .03) * g
def grattement(l, dens, g):
    for u in np.sort(rng.uniform(0, l, int(l * dens))): yield u, env(filt(bruit(.018), 'high', 2600) * np.exp(-t_(.018) / .004), .0005, .004) * g * rng.uniform(.4, 1)
def pattes(t0, l, g=.10, pan=0.0):
    for u, x in grattement(l, 46, g): poser(t0 + u, x, 1, pan + rng.uniform(-.1, .1), .1)
def whoosh(t, l=.55, g=.25, f0=300, f1=2600, pan=0.0): poser(t - l * .5, balaie(l, f0, f1), g, pan, .3)

# ---- fonds sonores
def boucle(t0, t1, x, g, a=.5, r=.6, rev=0.0):
    l = t1 - t0
    if l <= 0: return
    x = np.tile(x, (int(l * SR) // len(x) + 1, 1) if x.ndim == 2 else int(l * SR) // len(x) + 1)[:int(l * SR)]; e = np.minimum(1, np.minimum(t_(l)[:len(x)] / a, (l - t_(l)[:len(x)]) / r)); poser(t0, x * (e[:, None] if x.ndim == 2 else e), g, 0, rev)
def stereo(f): return np.stack([f(), f()], 1)
vent = stereo(lambda: filt(bruit(14), 'band', [180, 900]) * (.55 + .45 * np.sin(2 * np.pi * t_(14) / 7 + rng.uniform(0, 6)))); vent /= np.abs(vent).max()
eau = stereo(lambda: filt(bruit(12), 'band', [350, 2200]) * np.clip(.35 + .65 * np.sin(2 * np.pi * t_(12) / 3 + rng.uniform(0, 1)), .05, 1) ** 2); eau /= np.abs(eau).max()
def grillons(l=12):
    x = np.zeros((int(l * SR), 2)); t = t_(l)
    for f, v, ph, p in ((4300, 2.7, .0, -.6), (4750, 2.2, 1.3, .5), (3900, 3.1, 2.1, .1)):
        g = np.clip(np.sin(2 * np.pi * v * t / 2 + ph), 0, 1) ** 3 * (.5 + .5 * signal.square(2 * np.pi * 32 * t)); y = np.sin(2 * np.pi * f * t + .3 * np.sin(2 * np.pi * 32 * t)) * g; x[:, 0] += y * (1 - p) / 2; x[:, 1] += y * (1 + p) / 2
    return x / np.abs(x).max()
def oiseaux(t0, t1, n, g):
    for u in np.sort(rng.uniform(t0, t1, n)):
        f = rng.uniform(2600, 4600); k = rng.integers(2, 5); p = rng.uniform(-.8, .8)
        for j in range(k): poser(u + j * .11, env(glisse(.075, f * rng.uniform(.9, 1.1), f * rng.uniform(1.1, 1.5)), .01, .03), g * rng.uniform(.5, 1), p, .8)
def foule(l, n, voix, g):
    """rires / rumeur : petites syllabes voisées désordonnées"""
    x = np.zeros((int(l * SR), 2)); 
    for _ in range(n):
        f = rng.uniform(140, 340) * voix; u = rng.uniform(0, l - .9); p = rng.uniform(0, 1); v = rng.uniform(.11, .16)
        for j in range(rng.integers(3, 6)):
            t = t_(.10); s = signal.sawtooth(2 * np.pi * np.cumsum(f * (1.08 - .16 * t / .10) * (1 - .03 * j) * np.ones_like(t)) / SR); s = (filt(s, 'band', [600, 1300]) + .5 * filt(s, 'band', [2100, 3200]) + .3 * filt(bruit(.10), 'band', [900, 3500])) * np.sin(np.pi * t / .10) ** .8; i = int((u + j * v) * SR); s = s[:len(x) - i]; x[i:i + len(s), 0] += s * (1 - p); x[i:i + len(s), 1] += s * p
    return x / (np.abs(x).max() + 1e-9) * g
def bravos(l, g):
    x = np.zeros((int(l * SR), 2))
    for u in rng.uniform(0, l - .05, int(l * 95)): s = filt(bruit(.03), 'band', [rng.uniform(700, 1300), rng.uniform(2500, 4800)]) * np.exp(-t_(.03) / .006); i = int(u * SR); p = rng.uniform(); s = s[:len(x) - i] * rng.uniform(.3, 1); x[i:i + len(s), 0] += s * (1 - p); x[i:i + len(s), 1] += s * p
    e = np.minimum(1, np.minimum(t_(l) / .5, (l - t_(l)) / .7)); return x / np.abs(x).max() * g * e[:len(x), None]
gr = grillons()

# ================================================================= SCÈNES
# accroche : vent du soir
poser(0, boum(.75), 1, 0, .4); whoosh(.18, .7, .20, 200, 1500); boucle(0, T['jour1'], vent, .10, .2); poser(T['bulle1'], pop(380), .32, .2, .2)
for i in (0, 1): poser(T['croix'] + i * .15, balaie(.16, 900, 4200), .34, .2, .15)
poser(T['phrase1'], boum(.6), 1, 0, .4); poser(T['phrase1'], pop(250), .34, .1, .2)
# trois jours en accéléré : tic-tac et passages jour / nuit
for i, u in enumerate(np.arange(T['jours'], T['mort0'], .21)): poser(u, env(ton(.05, 2100 if i % 2 else 1600, .008, (1, 2.4), (1, .4)), .0005, .01), .20, .3 if i % 2 else -.3, .25)
for u in T['nuits']: whoosh(u, .40, .15, 250, 1400)
poser(T['mort0'], boum(.8), 1, 0, .5); boucle(T['jour1'], T['jours'], eau, .06, .3)
# la piqûre
whoosh(T['retour'], .7, .26, 2600, 260); boucle(T['retour'], T['cri0'], eau, .055, .3, .4); oiseaux(T['retour'], T['pique'], 4, .05)
for u in (T['retour'] + .25, T['retour'] + 1.55): poser(u, env(filt(bruit(1.0), 'band', [140, 520]) * np.sin(np.pi * t_(1.0) / 1.0) ** 2, .1, .2), .10, -.2)
pattes(T['retour'] + .2, T['pique'] - T['retour'] - .70, .13, .3)
poser(T['pique'] - .10, balaie(.14, 1500, 6500), .40, .2); poser(T['pique'], env(ton(.8, 1870, .16, (1, 1.51, 2.7), (1, .6, .4)), .0005, .2), .20, .2, .7); poser(T['pique'], boum(.9), .9, 0, .3); poser(T['pique'], env(filt(bruit(.12), 'high', 1800) * np.exp(-t_(.12) / .02), .0005, .02), .45, .2, .3)
pattes(T['pique'] + .5, T['cri0'] - T['pique'] - .5, .13, .5)
whoosh(T['cri0'], .32, .30, 500, 3800); poser(T['cri0'], boum(.7), 1, 0, .4); poser(T['troisjours'], boum(.9), 1, 0, .5)
# le rire, puis la nuit
poser(T['rire0'] - .05, pop(300), .25, -.2, .2); whoosh(T['nuit0'] + .3, 1.1, .16, 900, 220); boucle(T['nuit0'] + .2, T['matin0'] + .2, gr, .035, .7, .5, .3)
for i, u in enumerate(T['coeur']): poser(u, coeur(T['coeur_g'][i]), 1, 0, .15)
cristal(T['constel'], [86, 87, 90, 93, 90, 87, 86], .16, .05)
# matin, puis la proie
oiseaux(T['matin0'], T['cerf0'] + 2.4, 7, .055)
for i, u in enumerate(np.arange(T['cerf0'] + .1, T['cerf1'], .25)): poser(u, pas_sol(.8 if i % 2 else 1), .20, mix(-.8, .8, i / 11), .1)
poser(T['sablier'], pop(330), .30, .1, .2); boucle(T['sablier'] + .1, T['jour3'], np.stack([filt(bruit(3), 'high', 4200)] * 2, 1) / 4, .028, .2, .3)
# troisième jour : l'eau si proche, puis la dernière nuit
boucle(T['jour3'] - .1, T['nuit3'], eau, .12, .4, .5); boucle(T['nuit3'], T['retour_sco'] + .6, vent, .13, .9, .8); boucle(T['nuit3'], T['noir'], gr, .020, .6, .5, .3)
# le scorpion revient
pattes(T['retour_sco'] + .25, 1.35, .14, .4); oiseaux(T['retour_sco'] + .4, T['menti'], 4, .04); poser(T['surpris'], pop(620), .28, .3, .2); poser(T['surpris'] + .11, pop(820), .24, .35, .2)
poser(T['menti'], pop(300), .30, .1, .2); t = t_(.75); poser(T['nez'], env(np.sin(2 * np.pi * np.cumsum(340 * 2 ** (t / .75 * 1.3) * (1 + .012 * np.sin(2 * np.pi * 7 * t))) / SR) * .8, .03, .06), .11, .15, .25)
poser(T['bulle_venin'], pop(420), .28, .1, .2); poser(T['ploc'], env(glisse(.14, 900, 1900, .05), .001, .03), .26, .2, .4); poser(T['ploc'] + .1, env(filt(bruit(.5), 'high', 5200) * np.exp(-t_(.5) / .14), .005, .1), .07, .2)
cristal(T['gueri'], [74, 78, 81, 86, 90, 93], .09, .10)
whoosh(T['verite'], .9, .16, 300, 1300); boucle(T['envol'], T['toi'], np.stack([filt(bruit(4), 'band', [1800, 6000])] * 2, 1) / 4, .10, .35, .7); poser(T['envol'], boum(.7), 1, 0, .6)
# et toi
whoosh(T['toi'], .7, .20, 250, 1900); 
for i, u in enumerate(T['dards']): poser(u, env(ton(.7, 1500 + 160 * i, .13, (1, 1.5, 2.7), (1, .5, .3)), .0005, .2), .12, (-.4, 0, .4)[i], .7); poser(u, coeur(.55), 1, 0, .1)
poser(T['reve'], pop(420), .28, -.1, .3); cristal(T['reve'] + .05, [81, 86, 88, 93], .07, .06); whoosh(T['marchand'], .4, .28, 400, 3000)
poser(T['marchand'] + .15, env(signal.sosfilt(signal.butter(2, [900, 3000], 'band', fs=SR, output='sos'), bruit(1.5)) * (.5 + .5 * signal.square(2 * np.pi * 27 * t_(1.5))) * np.sin(np.pi * t_(1.5) / 1.5), .05, .2), .07, .5, .3); poser(T['marchand'], boum(.6), 1, .2, .4)
whoosh(T['depart'], .6, .18, 1500, 300)
for i, u in enumerate(np.arange(T['depart'] + .2, T['place'], .42)): poser(u, pas_sol(.8, 210), .16, 0, .5)
whoosh(T['place'], .45, .20, 400, 2400); boucle(T['place'], T['silence'], foule(4, 44, 1.0, 1.0), .11, .15, .5, .5); whoosh(T['silence'], .6, .16, 1600, 260)
whoosh(T['age'], .45, .18, 400, 2200); poser(T['age_bulle'], pop(360), .24, .3, .2); whoosh(T['etagere'], .5, .15, 900, 260); poser(T['etagere'] + .35, env(ton(.22, 210, .04, (1, 2.3, 3.9), (1, .5, .25)) + .4 * filt(bruit(.22), 'low', 900) * np.exp(-t_(.22) / .02), .0005, .05), .38, .1, .45)
whoosh(T['cafe'], .45, .18, 400, 2400); boucle(T['cafe'], T['sac'], foule(4, 20, .85, 1.0), .055, .15, .3, .4)
for u in (.35, .9, 1.25): poser(T['cafe'] + u, env(ton(.35, rng.uniform(2900, 3600), .07, (1, 1.47, 2.2), (1, .5, .2)), .0005, .1), .07, .3, .4)
whoosh(T['sac'], .5, .20, 900, 240); poser(T['sac'] + .05, boum(.85), 1, 0, .3)
for i, u in enumerate(np.arange(T['sac'] + .35, T['nocebo'] - .1, .62)): poser(u, pas_sol(1.0, 130), .34, 0, .45); poser(u + .05, env(filt(bruit(.4), 'band', [250, 900]) * np.sin(np.pi * t_(.4) / .4) ** 2, .05, .1), .05)
# effet nocebo : bougie, ombre qui grandit
whoosh(T['nocebo'], .8, .22, 1200, 180); boucle(T['nocebo'], T['espoir'] - .1, np.stack([filt(bruit(3) * (rng.uniform(size=3 * SR) > .9993) * 12, 'band', [900, 5000])] * 2, 1), .05, .3, .3, .2)
poser(T['titre'], boum(.9), 1, 0, .6); l = T['espoir'] - T['ombre'] - .25; poser(T['ombre'], balaie(l, 90, 340, [(0, 0), (.8, 1), (1, 0)], .8), .34, 0, .3)
for i, u in enumerate(np.arange(T['ombre'], T['espoir'] - .5, .62)): poser(u, coeur(.55 + .08 * i), 1, 0, .1)
# espoir
whoosh(T['espoir'], 1.0, .22, 260, 2400); poser(T['espoir'] + .28, boum(.75), 1, -.1, .2); poser(T['espoir'] + .28, env(filt(bruit(.5), 'band', [200, 1500]) * np.exp(-t_(.5) / .10), .002, .1), .30, -.1, .2); boucle(T['espoir'] + .2, T['boulangerie'], vent, .05, .6, .5); oiseaux(T['espoir'] + .5, T['boulangerie'] + 1, 7, .05)
cristal(T['paume_ok'], [74, 78, 81, 86, 90, 93, 98], .08, .11)
# les trois rêves
for k in ('boulangerie', 'chante', 'voilier'): whoosh(T[k], .55, .24, 350, 3000)
poser(T['boulangerie'] + .25, env(ton(.9, 2350, .25, (1, 2.0, 3.0), (1, .5, .25)), .0005, .2), .10, .4, .6); boucle(T['chante'], T['voilier'] + .3, bravos(3, 1.0), .16, .05, .3, .3)
boucle(T['voilier'], T['fin'] + 1.2, eau, .16, .3, 1.0)
for u in (.35, .85): poser(T['voilier'] + u, env(np.interp(t_(.42), [0, .1, .3, .42], [0, 1, .7, 0]) * signal.sawtooth(2 * np.pi * np.cumsum(np.interp(t_(.42), [0, .12, .42], [1250, 1650, 1050])) / SR), .02, .1) * .5, .045, .5 - u, .8)
poser(T['fin_carte'], pop(300), .26, 0, .3); cristal(T['fin_carte'] + .1, [86, 90, 93, 98], .07, .07); poser(T['clic'], env(ton(.05, 1900, .008, (1, 2.1), (1, .5)), .0005, .01), .26, 0, .2); poser(T['clic'] + .06, pop(520), .24, 0, .3)

nr = int(2.0 * SR); ir = rng.standard_normal((nr, 2)) * np.exp(-np.arange(nr) / SR / .45)[:, None]; ir = signal.sosfilt(signal.butter(2, [220, 7500], 'band', fs=SR, output='sos'), ir, axis=0); ir /= np.sqrt((ir ** 2).sum(0))
out = sec + .55 * np.stack([signal.fftconvolve(mouille[:, c], ir[:, c])[:N] for c in (0, 1)], 1); sf.write(os.path.join(ICI, 'pistes', 'bruitages.wav'), out.astype(np.float32), SR, subtype='FLOAT'); print('bruitages : crête', round(float(np.abs(out).max()), 2))
