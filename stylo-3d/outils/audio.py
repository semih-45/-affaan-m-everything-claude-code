#!/usr/bin/env python3
"""Habillage sonore original (synthèse numpy) : musique douce + bruitages calés sur l'image.
   python3 outils/audio.py  ->  rendus/audio/son.wav  (48 kHz stéréo, 35 s)"""
import numpy as np, wave, os

SR = 48000; DUREE = 35.0; N = int(SR * DUREE)
rng = np.random.default_rng(7)
G = np.zeros((2, N))          # bruitages
MU = np.zeros((2, N))         # musique

def tt(d): return np.arange(int(SR * d)) / SR
def ajoute(buf, sig, t0, gain=1.0, pan=0.0):
    i0 = int(t0 * SR); sig = np.asarray(sig) * gain
    if i0 >= N: return
    n = min(len(sig), N - max(i0, 0)); s = sig[max(0, -i0):max(0, -i0) + n]; i0 = max(i0, 0)
    a = (pan + 1) * np.pi / 4
    buf[0, i0:i0 + n] += s * np.cos(a); buf[1, i0:i0 + n] += s * np.sin(a)
def filtre(x, bas=None, haut=None, ordre=2):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); H = np.ones_like(f)
    if bas: H *= 1 / np.sqrt(1 + (f / bas) ** (2 * ordre))
    if haut: H *= 1 / np.sqrt(1 + (haut / np.maximum(f, 1e-3)) ** (2 * ordre))
    return np.fft.irfft(X * H, len(x))
def bruit(d): return rng.standard_normal(int(SR * d))
def reverb(x, duree=1.2, sec=.25):
    ir = bruit(duree) * np.exp(-tt(duree) * 5.5); ir = filtre(ir, bas=5000); ir /= np.sqrt((ir ** 2).sum())
    n = len(x) + len(ir); y = np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(ir, n), n)[:len(x)]
    return x + sec * y

# ---------------- bruitages ----------------
def pop(f0=420, f1=980, d=.09):
    t = tt(d); f = f0 + (f1 - f0) * (1 - np.exp(-t * 40)); ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 38) * (1 - np.exp(-t * 900))
def eclat(d=.22):
    t = tt(d); n = filtre(bruit(d), bas=6000, haut=700) * np.exp(-t * 28)
    th = np.sin(2 * np.pi * (180 - 120 * t / d) * t) * np.exp(-t * 30)
    return .7 * n / np.abs(n).max() + .6 * th
def souffle(d=1.0, pic=.5):
    t = tt(d); e = np.sin(np.pi * np.clip(t / d, 0, 1)) ** 2 * (t / d < pic) + 0
    e = np.where(t / d < pic, np.sin(np.pi / 2 * t / (d * pic)) ** 2, np.cos(np.pi / 2 * (t / d - pic) / (1 - pic)) ** 2)
    n = bruit(d); lo = filtre(n, bas=900, haut=150); hi = filtre(n, bas=3500, haut=800)
    k = np.clip(t / d, 0, 1); s = lo * (1 - k) + hi * k
    return s / np.abs(s).max() * e
def cloche(f, d=1.6, dec=3.2):
    t = tt(d); s = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t * dec * m ** .6) for m, a in [(1, 1), (2.76, .35), (5.4, .15), (8.9, .06)])
    return s * (1 - np.exp(-t * 2000))
def tic(f=1800, d=.06):
    t = tt(d); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 1.5 * t)) * np.exp(-t * 90)
def toc(f=620, d=.08):
    t = tt(d); return np.sin(2 * np.pi * f * t) * np.exp(-t * 60) + .3 * filtre(bruit(d), bas=4000) * np.exp(-t * 120)
def tape(d=.07):
    t = tt(d); return filtre(bruit(d), bas=900, haut=80) * np.exp(-t * 55) * 3
def impact(d=.9):
    t = tt(d); f = 95 * np.exp(-t * 3) + 38; ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 4.5) + .25 * filtre(bruit(d), bas=2500) * np.exp(-t * 18)
def triste():
    out = np.zeros(int(SR * 1.3))
    for i, (f0, f1) in enumerate([(392, 370), (349, 330), (311, 262)]):
        d = .32 if i < 2 else .62; t = tt(d); f = f0 + (f1 - f0) * t / d; ph = 2 * np.pi * np.cumsum(f * (1 + .012 * np.sin(2 * np.pi * 6 * t))) / SR
        s = (np.sin(ph) + .4 * np.sin(2 * ph) + .2 * np.sin(3 * ph)) * np.minimum(1, t * 30) * np.exp(-t * (2.5 if i < 2 else 1.6))
        i0 = int(i * .34 * SR); out[i0:i0 + len(s)] += s
    return filtre(out, bas=1800) * .6
def griffe(d=.32):
    t = tt(d); n = filtre(bruit(d), bas=5000, haut=1200); return n / np.abs(n).max() * np.sin(np.pi * t / d) ** .7

ajoute(G, toc(1400, .05), .05, .3)
for t0 in [.55, 1.35, 2.1, 2.75, 3.2]: ajoute(G, cloche(2400 + 400 * rng.random(), .9, 6), t0 + .15, .12, rng.uniform(-.6, .6))
for a, b in [(3.85, 4.95), (10.95, 12.15), (18.95, 19.85), (25.85, 26.35), (31.9, 32.45)]: ajoute(G, souffle(b - a + .25), a - .1, .45)
ajoute(G, toc(700), 4.92, .5)
for t0 in [5.6, 6.5, 7.4]: ajoute(G, pop(), t0, .5, -.15)
for t0 in [8.9, 9.1, 9.3]: ajoute(G, eclat(), t0, .55, rng.uniform(-.3, .3))
ajoute(G, triste(), 9.5, .55)
ajoute(G, pop(1400, 700, .08), 9.97, .18)
ajoute(G, toc(560), 13.0, .4, .2)
ajoute(G, souffle(.35, .4), 13.6, .25, .2)
ajoute(G, filtre(bruit(.18), bas=7000, haut=1500) * np.exp(-tt(.18) * 18), 14.45, .25)
ajoute(G, pop(), 14.6, .5, .2)
for t0 in np.arange(17.08, 17.48, .21): ajoute(G, tape(), t0, .32, -.1)
for t0 in np.arange(17.55, 18.15, .21): ajoute(G, tape(), t0, .32, .1)
ajoute(G, pop(500, 1300, .12), 18.15, .5, -.1)
ajoute(G, cloche(1760, 1.0, 5), 18.5, .2, .3)
ajoute(G, pop(300, 820, .12), 19.55, .55)
tics = list(np.arange(19.55 + .62, 23.0, .62)) + [19.55 + k * .42 for k in range(100) if 23.0 <= 19.55 + k * .42 < 25.75]
for i, t0 in enumerate(tics): ajoute(G, tic(1900 if i % 2 else 1500), t0, .32)
ajoute(G, souffle(.5, .3), 20.2, .3); ajoute(G, pop(380, 760), 21.0, .4); ajoute(G, pop(420, 880), 21.65, .4)
for i in range(9): ajoute(G, pop(500 + 60 * i, 1000 + 80 * i, .06), 23.0 + i * .075, .22)
ajoute(G, impact(), 23.0, .45); ajoute(G, griffe(.4), 23.85, .25)
typo = [26.4, 26.62, 26.84, 27.1, 27.45, 27.7, 29.6, 29.88, 30.3]
for t0 in typo: ajoute(G, pop(360, 700, .07), t0, .3)
ajoute(G, griffe(.38), 28.35, .35)
ajoute(G, impact(), 30.6, .55); ajoute(G, cloche(1320, 1.4, 3), 30.62, .15)
for t0 in [32.2, 32.27, 32.34, 32.41]: ajoute(G, pop(300, 650, .1), t0, .3, rng.uniform(-.5, .5))
for f, dt in [(1046.5, 0), (1318.5, .08), (1568, .16), (2093, .24)]: ajoute(G, cloche(f, 2.2, 2.2), 32.45 + dt, .16)

# ---------------- musique (96 BPM, do majeur, accords en septième) ----------------
B = 60 / 96; MES = 4 * B
def note(n): return 440 * 2 ** ((n - 69) / 12)
ACC = [[53, 57, 60, 64], [52, 55, 59, 62], [50, 53, 57, 60], [48, 52, 55, 59]]          # Fa7M, Mim7, Rém7, Do7M
BASSE = [41, 40, 38, 36]
def piano(f, d=1.2):
    t = tt(d); s = sum(a * np.sin(2 * np.pi * f * m * t + .3 * np.sin(2 * np.pi * f * t)) * np.exp(-t * (2.2 + m)) for m, a in [(1, 1), (2, .3), (3, .1)])
    return s * (1 - np.exp(-t * 300))
def nappe(fs, d):
    t = tt(d); s = sum(np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * 2 * f * t + 1) + .25 * np.sin(2 * np.pi * f * 1.003 * t) for f in fs)
    e = np.minimum(1, t / .5) * np.minimum(1, (d - t) / .5); return s * e / len(fs)
def basse(f, d=.5):
    t = tt(d); return (np.sin(2 * np.pi * f * t) + .25 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 3.5) * np.minimum(1, t * 200)
def grosse(d=.35):
    t = tt(d); f = 46 + 70 * np.exp(-t * 30); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)
def claque(d=.18):
    t = tt(d); return filtre(bruit(d), bas=7000, haut=1200) * np.exp(-t * 35) * 1.6
def charley(d=.05):
    t = tt(d); return filtre(bruit(d), haut=7000) * np.exp(-t * 90)

def section(t):
    if t < 4.0: return 'intro'
    if t < 9.3: return 'groove'
    if t < 11.0: return 'silence'
    if t < 17.0: return 'leger'
    if t < 19.0: return 'arret'
    if t < 26.0: return 'tension'
    if t < 32.0: return 'groove'
    return 'fin'
nmes = int(np.ceil(DUREE / MES))
for m in range(nmes):
    t0 = m * MES; acc = ACC[m % 4]
    sec = section(t0 + .01)
    if sec in ('intro', 'leger', 'tension', 'groove') and t0 < 32:
        ajoute(MU, nappe([note(n) for n in acc], MES + .4), t0, (.16 if sec == 'intro' else .1) if sec != 'tension' else .07)
    for k in range(8):                                   # croches
        tb = t0 + k * B / 2; s = section(tb)
        if tb >= 35: break
        if s in ('groove', 'leger', 'tension', 'arret'): ajoute(MU, charley(), tb, .05 if k % 2 else .08, .3)
        if k % 2 == 0:
            beat = k // 2
            if s in ('groove', 'leger') and beat in (0, 2): ajoute(MU, grosse(), tb, .55)
            if s == 'groove' and beat in (1, 3): ajoute(MU, claque(), tb, .18, -.2)
            if s in ('groove', 'leger', 'arret') and beat in (0, 2): ajoute(MU, basse(note(BASSE[m % 4])), tb, .32)
            if s == 'tension': ajoute(MU, basse(note(BASSE[m % 4]), .3), tb, .22)
        if s == 'groove' and k in (0, 3, 5):
            for n in acc: ajoute(MU, piano(note(n + 12)), tb, .05, .15)
# accord final
for n in [48, 55, 59, 62, 64, 67]: ajoute(MU, piano(note(n), 2.8), 32.45, .08)
ajoute(MU, nappe([note(n) for n in [48, 55, 59, 64]], 2.6), 32.4, .1)
ajoute(MU, grosse(), 32.45, .5)

MU[0] = reverb(MU[0], 1.4, .3); MU[1] = reverb(MU[1], 1.5, .3)
G[0] = reverb(G[0], .8, .12); G[1] = reverb(G[1], .8, .12)
mix = .55 * MU / (np.abs(MU).max() + 1e-9) + .9 * G / (np.abs(G).max() + 1e-9)
fade = np.ones(N); nf = int(.6 * SR); fade[-nf:] = np.linspace(1, 0, nf) ** 2; mix *= fade
mix = np.tanh(mix * 1.35) / np.tanh(1.35)
mix *= .84 / np.abs(mix).max()
os.makedirs(os.path.join(os.path.dirname(__file__), '..', 'rendus', 'audio'), exist_ok=True)
out = os.path.join(os.path.dirname(__file__), '..', 'rendus', 'audio', 'son.wav')
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((mix.T * 32767).astype('<i2').tobytes())
print('écrit', out)
