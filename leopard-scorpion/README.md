# Le léopard et le scorpion

Conte animé vertical en français (1080 × 1920, 60 images/s, environ 1 min 34) avec voix off, sous-titres mot par mot, musique et bruitages.
La structure (l'accroche, la fable, la morale, « et toi ? ») vient d'un réel Instagram turc. Le texte français, les dessins, la voix, la musique et les bruitages sont tous nouveaux.

**La vidéo : [`rendus/leopard-scorpion-fr.mp4`](rendus/leopard-scorpion-fr.mp4)** (53 Mo)

## Refaire la vidéo

| Étape | Commande | Résultat |
| --- | --- | --- |
| 1. Voix | `python son/monter_voix.py son/prises` | `son/voix.wav`, `son/montage.json` (l'instant de chaque mot), `son/volume.json` |
| 2. Musique et bruitages | `python son/musique.py` puis `python son/bruitages.py` | `son/pistes/` |
| 3. Mixage | `python son/mixer.py` | `son/mix.wav` (−14 LUFS) |
| 4. Dessins (si l'un d'eux change) | `python outils/preparer.py dessins/originaux <modèles> dec_lac_jour perso:leo_debout`, puis la retouche du dessin concerné (tableau plus bas) | `dessins/prepares/` |
| 5. Aperçu | `python moteur/film.py planche 0 20 1` | `apercus/planche.jpg` |
| 6. Vidéo | `MORCEAUX=/tmp/morceaux python moteur/film.py rendu video.mp4` | la vidéo finale |

À l'étape 6, la vidéo est calculée par morceaux de 5 secondes, gardés dans le dossier `MORCEAUX`. Pour changer une seule scène, efface les morceaux qui la contiennent (leur nom donne la première et la dernière image) et relance : les autres sont repris. Pour un fichier plus léger, à qualité visuelle égale : `ffmpeg -i video.mp4 -c:v libx264 -preset slow -tune animation -crf 21.5 -maxrate 9M -bufsize 14M -pix_fmt yuv420p -c:a copy -movflags +faststart leger.mp4`.

Il faut Python 3 avec numpy, scipy, soundfile, mido, opencv, pillow et faster-whisper, plus ffmpeg, fluidsynth et la banque de sons MuseScore General. L'étape 4 demande aussi torch, transformers et spandrel.

## Où changer quoi

| Pour changer… | Fichier |
| --- | --- |
| le texte, les coupes et les mots en couleur | `texte/histoire.py` (puis refaire la voix de la phrase) |
| la vitesse de la voix, les silences, les rires | `son/reglages_voix.json` |
| le niveau de la musique, l'écart avec la voix | `son/mixer.py` (`G` et `ECART`) |
| ce qui se passe dans une scène | `moteur/scenes.py` (une fonction par scène) |
| la place des personnages, les cadrages | `moteur/reglages.py` |
| la queue du scorpion (balancement, piqûre) | `moteur/scorpion.py` |
| les yeux qui se ferment, la larme | `moteur/paupieres.py` |
| l'ombre qui grandit sur le mur | `moteur/ombres.py` |
| les instants clés, déduits de la voix | `moteur/reperes.py` |
| la taille et la couleur des sous-titres | `moteur/soustitres.py` (`ST`) |

Comme tout part des instants de la voix, l'image, les bruitages et les sous-titres se recalent seuls quand une phrase change.

## Retouches à refaire après la préparation d'un dessin

| Dessin préparé de nouveau | Commande | Ce qu'elle fait |
| --- | --- | --- |
| `patte_plaie` | `python outils/retouches.py guerir` | crée `patte_guerie` : la même patte, plaie refermée |
| `h6_nocebo` | `python outils/retouches.py ombre` | sépare l'ombre du mur pour qu'elle puisse grandir |
| `h7b_paume` | `python outils/retouches.py paume` | réunit deux bouts de doigt : le dessin en avait six |

Les autres commandes de `retouches.py` sont décrites en tête du fichier.

## Ce qui a servi

| Quoi | Avec quoi | Licence |
| --- | --- | --- |
| Voix | Qwen3-TTS (voix inventées, pas de personne imitée) | Apache 2.0 |
| Dessins | FLUX.2 [klein] 4B | Apache 2.0 |
| Netteté | Real-ESRGAN (animation) | BSD 3 |
| Profondeur | Depth Anything V2 Small | Apache 2.0 |
| Instant de chaque mot | Whisper large-v3-turbo | MIT |
| Instruments de la musique | MuseScore General | MIT |
| Polices | Fraunces, Montserrat, Caveat Brush | OFL 1.1 |
