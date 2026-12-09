# BURTOS 3D — publicité motion design (33,6 s, 4K, vertical 9:16 et 16:9)

Film 3D temps réel (three.js) rendu image par image en 4K, calé sur le tempo de **BRODYAGA FUNK**
(129,2 BPM, drop à 10,40 s dans la vidéo).

| Temps | Scène |
|---|---|
| 0 – 6,9 s | Espace : la Terre de nuit, lever de soleil, logo BURTOS en 3D, « Burtos vous accompagne toutes les nuits de 20h à 5h » |
| 4,9 – 7,4 s | Chute depuis l'espace jusqu'à Orléans, traversée des nuages |
| 7,4 – 12,3 s | Orléans en 3D (vrais bâtiments, rues et Loire — IGN BD TOPO), tour de burgers place du Martroi, **explosion au ralenti sur le drop** |
| 12,3 – 17,8 s | Interface : carrousel de la carte, sélection du tacos Steak Tenders puis du burger Le Spicy, panier, « Commander » |
| 17,8 – 23,4 s | Smartphone 3D : conversation client, partage de position (place du Martroi, lieu public) |
| 23,4 – 29,0 s | Carte : Orléans et son agglomération, puis rayon de 30 km et communes desservies, minimum de commande |
| 29,0 – 33,6 s | Remontée dans l'espace, logo, « pour vos envies de nuit de 20h jusqu'à 5h du matin », téléphone et Snapchat |

## Modifier le contenu
Tout le texte est dans `config/contenu.js` : phrases, produits (ordre du carrousel, prix, composition),
sélection, conversation, communes et position de leurs étiquettes, coordonnées, minutage musical.
Les photos des produits détourées sont dans `assets/produits/` (PNG transparents, même nom que l'`id`).

## Commandes
```
npm install                                   # three.js
node outils/apercu.js h 12.5 20 x0.5          # images d'aperçu (h ou v ; x0.5 = 960x540, x2 = 4K)
python3 outils/audio.py                       # musique + bruitages -> rendus/audio/
node outils/rendu.js h                        # rendu 4K 16:9 image par image (reprend où il s'est arrêté)
./outils/livrables.sh h                       # vidéos finales : 4K et 1080p, avec et sans musique -> rendus/
```
Aperçu en direct dans un navigateur : servir le dossier (ex. `npx http-server`) et ouvrir `index.html?play=1`.
Formats livrés : vertical 9:16 (`node outils/rendu.js v` puis `./outils/livrables.sh v`) et 16:9 (`h`).

Préparation des données (déjà faite, résultats dans `assets/`) :
`outils/telecharger_ign.py` (IGN), `outils/preparer_geo.py` (ville 3D, carte, lumières de nuit),
`outils/detourer.py` + `outils/nettoyer_tacos.py` (détourage des produits).

## Son
- **Voix off** : l'enregistrement fourni (`assets/voix-off/voix-off.mp3`) est découpé en 6 morceaux calés sur les scènes
  (tableau `VOIX` en haut de `outils/audio.py` : début, fin dans l'enregistrement, position dans la vidéo).
  La musique et les bruitages baissent automatiquement quand la voix parle.
- `rendus/audio/burtos-3d-mix.wav` : voix off + musique originale (générée par `outils/audio.py`, sans échantillon tiers) + bruitages.
- `rendus/audio/burtos-3d-bruitages.wav` : voix off + bruitages, **sans musique**. Pour utiliser **BRODYAGA FUNK**, l'ajouter
  dans l'application (TikTok, Instagram, Snapchat, CapCut) en **démarrant le morceau à 0:09,6** et en baissant son volume
  pour laisser passer la voix : son drop tombe alors exactement sur l'explosion (10,40 s).
  Ce morceau n'est pas libre de droits : il n'est pas inclus dans les fichiers.

## Crédits
- Terre (nuit, nuages) : Solar System Scope, CC BY 4.0 · Terre (jour) : NASA Blue Marble
- Bâtiments, routes, Loire, communes : IGN BD TOPO / Admin Express, Licence Ouverte Etalab 2.0
- three.js (MIT) · polices Montserrat et Rajdhani (SIL OFL) · détourage : BiRefNet (MIT)
