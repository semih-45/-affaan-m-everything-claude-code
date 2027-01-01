# BURTOS, le drone : publicité motion design (34,5 s, 4K, vertical 9:16)

Vue de drone en haut d'un building de New York, plongée sur le drop, puis la caméra traverse les 4 burgers et les 4 tacos
des affiches, calée sur « Sem Tempo » (super slowed) : 97,469 BPM, drop à 8,67 s dans la vidéo.

| Temps musical | Dans la vidéo | Scène |
|---|---|---|
| -14 à -4 | 0 à 6,2 s | Décollage du toit, « nouvelle commande : 1 burger, 1 tacos » ; le drone regarde à gauche (burger géant, B-U-R), puis à droite (tacos géant, T-O-S) |
| -4 à 0 | 6,2 à 8,7 s | Il regarde le vide, les lettres tombent, 3-2-1 |
| 0 à 4 | 8,7 à 11,1 s | **Drop** : plongée, chute entre les immeubles, Times Square aux couleurs de BUR-TOS, entrée dans l'écran géant |
| 4 à 20 | 11,1 à 21 s | Le Big States, le Spicy, le Montagnard, le Mac-10 : gros plan, burger éclaté et son nom, la caméra passe à travers vers le suivant |
| 20 à 36 | 21 à 30,8 s | Poulet merguez, Viande hachée poulet curry, Cordon-bleu tenders, Viande tenders : les morceaux jaillissent avec leurs noms |
| 36 à 42 | 30,8 à 34,5 s | Logo, les 8 produits en orbite, horaires, zone, téléphone, Snapchat, site |

## La règle du projet
La nourriture vient **toujours des photos des affiches**, jamais d'aliments modélisés (version refusée par le client).
Chaque photo est découpée en couches (pain, fromage, steak, bacon…), mise en relief, puis filmée par une vraie caméra 3D
avec profondeur de champ et flou de mouvement calculés par pixel.

## Commandes
```
npm install                                            # three.js
node outils/apercu.js x0.5 k4.5 k12 15.2               # images d'essai (kN = temps musical, sinon secondes) -> rendus/apercu/
EXTRA="scenes=tacos" PREFIXE=t- node outils/apercu.js x0.6667 k22.4      # une seule scène
ECHELLE=0.6667 node outils/rendu.js - - 2              # aperçu complet 720 x 1280 (7 à 10 min)
PAS=16 node outils/rendu.js - - 3                      # 4K (environ 30 min sur 4 cœurs) : d'abord une image sur 16 pour tout voir, puis le reste ;
                                                       # ne recalcule que les images absentes
python3 outils/refaire.py rendus/images 22:23.1        # efface une plage (temps musicaux) pour la recalculer
python3 outils/verifier.py                             # avant livraison : images absentes, abîmées ou différentes de l'aperçu
./outils/livrer.sh apercu | 4k | 1080p                 # assemble les images avec la musique (couleurs converties en BT.709) -> rendus/
```
Aperçu en direct : servir le dossier et ouvrir `index.html?play=1`.

La musique n'est pas dans git : mettre le son du morceau fourni dans `donnees/musique/sem-tempo.wav`.

## Où modifier quoi
- `config/contenu.js` : musique, accents, ordre des burgers et des tacos.
- `src/scenes/ouverture.js`, `burgers.js`, `tacos.js`, `final.js` : caméra, titres, légendes et minutage de chaque scène.
- `src/photo3d.js` : photo en relief, flou d'objectif et flou de mouvement ; `src/ville.js` : décor ; `src/hud.js` : affichage du drone.
- `src/moteur.js` : sous-images, lumière diffuse, étalonnage final.

## Comment les photos ont été préparées (résultats dans `assets/`, à ne refaire que pour une nouvelle photo)
`outils/preparation/` contient les scripts utilisés (Python, PyTorch, OpenCV). Dossier de travail : variable `ATELIER`.
1. Agrandissement ×4 des affiches, flèches et textes effacés (`photos/fleches*.py`, `photos/finir_couches.py`).
2. Découpe de chaque ingrédient (`photos/sam*.py`), contours fins (`photos/couches.py`, `photos/tacos_couches.py`).
3. Parties cachées complétées, bords nettoyés (`photos/completer.py`, `photos/finition.py`, `photos/cordon.py`).
4. Relief (`photos/profondeur.py`, `photos/relief.py`) et export (`photos/fabriquer.py`).
5. Ville : photos nettoyées, enseignes BUR-TOS posées sur Times Square, relief (`ville/*.py`) ; avant du drone et bord du toit dans Blender (`ville/drone.py`).

Détails et ordre des scripts : `outils/preparation/LISEZMOI.md`.

## Crédits
- Photos des produits, logo et musique : fournis par BUR-TOS. Vérifier les droits de la musique avant une diffusion payante.
- Photos de New York : domaine public (CC0), collection PD12M / Wikimedia Commons ; liste dans `assets/ville/SOURCES.md`.
- three.js (MIT), polices Montserrat et Rajdhani (SIL OFL).
- Outils de préparation : agrandissement 4xNomos2 (Philip Hofmann, CC BY 4.0), SAM 2, ViTMatte et Depth Anything V2 Small (Apache 2.0),
  LaMa (Apache 2.0), Stable Diffusion 1.5 inpainting (CreativeML OpenRAIL-M) avec LCM-LoRA, Blender (GPL).
