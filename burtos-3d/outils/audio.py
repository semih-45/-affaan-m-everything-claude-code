"""BURTOS 3D — bande son : BRODYAGA FUNK (fourni par le client) ou musique originale de secours,
voix off, bruitages synchronisés sur l'image, mixage.

Usage : python3 outils/audio.py
  -> rendus/audio/burtos-3d-mix-brodyaga.wav   BRODYAGA FUNK (extrait à partir de 9,568 s) + voix off + bruitages
  -> rendus/audio/burtos-3d-mix.wav            musique originale (synthétisée ici, libre de droits) + voix off + bruitages
  -> rendus/audio/burtos-3d-bruitages.wav      voix off + bruitages, sans musique
Le morceau BRODYAGA FUNK n'est pas versionné : il est lu dans donnees/musique/brodyaga-funk.mp3."""
import os
import numpy as np
from scipy import signal
import wave

R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SR = 48000
BPM = 129.933; B = 60 / BPM; D = 10.40          # tempo mesuré de BRODYAGA FUNK ; drop à 10,40 s
def tb(k): return D + k * B
DUREE = tb(52)
OFF_MORCEAU = 9.568                              # le drop du morceau (19,968 s) tombe à 10,40 s dans la vidéo
N = int(np.ceil(DUREE * SR)) + SR
rng = np.random.default_rng(45)

# ---------------- outils ----------------
def noise(n): return rng.standard_normal(n)
def filt(x, kind, f, order=2): return signal.sosfilt(signal.butter(order, f, kind, fs=SR, output='sos'), x)
def env_exp(n, tau): return np.exp(-np.arange(n) / (tau * SR))
def mtof(m): return 440.0 * 2 ** ((m - 69) / 12)
def fade(x, a=.004, d=.01):
    x = x.copy(); na, nd = max(1, int(a * SR)), max(1, int(d * SR))
    x[:na] *= np.linspace(0, 1, na); x[-nd:] *= np.linspace(1, 0, nd); return x
def put(buf, t, x, g=1.0, pan=0.0):
    i = int(round(t * SR))
    if i >= len(buf): return
    if i < 0: x = x[-i:]; i = 0
    x = x[:len(buf) - i]
    l, r = np.cos((pan + 1) * np.pi / 4) * 1.4142, np.sin((pan + 1) * np.pi / 4) * 1.4142
    if x.ndim == 1: buf[i:i + len(x), 0] += x * g * l; buf[i:i + len(x), 1] += x * g * r
    else: buf[i:i + len(x)] += x * g
def osc(f, n, forme='sin', ph=0.0):
    f = np.broadcast_to(f, (n,)) if np.ndim(f) == 0 else f
    p = 2 * np.pi * np.cumsum(f) / SR + ph
    if forme == 'sin': return np.sin(p)
    if forme == 'carre': return np.sign(np.sin(p))
    if forme == 'scie': return 2 * ((p / (2 * np.pi)) % 1) - 1
    if forme == 'tri': return 2 * np.abs(2 * ((p / (2 * np.pi)) % 1) - 1) - 1
def stereo(x, larg=.3):
    d = int(.011 * SR); y = np.zeros((len(x), 2)); y[:, 0] = x; y[d:, 1] = x[:-d] * (1 - larg) + x[d:] * larg
    return y

# réverbération par convolution (réponse impulsionnelle synthétique, stéréo décorrélée)
def ri(duree=2.2, couleur=6000, pre=.012):
    n = int(duree * SR); t = np.arange(n) / SR
    out = np.zeros((n + int(pre * SR), 2))
    for c in range(2):
        e = noise(n) * np.exp(-t / (duree / 6.9)) * (1 - np.exp(-t / .004))
        out[int(pre * SR):, c] = filt(e, 'low', couleur)
    return out / np.sqrt((out ** 2).sum() / 2)
def reverb(x, ir, mix=.3):
    w = np.stack([signal.fftconvolve(x[:, c], ir[:, c])[:len(x)] for c in range(2)], 1)
    return x * (1 - mix) + w * mix

# ---------------- instruments ----------------
def kick(lourd=1.0):
    n = int(.5 * SR); t = np.arange(n) / SR
    f = 42 + 150 * np.exp(-t / .03) + 40 * np.exp(-t / .006)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (.16 + .1 * lourd))
    clic = filt(noise(n), 'high', 2500) * np.exp(-t / .003) * .5
    return np.tanh((x + clic) * (1.6 + lourd))
def clap():
    n = int(.4 * SR); x = np.zeros(n); nz = filt(noise(n), 'band', [900, 4200])
    for d in (0, .009, .019, .028): i = int(d * SR); x[i:] += nz[:n - i] * env_exp(n - i, .010)
    x += nz * env_exp(n, .12) * .55
    return x * .8
def snare():
    n = int(.35 * SR); t = np.arange(n) / SR
    corps = np.sin(2 * np.pi * np.cumsum(190 + 60 * np.exp(-t / .02)) / SR) * np.exp(-t / .08)
    return (corps * .6 + filt(noise(n), 'band', [1500, 9000]) * np.exp(-t / .11)) * .8
def hat(ouvert=False):
    n = int((.32 if ouvert else .06) * SR); x = filt(noise(n), 'high', 7800, 4)
    return x * env_exp(n, .09 if ouvert else .014)
def perc(f=320, d=.12):              # tambour « tamborzão » (tom métallique court)
    n = int(d * 2.5 * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * np.cumsum(f * (1 + .6 * np.exp(-t / .01))) / SR) * np.exp(-t / d)
    return np.tanh(x * 2 + filt(noise(n), 'band', [2000, 6000]) * np.exp(-t / .01) * .4) * .7
def cowbell(m, d=.22):                # cloche 808 accordée (signature phonk)
    f = mtof(m); n = int(d * 3 * SR); t = np.arange(n) / SR
    x = osc(f, n, 'carre') * .6 + osc(f * 1.4836, n, 'carre') * .45
    x = filt(x, 'band', [f * .8, min(f * 6, 16000)])
    e = np.exp(-t / .012) * .55 + np.exp(-t / d) * .45
    return fade(np.tanh(x * e * 1.4), .001, .02)
def basse808(m, d=.9, glisse=None):
    n = int(d * SR); t = np.arange(n) / SR
    f = mtof(m) * np.ones(n)
    if glisse is not None: k = np.clip(t / .12, 0, 1); f = mtof(glisse) + (mtof(m) - mtof(glisse)) * (1 - (1 - k) ** 3)
    f = f * (1 + .5 * np.exp(-t / .015))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR)
    x = np.tanh(x * 2.2) * .8 + np.sin(2 * np.pi * np.cumsum(f * 2) / SR) * .12
    e = np.minimum(1, t / .004) * np.exp(-t / (d * .55))
    return fade(x * e, .002, .05)
def nappe(notes, d, brillance=2500):
    n = int(d * SR); t = np.arange(n) / SR; x = np.zeros((n, 2))
    for i, m in enumerate(notes):
        for c, det in ((0, -.08), (1, .08)):
            f = mtof(m + det)
            v = osc(f, n, 'scie', ph=i) * .5 + osc(f * 1.003, n, 'scie', ph=i * 2) * .5
            x[:, c] += filt(v, 'low', brillance)
    e = np.minimum(1, t / (d * .35)) * np.minimum(1, (d - t) / (d * .3))
    return x * e[:, None] / len(notes)
def drone(f, d):
    n = int(d * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * f * 2.001 * t) + .2 * np.sin(2 * np.pi * f * 3.002 * t)
    return x * np.minimum(1, t / 1.5) * np.minimum(1, (d - t) / .8)

# ---------------- bruitages ----------------
def souffle(d, monte=True, lo=300, hi=6000, q=1.2):
    n = int(d * SR); k = np.linspace(0, 1, n); k = k if monte else 1 - k
    x = noise(n); out = np.zeros(n); bloc = 1024
    for i in range(0, n, bloc):                      # filtre passe-bande glissant
        fc = lo * (hi / lo) ** k[min(i + bloc // 2, n - 1)]
        sos = signal.butter(2, [fc / (1 + 1 / q), min(fc * (1 + 1 / q), SR / 2 - 100)], 'band', fs=SR, output='sos')
        out[i:i + bloc] = signal.sosfilt(sos, x[i:i + bloc])
    return out * np.sin(np.pi * np.linspace(0, 1, n)) ** 1.3
def montee(d):
    n = int(d * SR); t = np.arange(n) / SR; k = t / d
    f = 90 * 2 ** (k * 4)
    x = osc(f, n, 'scie') * .3 + osc(f * 1.5, n, 'scie') * .15
    x = filt(x, 'low', 4000) * (1 + .5 * np.sin(2 * np.pi * (4 + 18 * k) * t))
    return (x + souffle(d, True) * 1.3) * k ** 1.8
def impact(force=1.0, d=1.8):
    n = int(d * SR); t = np.arange(n) / SR
    f = 32 + 90 * np.exp(-t / .07)
    sub = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (.45 * force))
    craque = filt(noise(n), 'low', 3000) * np.exp(-t / .12)
    eclat = filt(noise(n), 'high', 5000) * np.exp(-t / .04)
    return np.tanh((sub * 1.6 + craque * .9 + eclat * .5) * force)
def eclats(d=1.2):                   # éclats métalliques / verre (explosion)
    n = int(d * SR); x = np.zeros(n)
    for _ in range(70):
        i = int(rng.random() ** 1.8 * n * .8); f = 2000 + rng.random() * 7000; m = int(.08 * SR)
        tt = np.arange(m) / SR; s = np.sin(2 * np.pi * f * tt + rng.random() * 6) * np.exp(-tt / (.01 + rng.random() * .03))
        x[i:i + m] += s[:n - i] * rng.random()
    return x * .35
def clic(f=2400, d=.03):
    n = int(d * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * f * t) * np.exp(-t / (d / 4)) + filt(noise(n), 'high', 3000) * np.exp(-t / .002) * .3
def bip(f1, f2=None, d=.09):
    n = int(d * SR); t = np.arange(n) / SR
    f = f1 if f2 is None else f1 + (f2 - f1) * t / d
    return fade(np.sin(2 * np.pi * np.cumsum(f * np.ones(n)) / SR) * np.exp(-t / (d * .6)), .002, .01)
def cloche(f, d=.5):
    n = int(d * 3 * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * f * t) + .45 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t / (d * .35)) + .2 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t / (d * .15))
    return x * np.exp(-t / d) * np.minimum(1, t / .002)
def pop(f1=300, f2=900, d=.07):
    n = int(d * SR); t = np.arange(n) / SR
    return np.sin(2 * np.pi * np.cumsum(f1 + (f2 - f1) * t / d) / SR) * np.sin(np.pi * t / d) ** .7
def tape(d=.035):
    n = int(d * SR); return filt(noise(n), 'band', [1800, 6500]) * env_exp(n, .004)
def scintille(d=1.0):
    n = int(d * SR); x = np.zeros(n)
    for _ in range(40):
        i = int(rng.random() * n * .85); f = 3000 + rng.random() * 6000
        c = cloche(f, .08 + rng.random() * .15)[:n - i]; x[i:i + len(c)] += c * rng.random() * .2
    return x
def balayage(d=1.0):                 # balayage radar (sinus glissant + écho)
    n = int(d * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * np.cumsum(700 + 900 * t / d) / SR) * np.exp(-t / (d * .5)) * .5
    return x + filt(noise(n), 'band', [1500, 3500]) * np.exp(-t / (d * .3)) * .15

# ---------------- MUSIQUE ----------------
def musique():
    bat = np.zeros((N, 2)); bas = np.zeros((N, 2)); mel = np.zeros((N, 2)); amb = np.zeros((N, 2))
    K, Kl, CL, SN, H, HO = kick(1.0), kick(1.5), clap(), snare(), hat(), hat(True)
    # tonalité : fa dièse mineur. accords : F#m - D - E - C#m (i - VI - VII - v)
    RAC = [42, 38, 40, 37]                         # notes de basse (F#2, D2, E2, C#2)
    ACC = [[66, 69, 73], [62, 66, 69], [64, 68, 71], [61, 64, 68]]
    # riff de cloche (pas de double croche, demi-ton relatif à F#4 = 66) sur 2 mesures
    RIFF = [(0, 78), (3, 81), (6, 78), (8, 76), (10, 73), (12, 76), (14, 78),
            (16, 78), (19, 81), (22, 83), (24, 81), (26, 78), (28, 76), (30, 73)]
    pas = B / 4
    # --- intro dans l'espace (0 -> drop) ---
    put(amb, 0.0, stereo(drone(46.25, D + 1.0) * .35))                       # F#1 grave
    put(amb, 0.3, nappe([54, 61, 66, 69], D - 0.3, 1800) * .45)
    put(amb, 1.2, nappe([78, 81, 85], 6.0, 5000) * .12)
    # cloche filtrée qui arrive (16 temps avant le drop)
    for rep in range(2):
        b0 = tb(-16) + rep * 8 * B
        for s, m in RIFF:
            if s >= 32: continue
            t = b0 + s * pas
            if t >= tb(-0.5): continue
            k = (t - tb(-16)) / (16 * B)
            put(mel, t, filt(cowbell(m), 'low', 900 + 6000 * k ** 2), .22 + .25 * k, .15)
    # roulement + montée avant le drop
    for i in range(16):
        t = tb(-4) + i * B / 4; put(bat, t, SN, .08 + .5 * (i / 16) ** 2, .1 * ((-1) ** i))
    for k in (-8, -7, -6, -5, -4, -3, -2):
        put(bat, tb(k), Kl if k >= -4 else K, .35 + .08 * (k + 8))
    # --- après le drop : beat funk (tamborzão) ---
    def mesure(b0, intensite=1.0, accord=0, melodie=True, legere=False, garde=lambda s: True):
        s16 = lambda s: b0 + s * pas
        put_ = globals()['put']
        def put(buf, t, x, g=1.0, pan=0.0):
            if garde(round((t - b0) / pas)): put_(buf, t, x, g, pan)
        for s in (0, 3, 7, 8, 10, 14) if not legere else (0, 8, 10):
            put(bat, s16(s), K, .95 * intensite)
        for s in (4, 12): put(bat, s16(s), CL, .7 * intensite, -.05)
        if not legere:
            for s, f in ((2, 300), (6, 380), (11, 300), (13, 420), (15, 380)): put(bat, s16(s), perc(f), .28 * intensite, .35 if s % 2 else -.35)
        for s in range(0, 16, 2): put(bat, s16(s) + (.012 if s % 4 else 0), HO if s % 8 == 6 else H, (.24 if s % 4 == 2 else .14) * intensite, .25)
        r = RAC[accord % 4]
        put(bas, s16(0), basse808(r, 2.2 * pas), .95 * intensite)
        put(bas, s16(3), basse808(r + 12, 2.5 * pas, glisse=r), .7 * intensite)
        put(bas, s16(7), basse808(r, 1.2 * pas), .8 * intensite)
        put(bas, s16(8), basse808(r, 2 * pas), .9 * intensite)
        put(bas, s16(10), basse808(r + 7, 3.5 * pas, glisse=r + 12), .7 * intensite)
        put(bas, s16(14), basse808(r, 2 * pas), .8 * intensite)
        if melodie:
            for s, m in RIFF:
                if (s >= 16) == (accord % 2 == 1):
                    ss = s % 16; put(mel, s16(ss), cowbell(m), .42 * intensite, .15 if ss % 3 else -.2)   # riff pentatonique : juste sur les 4 accords
    # structure (en temps musicaux après le drop) : 12 mesures + fin
    plan = [(0, 1.0, True, False), (4, 1.0, True, False), (8, 1.0, True, False), (12, .9, True, False),   # bouffe + interface
            (16, .8, False, True), (20, .82, True, True), (24, .85, True, False),                           # téléphone (plus léger)
            (28, 1.0, True, False), (32, 1.0, True, False), (36, 1.0, True, False),                         # carte
            (40, 1.0, True, False), (44, 1.0, True, False), (48, .9, True, False)]                          # final
    for i, (k, it, melo, leg) in enumerate(plan):
        if k == 28: mesure(tb(k), it, i, melo, leg, garde=lambda s: s < 4)        # coupure de la basse (temps 29 à 31,5)
        elif k == 32: mesure(tb(k), it, i, melo, leg, garde=lambda s: s >= 4)     # reprise après les trois coups
        else: mesure(tb(k), it, i, melo, leg)
    for k, g in ((31.5, 1.0), (32, .9), (32.5, .85)):                             # les trois coups
        put(bat, tb(k), Kl, g); put(bat, tb(k), CL, .7 * g); put(bas, tb(k), basse808(RAC[0] + (0, 3, 7)[int((k - 31.5) * 2)], .45), .95 * g)
    put(amb, tb(29), nappe([62, 66, 69, 74], 2.5 * B, 1500) * .22)               # nappe filtrée pendant la coupure
    for k in (1, 5, 9, 13, 17, 21, 25, 33, 37, 41, 45, 49):                       # gros coups (comme le morceau)
        put(bat, tb(k), Kl, .75); put(bas, tb(k), basse808(RAC[(k // 4) % 4], 1.6 * B), .85)
        put(bat, tb(k), hat(True), .35, -.2)
    # ponctuations : drop, entrée de la carte, retour dans l'espace, fin
    put(amb, tb(0), nappe([66, 69, 73, 78], 8 * B, 4000) * .18)
    put(amb, tb(28), nappe([62, 66, 69, 74], 6 * B, 4000) * .14)
    put(amb, tb(40), nappe([66, 69, 73, 78, 81], 10 * B, 5000) * .2)
    put(bat, tb(48), Kl, 1.0); put(bas, tb(48), basse808(42, 2.0 * B * 2), 1.0); put(bat, tb(48), CL, .6)
    for i, m in enumerate((78, 81, 85, 90)): put(mel, tb(48) + i * pas, cowbell(m, .35), .4, (-.4, .4)[i % 2])
    # compression latérale (la basse et la mélodie respirent avec la grosse caisse)
    sc = np.ones(N)
    tk = [tb(b) + s * pas for b in range(0, 48, 4) for s in (0, 3, 7, 8, 10, 14)]
    for t in tk:
        i = int(t * SR); e = 1 - .55 * env_exp(min(N - i, int(.25 * SR)), .07)
        sc[i:i + len(e)] = np.minimum(sc[i:i + len(e)], e)
    bas *= sc[:, None]; mel *= (0.4 + 0.6 * sc)[:, None]
    IR = ri(1.6, 7000)
    mel = reverb(mel, IR, .28); amb = reverb(amb, ri(3.0, 5000), .45)
    m = bat * .9 + bas * .85 + mel * .8 + amb * .9
    # fin : fondu sur les 0,6 dernière seconde
    i0 = int((DUREE - .6) * SR); m[i0:] *= np.linspace(1, 0, N - i0)[:, None] ** 1.5
    return m

# ---------------- BRUITAGES ----------------
def bruitages():
    s = np.zeros((N, 2))
    # intro
    put(s, .0, stereo(souffle(2.2, True, 150, 1500) * .25))
    put(s, 1.15, stereo(souffle(1.2, True, 400, 8000) * .5), 1.0)             # le logo arrive des profondeurs
    put(s, 2.28, impact(.55, 1.6), .55); put(s, 2.3, scintille(1.2), .7, .2)
    for i, t in enumerate((1.75, 2.53, 3.31)): put(s, t, bip(1500 + i * 220, 1900 + i * 220, .07), .12, (-.3, 0, .3)[i])
    put(s, 2.1, scintille(.9), .35, -.3); put(s, 3.9, scintille(.9), .35, .3)
    # la chute
    put(s, 4.4, stereo(montee(2.5)), .55)
    put(s, 4.85, stereo(souffle(2.1, True, 120, 4000, .8)), 1.0)
    put(s, 6.75, stereo(filt(noise(int(.7 * SR)), 'low', 900) * np.sin(np.linspace(0, np.pi, int(.7 * SR))) ** 2), .7)   # nuages (étouffé)
    # au-dessus d'Orléans
    for k in range(6): put(s, 7.35 + k * .1, bip(2200 + k * 90, d=.05), .1, .4)
    put(s, 7.4, bip(880, 1320, .14), .2)
    put(s, 7.45, stereo(souffle(1.3, True, 80, 900)), .5)                     # la ville se construit
    put(s, 7.8, stereo(drone(55, 2.6) * np.linspace(.3, 1, int(2.6 * SR)) * .25), 1.0)   # la tour s'allume
    put(s, tb(-1), stereo(souffle(B * 1, True, 1000, 12000)[::-1] * 1.2), .8)   # cymbale inversée vers le drop
    # DROP : explosion au ralenti
    put(s, D, stereo(impact(1.4, 2.6)), 1.0)
    put(s, D + .01, stereo(eclats(1.6)), .9)
    put(s, D + .02, stereo(filt(noise(int(2.4 * SR)), 'low', 600) * env_exp(int(2.4 * SR), .7)), .5)
    put(s, D + .2, stereo(souffle(1.6, False, 200, 3000) * .6), .7)
    put(s, tb(3.2), stereo(souffle(B * .8 + .2, True, 500, 9000)), .8)        # aspiration vers l'interface
    # interface
    put(s, tb(4), stereo(impact(.6, .9)), .45)
    for i in range(10): put(s, tb(4) + .05 + i * .085 * (1 + i * .12), clic(1800 + i * 40, .02), .25, ((-1) ** i) * .4)   # le carrousel tourne
    for k in (5, 9):                                                    # sélection sur les coups 5 et 9
        put(s, tb(k), bip(660, 1320, .16), .3); put(s, tb(k) + .06, bip(1320, d=.12), .2)          # sélection
        put(s, tb(k + 1), cloche(1568, .25), .22, .3); put(s, tb(k + 1) + .07, cloche(2093, .35), .2, .3)   # ajout au panier
        put(s, tb(k + 2), pop(400, 1200, .08), .35, .6)                                                     # le panier se met à jour
    put(s, tb(7), stereo(souffle(2 * B, True, 300, 4000) * .5), .5)                                         # rotation vers le burger
    put(s, tb(13), pop(300, 900, .09), .4); put(s, tb(15), clic(1200, .05), .6); put(s, tb(15) + .04, cloche(1318.5, .4), .25)
    put(s, tb(15.2), stereo(souffle(.6, True, 400, 9000)), .7)
    # téléphone
    put(s, tb(16), stereo(souffle(1.0, False, 200, 3000)), .6)
    put(s, tb(17), stereo(impact(.6, .9)), .45)                                                             # le téléphone se pose
    for i in range(14): put(s, tb(17) + .03 + i * .03 + rng.random() * .008, tape(), .25 + rng.random() * .1, .2)
    put(s, tb(18), bip(500, 1400, .11), .35, .2); put(s, tb(18), stereo(souffle(.3, True, 1500, 9000) * .4), .5)      # envoi
    for i in range(3): put(s, tb(19) + i * .25, pop(700, 900, .04), .08, -.2)
    put(s, tb(21), cloche(1318.5, .22), .3, -.2); put(s, tb(21) + .09, cloche(1975.5, .3), .28, -.2)                 # réception
    put(s, tb(25), bip(500, 1400, .11), .35, .2); put(s, tb(25) + .1, pop(250, 700, .1), .45, .2)                       # position partagée
    put(s, tb(26), stereo(montee(tb(28) - tb(26))), .55)
    # carte
    put(s, tb(28), stereo(impact(.7, 1.2)), .5)
    gamme = [78, 81, 83, 85, 88, 90, 93, 95, 97, 100]
    for i in range(6): put(s, tb(28.5 + i * .5), pop(220, 600, .08), .45, -.5 + i * .2); put(s, tb(28.5 + i * .5) + .02, cloche(mtof(gamme[i] - 12), .2), .14)
    put(s, tb(31.5), stereo(souffle(tb(34) - tb(31.5), False, 150, 2500) * .6), .6)
    for k, g in ((31.5, 1.0), (32, .8), (32.5, .75)): put(s, tb(k), stereo(impact(g, 1.4)), .7)          # « JUSQU'À » « 30 » « KM »
    put(s, tb(31.5), balayage(1.4), .35)
    for i in range(8): put(s, tb(33 + i * .5), pop(260, 700, .08), .4, (-.6, .6)[i % 2] * .7); put(s, tb(33 + i * .5) + .02, cloche(mtof(gamme[i % 10]), .18), .13)
    put(s, tb(35), stereo(souffle(.5, True, 600, 5000) * .3), .5)
    put(s, tb(38.8), stereo(souffle(tb(40) - tb(38.8) + .3, True, 200, 7000)), .9)                                  # envol
    # final
    put(s, tb(40), stereo(souffle(1.0, False, 300, 6000)), .7)
    put(s, tb(41) - .3, stereo(souffle(.3, True, 1000, 12000)), .7); put(s, tb(41), stereo(impact(1.1, 2.0)), .85); put(s, tb(41), scintille(1.6), .9)
    for i in range(3): put(s, tb(42.5 + i * .75), bip(1200 + i * 200, 1600 + i * 200, .06), .1)
    for i in range(2): put(s, tb(44.5 + i * .5), pop(300, 1000, .08), .4, (-.4, .4)[i]); put(s, tb(44.5 + i * .5) + .03, cloche(2349, .25), .12)
    put(s, tb(48), scintille(1.4), .6)
    return reverb(s, ri(1.8, 8000), .22)

# ---------------- VOIX OFF ----------------
# Enregistrement fourni : assets/voix-off/voix-off.mp3. Chaque morceau : (début, fin dans l'enregistrement, position dans la vidéo)
VOIX = [
    (0.00, 5.10, 0.30),     # « La nuit tombe sur Orléans, mais chez Burtos, la gourmandise ne dort jamais. »    -> espace
    (5.38, 8.54, 7.15),     # « Tacos généreux et burgers gourmands, »                                          -> la tour (avant le drop)
    (8.74, 12.38, 12.40),   # « il y a de quoi satisfaire toutes les envies, même au milieu de la nuit. »        -> interface
    (12.86, 17.46, 16.30),  # « Une petite faim, quelques messages suffisent, notre équipe s'occupe du reste. »  -> téléphone
    (18.84, 26.62, 21.00),  # « Livraison également disponible sur Orléans et ses agglomérations, jusqu'à 30 km,
                            #   un minimum de commande selon la distance. »                                     -> carte
    (26.86, 31.50, 28.78),  # « Burtos, disponible de 20h jusqu'à 5h tous les soirs. »                          -> final
]
def voix(table=VOIX, n=N):
    """Voix off : morceaux (début, fin dans l'enregistrement, position) de `table`, sur n échantillons."""
    import subprocess
    src = os.path.join(R, 'assets/voix-off/voix-off.mp3')
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.float32).astype(np.float64)
    a = filt(a, 'high', 90)
    v = np.zeros(n)
    for ligne in table:
        a0, a1, pos = ligne[:3]
        seg = fade(a[int(a0 * SR):int(a1 * SR)], .015, .04)
        i = int(pos * SR); v[i:i + len(seg)] += seg[:n - i]
    # compression douce + présence
    e = np.sqrt(signal.sosfilt(signal.butter(1, 15, 'low', fs=SR, output='sos'), v ** 2) + 1e-9); seuil = .06
    v *= np.where(e > seuil, (seuil / e) ** .4, 1)
    v += filt(v, 'band', [2500, 6500]) * .3
    return v / (np.abs(v).max() + 1e-9)

def ecrire(chemin, x):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    x = np.clip(x, -1, 1)
    with wave.open(chemin, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes())

def maitriser(x, cible=.89):
    x = np.tanh(x * 1.2) / np.tanh(1.2)
    return x / (np.abs(x).max() + 1e-9) * cible

# ---------------- BRODYAGA FUNK (fichier du client) ----------------
def brodyaga():
    import subprocess
    src = os.path.join(R, 'donnees/musique/brodyaga-funk.mp3')
    if not os.path.exists(src): return None
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
    i0 = int(round(OFF_MORCEAU * SR)); x = x[i0:i0 + N]
    out = np.zeros((N, 2)); out[:len(x)] = x
    out[:int(.25 * SR)] *= np.linspace(0, 1, int(.25 * SR))[:, None] ** 2          # entrée douce
    # fin : le filtre se referme (passe-bas) sur les deux derniers temps, puis fondu
    a, b = int(tb(50.5) * SR), int(DUREE * SR)
    sourd = np.stack([filt(out[:, c], 'low', 380, 4) for c in range(2)], 1)
    k = np.zeros(N); k[a:b] = np.linspace(0, 1, b - a) ** .7; k[b:] = 1
    out = out * (1 - k[:, None]) + sourd * k[:, None]
    g = np.ones(N); c0 = int((DUREE - .45) * SR); g[c0:b] = np.linspace(1, 0, b - c0) ** 1.6; g[b:] = 0
    return out * g[:, None]

def lufs_approx(x):
    """Sonie approximative (pondération K simplifiée), pour équilibrer les niveaux."""
    y = filt(x.mean(1) if x.ndim == 2 else x, 'high', 100)
    y = y + filt(y, 'high', 1500) * .58
    blocs = [y[i:i + int(.4 * SR)] for i in range(0, len(y) - int(.4 * SR), int(.1 * SR))]
    p = np.array([np.mean(b ** 2) for b in blocs]); p = p[p > 10 ** (-70 / 10)]
    if not len(p): return -99.0
    p = p[p > np.mean(p) * 10 ** (-10 / 10)]
    return -0.691 + 10 * np.log10(np.mean(p) + 1e-12)

# ---------------- versions courtes (config/versions.json) ----------------
def version(nom, musique_source=None):
    """Mixage d'une version courte : la musique est remontée passage par passage, coupée pile sur les temps
    (sauts d'un nombre entier de mesures, fondus enchaînés de 10 ms), avec la voix off propre à la version.
    -> rendus/audio/burtos-3d-mix-brodyaga-<nom>.wav, de la durée exacte de la vidéo (images entières)."""
    import json, sys
    V = json.load(open(os.path.join(R, 'config/versions.json'), encoding='utf-8'))[nom]
    val = lambda x: float(x) if isinstance(x, (int, float)) else tb(float(str(x)[1:]))      # 'k4' = tb(4)
    P = [(val(a), val(b)) for a, b in V['passages']]
    debuts = np.concatenate([[0], np.cumsum([b - a for a, b in P])])
    nimg = int(np.ceil(debuts[-1] * 30 - 1e-6)); nv = int(round(nimg / 30 * SR))
    bro = brodyaga() if musique_source is None else musique_source
    if bro is None: sys.exit('musique absente : déposer le morceau dans donnees/musique/brodyaga-funk.mp3')
    X = int(.010 * SR); h = X // 2
    rampe = np.sin(np.linspace(0, np.pi / 2, X))                                           # fondu à puissance constante (sin / cos)
    m = np.zeros((nv + X, 2)); tsrc = np.zeros(nv)
    for i, (a, b) in enumerate(P):
        o0, o1 = int(round(debuts[i] * SR)), int(round(debuts[i + 1] * SR))
        u = np.arange(o0, nv if i == len(P) - 1 else min(o1, nv)); tsrc[u] = a + (u - o0) / SR   # temps de la pub de chaque échantillon
        avant = 0 if i == 0 else h                                                        # marge pour le fondu d'entrée
        s0, s1 = int(round(a * SR)) - avant, int(round(b * SR)) + h
        seg = bro[max(0, s0):s1].copy()
        if len(seg) < s1 - max(0, s0): seg = np.vstack([seg, np.zeros((s1 - max(0, s0) - len(seg), 2))])
        env = np.ones(len(seg))
        if i == 0: k = int(.04 * SR); env[:k] = np.linspace(0, 1, k)                       # tout début : entrée de 40 ms
        else: env[:X] = rampe
        env[-X:] = rampe[::-1]
        d = o0 - avant
        m[d:d + len(seg)] += seg * env[:, None]
    m = m[:nv]
    v = voix(V['voix'], nv); V2 = np.stack([v, v], 1)
    # même réglage que le mixage principal (voir plus bas) : intro remontée de 6 dB, -2,5 dB et creux 0,9-4 kHz sous la voix
    env = np.sqrt(signal.sosfilt(signal.butter(1, 6, 'low', fs=SR, output='sos'), v ** 2))
    env = np.roll(env, -int(.06 * SR)); parle = np.clip(env / .05, 0, 1)
    parle = signal.sosfilt(signal.butter(1, 3, 'low', fs=SR, output='sos'), parle)
    lv, lb = lufs_approx(V2[parle > .5]), lufs_approx(m[tsrc > tb(1)])
    gb = 10 ** ((lv - 1.5 - lb) / 20)
    intro = np.clip((D - .05 - tsrc) / .15, 0, 1)
    g_intro = 10 ** (6 / 20) * intro + (1 - intro)
    bande = np.stack([signal.sosfiltfilt(signal.butter(3, [900, 4000], 'band', fs=SR, output='sos'), m[:, c]) for c in range(2)], 1)
    reste = m - bande
    g_plein = 1 - (1 - 10 ** (-2.5 / 20)) * parle * (1 - intro)
    g_bande = 1 - (1 - 10 ** (-6 / 20)) * parle
    mb = maitriser((reste * g_plein[:, None] + bande * (g_plein * g_bande)[:, None]) * (gb * g_intro)[:, None] + V2 * .95, .89)
    chemin = os.path.join(R, f'rendus/audio/burtos-3d-mix-brodyaga-{nom}.wav')
    ecrire(chemin, mb)
    print(f'version {nom} : {nimg} images, {nv / SR:.3f} s, coupes à', ', '.join(f'{u:.3f}' for u in debuts[1:-1]),
          f's ; gain morceau {20 * np.log10(gb):+.1f} dB ; sonie {lufs_approx(mb):.1f} LUFS -> {os.path.relpath(chemin, R)}')
    return mb, debuts


if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1:                                   # python3 outils/audio.py snapchat-15s
        version(sys.argv[1]); sys.exit(0)
    n = int(round(DUREE * SR))
    m = musique(); s = bruitages(); v = voix(); bro = brodyaga()
    m = m / np.abs(m).max(); s = s / np.abs(s).max()
    # la musique et les bruitages baissent quand la voix parle
    env = np.sqrt(signal.sosfilt(signal.butter(1, 6, 'low', fs=SR, output='sos'), v ** 2))
    env = np.roll(env, -int(.06 * SR)); parle = np.clip(env / .05, 0, 1)
    parle = signal.sosfilt(signal.butter(1, 3, 'low', fs=SR, output='sos'), parle)
    gm = 1 - .62 * parle; gs = 1 - .45 * parle
    V2 = np.stack([v, v], 1)
    mix = maitriser(m * .78 * gm[:, None] + s * .62 * gs[:, None] + V2 * .95)
    sans_musique = maitriser(s * .62 * gs[:, None] + V2 * .95, .85)
    out = os.path.join(R, 'rendus/audio')
    ecrire(os.path.join(out, 'burtos-3d-mix.wav'), mix[:n])
    ecrire(os.path.join(out, 'burtos-3d-bruitages.wav'), sans_musique[:n])     # voix + bruitages (sans musique)
    ecrire(os.path.join(out, 'burtos-3d-musique.wav'), maitriser(m, .85)[:n])
    ecrire(os.path.join(out, 'burtos-3d-voix.wav'), (V2 * .9)[:n])
    if bro is not None:
        # Mixage « musique de fond » : le morceau reste bien présent (pas de bruitages ajoutés).
        # - avant le drop, l'intro du morceau est naturellement très douce : on la remonte de 6 dB, sans la baisser sous la voix ;
        # - après le drop, le morceau baisse seulement de 2,5 dB quand la voix parle ;
        # - et l'on creuse 6 dB dans la bande de la voix (0,9 - 4 kHz) pendant qu'elle parle : la voix passe, la basse et la batterie restent.
        lv, lb = lufs_approx(V2[parle > .5]), lufs_approx(bro[tb(1) * SR < np.arange(N)])
        gb = 10 ** ((lv - 1.5 - lb) / 20)                         # après le drop : le morceau à ~1,5 dB sous la voix
        print(f'sonie : voix {lv:.1f}, morceau après le drop {lb:.1f} LUFS -> gain morceau {20 * np.log10(gb):+.1f} dB')
        tt = np.arange(N) / SR
        intro = np.clip((D - .05 - tt) / .15, 0, 1)               # 1 avant le drop, 0 après (transition de 0,15 s juste avant le drop)
        g_intro = 10 ** (6 / 20) * intro + (1 - intro)
        bande = np.stack([signal.sosfiltfilt(signal.butter(3, [900, 4000], 'band', fs=SR, output='sos'), bro[:, c]) for c in range(2)], 1)
        reste = bro - bande
        g_plein = 1 - (1 - 10 ** (-2.5 / 20)) * parle * (1 - intro)
        g_bande = 1 - (1 - 10 ** (-6 / 20)) * parle
        mb = (reste * g_plein[:, None] + bande * (g_plein * g_bande)[:, None]) * (gb * g_intro)[:, None] + V2 * .95
        mb = maitriser(mb, .89)
        ecrire(os.path.join(out, 'burtos-3d-mix-brodyaga.wav'), mb[:n])
        print('mix BRODYAGA FUNK : sonie', round(lufs_approx(mb[:n]), 1), 'LUFS')
    print('audio ok', round(n / SR, 3), 's')
