#!/bin/bash
# Prépare le dossier de montage Blender pour un format :  ./outils/export_blender.sh h|v
# Nécessite les images du rendu (node outils/rendu.js h|v) et les pistes (python3 outils/audio.py).
set -e
cd "$(dirname "$0")/.."
F=${1:-h}; NOM=$([ "$F" = v ] && echo BURTOS-blender-vertical-9x16 || echo BURTOS-blender-16x9)
D=blender/$NOM; rm -rf "$D"; mkdir -p "$D/clips" "$D/audio" "$D/elements/produits" "$D/elements/polices" "$D/export"
decoupe() { ffmpeg -v error -y -framerate 30 -start_number "$2" -i rendus/images-$F/%05d.jpg -frames:v $(( $3 - $2 )) -c:v libx264 -preset medium -crf 16 -g 15 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 "$D/clips/$1.mp4"; }
decoupe 01-intro 0 150; decoupe 02-produits 150 315; decoupe 03-menu 315 390; decoupe 04-telephone 390 555
decoupe 05-carte 555 795; decoupe 06-avis 795 900; decoupe 07-final 900 1050
cp rendus/pistes/*.wav "$D/audio/"; cp rendus/burtos-audio.wav "$D/audio/mixage-complet-reference.wav"
cp assets/logo/logo-rond.png "$D/elements/"; cp assets/produits/*.jpg "$D/elements/produits/"; cp assets/menu/*.jpg "$D/elements/"; cp assets/polices/ttf/*.ttf "$D/elements/polices/"
cp outils/blender_projet.py "$D/creer_projet_blender.py"; cp outils/LISEZ-MOI-blender.txt "$D/LISEZ-MOI.txt"
${BLENDER:-blender} -b --factory-startup -P outils/blender_projet.py -- "$D" "$F" 2>&1 | grep -E "PROJET|rror"
rm -f "$D"/*.blend1
(cd blender && rm -f "$NOM.zip" && zip -q -r -0 "$NOM.zip" "$NOM")
du -sh "$D" "blender/$NOM.zip"
