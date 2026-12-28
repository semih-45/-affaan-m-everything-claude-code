"""Musique originale composée pour l'histoire, calée sur la voix (son/montage.json).
Ré mineur / hijaz pour le scorpion, puis ré majeur quand la blessure se referme. Sons : MuseScore General (licence MIT)."""
import os, sys, json, subprocess, tempfile, math
import numpy as np, soundfile as sf, mido
ICI = os.path.dirname(os.path.abspath(__file__)); SR = 48000
SF = '/usr/share/sounds/sf3/MuseScore_General_Lite.sf3'
M = json.load(open(os.path.join(ICI, 'montage.json'))); P = {p['id']: p for p in M['phrases']}; DUREE = M['duree']
d = lambda i: P[i]['debut']; f = lambda i: P[i]['fin']
def mot(i, x, n=0): return [m for m in P[i]['mots'] if x.lower() in m['mot'].lower()][n]['debut']
NOM = {'C': 0, 'Db': 1, 'C#': 1, 'D': 2, 'Eb': 3, 'D#': 3, 'E': 4, 'F': 5, 'F#': 6, 'Gb': 6, 'G': 7, 'G#': 8, 'Ab': 8, 'A': 9, 'Bb': 10, 'A#': 10, 'B': 11}
def n(x): k = x[:-1]; return NOM[k] + 12 * (int(x[-1]) + 1)
def ns(s): return [n(x) for x in s.split()]

PROG = dict(piano=0, celesta=8, glock=9, vibra=11, santour=15, guitare=24, violon=40, alto=41, violonc=42, contreb=43, tremolo=44, pizz=45, harpe=46, timbales=47, cordes=48, cordes2=49, choeur=52, cor=60, trombone=57, clarinette=71, basson=70, flute=73, ney=75, taiko=116)
pistes = {k: [] for k in PROG}; cc = {k: [] for k in PROG}; perc = []
def note(p, t, l, h, v): 
    for x in (h if isinstance(h, (list, tuple)) else [h]): pistes[p].append((t, l, x, int(max(1, min(127, v)))))
def souffle(p, t, l, a, b, c=None):
    """expression : a -> b (-> c) sur la durée l"""
    k = max(2, int(l / .08))
    for i in range(k + 1):
        u = i / k; v = a + (b - a) * u if c is None else (a + (b - a) * u * 2 if u < .5 else b + (c - b) * (u - .5) * 2); cc[p].append((t + l * u, int(max(0, min(127, v)))))
def arpege(p, t, l, notes, pas, v, dv=0, tenue=None):
    k = int(l / pas + 1e-6)
    for i in range(k): note(p, t + i * pas, tenue or pas * 2.2, notes[i % len(notes)], v + dv * i / max(1, k) + (4 if i % len(notes) == 0 else 0))
def accord(p, t, l, notes, v, a=40, b=100, c=30): note(p, t, l, notes, v); souffle(p, t, l, a, b, c)

s02, s03, s04, s05, s06, s07, s08 = d('02'), d('03'), d('04'), d('05'), d('06'), d('07'), d('08')
s11, s12, e12, s13, s14, s15, s16, s17, s18 = d('11'), d('12'), f('12'), d('13'), d('14'), d('15'), d('16'), d('17'), d('18')
s21, s22, s24, s25, s26, s27, e27 = d('21'), d('22'), d('24'), d('25'), d('26'), d('27'), f('27'); FIN = DUREE

# A. l'accroche : bourdon grave et motif du scorpion
L = s03 - .15; note('contreb', 0, L, n('D1') + 12, 70); note('violonc', 0, L, ns('D2 A2'), 52); souffle('violonc', 0, L, 60, 100, 50); souffle('contreb', 0, L, 80, 110, 60)
for i, (x, v) in enumerate(zip(ns('D4 Eb4 F#4 Eb4 D4'), (70, 58, 66, 54, 62))): note('santour', .30 + i * .42, 1.6, x, v)
note('piano', d('01b'), 3, ns('D1 D2 A2'), 62); note('santour', d('01b') + .5, 2, ns('D5'), 48); note('santour', d('01b') + .85, 2, ns('Eb5'), 44)
t3 = mot('02', 'trois'); arpege('harpe', s02 + .1, t3 - s02 - .1, ns('D3 A3 D4 F4 A4 F4 D4 A3'), .29, 48)
accord('tremolo', t3 - .1, f('02') - t3 + .5, ns('D4 F4 A4'), 46, 20, 95, 20); tm = mot('02', 'mort'); note('piano', tm, 3.5, ns('D1 A1 D2'), 74); note('timbales', tm, 1.5, n('D2'), 62)

# B. la piqûre : pizzicati qui avancent à pas de loup, puis le cri
bat = .30; T = s03 + .05; motif = ns('D3 D3 Eb3 D3 F#3 Eb3 D3 A2')
k = int((s04 - .2 - T) / bat)
for i in range(k): note('pizz', T + i * bat, .25, motif[i % 8], 52 + 26 * i / k); 
for i in range(k // 4): note('contreb', T + i * bat * 4, bat * 3, n('D2') - (0 if i % 2 else 12), 58 + 5 * i)
tp = mot('03', 'piqué'); note('tremolo', tp, 1.0, ns('D5 Eb5 A5'), 78); souffle('tremolo', tp, 1.0, 118, 30); note('taiko', tp, 1, n('D2'), 86); note('pizz', tp, .5, ns('D4 Eb4 A4'), 105)
accord('trombone', s04 - .02, f('04') - s04 + .1, ns('D2 A2 Eb3'), 74, 100, 112, 60); note('taiko', s04, 1.4, n('D2'), 105); note('taiko', mot('04', 'trois'), 1.4, n('A1'), 112); note('timbales', f('04') - .25, 1.2, n('D2'), 92)
accord('tremolo', s04, f('04') - s04, ns('D4 Eb4 A4'), 72, 50, 120, 40)

# C. le rire : basson et pizzicati légers
T = s05 + .1; u = (s06 - .25 - T) / 12
for i, x in enumerate(ns('F2 C3 F2 C3 G2 D3 G2 C3 F2 A2 C3 F3')): note('basson', T + i * u, u * .55, x, 66)
for i, x in enumerate(ns('A4 C5 F5 C5 B4 D5 F5 E5 C5 F5 A5 F5')): note('pizz', T + i * u, .2, x, 62 if i % 2 else 72)
for i in (0, 4, 8): note('clarinette', T + i * u + u * 2, u * 1.4, n(('C5', 'D5', 'A4')[i // 4]), 52)

# D. la nuit : célesta, cordes hautes immobiles
L = s07 - s06; accord('cordes2', s06 - .2, L + .2, ns('D5 A5'), 40, 30, 80, 40); accord('violonc', s06, L, ns('D2 A2'), 44, 40, 90, 50)
for i, (x, a) in enumerate(zip(ns('A5 D5 Eb5 F#5 Eb5 D5 A4 D5 Eb5 D5'), np.linspace(.2, L - .6, 10))): note('celesta', s06 + a, 2, x, 44 + 3 * (i % 3))
tq = mot('06', 'tête'); note('contreb', tq, L - (tq - s06), n('D1') + 12, 66); note('basson', tq + .1, .5, n('D3'), 44); note('basson', tq + .5, .5, n('Eb3'), 44); note('basson', tq + .9, .9, n('D3'), 40)

# E. matin et deuxième jour : violoncelle seul et harpe
L = s11 - s07; q = L / 4; acc = [ns('D3 A3 D4 F4'), ns('G2 D3 G3 Bb3'), ns('A2 E3 A3 C#4'), ns('D3 F3 A3 D4')]
for i, a in enumerate(acc): arpege('harpe', s07 + i * q, q, a + a[1:3][::-1], q / 6, 46); note('cordes', s07 + i * q, q, [a[1], a[2]], 36)
souffle('cordes', s07, L, 40, 78, 50)
mel = [('A3', 1.5), ('F3', .5), ('E3', 1), ('D3', 1), ('Bb3', 1.5), ('A3', .5), ('G3', 1), ('F3', 1), ('E3', 2), ('G3', 1), ('F3', .5), ('E3', .5), ('D3', 3), ('C#3', 1)]; T = s07; z = L / sum(b for _, b in mel)
for x, b in mel: note('violonc', T, b * z * .98, n(x), 66); T += b * z
souffle('violonc', s07, L, 70, 112, 70)

# F. troisième jour : basse qui descend (lamento) et ney
L = s12 - s11; q = L / 4
for i, (b, a) in enumerate([('D2', 'D4 F4 A4'), ('C2', 'C4 E4 G4'), ('Bb1', 'Bb3 D4 F4'), ('A1', 'A3 D4 E4')]): note('contreb', s11 + i * q, q, n(b), 64); note('cordes', s11 + i * q, q * 1.02, ns(a), 50); note('piano', s11 + i * q, q, [n(b), n(b) + 12], 40)
souffle('cordes', s11, L, 55, 108, 70); note('cordes', s11 + 3.55 * q, q * .45, ns('C#4'), 44)
T = s11 + .3
for x, b in [('A4', 1.2), ('Bb4', .3), ('A4', .5), ('G4', 1.0), ('E4', .6), ('F4', 1.4), ('D4', .6), ('E4', 1.6)]: note('ney', T, b * L / 7.4, n(x), 56); T += b * L / 7.4
souffle('ney', s11, L, 60, 105, 50)
L = e12 - s12; tj = mot('12', 'jamais')
for a, x, v in ((0, 'A4', 50), (.24, 'F4', 46), (.46, 'E4', 42), (.70, 'D4', 38)): note('piano', s12 + a * L, 2.6, n(x), v)
note('cordes', s12, L + .5, ns('D3 A3'), 40); souffle('cordes', s12, L + .5, 70, 45, 0); note('piano', tj, 4, ns('D2 D3'), 40)

# G. le retour du scorpion, puis la vérité
T = s13 - .35; pas = .26; mt = ns('D3 Eb3 F#3 Eb3 D3 A2 D3 Eb3 F#3 G3 F#3 Eb3')
for i in range(int((s14 - .1 - T) / pas)): note('pizz', T + i * pas, .2, mt[i % 12], 56 + (8 if i % 4 == 0 else 0)); 
note('basson', s13, .5, n('D3'), 50); note('basson', s13 + .55, .35, n('Eb3'), 50); note('basson', s13 + .95, 1.0, n('D3'), 46)
tm = mot('14', 'menti'); accord('tremolo', tm, 1.4, ns('B3 D4 F4 G#4'), 60, 110, 60, 10); note('contreb', tm, 1.4, n('G#1') + 12, 70); note('taiko', tm, 1, n('D2'), 66)
T = tm + 1.45; L = s16 - T; q = L / 4
for i, (b, a) in enumerate([('G1', 'G3 Bb3 D4 G4'), ('Bb1', 'Bb3 D4 F4 Bb4'), ('C2', 'C4 E4 G4 C5'), ('A1', 'A3 C#4 E4 A4')]): note('contreb', T + i * q, q, n(b) + (12 if b == 'G1' else 0), 60); note('cordes', T + i * q, q, ns(a)[:3], 46); arpege('harpe', T + i * q, q, ns(a), q / 4, 50)
souffle('cordes', T, L, 40, 88, 80)
L = s17 - s16; q = L / 3
for i, (b, a) in enumerate([('F2', 'A3 D4 F4'), ('Bb1', 'Bb3 D4 F4'), ('A1', 'A3 C#4 E4')]): note('contreb', s16 + i * q, q, n(b), 66); note('cordes', s16 + i * q, q, ns(a), 58)
souffle('cordes', s16, L, 85, 112, 25); tc = mot('16', 'cru'); note('piano', tc, 3, ns('D1 D2 A2 D3'), 70); note('timbales', tc, 1.2, n('D2'), 60)
for i, x in enumerate(ns('D5 Eb5 F#5 Eb5 D5')): note('santour', s16 + .3 + i * .45, 1.8, x, 50)

# H. et toi : piano qui avance, coeur sourd
def couplet(t0, t1, accords, v0, v1, basse=True):
    q = (t1 - t0) / len(accords)
    for i, (b, a) in enumerate(accords):
        a = ns(a); r = max(4, round(q / .34 / 2) * 2); p = q / r; ft = [a[0], a[1], a[2], a[1]]; v = v0 + (v1 - v0) * i / len(accords)
        for j in range(r): note('piano', t0 + i * q + j * p, p * 1.9, ft[j % 4], v + (6 if j % 4 == 0 else 0))
        note('piano', t0 + i * q, q, n(b), v + 2)
        if basse: note('contreb', t0 + i * q, q * .98, n(b) + (12 if n(b) < 33 else 0), 54 + (v - 40)); note('cordes', t0 + i * q, q, [x + 0 for x in a], 34 + (v - 40) * .6)
couplet(s17 - .1, s18 - .1, [('D2', 'D4 F4 A4'), ('Bb1', 'D4 F4 Bb4')], 40, 44, False)
couplet(s18 - .1, s21 - .1, [('D2', 'A3 D4 F4'), ('Bb1', 'Bb3 D4 F4'), ('G2', 'Bb3 D4 G4'), ('A1', 'A3 C#4 E4')], 46, 50)
couplet(s21 - .1, s22 - .1, [('D2', 'A3 D4 F4'), ('C2', 'G3 C4 E4'), ('Bb1', 'F3 Bb3 D4')], 48, 52)
couplet(s22 - .1, s24 - .1, [('G2', 'G3 Bb3 D4'), ('D2', 'F3 A3 D4'), ('A1', 'E3 A3 C#4')], 50, 54)
souffle('cordes', s17, s24 - s17, 40, 95, 70); note('timbales', mot('17', 'piqué'), 1.2, n('D2'), 50)
T = s18
for x, b in [('A3', 2), ('G3', 1), ('F3', 1), ('E3', 1), ('F3', 2), ('D3', 1), ('E3', 2), ('C#3', 2), ('D3', 2), ('F3', 1), ('A3', 1), ('G3', 2), ('E3', 2), ('D3', 2), ('F3', 2), ('G3', 1), ('F3', 1), ('E3', 2), ('A2', 2)]:
    z = (s24 - s18) / 31; note('violonc', T, b * z * .97, n(x), 54); T += b * z
souffle('violonc', s18, s24 - s18, 55, 105, 80)
# le café insouciant puis le sac trop lourd
tt = mot('24', 'Toi'); T = s24; u = (tt - .1 - T) / 10
for i, x in enumerate(ns('F4 A4 C5 A4 F4 G4 Bb4 C5 A4 F4')): note('santour', T + i * u, .7, x, 58); note('pizz', T + i * u, .2, n('F2') if i % 4 == 0 else n('C3'), 50) if i % 2 == 0 else None
L = s25 - tt; accord('violonc', tt - .05, L, ns('D2 A2 F3'), 70, 80, 118, 60); note('contreb', tt - .05, L, n('D2') - 0, 76); note('contreb', tt, L, n('D1') + 12, 70)
for i in range(4): note('taiko', tt + i * L / 4, .8, n('D2'), 56)

# I. l'effet nocebo : l'ombre grandit
L = s26 - s25; note('contreb', s25, L - .1, n('D1') + 12, 78); accord('tremolo', s25, L - .15, ns('D3 A3 Eb4'), 56, 20, 122, 40); accord('cordes2', s25 + L * .4, L * .55, ns('D4 F4 A4 Eb5'), 46, 10, 110, 20)
for i, x in enumerate(ns('D2 Eb2 F#2 Eb2 D2 D2 Eb2 F#2 A2 G2 F#2 Eb2')): note('basson', s25 + .3 + i * (L - .8) / 12, .5, x + 12, 52 + 2 * i); note('pizz', s25 + .3 + i * (L - .8) / 12, .3, x, 56 + 3 * i)
tv = mot('25', 'vraiment'); note('taiko', tv, 1.4, n('D2'), 84); note('timbales', tv, 1.6, n('D2'), 74)

# J. l'espoir : ré majeur
THEME = [('D2', 'D3 A3 D4 F#4'), ('C#2', 'C#3 A3 E4 A4'), ('B1', 'B2 F#3 D4 F#4'), ('G2', 'G2 D3 B3 D4')]
def lumiere(t0, t1, tours, v0, v1, cordes=True):
    q = (t1 - t0) / (4 * tours)
    for i in range(4 * tours):
        b, a = THEME[i % 4]; a = ns(a); p = q / 8; v = v0 + (v1 - v0) * i / (4 * tours)
        for j, x in enumerate([a[0], a[1], a[2], a[3], a[3] + (5 if i % 2 == 0 else 3), a[3], a[2], a[1]]): note('piano', t0 + i * q + j * p, p * 2.6, x, v + (5 if j == 0 else 0))
        if cordes: note('contreb', t0 + i * q, q, n(b) + (0 if n(b) >= 35 else 12), v + 6); note('cordes', t0 + i * q, q * 1.02, a[1:], v - 4)
lumiere(s26 - .1, e27 + .1, 1, 40, 56); souffle('cordes', s26, e27 - s26, 45, 112, 112)
T = s26; z = (e27 - s26) / 8
for x, b in [('F#4', 1.5), ('E4', .5), ('A4', 2), ('F#4', 1), ('D4', 1), ('B4', 1), ('A4', 1)]: note('flute', T + .2, b * z, n(x), 56); T += b * z
souffle('flute', s26, e27 - s26, 60, 108, 90)
# les trois rêves réalisés : tout l'orchestre
T0 = e27 + .1; T1 = FIN - 3.3; lumiere(T0, T1, 1, 66, 78); q = (T1 - T0) / 4
for i, (x, a) in enumerate(zip(('F#5', 'A5', 'B5', 'D6'), ('D4 F#4 A4', 'C#4 E4 A4', 'D4 F#4 B4', 'D4 G4 B4'))): note('cordes2', T0 + i * q, q, [n(x), n(x) - 12], 74); note('cor', T0 + i * q, q, ns(a), 62); note('choeur', T0 + i * q, q, ns(a), 58); note('timbales', T0 + i * q, .8, n('D2') if i % 2 == 0 else n('A1'), 62); note('glock', T0 + i * q, 1, n(x), 60); note('harpe', T0 + i * q, 1, ns(a), 60)
souffle('cordes2', T0, T1 - T0, 85, 122); souffle('cor', T0, T1 - T0, 80, 118); souffle('choeur', T0, T1 - T0, 70, 112); souffle('cordes', T0, T1 - T0, 100, 122)
for p, h, v in (('piano', 'D2 A2 D3 F#3 A3 D4', 66), ('cordes', 'D3 A3 D4 F#4', 60), ('cordes2', 'A5 D6', 52), ('choeur', 'D4 F#4 A4', 50), ('contreb', 'D2', 66), ('cor', 'D3 A3', 50)): note(p, T1, 3.2, ns(h), v)
for p in ('cordes', 'cordes2', 'choeur', 'cor', 'contreb'): souffle(p, T1, 3.2, 115, 20)
for i, x in enumerate(ns('D4 F#4 A4 D5 E5 F#5 A5 D6')): note('harpe', T1 + i * .085, 2.5, x, 58 + i); note('celesta', T1 + .9 + i * .11, 2, x + 12, 40) if i > 3 else None

# ------------------------------------------------------------- rendu par familles
FAM = dict(basses=['contreb', 'violonc', 'timbales', 'taiko'], cordes=['cordes', 'cordes2', 'tremolo', 'pizz'], claviers=['piano', 'celesta', 'glock', 'harpe', 'santour'], vents=['choeur', 'cor', 'trombone', 'clarinette', 'basson', 'flute', 'ney'])
def rendre(noms, sortie):
    mid = mido.MidiFile(ticks_per_beat=960)
    for c, k in enumerate(noms):
        c = c if c < 9 else c + 1; ev = [(0, 0, mido.Message('program_change', channel=c, program=PROG[k])), (0, 0, mido.Message('control_change', channel=c, control=91, value=0)), (0, 0, mido.Message('control_change', channel=c, control=93, value=0)), (0, 0, mido.Message('control_change', channel=c, control=11, value=100))]
        for t, l, h, v in pistes[k]: t = max(0, t); ev += [(t, 2, mido.Message('note_on', channel=c, note=h, velocity=v)), (t + max(.05, l), 1, mido.Message('note_off', channel=c, note=h, velocity=0))]
        ev += [(max(0, t), 0, mido.Message('control_change', channel=c, control=11, value=v)) for t, v in cc[k]]
        ev.sort(key=lambda x: (x[0], x[1])); tr = mido.MidiTrack(); tr.append(mido.MetaMessage('set_tempo', tempo=1000000)); a = 0
        for t, _, m in ev: b = int(t * 960); tr.append(m.copy(time=max(0, b - a))); a = max(a, b)
        mid.tracks.append(tr)
    m = tempfile.mktemp(suffix='.mid'); mid.save(m); subprocess.run(['fluidsynth', '-ni', '-q', '-R', '0', '-C', '0', '-g', '.5', '-r', str(SR), '-F', sortie, SF, m], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); os.remove(m)
N = int(DUREE * SR); PAN = dict(basses=.0, cordes=-.12, claviers=.12, vents=.05); GAIN = dict(basses=1.0, cordes=1.0, claviers=1.05, vents=.85); os.makedirs(os.path.join(ICI, 'pistes'), exist_ok=True)
from concurrent.futures import ThreadPoolExecutor
with ThreadPoolExecutor(4) as ex: list(ex.map(lambda k: rendre(FAM[k], os.path.join(ICI, 'pistes', f'mus_{k}.wav')), FAM))
from scipy import signal
rng = np.random.default_rng(1); nr = int(2.6 * SR); tt_ = np.arange(nr) / SR
ir = rng.standard_normal((nr, 2)) * np.exp(-tt_ / .62)[:, None]; ir = signal.sosfilt(signal.butter(2, [160, 6500], 'band', fs=SR, output='sos'), ir, axis=0); ir = np.vstack([np.zeros((int(.028 * SR), 2)), ir]); ir /= np.sqrt((ir ** 2).sum(0))
mix = np.zeros((N, 2)); env = np.zeros((N, 2))
for k in FAM:
    x, _ = sf.read(os.path.join(ICI, 'pistes', f'mus_{k}.wav'), always_2d=True); x = x[:N]; x = np.vstack([x, np.zeros((N - len(x), 2))]) * GAIN[k]; g, r = math.cos((PAN[k] + 1) * math.pi / 4) * 1.414, math.sin((PAN[k] + 1) * math.pi / 4) * 1.414; x = x * [g, r]; mix += x; env += x * (.20 if k == 'basses' else .42)
mix += np.stack([signal.fftconvolve(env[:, c], ir[:, c])[:N] for c in (0, 1)], 1)
# silence après la mort du léopard, et coupures nettes
a, b = int((e12 + .25) * SR), int((s13 - .45) * SR); g = np.ones(N); 
if b > a: g[a:b] = np.linspace(1, .12, b - a); r = int(.4 * SR); g[b:b + r] = np.linspace(.12, 1, r)
g[-int(1.4 * SR):] *= np.linspace(1, 0, int(1.4 * SR)) ** 1.3; mix *= g[:, None]
mix /= np.abs(mix).max() / .8; sf.write(os.path.join(ICI, 'pistes', 'musique.wav'), mix.astype(np.float32), SR, subtype='PCM_24')
lv = [20 * math.log10(np.sqrt((mix[i * SR:(i + 1) * SR] ** 2).mean()) + 1e-6) for i in range(int(DUREE))]; print('niveau par seconde', ' '.join(f'{v:.0f}' for v in lv))
