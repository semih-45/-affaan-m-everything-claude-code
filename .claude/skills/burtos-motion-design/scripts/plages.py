#!/usr/bin/env python3
"""Temps <-> images <-> temps musicaux <-> scènes du projet burtos-3d (lit le code, rien à régler).

  python3 plages.py                 tableau des scènes : début, fin, temps musicaux, images
  python3 plages.py 11.85  0:12     un instant (s, ou m:ss comme le lecteur) : image affichée, scène, temps musical
  python3 plages.py 10.4-12.25      une plage de temps : images à refaire (format de chaine.sh)
  python3 plages.py k17 k18.5       des temps musicaux (0 = drop) : instant et première image
  python3 plages.py telephone       les images d'une scène
  python3 plages.py --total         nombre total d'images de la vidéo
  python3 plages.py --version snapchat-15s          passages d'une version courte (config/versions.json)
  python3 plages.py --version snapchat-15s 0:07     instant de la version -> instant, image et scène de la pub
Option : --projet <dossier burtos-3d> (par défaut : dossier courant s'il contient config/contenu.js,
sinon burtos-3d à la racine du dépôt git).
"""
import json, math, os, re, subprocess, sys

ORDRE = ['intro', 'ville', 'interface', 'telephone', 'carte', 'final']


def projet(args):
    if '--projet' in args:
        i = args.index('--projet'); d = args[i + 1]; del args[i:i + 2]; return os.path.abspath(d)
    if os.path.exists('config/contenu.js'):
        return os.getcwd()
    try:
        racine = subprocess.run(['git', 'rev-parse', '--show-toplevel'], capture_output=True, text=True, check=True).stdout.strip()
        return os.path.join(racine, 'burtos-3d')
    except Exception:
        sys.exit('Projet introuvable : lancez depuis burtos-3d/ ou passez --projet <dossier>.')


def lire(d):
    cfg = open(os.path.join(d, 'config/contenu.js'), encoding='utf-8').read()
    nombre = lambda cle, defaut=None: float(m.group(1)) if (m := re.search(rf'\b{cle}\s*:\s*([\d.]+)', cfg)) else defaut
    ips, bpm, drop, duree_temps = nombre('ips', 30), nombre('bpm'), nombre('drop'), nombre('dureeTemps')
    B = 60 / bpm
    tb = lambda k: drop + k * B
    DUREE = tb(duree_temps)

    def val(expr):
        expr = expr.strip()
        if (m := re.fullmatch(r'tb\(\s*([-\d.]+)\s*\)', expr)): return tb(float(m.group(1)))
        if expr in ('M.DUREE', 'DUREE'): return DUREE
        return float(expr)

    scenes = {}
    for nom in ['ville', 'interface', 'telephone', 'carte']:
        src = open(os.path.join(d, f'src/scenes/{nom}.js'), encoding='utf-8').read()
        m = re.search(r'^const T0 = ([^,]+), T1 = ([^;]+);', src, re.M)
        if m: scenes[nom] = (val(m.group(1)), val(m.group(2)))
    src = open(os.path.join(d, 'src/scenes/espace.js'), encoding='utf-8').read()
    m = re.search(r't0: intro \? ([^:]+) : ([^,]+), t1: intro \? ([^:]+) : ([^,]+),', src)
    if m:
        scenes['intro'] = (val(m.group(1)), val(m.group(3)))
        scenes['final'] = (val(m.group(2)), val(m.group(4)))
    manquent = [s for s in ORDRE if s not in scenes]
    if manquent:
        print(f'(attention : bornes non trouvées dans le code pour {", ".join(manquent)})', file=sys.stderr)
    return dict(ips=ips, B=B, D=drop, tb=tb, DUREE=DUREE, scenes=scenes)


def premiere(t, ips): return math.ceil(t * ips - 1e-9)               # première image à partir de l'instant t
def k_de(t, P): return (t - P['D']) / P['B']
def scene_de(t, P): return next((s for s, (a, b) in P['scenes'].items() if a <= t < b), '?')


def instant(a):
    mn, _, sec = a.rpartition(':')                                  # « 0:12 » comme dans le lecteur, ou « 11.85 »
    return float(mn or 0) * 60 + float(sec)


def version(d, nom, P, args):
    """Version courte (config/versions.json) : passages, durée, et correspondance temps de la version -> pub."""
    V = json.load(open(os.path.join(d, 'config/versions.json'), encoding='utf-8'))[nom]
    val = lambda x: float(x) if isinstance(x, (int, float)) else P['tb'](float(str(x)[1:]))
    pas = [(val(a), val(b)) for a, b in V['passages']]
    debuts = [0.0]
    for a, b in pas: debuts.append(debuts[-1] + b - a)
    ips = P['ips']; total = math.ceil(debuts[-1] * ips - 1e-6)
    if '--total' in args:
        print(total); return
    instants = [a for a in args if not a.startswith('--')]
    if not instants:
        print(f"version {nom} : {debuts[-1]:.3f} s, {total} images (rendus/images-v-{nom}/)")
        for i, (a, b) in enumerate(pas):
            print(f"  passage {i + 1} : version {debuts[i]:6.3f}–{debuts[i + 1]:6.3f} s <- pub {a:6.3f}–{b:6.3f} s "
                  f"(temps {k_de(a, P):+.1f}→{k_de(b, P):+.1f}, {scene_de(a, P)} → {scene_de(b - 1e-6, P)})")
        return
    for a in instants:
        u = instant(a); i = max(j for j in range(len(pas)) if debuts[j] <= u + 1e-9) if u >= 0 else 0
        i = min(i, len(pas) - 1); t = pas[i][0] + (u - debuts[i])
        print(f"{u:g} s de la version -> image {math.floor(u * ips + 1e-9)} de la version ; "
              f"pub {t:.3f} s (image {math.floor(t * ips + 1e-9)}), scène {scene_de(t, P)}, temps musical {k_de(t, P):+.2f}")


def main():
    args = sys.argv[1:]
    nomv = None
    if '--version' in args:
        i = args.index('--version'); nomv = args[i + 1]; del args[i:i + 2]
    d = projet(args); P = lire(d); ips = P['ips']
    if nomv:
        version(d, nomv, P, args); return
    total = math.ceil(P['DUREE'] * ips - 1e-6)
    if '--total' in args:
        print(total); return
    if not args:
        print(f"{P['DUREE']:.3f} s, {total} images à {ips:g} i/s ; temps musical = {P['B']:.5f} s, drop à {P['D']:.2f} s")
        print(f"{'scène':<10} {'début':>8} {'fin':>8} {'temps':>14} {'images':>12}")
        for s in ORDRE:
            if s not in P['scenes']: continue
            a, b = P['scenes'][s]
            print(f"{s:<10} {a:8.3f} {b:8.3f} {k_de(a, P):6.1f}→{k_de(b, P):<6.1f} {premiere(a, ips):5d}–{premiere(b, ips) - 1:<5d}")
        return
    for a in args:
        if a in P['scenes']:
            t0, t1 = P['scenes'][a]
            print(f"{a} : {t0:.3f}–{t1:.3f} s -> images {premiere(t0, ips)}-{premiere(t1, ips) - 1}")
        elif a.startswith('k'):
            t = P['tb'](float(a[1:]))
            print(f"temps {a[1:]} -> {t:.3f} s, première image {premiere(t, ips)} ({scene_de(t, P)})")
        elif re.fullmatch(r'[\d.]+-[\d.]+', a):
            t0, t1 = map(float, a.split('-'))
            print(f"{t0:g}–{t1:g} s ({scene_de(t0, P)} → {scene_de(t1, P)}) -> images {math.floor(t0 * ips + 1e-9)}-{math.ceil(t1 * ips - 1e-9)}")
        else:
            t = instant(a)
            f = math.floor(t * ips + 1e-9)
            print(f"{t:g} s -> image {f} (rendue à {f / ips:.3f} s), scène {scene_de(t, P)}, temps musical {k_de(t, P):+.2f}")


if __name__ == '__main__':
    main()
