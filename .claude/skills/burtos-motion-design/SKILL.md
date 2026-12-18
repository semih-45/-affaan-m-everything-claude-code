---
name: burtos-motion-design
description: Produit et modifie les vidéos publicitaires en motion design 3D de BURTOS (livraison de nuit de tacos et burgers à Orléans, 20h–5h) avec le projet burtos-3d — scènes three.js calées sur le tempo et le drop de la musique, ralentis, caméra qui suit les burgers, écran de téléphone, rendu 4K vertical 9:16 et 1080p, voix off, contrôle image par image, encodage et livraison. À utiliser dès que l'utilisateur parle d'une vidéo, pub, clip, motion design, animation, réel, story ou montage pour BURTOS ou ses produits (burgers, tacos, logo, menu, carte de livraison), envoie une capture d'écran de la vidéo pour demander un changement, veut modifier une scène, un texte, un burger, la caméra, la musique, un effet ou le rythme, ou veut une nouvelle vidéo dans le même style — même s'il ne dit pas « motion design ».
---

# Vidéos motion design BURTOS

Une pub BURTOS est un film 3D calculé image par image : chaque image est une fonction pure du temps,
rendue en 4K dans Chromium sans écran (three.js + Playwright), puis encodée avec la musique et la voix off.
Le projet de référence est `burtos-3d/` dans ce dépôt : une pub de 34,4 s en 6 scènes, déjà validée par
l'utilisateur. Repartez de lui — changez le contenu et les scènes plutôt que de tout réécrire : c'est ce qui
permet de livrer vite une vidéo propre, sans perdre ce qui a déjà été réglé.

## Parler avec l'utilisateur

- Français, vouvoiement, phrases courtes et concrètes : il suit souvent depuis son iPhone.
- Parlez en secondes de la vidéo (« vers 0:12 »), comme dans son lecteur. Quand il envoie une capture de la
  vidéo, le temps affiché donne le moment : image = temps × 30, puis la scène (`scripts/plages.py`).
- Montrez avant de rendre en 4K : les aperçus et planches sont rapides, le 4K est lent (≈ 8 images/min).
  Envoyez une planche ou un court extrait (SendUserFile) pendant que le rendu tourne.
- Texte qu'il dicte pour l'écran (gravure, slogan, message) : reprenez-le mot pour mot, rires et
  onomatopées compris (« hehehe » fait partie de la blague). En cas de doute, incluez-le et dites-le.
- Musique : utilisez celle qu'il fournit. Pas de morale sur les droits, pas de version avec une autre
  musique s'il ne la demande pas.
- Capture d'une app (iMessage, Snapchat…) comme modèle : reproduisez le style, jamais le contenu privé
  de sa capture (noms de contacts, messages personnels).
- Format livré : vertical 9:16 (2160×3840 et 1080×1920). Le 16:9 (`h`) seulement s'il le demande.

## Sans le projet sous la main

Si `burtos-3d/` n'est pas là (conversation claude.ai, autre dépôt), aidez à préparer ce qui ne demande
pas de rendu : brief, découpage des scènes calé sur la musique, textes à l'écran, texte de la voix off.
Pour fabriquer la vidéo, proposez une session Claude Code sur le dépôt
`semih-45/-affaan-m-everything-claude-code` (dossier `burtos-3d`).

## Démarrer une session

1. `cd burtos-3d && npm install` (three.js) et `pip install scipy` (mixage, détection des taches).
   Playwright et Chromium sont déjà installés dans l'environnement cloud : `require('playwright')` marche,
   ne les réinstallez pas.
2. Ce qui n'est pas dans git et disparaît à chaque nouvelle machine : `donnees/` (dont la musique
   `donnees/musique/brodyaga-funk.mp3`) et `rendus/` (images, mixage, vidéos).
   - Musique absente → demandez-lui le fichier (bouton + puis Fichiers) avant de mixer.
   - Mixage : `python3 outils/audio.py` → `rendus/audio/burtos-3d-mix-brodyaga.wav`.
   - Images absentes → tout recalculer (4K + aperçu) prend 2 à 3 heures : prévenez-le avant.

## Le temps musical : la base du montage

Tout est calé sur la grille de la musique (`config/contenu.js` → `musique`, `dureeTemps`) :
B = 60 / bpm, D = instant du drop, **tb(k) = D + k·B** (k = numéro de temps, 0 = drop, négatif avant).
La durée vaut tb(dureeTemps), à 30 images/s (image f à t = f/30).

- Scènes, apparitions et effets se placent sur des temps : `tb(18)`, `tb(21.5)`…
- Les ralentis (`ralentis`) déforment le temps à l'intérieur de chaque temps mais retombent pile sur
  chacun : sur tout tb(k), temps de la vidéo = temps de la scène.
- `accents`, `pulsations`, `attenuation` : coups de zoom, secousses, aberration chromatique sur les coups
  forts ; atténués sur les écrans à lire (menu, téléphone).
- Nouvelle musique : mesurez le tempo et l'instant du drop, réglez `musique` (bpm, drop,
  debutDansLeMorceau) et les tableaux de `outils/audio.py`, puis vérifiez à l'oreille sur un extrait.
  Détails dans `references/projet.md`.

## Déroulé d'une modification

1. **Situer** : temps → image → scène (`python3 <skill>/scripts/plages.py 11.85`, ou sans argument
   pour le tableau des scènes).
2. **Modifier** : textes, produits, minutage → `config/contenu.js` ; mise en scène →
   `src/scenes/<scène>.js` ; effets et post-traitement → `src/moteur.js`.
3. **Aperçu** : `node outils/apercu.js v x0.5 11.3 11.65 12.0` → `rendus/apercu/v-<t>.jpg`,
   puis `python3 <skill>/scripts/planche.py planche.jpg apercu v` et regardez la planche.
   `x1` (1080×1920) pour juger un texte fin.
4. **Lister les images touchées** : toutes celles où quelque chose change, y compris loin du point
   modifié (réordonner la tour change toute la tour, décaler un message décale la suite). Vérifiez les
   bornes en comparant un aperçu neuf à l'ancienne image x0.5 (`references/lecons.md`).
5. **Rendu ciblé, en arrière-plan** : `<skill>/scripts/chaine.sh v "230-367 534-620" "raison"` supprime
   ces images (4K et aperçu) puis rend les manquantes, contrôle et encode. `rendu.js` ne recalcule
   que les images absentes.
6. **Contrôler et livrer** (ci-dessous), puis commit + push du code (les rendus ne sont pas versionnés).

`<skill>` = le dossier de cette skill (dans le dépôt : `.claude/skills/burtos-motion-design`). Ses scripts
trouvent seuls le projet (dossier courant ou `burtos-3d/` à la racine du dépôt ; sinon `--projet`).

## Versions courtes (Snapchat, story, 6 s…)

Une version courte est un montage de passages de la pub, sans toucher aux scènes : elle se décrit dans
`config/versions.json` (exemple : `snapchat-15s`, 15 s pour Snapchat).
- `passages` : `[début, fin]` dans la pub, en secondes ou en temps musicaux (`"k4"` = tb(4)). Coupez sur les
  temps et sautez un nombre entier de mesures (multiples de 4 temps) : la musique, remontée aux mêmes
  coupes, reste dans le rythme et chaque passage garde ses effets synchronisés.
- `zone: "snap"` : textes et contacts remontés hors des bandes masquées par Snapchat (≈ 150 px en haut,
  340 px en bas en 1080×1920). Vérifiez avec une planche où ces bandes sont dessinées.
- `voix` : morceaux de l'enregistrement (début, fin, position dans la version, texte). Pour couper entre
  deux mots, prenez les temps des mots avec Whisper (`references/lecons.md`).
- Commandes : aperçu `VERSION=<nom> ECHELLE=0.5 MSAA=0 node outils/rendu.js v` ; son
  `python3 outils/audio.py <nom>` ; 4K, contrôles et encodage `VERSION=<nom> <skill>/scripts/chaine.sh v - "raison"` ;
  correspondance temps de la version → pub `python3 <skill>/scripts/plages.py --version <nom> 0:07`.
- Fichiers : `rendus/images-v-<nom>/`, `rendus/audio/burtos-3d-mix-brodyaga-<nom>.wav`,
  `rendus/BURTOS-3D-vertical-9x16-<nom>-1080p.mp4` (et `-4K.mp4`).

## Contrôler avant de livrer

- Nombre d'images = arrondi supérieur de durée × 30 (1033 pour 34,4 s), en 4K et en aperçu x0.5.
- `python3 outils/detecter_taches.py v` → « 0 images suspectes » (compare 4K et x0.5 : les deux
  doivent être à jour, d'où le rendu x0.5 dans la chaîne).
- `python3 <skill>/scripts/verifier_jpeg.py v` → aucun JPEG tronqué (surtout après un arrêt).
- ffprobe : 2160×3840 et 1080×1920, durée attendue, audio présent.
- Planche tirée de la vidéo finale aux moments modifiés :
  `python3 <skill>/scripts/planche.py fin.jpg video rendus/BURTOS-3D-vertical-9x16-1080p.mp4 10.95 11.3`.
- Livrez `rendus/BURTOS-3D-vertical-9x16-1080p.mp4` (pour le téléphone) et `…-4K.mp4` avec
  SendUserFile, en résumant ce qui a changé et ce qui a été vérifié.

## Règles de mise en scène apprises sur la première pub

- **Vertical 9:16** : gardez le sujet dans le cadre. Un plan large qui marche en 16:9 sort souvent du
  cadre en vertical : vérifiez chaque plan en `v`.
- **Ralenti / bullet time** : la caméra suit un sujet (un burger) et tourne autour de lui, la ville et les
  étincelles défilant derrière. Jamais un cadre figé au centre d'une explosion où l'on ne voit que des
  étincelles « dans le vide ». Pas de recadrage sec (`coupes`) pendant un ralenti : il casse l'effet.
- **Burger héros** : le 3e de `tour` dans `config/contenu.js` (actuellement le Big States). La caméra le
  suit puis plonge dedans ; pour changer de héros, réordonnez `tour` plutôt que de toucher la caméra.
- **Texte à lire** (gravure, légende, message) : au moins ~0,5 s face caméra, hors flash, capitales d'au
  moins ~30 px en 1080p. Pour gagner du temps, décalez la suite d'un temps plutôt que d'accélérer.
- **Écrans et interfaces dans la 3D** : l'étalonnage écrase les gris sombres (≤ 40 → noir) et tire le
  bleu vers le cyan. Pré-compensez les couleurs (table dans `references/lecons.md`) et jugez dans le
  rendu 3D, pas sur la texture à plat.
- **Lumières de présentation** (reflet qui glisse sur un objet) : éteignez-les avant que l'écran du
  téléphone ne passe face caméra, sinon il se délave.
- **Changer un minutage sans casser le reste** : ce qui a été validé ne doit pas bouger. Comparez le
  cadrage aux anciennes images aux moments clés (envoi d'un message, logo final).
- **Typographie française** : apostrophe ’, espace fine insécable (`\u202F`) avant ! ? ; :.
- **Retirer un élément** (ex. éclairs autour du logo) : supprimez l'objet et toutes ses animations dans
  chaque scène qui l'utilise, gardez le reste (halo, onde de choc), puis rendez les images concernées.

## Pièges du rendu

- Le 4K est long : lancez la chaîne en arrière-plan (Bash `run_in_background`) et attendez sa
  notification de fin ; `sleep` est bloqué au premier plan.
- `rendu.js` charge le code au démarrage : une modification faite pendant un rendu n'y entre pas.
  Arrêtez (`pkill -f chaine.sh; pkill -f outils/rendu.js; pkill -f chrome-headless-shell`), vérifiez les
  JPEG, puis relancez sans re-supprimer les images déjà refaites (`chaine.sh v - "reprise"`).
- Les noms d'aperçus sont complétés à 6 caractères (`v-018.25.jpg`, `v-0010.0.jpg`) : utilisez un glob.
- Une vidéo encodée alors que des images manquent est tronquée (ffmpeg s'arrête au premier trou) :
  n'encodez qu'avec toutes les images.

## Travailler à plusieurs agents (Claude Code)

Quatre agents spécialisés sont définis dans `.claude/agents/` ; chacun charge cette skill.

| Agent | Rôle |
|---|---|
| `burtos-realisateur` | plan calé sur la musique : scènes, caméra, textes, voix off, images à refaire (ne code pas) |
| `burtos-scene-3d` | réalise une scène et la vérifie en aperçu ; un par scène, en parallèle |
| `burtos-son-rythme` | musique (tempo, drop), grille, accents, ralentis, voix off, mixage |
| `burtos-verificateur` | contrôle qualité indépendant des aperçus et de la vidéo finale (ne modifie rien) |

Quand l'utilisateur demande plusieurs agents, ou pour une nouvelle vidéo :
1. `burtos-realisateur` fait le plan ; montrez-le à l'utilisateur s'il change beaucoup de choses.
2. En parallèle : un `burtos-scene-3d` par scène (fichiers différents) et `burtos-son-rythme` si la musique
   ou la voix change. Donnez à chacun sa partie du plan, sa scène et ce qui a déjà été validé.
3. L'agent principal rassemble, vérifie la cohérence (moteur, config partagée), lance la seule chaîne de
   rendu 4K (`chaine.sh` : une seule à la fois, la machine est partagée), puis commit et push.
4. `burtos-verificateur` relit les aperçus, puis la vidéo finale avant la livraison ; corrigez ce qu'il trouve.

Pour une petite retouche (un texte, un burger), faites-la directement : lancer des agents coûte plus cher
que la retouche. Si vous êtes l'un de ces agents, faites seulement votre partie et suivez votre consigne.

## Fichiers de référence

- `references/projet.md` — arborescence, scènes, clés de `config/contenu.js`, API du moteur, commandes,
  audio et voix off, temps de rendu. À lire avant de modifier le code.
- `references/lecons.md` — table d'étalonnage des écrans, recettes (caméra qui suit, gravure laser,
  écran iMessage, vérification des bornes), historique des demandes de l'utilisateur.
- `references/marque.md` — identité BURTOS : produits, couleurs, polices, logo, coordonnées, ton, voix off.

## Scripts (`scripts/`)

- `plages.py` — temps ↔ images ↔ temps musicaux ↔ scènes (lit le projet).
- `planche.py` — planche contact d'aperçus, d'images rendues ou d'instants d'une vidéo.
- `chaine.sh` — supprime des plages d'images, rend (4K + aperçu), détecte les taches, encode.
- `verifier_jpeg.py` — repère (et peut supprimer) les JPEG tronqués.
