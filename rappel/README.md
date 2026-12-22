# Rappel

Vidéo verticale en motion design, faite avec [Remotion](https://www.remotion.dev) :
1080 × 1920, 43 s, 30 images/s, voix off, aucune musique.

## Utilisation

Il faut Node 22.18 ou plus récent.

```bash
npm install
npm run dev      # aperçu dans le navigateur
npm run rendu    # exporte out/rappel.mp4
npm run sons     # refait les sons de public/ (après un changement de voix)
```

## Tout se règle dans `src/config.ts`

| Pour changer…                         | Modifier                       |
| ------------------------------------- | ------------------------------ |
| un texte à l'écran ou sa taille       | `TEXTES`                       |
| le moment où une phrase est dite      | `VOIX` → `place` (en secondes) |
| la durée d'une scène                  | `SCENES`                       |
| une couleur                           | `COULEURS`                     |
| le volume de la voix ou d'un bruitage | `SONS` → `volume`              |
| la force du vent                      | `SONS` → `vent.force`          |

Les textes, la poussière et la lumière qui sort de la tombe suivent la voix :
quand on déplace une phrase, ils se déplacent avec elle. L'extinction du
projecteur et le noir complet se règlent dans `REPERES`, les départs dans
`PROCHES` ; leurs bruitages suivent tout seuls.

## La voix

`public/voix.mp3` dure 29 s et la vidéo 43 s. Chaque phrase est jouée telle
quelle ; seuls les silences entre les phrases ont été allongés.

Avec une autre voix : remplacer `public/voix.mp3`, relever le début et la fin de
chaque phrase dans `VOIX` (`source` et `mots`), puis lancer `npm run sons`.

## Fichiers

- `src/scenes/` : une scène par fichier
- `src/composants/` : personnage, objets, tombe, poussière, texte, sons…
- `scripts/sons.ts` : bruitages calculés par code, et mise à niveau de la voix
- `public/fonts/` : Montserrat (licence libre OFL)
