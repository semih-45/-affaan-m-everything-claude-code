#!/bin/bash
# Re-rendu ciblé de burtos-3d : supprime des plages d'images (4K + aperçu), rend les images manquantes
# (4K puis aperçu x0.5), détecte les taches, puis encode les vidéos si toutes les images sont là.
#
#   chaine.sh v "230-367 534-620" "Big States + gravure"    # format v (ou h), plages d'images, raison
#   chaine.sh v - "reprise"                                 # "-" : ne rien supprimer, compléter seulement
#   VERSION=snapchat-15s chaine.sh v - "version Snapchat"   # version courte (config/versions.json)
#
# À lancer en arrière-plan (Bash run_in_background) : le 4K prend ~8 images/min.
# Journal : rendus/chaine-<f>[-<version>].log (dernière ligne « FINI » ou « ERREUR … ») ; progression : rendus/rendu-….log.
# Projet : $PROJET, sinon le dossier courant s'il contient config/contenu.js, sinon <racine git>/burtos-3d.
set -u
SCRIPTS=$(cd "$(dirname "$0")" && pwd)
F=${1:?format v ou h}; PLAGES=${2:--}; RAISON=${3:-re-rendu}
VER=${VERSION:-}; SUF=${VER:+-$VER}; FV=$F$SUF                # ex. v-snapchat-15s
if [ -z "${PROJET:-}" ]; then
  if [ -f config/contenu.js ]; then PROJET=$PWD; else PROJET="$(git rev-parse --show-toplevel 2>/dev/null)/burtos-3d"; fi
fi
cd "$PROJET" || { echo "projet introuvable : $PROJET"; exit 1; }
mkdir -p rendus; LOG=rendus/chaine-$FV.log
journal() { echo "$(date +%T) $*" | tee -a "$LOG"; }
compte() { ls "$1"/*.jpg 2>/dev/null | wc -l; }

journal "--- $RAISON ---"
if [ "$PLAGES" != "-" ]; then
  for p in $PLAGES; do
    a=${p%-*}; b=${p#*-}
    for f in $(seq "$a" "$b"); do n=$(printf %05d "$f"); rm -f "rendus/images-$FV/$n.jpg" "rendus/images-$FV-x0.5/$n.jpg"; done
  done
  journal "images supprimées ($PLAGES) : $(compte rendus/images-$FV) restantes"
fi

node outils/rendu.js "$F" >> "rendus/rendu-$FV.log" 2>&1 || journal "ERREUR pendant le rendu 4K (voir rendus/rendu-$FV.log)"
ECHELLE=0.5 MSAA=0 node outils/rendu.js "$F" >> "rendus/apercu-$FV.log" 2>&1 || journal "ERREUR pendant le rendu de l'aperçu (voir rendus/apercu-$FV.log)"

TOTAL=$(python3 "$SCRIPTS/plages.py" --projet . --total ${VER:+--version "$VER"})
N4=$(compte rendus/images-$FV); N05=$(compte rendus/images-$FV-x0.5)
journal "images : $N4/$TOTAL en 4K, $N05/$TOTAL en aperçu"
python3 "$SCRIPTS/verifier_jpeg.py" "$FV" --projet . > "rendus/jpeg-$FV.txt" 2>&1 || journal "ERREUR : JPEG abîmés (voir rendus/jpeg-$FV.txt)"
python3 outils/detecter_taches.py "$FV" > "rendus/taches-$FV.txt" 2>&1; journal "$(head -1 "rendus/taches-$FV.txt")"

if [ "$N4" -ne "$TOTAL" ]; then journal "ERREUR : il manque des images 4K, pas d'encodage"; exit 1; fi
MIX=rendus/audio/burtos-3d-mix-brodyaga$SUF.wav
if [ ! -f "$MIX" ]; then
  journal "ERREUR : pas de mixage $MIX (musique dans donnees/musique/, puis python3 outils/audio.py $VER) : pas d'encodage"; exit 1
fi
./outils/livrables.sh "$F" $VER > "rendus/livrables-$FV.log" 2>&1 || { journal "ERREUR pendant l'encodage (voir rendus/livrables-$FV.log)"; exit 1; }
journal "$(grep -c mp4 "rendus/livrables-$FV.log") vidéos encodées"
journal "FINI"
