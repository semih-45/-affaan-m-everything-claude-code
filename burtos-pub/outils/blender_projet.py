"""BURTOS — crée le projet Blender (éditeur vidéo) à partir d'un dossier d'export.

Deux façons de l'utiliser :
  1) Dans Blender : onglet « Scripting » > Ouvrir ce fichier > régler DOSSIER ci-dessous > « Exécuter le script ».
  2) En ligne de commande : blender -b -P blender_projet.py -- <dossier> <h|v>

Le dossier doit contenir : clips/*.mp4, audio/voix.wav, audio/musique.wav, audio/bruitages.wav
Compatible Blender 4.2 et versions suivantes."""
import bpy, os, sys

DOSSIER = ''        # ex. r'C:\Users\moi\Videos\BURTOS-blender-16x9'  (laisser vide en ligne de commande)
FORMAT = 'h'        # 'h' = 16:9 (3840x2160)   'v' = 9:16 (2160x3840)

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [a for a in sys.argv[1:] if not a.startswith('-') and not a.endswith('.py')]
if not DOSSIER and len(args) >= 1: DOSSIER = args[0]
if len(args) >= 2: FORMAT = args[1]
DOSSIER = os.path.abspath(DOSSIER)
IPS = 30
SCENES = [  # (fichier, nom affiché, première image, dernière image exclue, couleur)
    ('01-intro', 'INTRO — logo', 0, 150, 'COLOR_03'),
    ('02-produits', 'PRODUITS — carrousel', 150, 315, 'COLOR_02'),
    ('03-menu', 'MENU — la carte', 315, 390, 'COLOR_02'),
    ('04-telephone', 'TÉLÉPHONE — commande', 390, 555, 'COLOR_05'),
    ('05-carte', 'CARTE — zone de livraison', 555, 795, 'COLOR_04'),
    ('06-avis', 'AVIS clients', 795, 900, 'COLOR_06'),
    ('07-final', 'FINAL — horaires et contact', 900, 1050, 'COLOR_03'),
]
PISTES = [('musique', 1, 'COLOR_07'), ('bruitages', 2, 'COLOR_08'), ('voix', 3, 'COLOR_01')]

if bpy.app.background:
    try: bpy.ops.wm.read_homefile(app_template='Video_Editing')
    except Exception: bpy.ops.wm.read_homefile()
sc = bpy.context.scene
sc.name = 'BURTOS'
W, H = (2160, 3840) if FORMAT == 'v' else (3840, 2160)
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100
r.fps, r.fps_base = IPS, 1
sc.frame_start, sc.frame_end = 1, 1050
r.image_settings.file_format = 'FFMPEG'
r.ffmpeg.format, r.ffmpeg.codec = 'MPEG4', 'H264'
r.ffmpeg.constant_rate_factor = 'HIGH'
r.ffmpeg.audio_codec, r.ffmpeg.audio_bitrate = 'AAC', 320
r.filepath = '//export/BURTOS-modifie'
sc.view_settings.view_transform = 'Standard'     # couleurs fidèles à la vidéo d'origine

se = sc.sequence_editor_create()
strips = se.strips if hasattr(se, 'strips') else se.sequences
for s in list(strips): strips.remove(s)

for nom, canal, coul in PISTES:
    s = strips.new_sound(nom.upper(), os.path.join(DOSSIER, 'audio', nom + '.wav'), canal, 1)
    s.color_tag = coul
for f, nom, a, b, coul in SCENES:
    s = strips.new_movie(nom, os.path.join(DOSSIER, 'clips', f + '.mp4'), 4, 1 + a)
    s.color_tag = coul
    sc.timeline_markers.new(nom.split(' ')[0], frame=1 + a)
sc.frame_end = 1050

# exemple de texte (désactivé) : à activer, déplacer, modifier ou dupliquer
t = strips.new_effect('EXEMPLE — VOTRE TEXTE ICI', 'TEXT', 6, 1, **({'length': 90} if 'length' in strips.bl_rna.functions['new_effect'].parameters else {'frame_end': 91}))
t.text = 'VOTRE TEXTE ICI'; t.font_size = 220 if FORMAT == 'h' else 170; t.color = (1, 0.82, 0, 1)
t.use_shadow = True; t.location = (0.5, 0.5); t.mute = True
police = os.path.join(DOSSIER, 'elements', 'polices', 'montserrat-latin-900-italic.ttf')
if os.path.exists(police): t.font = bpy.data.fonts.load(police)
for canal, nom in ((1, 'Musique'), (2, 'Bruitages'), (3, 'Voix off'), (4, 'Vidéo — scènes'), (5, 'Vos ajouts'), (6, 'Vos textes')):
    try: se.channels[canal].name = nom
    except Exception: pass

blend = os.path.join(DOSSIER, 'BURTOS-%s.blend' % ('vertical-9x16' if FORMAT == 'v' else '16x9'))
bpy.ops.wm.save_as_mainfile(filepath=blend)
bpy.ops.file.make_paths_relative()
bpy.ops.wm.save_mainfile()
print('PROJET BLENDER :', blend, '-', len(strips), 'bandes')
