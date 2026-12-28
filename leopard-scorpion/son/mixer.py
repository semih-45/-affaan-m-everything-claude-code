"""Mixage final : voix devant, musique qui s'efface sous la voix, bruitages, rires et écho du scorpion. -> son/mix.wav"""
import os, sys, math, json, subprocess
import numpy as np, soundfile as sf
from scipy import signal
ICI = os.path.dirname(os.path.abspath(__file__)); SR = 48000; sys.path.insert(0, os.path.join(ICI, '..', 'moteur')); from reperes import *; from reperes import _P
G = {'musique': 1.0, 'bruitages': .50, 'rires et échos': .85}                         # niveaux des pistes
ECART = 12.5
PRISES = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ICI, 'prises'); N = int(DUREE * SR); rng = np.random.default_rng(3)
def filt(x, k, f, o=2): return signal.sosfilt(signal.butter(o, f, k, fs=SR, output='sos'), x, axis=0)
def cloche(x, f, db, q=1.0):
    A = 10 ** (db / 40); w = 2 * math.pi * f / SR; a = math.sin(w) / (2 * q); b = [1 + a * A, -2 * math.cos(w), 1 - a * A]; c = [1 + a / A, -2 * math.cos(w), 1 - a / A]; return signal.lfilter(np.array(b) / c[0], np.array(c) / c[0], x, axis=0)
def lire(f): x, sr = sf.read(f); x = x if x.ndim == 1 else x.mean(1); return signal.resample_poly(x, SR // 1000, sr // 1000) if sr != SR else x
def lisse(x, a, r):
    """suiveur d'enveloppe (attaque / relâchement en s), calculé au millième"""
    k = SR // 1000; e = np.abs(x[:len(x) // k * k]).reshape(-1, k).max(1); y = np.zeros_like(e); v = 0.0; ca, cr = math.exp(-1 / (a * 1000)), math.exp(-1 / (r * 1000))
    for i, z in enumerate(e): c = ca if z > v else cr; v = c * v + (1 - c) * z; y[i] = v
    return np.interp(np.arange(len(x)), np.arange(len(y)) * k + k / 2, y)
def comprime(x, seuil=-22, taux=3.0, gain=5): e = 20 * np.log10(lisse(x, .004, .09) + 1e-6); g = np.minimum(0, (seuil - e) * (1 - 1 / taux)) + gain; return x * 10 ** (g / 20)
nr = int(1.8 * SR)
def reverb(x, duree=.35, avant=.02, bas=250, haut=6000):
    ir = rng.standard_normal((nr, 2)) * np.exp(-np.arange(nr) / SR / duree)[:, None]; ir = filt(ir, 'band', [bas, haut]); ir = np.vstack([np.zeros((int(avant * SR), 2)), ir]); ir /= np.sqrt((ir ** 2).sum(0)); x = x if x.ndim == 2 else np.stack([x, x], 1); return np.stack([signal.fftconvolve(x[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
def place(buf, t, x, g=1.0, pan=0.0): i = int(t * SR); x = x[:N - i]; buf[i:i + len(x), 0] += x * g * math.cos((pan + 1) * math.pi / 4) * 1.414; buf[i:i + len(x), 1] += x * g * math.sin((pan + 1) * math.pi / 4) * 1.414
def fondu(x, a, r): x = x.copy(); na, nr_ = int(a * SR), int(r * SR); x[:na] *= np.linspace(0, 1, na); x[-nr_:] *= np.linspace(1, 0, nr_); return x

v = lire(os.path.join(ICI, 'voix.wav'))[:N]; v = np.concatenate([v, np.zeros(N - len(v))])
v = filt(v, 'high', 72); v = cloche(v, 210, 1.2, .8); v = cloche(v, 420, -1.8, 1.0); v = cloche(v, 3400, 2.6, .8); v = v + .16 * filt(v, 'high', 7500)
sif = filt(v, 'band', [5200, 9500]); v = v - sif * np.clip((lisse(sif, .001, .03) - .035) / .06, 0, .55)      # adoucit les « s »
v = comprime(v); voix = np.stack([v, v], 1); seche = v.copy()
def tranche(i): a, b = int((d(i) - .03) * SR), int((f(i) + .06) * SR); m = np.zeros(N); m[a:b] = v[a:b]; return m
# couleurs de personnages : le scorpion résonne, le léopard est lointain (pensée)
sc = tranche('04'); voix += .30 * reverb(sc, .5) + .10 * np.stack([np.roll(sc, int(.095 * SR)), np.roll(sc, int(.13 * SR))], 1)
le = tranche('09'); voix += .42 * reverb(le, .7) - .25 * np.stack([le, le], 1); voix += .055 * reverb(v, .28)
# rires
eff = np.zeros((N, 2)); R = json.load(open(os.path.join(ICI, 'reglages_voix.json'))).get('rires', {})
for k, r in R.items():
    x = lire(os.path.join(PRISES, r['prise'])); x = x[int(r['de'] * SR):int(r['a'] * SR)]; x = fondu(x, .02, r.get('fondu', .3)); x = x / np.sqrt((x[np.abs(x) > .02] ** 2).mean()) * .12
    if r.get('grave'): x = signal.resample(x, int(len(x) * r['grave']))
    for t0, g, p in r['places']: t0 = T[t0[0]] + t0[1] if isinstance(t0, list) else t0; y = np.zeros((N, 2)); place(y, t0, x, g, p); eff += y + r.get('rev', .25) * reverb(y, .5)
# la phrase du scorpion revient en écho, la nuit
a, b = int((mot('04', 'trois') - .02) * SR), int((f('04') + .05) * SR); x = fondu(filt(v[a:b], 'band', [380, 2600]), .03, .15); y = np.zeros((N, 2))
for k, (u, g) in enumerate(((T['constel'] + .35, .50), (T['constel'] + 1.45, .40), (T['constel'] + 2.55, .30))): place(y, u, x, g, (-.7, .7, -.2)[k])
eff += .25 * y + .85 * reverb(y, .95, .05, 300, 3500)
z = np.zeros((N, 2)); a = int((d('04') - .02) * SR); x = fondu(filt(v[a:b], 'band', [420, 2300]), .03, .2); place(z, T['verite'] + .9, x, .34, .5); eff += .15 * z + .8 * reverb(z, .9, .05, 300, 3200)

mus = sf.read(os.path.join(ICI, 'pistes', 'musique.wav'))[0][:N]; mus = np.vstack([mus, np.zeros((N - len(mus), 2))]); bru = sf.read(os.path.join(ICI, 'pistes', 'bruitages.wav'))[0][:N]; bru = np.vstack([bru, np.zeros((N - len(bru), 2))])
mus = filt(mus, 'high', 30); e = np.clip(lisse(seche, .03, .38) / .10, 0, 1); creux = 1 - .58 * e
m2 = mus - .45 * filt(mus, 'band', [900, 4200]) * e[:, None]                                                                     # laisse la place aux consonnes
P_MUS, P_BRU, P_EFF = m2 * creux[:, None] * G['musique'], bru * (1 - .35 * e)[:, None] * G['bruitages'], eff * (1 - .35 * e)[:, None] * G['rires et échos']
# la voix reste toujours au moins ECART dB au-dessus du reste, dans la bande de la parole
def niveau(x, s=.25): n = int(s * SR); y = filt(x.mean(1), 'band', [250, 5000]) ** 2; c = np.cumsum(np.concatenate([[0], y])); i = np.arange(N); a, b = np.maximum(0, i - n // 2), np.minimum(N, i + n // 2); return np.sqrt((c[b] - c[a]) / (b - a)) + 1e-6
ev = niveau(voix, .45); trop = np.clip(ev * 10 ** (-ECART / 20) / niveau(P_MUS + P_BRU + P_EFF), .18, 1); actif = np.clip((ev - .012) / .03, 0, 1); g = 1 - (1 - trop) * actif; n = int(.22 * SR); h = np.hanning(2 * n + 1); g = signal.fftconvolve(np.pad(g, n, 'edge'), h / h.sum(), 'valid')[:N, None]
P_MUS, P_BRU, P_EFF = P_MUS * g, P_BRU * g, P_EFF * g; mix = voix + P_MUS + P_BRU + P_EFF
k = np.maximum(1, lisse(np.abs(mix).max(1), .0008, .06) / .80); mix = mix / k[:, None]                                         # limiteur doux
brut = os.path.join(ICI, 'pistes', 'mix_brut.wav'); sf.write(brut, mix.astype(np.float32), SR, subtype='FLOAT')
r = subprocess.run(['ffmpeg', '-hide_banner', '-i', brut, '-af', 'loudnorm=I=-14:TP=-1.2:LRA=9:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr; j = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', brut, '-af', f"loudnorm=I=-14:TP=-1.2:LRA=9:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true", '-ar', str(SR), '-c:a', 'pcm_s24le', os.path.join(ICI, 'mix.wav')], check=True)
print('avant normalisation', j['input_i'], 'LUFS, crête', j['input_tp'])
def niv(x, a, b): return 20 * math.log10(np.sqrt((x[int(a * SR):int(b * SR)] ** 2).mean()) + 1e-9)
B = [filt(x, 'band', [250, 5000]) for x in (voix, P_MUS, P_BRU, P_EFF, P_MUS + P_BRU + P_EFF)]                                 # contrôle : écart avec la voix dans la bande de la parole
print('phrase  musique bruitages rires  total (dB sous la voix)'); [print(f'{i:5}', ' '.join(f"{niv(B[0], d(i), f(i)) - niv(x, d(i), f(i)):8.0f}" for x in B[1:])) for i in _P]
