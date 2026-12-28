"""Après un silence, un mot commence quand la voix reprend : corrige les instants que la reconnaissance vocale place trop tard.
Appelé par monter_voix.py ; seul, il corrige son/montage.json à partir de son/voix.wav."""
import os, json, numpy as np
def recaler(piste, sr, phrases, seuil=-32, silence=.14, ecart=.36):
    e = np.sqrt(np.convolve(piste ** 2, np.ones(sr // 100) / (sr // 100), 'same'))[::sr // 200]; bas = e < e.max() * 10 ** (seuil / 20); n = 0
    for p in phrases:
        i, fin = int(p['debut'] * 200) + 10, int(p['fin'] * 200)
        while i < fin:
            if bas[i]:
                j = i
                while j < fin and bas[j]: j += 1
                if j - i >= silence * 200 and j < fin:
                    o = round(j / 200 - .01, 3); M = p['mots']; k = next((k for k, m in enumerate(M) if m['debut'] > o - .10), None)
                    if k and .06 < M[k]['debut'] - o < ecart and M[k - 1]['debut'] < i / 200: print(f"   {p['id']} « {M[k]['mot']} » {M[k]['debut']} -> {o}"); M[k]['debut'] = o; M[k - 1]['fin'] = min(M[k - 1]['fin'], o); n += 1
                i = j
            i += 1
    return n
if __name__ == '__main__':
    import soundfile as sf
    D = os.path.dirname(os.path.abspath(__file__)); f = os.path.join(D, 'montage.json'); M = json.load(open(f)); x, sr = sf.read(os.path.join(D, 'voix.wav')); print(recaler(x, sr, M['phrases']), 'mots recalés'); json.dump(M, open(f, 'w'), ensure_ascii=False, indent=1)
