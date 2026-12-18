# BURTOS 3D — publicité motion design (34,4 s, 4K, vertical 9:16)

Film 3D temps réel (three.js) rendu image par image en 4K, calé sur le tempo de **BRODYAGA FUNK**
(129,93 BPM mesurés, drop à 10,40 s dans la vidéo, 52 temps après le drop).

| Temps | Scène |
|---|---|
| 0 – 6,9 s | Espace : la Terre de nuit, lever de soleil, logo BURTOS en 3D, « Burtos vous accompagne toutes les nuits de 20h à 5h » |
| 4,9 – 7,4 s | Chute depuis l'espace jusqu'à Orléans, traversée des nuages |
| 7,4 – 12,3 s | Orléans en 3D (vrais bâtiments, rues et Loire — IGN BD TOPO), tour de burgers place du Martroi, **explosion au ralenti sur le drop** : la caméra suit le Big States qui jaillit de la tour, puis plonge dedans |
| 12,3 – 17,8 s | Interface : carrousel de la carte, sélection du tacos Steak Tenders puis du burger Le Spicy, panier, « Commander » |
| 17,8 – 23,4 s | Smartphone 3D : il arrive de dos (gravure laser « C’est pas de l’IA hehehe »), se retourne ; écran au style iMessage (mode sombre) : conversation client, partage de position (place du Martroi, lieu public) |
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
node outils/rendu.js v                        # rendu 4K vertical image par image (h = 16:9 ; reprend où il s'est arrêté)
./outils/livrables.sh v                       # vidéos finales 4K et 1080p (BRODYAGA FUNK + voix off) -> rendus/
```
Aperçu en direct dans un navigateur : servir le dossier (ex. `npx http-server`) et ouvrir `index.html?play=1`.
Formats livrés : vertical 9:16 (`node outils/rendu.js v` puis `./outils/livrables.sh v`) et 16:9 (`h`).

Préparation des données (déjà faite, résultats dans `assets/`) :
`outils/telecharger_ign.py` (IGN), `outils/preparer_geo.py` (ville 3D, carte, lumières de nuit),
`outils/detourer.py` + `outils/nettoyer_tacos.py` (détourage des produits).

## Versions courtes
`config/versions.json` décrit des montages de passages de la pub, coupés sur les temps (sauts de mesures
entières : la musique remontée aux mêmes instants reste dans le rythme). Version actuelle : **`snapchat-15s`**
(15 s, 450 images) — chute sur Orléans, tour et explosion (Big States), téléphone (gravure, message),
« jusqu'à 30 km », logo et contacts ; titres et contacts remontés hors des zones masquées par Snapchat
(`zone: "snap"`), voix off réduite à quatre phrases.
```
VERSION=snapchat-15s node outils/rendu.js v      # images 4K de la version (ECHELLE=0.5 MSAA=0 pour l'aperçu)
python3 outils/audio.py snapchat-15s             # son de la version (musique remontée + voix off)
./outils/livrables.sh v snapchat-15s             # rendus/BURTOS-3D-vertical-9x16-snapchat-15s-1080p.mp4 et -4K.mp4
```

## Son
- **Musique** : BRODYAGA FUNK (Eternxlkz), fichier fourni par le client pour un usage personnel, lu dans
  `donnees/musique/brodyaga-funk.mp3` (non versionné). Extrait à partir de 9,568 s : le drop du morceau (19,968 s)
  tombe sur l'explosion (10,40 s). Fin : le filtre se referme sur les deux derniers temps.
- **Voix off** : l'enregistrement fourni (`assets/voix-off/voix-off.mp3`), découpé en 6 morceaux calés sur les scènes
  (tableau `VOIX` en haut de `outils/audio.py` : début, fin dans l'enregistrement, position dans la vidéo).
- **Mixage** (`rendus/audio/burtos-3d-mix-brodyaga.wav`) : uniquement la musique et la voix, sans bruitage ajouté.
  Après le drop, la musique est au niveau de la voix ; elle ne baisse que de 2,5 dB quand la voix parle, et l'on creuse
  6 dB dans la bande de la voix (0,9 - 4 kHz) pour qu'elle reste compréhensible. L'intro du morceau, très douce, est remontée de 6 dB.
- `outils/audio.py` sait aussi produire une musique originale et des bruitages (`burtos-3d-mix.wav`), non utilisés dans la version finale.

## Effets synchronisés sur la musique (`config/contenu.js`)
- `accents` : sur chaque coup fort du morceau, coup de zoom, secousse, aberration chromatique et éclat de lumière.
- `pulsations` : petite pulsation sur chaque temps.
- `ralentis` : ralentis rythmiques (« speed ramp ») — l'image ralentit juste après chaque temps puis accélère pour
  retomber pile sur le suivant, avec un flou de vitesse pendant les accélérations.
- Scènes : explosion de la tour au ralenti sur le drop ; carte au ralenti et désaturée pendant la coupure de la
  basse (temps 29 à 31,5), puis « JUSQU'À » / « 30 » / « KM » sur les trois coups qui suivent ; logo final sur le coup du temps 41.

## Crédits
- Terre (nuit, nuages) : Solar System Scope, CC BY 4.0 · Terre (jour) : NASA Blue Marble
- Bâtiments, routes, Loire, communes : IGN BD TOPO / Admin Express, Licence Ouverte Etalab 2.0
- three.js (MIT) · polices Montserrat, Rajdhani et Inter (SIL OFL) · détourage : BiRefNet (MIT)
