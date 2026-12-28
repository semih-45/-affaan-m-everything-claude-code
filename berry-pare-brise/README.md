# Berry Pare-Brise — publicité 3D « bientôt l'ouverture »

Film vertical 9:16 de 32 secondes, 30 images/seconde, calé sur 120 battements/minute.

| Temps | Ce qu'on voit |
|---|---|
| 0–4 s | À bord de la citadine : impact, fissure, puis la caméra traverse le pare-brise |
| 4–8 s | Le logo s'assemble au milieu des éclats, « On ouvre bientôt à Châteauroux », puis la caméra replonge à travers le pare-brise du logo |
| 8–18 s | La citadine 3D : pare-brise, vitres latérales, lunette, toit et rétroviseurs se détachent, puis les vitrages neufs se remettent en place |
| 18–22 s | Jusqu'à 300 € offerts |
| 22–26 s | Carte : Châteauroux et le cercle exact des 150 km |
| 26–32 s | Logo, téléphone, e-mail |

## Changer quelque chose

- **Un texte affiché** : `config/textes.json`, puis refaire seulement l'assemblage (pas la 3D).
- **Une phrase dite** : `config/voix.json`, puis `voix.py`, `placer_voix.py` et `mixage.py`.
- **Une scène 3D** : `src/scene_*.py`, puis relancer `outils/rendre.sh` après avoir retiré les images concernées.

## Étapes

```bash
python src/citadine.py donnees/citadine.blend .012        # la voiture (dessinée ici, aucun modèle importé)
python src/ancres.py                                      # position des étiquettes à l'écran
outils/rendre.sh 720 1280 12 "$PWD/rendus/final" 1 2      # images 3D ; reprend là où il s'est arrêté
python src/musique.py son/musique.wav                     # musique
python src/bruitages.py son/bruitages.wav                 # bruitages
python src/voix.py son/essais/voix 4                      # voix off
python src/placer_voix.py son/essais/voix/v4.wav son/voix.wav
python src/mixage.py son/musique.wav son/bruitages.wav son/voix.wav son/mix.wav
python src/compo.py rendus/final film.mp4 1080 --son son/mix.wav
```

Outils : Blender (module `bpy`) et Cycles, OpenCV, Skia, NumPy, FFmpeg.

## Crédits

- Contours des départements : IGN Admin Express, Licence Ouverte, simplifiés par [france-geojson](https://github.com/gregoiredavid/france-geojson).
- Polices : Montserrat, Rajdhani, Inter (SIL Open Font License).
- Voix de synthèse : Qwen3-TTS (Apache 2.0).
