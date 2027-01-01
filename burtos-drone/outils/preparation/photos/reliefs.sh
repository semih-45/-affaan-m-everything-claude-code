#!/bin/bash
# reliefs de tous les burgers vers le projet : bash reliefs.sh [id...]
ICI=$(cd "$(dirname "$0")" && pwd); A=$(cd "$ICI/../../../.." && pwd)/burtos-drone/assets/couches; cd "${ATELIER:-/tmp/atelier}/hd"
for n in "$@"; do case $n in
 le-big-states) python3 "$ICI/relief.py" $n prof-bigstates.png bigstates- $A/$n pain_haut,steak1,steak2,bacon,ring1,ring2,pain_bas 1167,1477,804;;
 le-spicy) python3 "$ICI/relief.py" $n prof-le-spicy.png $n- $A/$n pain_haut,sauce,jal3,jal1,jal5,jal2,jal4,bacon,steak1,steak2,pain_bas 975,1345,690;;
 le-montagnard) python3 "$ICI/relief.py" $n prof-le-montagnard.png $n- $A/$n pain_haut,sauce,galette,steak1,steak2,pain_bas 1150,1408,860;;
 le-mac-10) python3 "$ICI/relief.py" $n prof-le-mac-10.png $n- $A/$n sauce,goutte1,goutte2,pain_haut,poulet,steak1,steak2,pain_bas 1160,1540,835;;
esac; done
