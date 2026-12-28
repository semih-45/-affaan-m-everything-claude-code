#!/bin/bash
# rendre.sh largeur hauteur échantillons dossier pas travailleurs [début fin] : rend tout le film (reprend où il s'est arrêté)
# chaque scène écrit ses images dans le même dossier ; "pas" = 1 pour toutes les images, 2 pour une sur deux...
. /opt/atelier/blender/bin/activate; cd "$(dirname "$0")/../src"; W=$1 H=$2 E=$3 O=$4 PAS=$5 N=$6 A=${7:-0} B=${8:-960}; mkdir -p "$O"; F=$((4/N)); [ $F -lt 1 ] && F=1
lot(){ # scène début fin
  local s=$1 a=$(( $2>A ? $2 : A )) b=$(( $3<B ? $3 : B )); [ $a -ge $b ] && return; local L=$(python3 -c "print(','.join(str(i) for i in range($a,$b) if i%$PAS==0 and not __import__('os').path.exists('$O/%05d.exr'%i)))"); [ -z "$L" ] && return; timeout 7000 python -W ignore scene_$s.py $L $W $H $E "$O" $F 2>&1 | grep -E --line-buffered "IMG|Error|rror:|MAL"; }
export -f lot; export W H E O PAS A B F
printf '%s\n' "ouverture 0 60" "ouverture 60 120" "ouverture 120 180" "ouverture 180 240" "voiture 240 315" "voiture 315 390" "voiture 390 465" "voiture 465 540" "offre 540 600" "offre 600 660" "carte 660 720" "carte 720 780" "fin 780 870" "fin 870 960" | xargs -P $N -L 1 bash -c 'lot $0 $1 $2'
echo FINI $(ls "$O" | grep -c 'exr$')
