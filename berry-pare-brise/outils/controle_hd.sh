#!/bin/bash
# controle_hd.sh dossier [échantillons] : rend une quarantaine d'images clés en 1080×1920 pour vérifier le film avant le rendu complet
. /opt/atelier/blender/bin/activate; cd "$(dirname "$0")/../src"; O=$1 E=${2:-6}; mkdir -p "$O"; export O E
r(){ timeout 3000 python -W ignore scene_$1.py $2 1080 1920 $E "$O" 2 2>&1 | grep -E --line-buffered "IMG|Error|rror:|MAL"; }; export -f r
printf '%s\n' "ouverture 60,64,82,100,118,124,130,140" "voiture 272,285,312,345" "ouverture 156,178,205,226,233" "voiture 378,405,424,455" "ouverture 236,246,262" "voiture 481,505,522,534" "offre 541,556,572,588,596" "carte 662,672,690,706,716" "offre 604,620,640,655" "carte 724,750,768,774" "fin 781,788,805,826" "fin 838,848,866,900,950" | xargs -P 2 -L 1 bash -c 'r $0 $1'
echo FINI
