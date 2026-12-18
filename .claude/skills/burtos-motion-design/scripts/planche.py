#!/usr/bin/env python3
"""Planche contact légendée (temps et numéro d'image), à regarder avec Read ou à envoyer à l'utilisateur.

  python3 planche.py sortie.jpg apercu [v|h]                       aperçus rendus/apercu/<f>-*.jpg, triés par temps
  python3 planche.py sortie.jpg images v 534 540 550-560:2         images rendues (v, h, v-x0.5…) : numéros ou plages a-b[:pas]
  python3 planche.py sortie.jpg video film.mp4 10.95 11.3 12.15    instants d'une vidéo (extraits avec ffmpeg)
Options : --cols N (défaut 7), --largeur L px par vignette (défaut 270), --projet <dossier burtos-3d>.
Les chemins apercu/images sont relatifs au projet ; le chemin d'une vidéo, au dossier courant.
"""
import glob, io, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFont


def option(args, nom, defaut, conv=str):
    if nom in args:
        i = args.index(nom); v = conv(args[i + 1]); del args[i:i + 2]; return v
    return defaut


def projet(args):
    d = option(args, '--projet', None)
    if d: return os.path.abspath(d)
    if os.path.exists('config/contenu.js'): return os.getcwd()
    try:
        r = subprocess.run(['git', 'rev-parse', '--show-toplevel'], capture_output=True, text=True, check=True).stdout.strip()
        return os.path.join(r, 'burtos-3d')
    except Exception:
        return os.getcwd()


def numeros(specs):
    out = []
    for s in specs:
        m = re.fullmatch(r'(\d+)-(\d+)(?::(\d+))?', s)
        out += list(range(int(m.group(1)), int(m.group(2)) + 1, int(m.group(3) or 1))) if m else [int(s)]
    return out


def police(taille):
    for f in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/dejavu/DejaVuSans-Bold.ttf']:
        if os.path.exists(f): return ImageFont.truetype(f, taille)
    try: return ImageFont.load_default(size=taille)
    except TypeError: return ImageFont.load_default()


def main():
    args = sys.argv[1:]
    cols = option(args, '--cols', 7, int); larg = option(args, '--largeur', 270, int); P = projet(args)
    if len(args) < 2: sys.exit(__doc__)
    sortie, mode, reste = args[0], args[1], args[2:]
    vignettes = []                                            # (légende, image)
    if mode == 'apercu':
        f = reste[0] if reste else 'v'
        fs = glob.glob(os.path.join(P, f'rendus/apercu/{f}-*.jpg'))
        fs.sort(key=lambda p: float(os.path.basename(p)[len(f) + 1:-4]))
        vignettes = [(f'{float(os.path.basename(p)[len(f) + 1:-4]):g} s', Image.open(p)) for p in fs]
    elif mode == 'images':
        f, nums = reste[0], numeros(reste[1:])
        for n in nums:
            p = os.path.join(P, f'rendus/images-{f}/{n:05d}.jpg')
            if os.path.exists(p): vignettes.append((f'{n}  {n / 30:.2f} s', Image.open(p)))
            else: print('absente :', p, file=sys.stderr)
    elif mode == 'video':
        film, ts = reste[0], reste[1:]
        for t in ts:
            png = subprocess.run(['ffmpeg', '-v', 'error', '-ss', t, '-i', film, '-frames:v', '1', '-f', 'image2pipe', '-vcodec', 'png', '-'],
                                 capture_output=True, check=True).stdout
            vignettes.append((f'{float(t):g} s', Image.open(io.BytesIO(png))))
    else:
        sys.exit(__doc__)
    if not vignettes: sys.exit('aucune image trouvée')
    w0, h0 = vignettes[0][1].size; H = round(larg * h0 / w0); cols = min(cols, len(vignettes))
    planche = Image.new('RGB', (cols * larg, -(-len(vignettes) // cols) * H), 'black')
    fnt = police(max(12, larg // 16))
    for i, (leg, im) in enumerate(vignettes):
        v = im.convert('RGB').resize((larg, H), Image.LANCZOS); d = ImageDraw.Draw(v)
        d.text((7, 6), leg, fill=(255, 230, 0), font=fnt, stroke_width=2, stroke_fill=(0, 0, 0))
        planche.paste(v, ((i % cols) * larg, (i // cols) * H))
    planche.save(sortie, quality=88)
    print(f'{len(vignettes)} vignettes -> {sortie} {planche.size}')


if __name__ == '__main__':
    main()
