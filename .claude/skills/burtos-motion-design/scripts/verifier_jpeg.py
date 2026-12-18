#!/usr/bin/env python3
"""Repère les JPEG tronqués ou illisibles des rendus (par ex. après un rendu interrompu).

  python3 verifier_jpeg.py v               vérifie rendus/images-v/ et rendus/images-v-x0.5/
  python3 verifier_jpeg.py v --supprimer   supprime les fichiers abîmés (rendu.js les recalculera)
Option : --projet <dossier burtos-3d>. Code de sortie 1 s'il reste des fichiers abîmés.
"""
import glob, os, subprocess, sys
from PIL import Image


def projet(args):
    if '--projet' in args:
        i = args.index('--projet'); d = args[i + 1]; del args[i:i + 2]; return os.path.abspath(d)
    if os.path.exists('config/contenu.js'): return os.getcwd()
    try:
        r = subprocess.run(['git', 'rev-parse', '--show-toplevel'], capture_output=True, text=True, check=True).stdout.strip()
        return os.path.join(r, 'burtos-3d')
    except Exception:
        return os.getcwd()


def abime(p):
    try:
        with open(p, 'rb') as fh:
            fh.seek(-2, os.SEEK_END)
            if fh.read(2) != b'\xff\xd9': return True            # marqueur de fin JPEG absent : fichier coupé
        Image.open(p).load()
        return False
    except Exception:
        return True


def main():
    args = sys.argv[1:]; P = projet(args)
    supprimer = '--supprimer' in args; args = [a for a in args if a != '--supprimer']
    f = args[0] if args else 'v'
    mauvais = []
    for d in [f'rendus/images-{f}', f'rendus/images-{f}-x0.5']:
        fs = sorted(glob.glob(os.path.join(P, d, '*.jpg')))
        bad = [p for p in fs if abime(p)]
        print(f'{d} : {len(fs)} images, {len(bad)} abîmée(s)')
        mauvais += bad
    for p in mauvais:
        print('  ', os.path.relpath(p, P))
        if supprimer: os.remove(p)
    if mauvais and supprimer: print(f'{len(mauvais)} fichier(s) supprimé(s) : relancer le rendu pour les recalculer')
    sys.exit(1 if mauvais and not supprimer else 0)


if __name__ == '__main__':
    main()
