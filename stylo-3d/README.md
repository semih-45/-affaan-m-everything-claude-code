# Vendez-moi ce stylo — motion design 3D (35 s, vertical 9:16, 1080×1920, 30 i/s)

Film 3D en pâte à modeler (three.js), rendu image par image dans Chromium sans écran, puis encodé avec un
habillage sonore original. Personnages aux proportions humaines, studio crème, cartes d'interface blanches,
sous-titres mot par mot (mot actif en vert menthe `#3EE6B0`).

| Temps | Scène |
|---|---|
| 0 – 4 s | Accroche : stylo doré qui tourne sur un piédestal — « VENDEZ-MOI CE STYLO. » |
| 4 – 11 s | Séminaire : le stylo vole jusqu'au vendeur ; bulles « C’EST UN SUPER STYLO », « POUR LES PROFESSIONNELS », « ENCRE HAUT DE GAMME » qui grisent et éclatent ; visage déçu, goutte de sueur |
| 11 – 19 s | Diner rétro : l'ami en blouson bleu prend le stylo, le met dans sa poche, pose une serviette — « ÉCRIS-MOI TON NOM SUR CETTE SERVIETTE. » ; le vendeur fouille ses poches : pas de stylo |
| 19 – 26 s | Sablier qui pulse, carte « INTÉRÊT DU CLIENT » avec courbe montante, « BESOIN ↑ » « URGENCE ↑ », « L’URGENCE » écrit en grand |
| 26 – 32 s | Typographie : « ON NE VEND PAS UN STYLO. » puis « ON CRÉE LE BESOIN. » |
| 32 – 35 s | Final : tous les personnages surgissent en bas, emplacement « VOTRE LOGO » au centre |

## Modifier
- Textes, sous-titres, bulles et minutage : `config/contenu.js`.
- Personnages (visage, coiffures, tenues, poses) : `src/personnage.js` ; distribution : `src/decors.js` (`DISTRIB`).
- Décors : `src/decors.js` ; objets (stylo, bulles, sablier) : `src/objets.js`.
- Caméra et mise en scène : `src/film.js` (tableau `CAM` et une fonction par scène).
- Interface (sous-titres, carte, typographie, logo) : `src/ui.js` et `src/style.css`.
- Son : `outils/audio.py` (musique et bruitages synthétisés, liste des instants en clair).

## Commandes
```
npm install                                  # three.js (Playwright et Chromium sont déjà installés)
node outils/apercu.js x0.5 2 7.9 15.6        # aperçus -> rendus/apercu/
python3 outils/planche.py planche.jpg rendus/apercu/*.jpg
node outils/rendu.js 0 35 4                  # 1050 images PNG -> rendus/images/ (reprend où il s'est arrêté)
./outils/encoder.sh                          # son + vidéos -> rendus/Vendez-moi-ce-stylo-9x16-1080p(.mp4 | -sans-son.mp4)
```
Aperçu en direct : servir le dossier (`npx http-server`) et ouvrir `index.html?play=1`.

## Crédits
three.js (MIT) · police Montserrat (SIL OFL) · musique et bruitages : synthèse originale (`outils/audio.py`).
