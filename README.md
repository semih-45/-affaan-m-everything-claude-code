# -affaan-m-everything-claude-code

## Vidéos BURTOS avec Claude Code

- `burtos-3d/` — la pub motion design 3D (34,4 s, 4K vertical) et ses outils de rendu : voir `burtos-3d/README.md`.
- `burtos-drone/` — la pub « drone à New York » (34,5 s, 4K vertical) : la caméra plonge d'un building et traverse les
  vraies photos des burgers et des tacos, sur « Sem Tempo » : voir `burtos-drone/README.md`.
- `burtos-pub/` — première version, plus ancienne (2D).
- `.claude/skills/burtos-motion-design/` — la skill : méthode pour faire et modifier les vidéos BURTOS
  (temps musical, aperçus, rendu ciblé, contrôles, identité de la marque). Elle se charge seule dès qu'on
  parle d'une vidéo BURTOS.
- `.claude/agents/` — les agents spécialisés, qui chargent la skill :

| Agent | Rôle |
|---|---|
| `burtos-realisateur` | transforme une demande en plan calé sur la musique (ne code pas) |
| `burtos-scene-3d` | réalise une scène et la vérifie en aperçu ; plusieurs en parallèle, une scène chacun |
| `burtos-son-rythme` | musique, grille musicale, voix off, mixage |
| `burtos-verificateur` | contrôle qualité avant livraison (ne modifie rien) |

Exemples de demandes : « change le burger à 0:12 », « fais-moi une version 15 secondes pour Snapchat »,
« utilise tes agents en parallèle pour refaire la scène de la carte et vérifier le rendu ».

Non versionnés : la musique (`donnees/musique/` de chaque vidéo) et les rendus (`rendus/`) — à chaque
nouvelle machine, renvoyer la musique et recalculer les images.
