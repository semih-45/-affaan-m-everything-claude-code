# Le projet burtos-3d

## Sommaire
1. Arborescence
2. Scènes et minutage
3. `config/contenu.js`
4. Le moteur (`src/moteur.js`) et le contrat d'une scène
5. Commandes
6. Son : musique, voix off, mixage
7. Temps de rendu et ressources

## 1. Arborescence

```
burtos-3d/
├── index.html, src/style.css      page rendue (polices @font-face : Mont = Montserrat, Raj = Rajdhani, Inter)
├── src/principal.js               assemble les scènes, expose window.renderAt(t), DUREE, SCENES, READY
├── src/moteur.js                  rendu WebGL, post-traitement, temps musical, ralentis, effets musique, utilitaires
├── src/scenes/                    espace.js (intro + final), ville.js, interface.js, telephone.js, carte.js
├── config/contenu.js              TOUT le contenu modifiable (textes, produits, conversation, carte, minutage)
├── assets/                        produits/ (PNG détourés, nom = id), logo/, polices/, geo/ (IGN), terre/, voix-off/
├── outils/                        apercu.js, rendu.js, serveur.js, livrables.sh, encoder.sh, audio.py,
│                                  detecter_taches.py, planche.py, detourer.py, nettoyer_tacos.py, preparer_geo.py…
├── donnees/   (non versionné)     musique/brodyaga-funk.mp3, données IGN brutes
└── rendus/    (non versionné)     images-v/ (4K), images-v-x0.5/ (aperçu), apercu/, audio/, vidéos finales
```

`burtos-pub/` (à la racine du dépôt) est une première version plus ancienne, en 2D/CSS : ne pas s'en servir
pour les nouvelles vidéos.

## 2. Scènes et minutage

Valeurs actuelles (BRODYAGA FUNK : 129,933 BPM, drop à 10,40 s, 52 temps après le drop) :

| Scène (`id`) | Début | Fin | Images (v, 30 i/s) | Contenu |
|---|---|---|---|---|
| intro (espace.js) | 0 | 6,9 s | 0–206 | Terre de nuit, lever de soleil, logo 3D, phrases d'intro ; chute vers Orléans dès 4,85 s |
| ville | 6,9 s | tb(4) = 12,25 s | 207–367 | Orléans 3D (IGN), tour de burgers place du Martroi, explosion au ralenti sur le drop, caméra qui suit le burger héros |
| interface | tb(4) | tb(16) = 17,79 s | 368–533 | carrousel du menu, sélection, panier, « Commander » |
| telephone | tb(16) | tb(28) = 23,33 s | 534–699 | téléphone qui arrive de dos (gravure), se retourne, conversation iMessage, position partagée, plongée dans la carte |
| carte | tb(28) | tb(40) = 28,87 s | 700–866 | carte d'Orléans, rayon de 30 km, communes, minimum de commande (ralenti et désaturé pendant la coupure de la basse) |
| final (espace.js) | tb(40) | tb(52) = 34,41 s | 867–1032 | remontée dans l'espace, logo sur le temps 41, horaires, téléphone, Snapchat |

`python3 <skill>/scripts/plages.py` recalcule ce tableau depuis le code (à préférer si le minutage change).
Une image f est à t = f/30 ; une scène couvre les images f telles que t0 ≤ f/30 < t1.
La scène est choisie sur le temps de scène (après ralentis), égal au temps vidéo sur chaque temps musical.

## 3. `config/contenu.js` (objet `window.BURTOS3D`)

| Clé | Rôle |
|---|---|
| `musique { bpm, drop, debutDansLeMorceau }` | grille musicale ; `debutDansLeMorceau` = instant du morceau qui tombe à 0 s |
| `dureeTemps` | la vidéo s'arrête ce nombre de temps après le drop |
| `accents [[temps, force]]` | coups forts : zoom, rotation, secousse (force ≥ 0,7), aberration chromatique, lueur |
| `pulsations { debut, fin, sauf, force }` | petite pulsation sur chaque temps |
| `ralentis [[k0, k1, vitesse, 'doux'?]]` | « speed ramp » : ralenti juste après chaque temps, accélération jusqu'au suivant |
| `attenuation [[k0, k1, mouvements, couleur]]` | coefficient des accents dans une plage (0 = aucun mouvement de caméra sur les écrans à lire) |
| `coupes [[k0, k1, [[échelle, dx, dy]…]]]` | recadrages secs sur les temps (vide : incompatibles avec un ralenti suivi) |
| `marque`, `intro`, `final` | logo, phrases (`|` = retour à la ligne, `*mot*` = mot en jaune) |
| `tour` | burgers de la tour, de bas en haut ; le 3e est le héros suivi par la caméra |
| `produits`, `selection`, `details`, `interface`, `devise` | menu de l'interface (ordre du carrousel, prix, compositions) |
| `contact`, `conversation` | écran iMessage (nom, heure, messages ; `position` = position partagée) |
| `carte` | titres, communes proches et lointaines, position des étiquettes (h et v), rayon, minimum |
| `coordonnees` | téléphone et Snapchat de l'écran final |

Les versions courtes sont dans `config/versions.json` (lu par `outils/rendu.js` et `outils/audio.py`) :
`passages` (secondes ou `"kN"`), `zone` (`"snap"` → paramètre d'URL `zone=snap`, `M.ZONE_SURE` dans les scènes),
`voix` ([début, fin dans l'enregistrement, position dans la version, texte]).

## 4. Le moteur et le contrat d'une scène

Import : `import * as M from '../moteur.js'; const { THREE, V, F, p, mix, E, clamp, CFG, tb } = M;`

- `V` vrai en vertical ; `F(h, v)` choisit une valeur selon le format (cadrages, tailles, focales).
- `p(t, a, b)` progression bornée 0→1 ; `mix(a, b, k)` ; `E.in2/out3/io3/back/expo…` courbes d'animation ;
  `M.impulsion(t, t0, k)` décroissance exponentielle ; `M.ralenti(t, [[t, vitesse]…])` temps intégré à
  vitesse variable (orbites au ralenti) ; `M.rng(graine)` aléatoire déterministe.
- `M.tex(url)`, `M.texHalo()` textures ; `M.h`, `M.css`, `M.ligne`, `M.lettresMontent`, `M.motsClaquent`
  pour les textes HTML superposés (calque `dom` de la scène).
- Une scène est `{ id, t0, t1, scene, camera, dom, init, update }`. `init()` (async) construit tout une fois ;
  `update(t)` pose tout en fonction de t (aucun état qui dépend de l'image précédente : les images sont
  rendues dans le désordre par plusieurs navigateurs) et renvoie les effets de l'image :
  `{ bloom, rayon, seuil, flash, flashCol, zoom, zx, zy, ca, expo, sat, vign, grain, noir, contraste, teinte }`.
- Un objet transparent d'opacité nulle n'est pas dessiné (gain de temps) ; `userData.toujours` force
  l'affichage, `userData.cache` le masque.
- Paramètres d'URL utiles : `format=v|h`, `t=…`, `play=1` (lecture en boucle), `sanseffets=1`, `diag=1`.

## 5. Commandes (depuis `burtos-3d/`)

```
npm install                                         # three.js (node_modules non versionné)
node outils/apercu.js v x0.5 10.6 11.3 12.0          # aperçus 540×960 -> rendus/apercu/v-<t>.jpg (x1 = 1080×1920, x2 = 4K)
node outils/rendu.js v [début] [fin] [travailleurs]  # 4K -> rendus/images-v/NNNNN.jpg, ne refait que les images absentes
ECHELLE=0.5 MSAA=0 node outils/rendu.js v            # même chose en aperçu -> rendus/images-v-x0.5/
python3 outils/detecter_taches.py v                  # taches de halo : compare 4K et x0.5 -> « N images suspectes »
python3 outils/audio.py                              # mixage -> rendus/audio/burtos-3d-mix-brodyaga.wav
./outils/livrables.sh v                              # rendus/BURTOS-3D-vertical-9x16-4K.mp4 et -1080p.mp4

# versions courtes (config/versions.json : passages, zone sûre, voix off)
VERSION=snapchat-15s node outils/rendu.js v          # -> rendus/images-v-snapchat-15s/ (debut/fin = temps de la version)
python3 outils/audio.py snapchat-15s                 # -> rendus/audio/burtos-3d-mix-brodyaga-snapchat-15s.wav
./outils/livrables.sh v snapchat-15s                 # -> rendus/BURTOS-3D-vertical-9x16-snapchat-15s-4K.mp4 et -1080p.mp4
python3 outils/detecter_taches.py v-snapchat-15s     # compare rendus/images-v-snapchat-15s/ et …-x0.5/
EXTRA="zone=snap" node outils/apercu.js v x0.5 33.5  # aperçu (temps de la pub) avec la mise en page « zone sûre »
```

`rendu.js` répartit les images entre 3 navigateurs (image f pour le travailleur f mod 3) et écrit sa
progression dans la sortie (`v : 25/166 — 219 s — reste ~21 min`). La chaîne de `scripts/chaine.sh` la
redirige dans `rendus/rendu-v.log`.

Extrait court avec le son, pour faire valider un mouvement : rendre les aperçus x0.5 d'une plage d'images
dans un dossier, puis
`ffmpeg -framerate 30 -start_number <f0> -i dossier/%05d.jpg -ss <f0/30> -i rendus/audio/burtos-3d-mix-brodyaga.wav -map 0:v -map 1:a -shortest -pix_fmt yuv420p extrait.mp4`.

## 6. Son

- Musique : BRODYAGA FUNK (Eternxlkz), fournie par l'utilisateur pour un usage personnel, lue dans
  `donnees/musique/brodyaga-funk.mp3` (non versionné). L'extrait commence à 9,568 s du morceau pour que
  le drop du morceau (19,968 s) tombe sur l'explosion (10,40 s). Le filtre se referme sur les deux derniers temps.
- Voix off : l'enregistrement de l'utilisateur, `assets/voix-off/voix-off.mp3`, découpé en 6 morceaux par le
  tableau `VOIX` en haut de `outils/audio.py` : (début, fin dans l'enregistrement, position dans la vidéo).
  Pas de synchronisation à l'image près : un message peut bouger d'un temps sans retoucher la voix.
- Mixage : seulement musique + voix. Après le drop, musique au niveau de la voix, baissée de 2,5 dB quand la
  voix parle, creusée de 6 dB entre 0,9 et 4 kHz ; intro du morceau remontée de 6 dB.
- `audio.py` sait aussi synthétiser une musique originale et des bruitages (non utilisés) ; `livrables.sh`
  ne produit la version « musique libre » que si `AUSSI_MUSIQUE_LIBRE=1`.
- Nouvelle musique : mesurer le tempo sur les attaques (le tempo annoncé peut être faux : 129,2 annoncé,
  129,933 mesuré), repérer le drop, mettre à jour `musique` dans `config/contenu.js` ET les constantes
  `BPM`, `D`, `OFF_MORCEAU` de `outils/audio.py`, puis réécouter un extrait avec l'image.

## 7. Temps de rendu et ressources

- Rendu logiciel (SwiftShader) : en 4K avec 3 travailleurs, environ 7 à 11 images/min selon la scène
  (ville et explosion plus lentes) ; l'aperçu x0.5 est 3 à 4 fois plus rapide.
- Ordres de grandeur : une scène (~160 images) ≈ 20 min en 4K ; la vidéo entière (1033 images) ≈ 2 à 3 h
  avec l'aperçu, la détection et l'encodage (~6 min pour les deux vidéos).
- Disque : les images 4K prennent beaucoup de place. En cas de « no space left », supprimer d'anciens
  aperçus, extraits ou vidéos intermédiaires, jamais des images 4K encore utiles.
