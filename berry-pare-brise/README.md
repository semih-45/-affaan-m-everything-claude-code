# Berry Pare-Brise — publicité 3D « bientôt disponible »

Film vertical 9:16 de 34 secondes, 1080×1920, 30 images/seconde, calé sur 120 battements/minute.
Les temps ci-dessous sont ceux du code : le film commence à 2 s (image 60), directement sur le logo.

| Temps | Ce qu'on voit |
|---|---|
| 2–4 s | Le logo derrière un pare-brise : un gravillon tape, la fissure avance à chaque temps ; « Besoin de changer votre pare-brise ? » |
| 4–8 s | La vitre éclate et souffle la question ; « Bientôt disponible à Châteauroux » ; la caméra traverse le pare-brise du logo |
| 8–18 s | La citadine apparaît en entier : « On change tout ! », puis pare-brise, vitres latérales et lunette arrière s'enlèvent un par un ; « Tout vitrage automobile » ; les vitrages neufs se remettent en place |
| 18–22 s | Deux cadeaux qui s'additionnent : « Franchise offerte + jusqu'à 300 € offerts* » ; les mots s'empilent sur le toit de la voiture, un par battement ; la pile retombe sur « offerts » et fait jaillir les pièces ; « * voir conditions » |
| 22–26 s | Carte : Châteauroux et le cercle exact des 150 km |
| 26–30 s | Le pare-brise changé sur place : « Sur votre lieu de travail », puis « ou à votre domicile » |
| 30–36 s | L'atelier : le rideau se lève, « Bientôt disponible », téléphone et e-mail |

## Changer quelque chose

- **Un texte affiché** : `config/textes.json`, puis refaire les images de la scène concernée (les textes sont de vraies lettres en 3D). Si seule une petite zone change, `ZONE=…` ne calcule qu'elle et `outils/recoller.py` la pose sur les images déjà faites.
- **Une phrase dite** : `config/voix.json`, puis `voix.py`, `placer_voix.py` et `mixage.py`. Un vrai enregistrement de tout le texte peut remplacer `voix.py`. Une nouvelle prise change de timbre : pour garder une voix déjà choisie, faire redire seulement la phrase avec `reprise.py`.
- **Une scène 3D** : `src/scene_*.py`, puis relancer `outils/rendre.sh` dans un nouveau dossier, ou après avoir retiré les images concernées.
- **Un instant partagé par l'image et le son** (vitre qui part, chiffre, pare-brise posé…) : `src/calage.py`.

## Étapes

```bash
# la voiture : placer d'abord le modèle (voir Crédits) dans donnees/modele/citadine.glb
python src/voiture.py                                     # -> donnees/voiture.blend (marques retirées, vitrages séparés, plaques)

# l'image
outils/controle_hd.sh "$PWD/rendus/hd"                    # une quarantaine d'images clés en pleine qualité, à vérifier avant tout
outils/rendre.sh 1080 1920 6 "$PWD/rendus/final" 1 3      # tout le film (environ 2 h 30 sur 4 cœurs) ; reprend là où il s'est arrêté ; lancé deux fois, les deux se partagent les images

# le son
python src/musique.py son/essais/guide.wav son/essais/pistes          # musique composée ici, calée sur chaque coupe
python src/arrangement.py son/essais/guide.wav son/essais/musique 0.833:2   # le même morceau, rejoué par un modèle musical
python src/bruitages.py son/bruitages.wav                 # bruitages
python src/voix.py son/essais/voix 4                      # voix off
python src/placer_voix.py son/essais/voix/v4.wav son/voix.wav      # marche aussi avec un vrai enregistrement ; --reprend 15=1 : la phrase n° 15, mal dite, est reprise au même endroit que la n° 1
python src/reprise.py extrait.wav "ce que dit l'extrait" "la nouvelle phrase" son/essais/reprise 1 2 3     # même voix, nouvelle phrase (extrait : une dizaine de secondes de la prise)
python src/placer_voix.py son/essais/voix/v4.wav son/voix.wav --reprise 7=son/essais/reprise/r1.wav     # la phrase n° 7 vient de ce fichier, le reste ne bouge pas
python outils/prise.py son/essais/prise.wav p0.wav p1.wav v4.wav:3.04-3.91     # plusieurs phrases dites à part, mises bout à bout dans une seule prise pour placer_voix.py
python outils/allonger.py son/essais/musique/m0833_2_pub.wav son/essais/musique.wav 22 26     # le film dure 4 s de plus que la musique : deux mesures sont rejouées
python outils/allonger.py son/essais/pistes son/essais/pistes_longues 22 26
python src/mixage.py son/essais/musique.wav son/bruitages.wav son/voix.wav son/mix.wav -11.5 son/essais/pistes_longues
python src/mixage.py son/essais/musique.wav son/bruitages.wav - son/mix_sans_voix.wav -14 son/essais/pistes_longues     # « - » : sans voix, pour poser la sienne par-dessus

# le film
python src/compo.py rendus/final film.mp4 1080 --son son/mix.wav --debit 18M --crf 17 --preset slow   # environ 5 min
python outils/changer_son.py film.mp4 son/autre_mix.wav film2.mp4     # même image, autre voix ou autre musique, en quelques secondes

# un fichier Blender à ouvrir et à modifier : la voiture devant la maison (scène « ou à votre domicile »), Blender 4.5 ou plus récent
# (couleurs, textes du titre et des plaques, position, angle : le mode d'emploi est dans le fichier, onglet « Scripting » ; demande le module skia-pathops)
python outils/blender_maison.py rendus/BerryPareBrise_voiture_maison.blend
python outils/blender_maison.py rendus/BerryPareBrise_voiture_maison_leger.blend --leger      # même scène pour un petit ordinateur : vue simplifiée à l'ouverture, moins de faces, même image finale
```

Pour contrôler : `outils/ecoute.py` (relit la voix), `outils/note_musique.py` et `outils/bandes.py` (qualité et équilibre du son), `outils/images_suspectes.py dossier planche.jpg` (repère une image abîmée en la comparant à ses voisines, avant l'assemblage), `outils/controle.py film.mp4` (images figées ou noires, éclairs, niveau du son), `python src/compo.py rendus/final essai.jpg 540 --image 180,420` (quelques images étalonnées).

| Fichier | Rôle |
|---|---|
| `calage.py` | instants partagés par l'image et le son |
| `studio.py` | studio bleu : lumières, sol, matières de la voiture et du verre |
| `titres.py` | lettres, chiffres et icônes en 3D |
| `vitres.py` | vitrages de la voiture : trajectoires, liserés, textes posés dessus |
| `verre_brise.py` | vitre qui éclate |
| `logo3d.py` | logo en volume, à partir des tracés de `assets/logo` |
| `scene_*.py` | les six scènes ; un essai rapide : `python src/scene_voiture.py 300,420 540 960 8 rendus/essai` |
| `compo.py` | halo, étalonnage, traversée du verre, assemblage |

Outils : Blender (module `bpy`) et Cycles, OpenCV, NumPy, FFmpeg, fdkaac.

## Crédits

- Voiture 3D : « [FREE // Honda E (Detailed Interior) 2021](https://sketchfab.com/3d-models/free-honda-e-detailed-interior-2021-814cf3f8cfd64594b1c4f96e873c3cef) » par [Xlay3D](https://sketchfab.com/Xlay3D), licence [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), modifiée (marques retirées, repeinte, vitrages séparés, plaques). **À citer en publiant la vidéo** : « Voiture 3D : Honda E par Xlay3D, CC BY 4.0, modifiée ».
- Contours des départements : IGN Admin Express, Licence Ouverte, simplifiés par [france-geojson](https://github.com/gregoiredavid/france-geojson).
- Police : Montserrat (SIL Open Font License, voir `assets/polices/OFL.txt`).
- Musique : composée pour ce film (`src/musique.py`), rejouée par ACE-Step 1.5 (licence MIT).
- Vrais bruits de verre et de ventouse (`son/sources/`) : Joseph Sardin, [BigSoundBank](https://bigsoundbank.com) (CC0).
- Voix de synthèse : Qwen3-TTS (Apache 2.0).
