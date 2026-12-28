"""Assemble les phrases de la voix off, cale chaque mot et écrit son/voix.wav + son/montage.json.
Usage : python monter_voix.py <dossier des prises>   (les prises retenues et les silences sont réglés ici)"""
import sys, os, json, re, subprocess, difflib, tempfile
import numpy as np, soundfile as sf
from scipy import signal
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(ICI, '..', 'texte'))
from histoire import HISTOIRE
from recaler import recaler
PRISES = sys.argv[1]; SR = 48000
R = json.load(open(os.path.join(ICI, 'reglages_voix.json')))          # {id: {prise, vitesse, avant, gain}}, fin

def lire(f, vitesse):
    t = tempfile.mktemp(suffix='.wav')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-ac', '1', '-ar', str(SR), '-af', f'rubberband=tempo={vitesse}:formant=preserved:pitchq=quality' if vitesse != 1 else 'anull', t], check=True)
    x, _ = sf.read(t); os.remove(t); n = int(.01 * SR); e = np.sqrt(np.convolve(x ** 2, np.ones(n) / n, 'same')); s = e.max() * 10 ** (-36 / 20); i = np.where(e > s)[0]
    a, b = max(0, i[0] - int(.03 * SR)), min(len(x), i[-1] + int(.10 * SR)); x = x[a:b].copy(); k = int(.012 * SR); x[:k] *= np.linspace(0, 1, k); k = int(.06 * SR); x[-k:] *= np.linspace(1, 0, k)
    # silences internes trop longs ramenés à R['pause']
    v = e[a:b][:len(x)]; bas = v < s; i = 0; garde = np.ones(len(x), bool); lim = int(R['pause'] * SR)
    while i < len(x):
        if bas[i]:
            j = i
            while j < len(x) and bas[j]: j += 1
            if j - i > lim and i > 0 and j < len(x): m = i + lim // 2; garde[m:m + (j - i - lim)] = False
            i = j
        else: i += 1
    x, v = x[garde], v[garde]; r = np.sqrt((x[v > e.max() * .12] ** 2).mean()); return x * (.115 / r)

def norm(m): return re.sub(r"[^a-zàâçéèêëîïôöùûüœ0-9]", '', m.lower().replace('’', "'"))
def decoupe(texte):
    """texte balisé -> liste de (mot affiché, groupe, clé)"""
    out = []
    for g, bloc in enumerate(texte.split('|')):
        cle = False
        for brut in bloc.split():
            deb = '*' in brut and not cle; seul = brut.count('*') == 2
            if deb: cle = True
            m = brut.replace('*', ''); out.append([m, g, cle])
            if '*' in brut and (seul or not deb): cle = False
    # colle les guillemets et la ponctuation haute (espace insécable)
    fus = []
    for m, g, c in out:
        if m in ('»', '!', '?', ':', ';', '! »') and fus and fus[-1][1] == g: fus[-1][0] += '\u00a0' + m
        elif fus and fus[-1][0] == '«' and fus[-1][1] == g: fus[-1] = ['«\u00a0' + m, g, c]
        else: fus.append([m, g, c])
    return [(m.replace("'", '’').replace('...', '…'), g, c) for m, g, c in fus]

from faster_whisper import WhisperModel
W = WhisperModel('large-v3-turbo', device='cpu', compute_type='int8', cpu_threads=4)
def caler(x, texte):
    y = signal.resample_poly(x, 1, 3).astype(np.float32); plein = re.sub(r'[*|]', '', texte)
    seg, _ = W.transcribe(np.concatenate([y, np.zeros(8000, np.float32)]), language='fr', beam_size=5, word_timestamps=True, condition_on_previous_text=False, initial_prompt='Le scorpion et le léopard. ' + plein)
    mots = [(norm(w.word), w.start, w.end) for s in seg for w in s.words if norm(w.word)]
    # recolle les morceaux après apostrophe, comme dans notre découpe
    cible = decoupe(texte); A = [norm(m) for m, _, _ in cible]; car = []; [car.extend([(c, a + (b - a) * i / len(m), a + (b - a) * (i + 1) / len(m)) for i, c in enumerate(m)]) for m, a, b in mots]
    sc = ''.join(c[0] for c in car); sa = ''.join(A); lien = {}
    for i, j, n in difflib.SequenceMatcher(None, sa, sc, autojunk=False).get_matching_blocks():
        for k in range(n): lien[i + k] = car[j + k]
    res, p = [], 0
    for (m, g, c), a in zip(cible, A):
        z = [lien[i] for i in range(p, p + len(a)) if i in lien]; p += len(a); res.append(dict(mot=m, groupe=g, cle=bool(c), debut=z[0][1] if z else None, fin=z[-1][2] if z else None))
    D = len(x) / SR
    for i, r in enumerate(res):
        if r['debut'] is None: r['debut'] = res[i - 1]['fin'] if i else 0.0
        if r['fin'] is None: r['fin'] = next((q['debut'] for q in res[i + 1:] if q['debut'] is not None), D)
    for a, b in zip(res, res[1:]): b['debut'] = max(b['debut'], a['debut'] + .05)
    for r in res: r['debut'] = round(float(min(r['debut'], D)), 3); r['fin'] = round(float(min(max(r['fin'], r['debut'] + .08), D)), 3)
    return res, round(difflib.SequenceMatcher(None, sa, sc, autojunk=False).ratio(), 3), ' '.join(m[0] for m in mots)

t, parts, phrases = R['debut'], [], []
for i, style, texte in HISTOIRE:
    r = R['phrases'][i]; x = lire(os.path.join(PRISES, r['prise']), r.get('vitesse', R['vitesse'])) * r.get('gain', 1.0); t += r['avant']
    mots, acc, dit = caler(x, texte)
    for m in mots: m['debut'] = round(m['debut'] + t, 3); m['fin'] = round(m['fin'] + t, 3)
    parts.append((t, x)); phrases.append(dict(id=i, style=style, texte=re.sub(r'\s*\|\s*', ' ', texte.replace('*', '')), debut=round(t, 3), fin=round(t + len(x) / SR, 3), mots=mots))
    print(f'{i:4} {t:6.2f} -> {t + len(x) / SR:6.2f}  accord {acc}' + ('' if acc > .93 else f'   <<< {dit}'), flush=True); t += len(x) / SR
fin_voix = t; duree = round(t + R['fin'], 2)
piste = np.zeros(int(duree * SR) + 1); [piste.__setitem__(slice(int(a * SR), int(a * SR) + len(x)), piste[int(a * SR):int(a * SR) + len(x)] + x) for a, x in parts]
recaler(piste, SR, phrases); sf.write(os.path.join(ICI, 'voix.wav'), piste.astype(np.float32), SR, subtype='PCM_24')
e = np.sqrt(np.convolve(piste ** 2, np.ones(SR // 25) / (SR // 25), 'same'))[::SR // 100]; json.dump([round(float(v), 3) for v in np.clip(e / .22, 0, 1)], open(os.path.join(ICI, 'volume.json'), 'w'))   # volume 100 fois par seconde : ouvre les bouches
json.dump(dict(duree=duree, fin_voix=round(fin_voix, 3), phrases=phrases), open(os.path.join(ICI, 'montage.json'), 'w'), ensure_ascii=False, indent=1)
print('voix', round(fin_voix, 2), 's | vidéo', duree, 's')
