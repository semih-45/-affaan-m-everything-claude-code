"""Assemble la vidéo : enchaîne les scènes, pose les sous-titres, calcule et encode les images.
  python film.py apercu 3.2 8.5 ...               -> apercus/003.20.jpg
  python film.py planche 0 20 .5 [planche.jpg]    -> planche-contact, une image toutes les .5 s
  python film.py rendu video.mp4 [debut fin]      -> la vidéo (4 calculs en parallèle) avec son/mix.wav
  python film.py morceaux dossier n [k ...]       -> seulement les morceaux de 5 s (n à la fois, sans les morceaux k)"""
import sys, os, subprocess, time, tempfile, shutil
import numpy as np, cv2
from base import *
from scenes import SCENES
import soustitres
from reperes import DUREE

# ------------------------------------------------------------------ transitions entre deux scènes
def _agrandi(f, e, flou=0):
    M = np.array([[e, 0, W / 2 * (1 - e)], [0, e, H / 2 * (1 - e)]], np.float32); g = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return cv2.GaussianBlur(g, (0, 0), flou) if flou > .3 else g
def _glisse(f, dx, flou):
    M = np.array([[1, 0, dx], [0, 1, 0]], np.float32); g = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0); k = int(flou) | 1
    return cv2.blur(g, (k, 1)) if k > 3 else g
def passer(sorte, a, b, p):
    """a, b : fonctions qui donnent l'image d'avant et d'après ; p : avancement 0..1"""
    if sorte == 'fondu': q = doux(p); return a() * (1 - q) + b() * q
    if sorte == 'noir': return a() * (1 - doux(p / .5)) if p < .5 else b() * doux((p - .5) / .5)
    if sorte == 'flash':
        q = p / .35 if p < .35 else (1 - p) / .65; f = (a() if p < .35 else b()); q = borne(q) ** 1.6; return f * (1 - q) + q * np.array([1, .97, .90], np.float32)
    if sorte == 'zoom':
        q = rampe(p, .30, .62); g = 0
        if q < 1: g = _agrandi(a(), 1 + .45 * entree(p / .62), 5 * p) * (1 - q)
        if q > 0: g = g + _agrandi(b(), 1 + .22 * (1 - sortie((p - .30) / .70)), 4 * (1 - p)) * q
        return g
    if sorte == 'glisse':
        q = p ** 3 * (p * (6 * p - 15) + 10); v = 30 * p ** 2 * (1 - p) ** 2; return _glisse(a(), -W * q, 90 * v) + _glisse(b(), W * (1 - q), 90 * v)
    raise ValueError(sorte)

def image(t):
    """l'image de la vidéo à l'instant t (RGB 0..255)"""
    i = max(k for k, (a, _, s, n) in enumerate(SCENES) if t >= a - .4 * n); a, scene, sorte, n = SCENES[i]
    if n and t < a + .6 * n: f = passer(sorte, lambda: SCENES[i - 1][1](t), lambda: scene(t), entre(t, a - .4 * n, a + .6 * n))
    else: f = scene(t)
    f = np.ascontiguousarray(f, np.float32); soustitres.dessiner(f, t); k = int(t * IPS + .5)
    f += np.roll(_grain, ((k * 37) % 256, (k * 91) % 256), (0, 1))[_iy, _ix]                    # tramage léger : pas de bandes dans les dégradés
    return en_u8(f)
_grain = (np.random.default_rng(1).uniform(-.5, .5, (256, 256, 1)) / 255 * 1.3).astype(np.float32); _iy, _ix = np.ix_(np.arange(H) % 256, np.arange(W) % 256)

# ------------------------------------------------------------------ aperçus
APERCUS = os.path.join(ICI, 'apercus')
def ecrire(f, im): os.makedirs(os.path.dirname(f) or '.', exist_ok=True); cv2.imwrite(f, cv2.cvtColor(im, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 92])
def planche(a, b, pas, sortie_, col=8, l=236):
    T_, v = np.arange(a, b, pas), []
    for t in T_:
        im = cv2.resize(image(float(t)), (l, l * H // W), interpolation=cv2.INTER_AREA); cv2.putText(im, f'{t:.2f}', (6, l * H // W - 8), cv2.FONT_HERSHEY_SIMPLEX, .55, (0, 0, 0), 4, cv2.LINE_AA); cv2.putText(im, f'{t:.2f}', (6, l * H // W - 8), cv2.FONT_HERSHEY_SIMPLEX, .55, (255, 255, 255), 1, cv2.LINE_AA); v.append(im)
    while len(v) % col: v.append(np.zeros_like(v[0]))
    ecrire(sortie_, np.vstack([np.hstack(v[i:i + col]) for i in range(0, len(v), col)]))

# ------------------------------------------------------------------ rendu
def segment(a, b, f):
    """images a..b-1 encodées dans f (écrit sous un nom provisoire, renommé une fois complet)"""
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(IPS), '-i', '-', '-an', '-vf', 'scale=in_range=full:out_range=tv:out_color_matrix=bt709', '-c:v', 'libx264', '-preset', 'medium', '-crf', os.environ.get('CRF', '19'),
                          '-maxrate', '12M', '-bufsize', '20M', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-g', '120', '-threads', '1', '-f', 'mp4', f + '.tmp'], stdin=subprocess.PIPE)
    for k in range(a, b): p.stdin.write(image(k / IPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; os.replace(f + '.tmp', f)
def morceaux(dos, a=0.0, b=DUREE, n=4, pas=5.0, sans=()):
    """calcule dans dos, n à la fois, les morceaux de pas secondes qui n'y sont pas encore ; renvoie leurs noms"""
    ia, ib = int(round(a * IPS)), int(round(b * IPS)); m = int(pas * IPS); noms = {i: f'{dos}/{i:05}_{min(i + m, ib):05}.mp4' for i in range(ia, ib, m)}; os.makedirs(dos, exist_ok=True); t0 = time.time(); enc, faits = {}, 0
    reste = [i for k, i in enumerate(noms) if k not in sans and not os.path.exists(noms[i])]; total = len(reste)
    while reste or enc:
        while reste and len(enc) < n: i = reste.pop(0); enc[subprocess.Popen([sys.executable, os.path.abspath(__file__), 'segment', str(i), str(min(i + m, ib)), noms[i]])] = i
        time.sleep(.3)
        for p in [p for p in enc if p.poll() is not None]:
            i = enc.pop(p); assert p.returncode == 0, f'morceau {i / IPS:.0f} s en échec'; faits += 1; print(f'{faits}/{total} morceaux, {time.time() - t0:.0f} s : {i / IPS:.0f} s, {os.path.getsize(noms[i]) / 1e6:.1f} Mo', flush=True)
    return list(noms.values())
def rendu(sortie_, a=0.0, b=DUREE, n=4):
    """calcule la vidéo par morceaux, puis les recolle avec le son. MORCEAUX=dossier garde les morceaux et reprend ceux qui existent"""
    garde = os.environ.get('MORCEAUX'); dos = garde or tempfile.mkdtemp(prefix='segments_', dir=os.path.dirname(os.path.abspath(sortie_))); t0 = time.time()
    try:
        F = morceaux(os.path.abspath(dos), a, b, n); open(f'{dos}/liste.txt', 'w').write(''.join(f"file '{f}'\n" for f in F)); son = os.path.join(ICI, 'son', 'mix.wav')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{dos}/liste.txt', '-ss', str(a), '-t', str((int(round(b * IPS)) - int(round(a * IPS))) / IPS), '-i', son, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', sortie_], check=True)
    finally:
        if not garde: shutil.rmtree(dos)
    print('terminé', sortie_, f'{os.path.getsize(sortie_) / 1e6:.1f} Mo en {time.time() - t0:.0f} s')

if __name__ == '__main__':
    q, r = sys.argv[1], sys.argv[2:]
    if q == 'apercu':
        for t in map(float, r): ecrire(f'{APERCUS}/{t:06.2f}.jpg', image(t))
    elif q == 'planche': planche(float(r[0]), float(r[1]), float(r[2]), r[3] if len(r) > 3 else f'{APERCUS}/planche.jpg')
    elif q == 'segment': segment(int(r[0]), int(r[1]), r[2])
    elif q == 'morceaux': morceaux(os.path.abspath(r[0]), n=int(r[1]), sans=set(map(int, r[2:])))
    elif q == 'rendu': rendu(r[0], *map(float, r[1:3]))
