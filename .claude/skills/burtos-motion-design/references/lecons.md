# Leçons et recettes de la première pub

## Sommaire
1. Étalonnage des écrans dans la 3D
2. Caméra qui suit un burger au ralenti
3. Gravure laser au dos du téléphone
4. Écran iMessage
5. Vérifier les bornes d'une modification
6. Arrêter et reprendre un rendu
7. Version Snapchat de 15 s
8. Ce que l'utilisateur a demandé, et pourquoi

## 1. Étalonnage des écrans dans la 3D

L'écran du téléphone est une texture canvas posée sur un `MeshBasicMaterial` (couleur × 1,32,
`toneMapped: false`), puis toute l'image passe par l'étalonnage final (ACES, contraste, saturation,
vignette). Résultat : les gris sombres disparaissent et le bleu tire vers le cyan. Mesuré sur une mire
(valeur dans la texture → valeur dans l'image finale) :

| entrée | 42 | 44 | 46 | 48 | 50 | 52 | 54 | 56 | 58 | 62 | 66 | 70 | 80 | 90 | 100 | 110 | 120 | 140 | 160 | 200 | 240 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sortie | 4 | 14 | 21 | 27 | 33 | 37 | 43 | 48 | 52 | 60 | 69 | 77 | 99 | 119 | 137 | 152 | 164 | 185 | 204 | 224 | 244 |

- En dessous de ~40, tout devient noir : une bulle grise iOS (28,28,30) serait invisible.
- Bleu : (70,110,255) ressort (70,148,243) → baisser le vert du bleu pour retrouver le bleu iMessage.
- Palette compensée utilisée (telephone.js) : bulles grises `rgb(53,53,54)`, texte gris `rgb(104,104,108)`,
  texte d'aide `rgb(82,82,83)`, champ `rgb(50,50,51)`, bleu `rgb(72,108,255)` (dégradé 76,113,255 → 68,105,255) ;
  carte « Plans » sombre : terre `rgb(51,52,55)`, eau `rgb(46,56,72)`, bâtiments `rgb(57,58,62)`.
- Méthode pour un nouvel écran ou une nouvelle scène : dessiner une mire (bandes de gris 30→250 et quelques
  couleurs) dans la texture, rendre une image `x1`, mesurer les pixels, en déduire la compensation, et
  toujours juger dans le rendu 3D (un export à plat de la texture ne montre pas l'écrasement).
- Les éléments très clairs « bavent » avec le bloom (ex. barre d'accueil blanche : alpha 0,7 au lieu de 0,9).

## 2. Caméra qui suit un burger au ralenti (ville.js)

Demande : au drop, la caméra ne doit pas rester figée au centre de l'explosion (« ça focus que les étoiles,
comme si c'était dans le vide ») mais suivre un burger, effet motion design au ralenti.

- `tauExp(t)` : temps de l'explosion, très ralenti juste après le drop (vitesses par paliers avec `M.ralenti`).
- `heros(t)` : position du burger héros (`burgers[2]`, le 3e de `CFG.tour`), qui jaillit de la tour le long
  d'une direction fixe choisie du côté où passe la caméra (`dirHeros`), sur 150 unités.
- `poseCamera`, après le drop : le centre de l'orbite glisse de la tour vers le héros (`suit`, 0,6 s), la caméra
  s'approche à `F(120, 100)` (`approche`), garde l'angle d'orbite de `ralentiOrbite(t)` (la ville et les
  étincelles défilent derrière), puis plonge dedans du temps 3 à la fin de la scène (`plonge`), avant le flash.
- Les autres burgers partent sur les côtés (`F(250, 110)` en vertical, pour rester visibles près du héros).
- `coupes: []` dans la config : les recadrages secs sur les temps cassaient le ralenti.
- Le Big States (plus large que le BURTOS) tient dans le cadre vertical à la distance `F(120, 100)`.

## 3. Gravure laser au dos du téléphone (telephone.js)

- Texte et placement dans la constante `GRAVURE` : texte, hauteur du centre (cm, repère du dos), zone
  gravée (largeur, hauteur), hauteur des capitales (0,36 cm), résolution (240 px/cm). La taille se réduit
  automatiquement si le texte dépasse la zone.
- `gravure()` dessine le texte (Inter 500) dans un petit canvas qui ne couvre que la zone, et en tire
  4 cartes pour le matériau du dos : couleur (verre dépoli plus clair : 118,113,106 sur 36,34,31),
  rugosité (0,92 au lieu de 0,55, canal G), vernis (supprimé dans la gravure, canal R) et relief
  (normales des bords du creux, à partir du masque flouté).
- Astuce : les UV d'une `ShapeGeometry` sont les coordonnées en cm. En `ClampToEdgeWrapping`, avec
  `repeat = (1/largeur, 1/hauteur)` et `offset = (0,5, −(y − hauteur/2)/hauteur)`, la petite texture se pose
  exactement sur la zone et son bord (dos intact) s'étend à tout le dos : pas de calque, pas de z-fighting.
- Lisibilité : au départ, le dos n'était visible que ~0,2 s, à moitié sous le flash d'entrée. Le téléphone
  arrive maintenant de dos presque de face (rotation π·1,12 → π·0,985), se retourne entre tb(17,3) et
  tb(18), et toute la conversation a été décalée d'un temps (`RETOURNE, POSE, ENVOI, ECRIT, REPONSE,
  POSITION`). Le texte se lit ~0,5 s.
- Un léger travelling avant sur le dos est rendu pendant le retournement : une fois posé, le cadrage est
  identique à l'ancien (vérifié en comparant le moment de l'envoi du message).
- `lumDos` : lumière ponctuelle qui suit le téléphone et fait glisser un reflet sur le verre ; elle s'éteint
  quand le retournement atteint 40 %, sinon l'écran se délave en passant face caméra.

## 4. Écran iMessage (telephone.js, `dessiner(t)`)

Reproduit le style iMessage mode sombre (jamais le contenu de la capture de l'utilisateur) : barre d'état,
bouton retour avec badge, avatar (logo) et nom dans une pastille « verre », bouton vidéo, « iMessage /
Aujourd'hui 23:46 », bulles avec la queue iOS (`cheminBulle`), « Distribué » sous le dernier message envoyé,
indicateur « en train d'écrire » (trois points qui pulsent), bulle de position partagée avec un aperçu
façon Plans et une épingle rouge, barre de saisie (bouton +, champ qui passe sur deux lignes pendant la
frappe, bouton bleu d'envoi), barre d'accueil. Canvas de 1320×2825 px, police Inter, typographie française
(`ios()` remplace les apostrophes et ajoute l'espace fine avant ! ? ; :). Les messages apparaissent sur des
temps musicaux avec un petit rebond.

## 5. Vérifier les bornes d'une modification

Comparer un aperçu neuf à l'image x0.5 déjà rendue au même instant :

```python
import numpy as np
from PIL import Image
a = np.asarray(Image.open('rendus/apercu/v-20.6667.jpg').convert('L'), float)   # aperçu neuf (x0.5)
b = np.asarray(Image.open('rendus/images-v-x0.5/00620.jpg').convert('L'), float) # même instant, déjà rendu
print(np.abs(a - b).mean())   # < ~1 : identique (bruit JPEG) -> image inchangée ; nettement plus : à refaire
```

Prendre une image de contrôle sûrement inchangée pour connaître le niveau de bruit (≈ 0,7–0,9).
Penser aux effets indirects : un objet invisible (opacité 0) ne change rien, une lumière éteinte non plus,
mais réordonner des objets, décaler un minutage ou changer la caméra touche toutes les images concernées.

## 6. Arrêter et reprendre un rendu

1. `pkill -f chaine.sh; pkill -f outils/rendu.js; pkill -f chrome-headless-shell`
2. `python3 <skill>/scripts/verifier_jpeg.py v --supprimer` (une image interrompue peut être tronquée).
3. Corriger le code, vérifier par un aperçu.
4. `<skill>/scripts/chaine.sh v - "reprise"` : ne supprime rien, rend seulement ce qui manque.

Ne jamais encoder la vidéo tant qu'il manque des images : ffmpeg s'arrête au premier trou et la vidéo
serait coupée à cet endroit.

## 7. Version Snapchat de 15 s (`snapchat-15s`)

- Passages : chute dans les nuages et tour → explosion et Big States → plongée (6,49 s → tb(4)) ; téléphone :
  gravure, frappe, envoi (tb(16) → tb(21)) ; carte : « LIVRAISON SUR ORLÉANS » puis « JUSQU'À 30 KM » sur les coups
  (tb(29) → tb(33)) ; final : le logo claque sur le temps 41, horaires, contacts (tb(41) → fin). Total 14,99 s,
  450 images. Les sauts (12, 8 et 8 temps) sont des mesures entières ; les flashs jaunes de fin de passage et
  d'entrée de scène font les transitions.
- Son (`audio.py <version>`) : musique traitée comme dans la pub (intro +6 dB, fin filtrée), découpée aux mêmes
  instants que l'image, fondus enchaînés de 10 ms à puissance constante ; voix off de la version, même mixage.
- Voix : « Tacos généreux et burgers gourmands » (finit avant le drop), « quelques messages suffisent »
  (téléphone), « jusqu'à 30 km » (carte), « Burtos, disponible de 20h jusqu'à 5h tous les soirs » (après le logo).
- Temps des mots avec Whisper : `pip install faster-whisper`, modèle `small`, langue `fr`,
  `word_timestamps=True`. Décoder l'audio avec ffmpeg (16 kHz, mono, float32) et passer le tableau numpy :
  la version de PyAV installée refuse l'option `metadata_errors`. Couper dans le silence d'occlusion d'une
  consonne (/k/ de « quelques ») ou dans une pause, avec un fondu de 15 à 40 ms.
- Zone sûre (`?zone=snap`, `M.ZONE_SURE`) : titres de la carte à 230 px du haut (au lieu de 110–120), texte final
  à 43 % de la hauteur et contacts à 66,5 % (au lieu de 50 % et 78,5 %). La pub complète garde sa mise en page.

## 8. Ce que l'utilisateur a demandé, et pourquoi

Première pub (décembre 2026), dans l'ordre :

1. Pub 3D de 30–35 s, 4K, calée sur BRODYAGA FUNK, avec sa voix off ; livrée en **vertical uniquement**.
2. Conversation client « comme iPhone » : style iMessage mode sombre, d'après sa capture (style seulement).
3. Retirer les petits éclairs autour du logo BURTOS (début et fin).
4. Explosion : plus de moment où l'on ne voit que les étincelles ; puis « au lieu que ça reste figé au milieu,
   que ça suive un des burgers » pour l'effet ralenti motion design → caméra qui suit le burger.
5. Le burger suivi devient le Big States (oignons frits en rondelles, bacon de bœuf).
6. Gravure au dos du téléphone : « C’est pas de l’IA hehehe » — il a fallu ajouter le « hehehe » oublié.
7. Une version de 15 s pour Snapchat (voir § 7).

Ce qu'il aime : mouvements fluides et premium, ralentis qui suivent un sujet, rien de « vide » à l'écran,
des clins d'œil. Il vérifie sur son iPhone, en envoyant des captures avec le temps du lecteur ; il veut des
réponses courtes et concrètes, et des aperçus avant la version finale.
