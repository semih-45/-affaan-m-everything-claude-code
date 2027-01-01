#!/bin/bash
# Assemble un extrait avec la musique : ./outils/extrait.sh dossier_images premiere_image derniere_image sortie.mp4 [largeur]
set -e; cd "$(dirname "$0")/.."; IMG=$1; A=$2; Z=$3; OUT=$4; L=${5:-720}; MUS=${MUSIQUE:-donnees/musique/sem-tempo.wav}
DEB=$(python3 -c "print(11.063+$A/30)"); DUR=$(python3 -c "print(($Z-$A+1)/30)")
ffmpeg -v error -y -framerate 30 -start_number $A -i "$IMG/%05d.jpg" -ss $DEB -t $DUR -i "$MUS" -frames:v $((Z-A+1)) -map 0:v -map 1:a -vf "scale=$L:-2:flags=lanczos" -c:v libx264 -preset medium -crf 18 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -af "afade=t=in:d=0.03,afade=t=out:st=$(python3 -c "print(max(0,$DUR-0.25))"):d=0.25" -movflags +faststart "$OUT"
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv=p=0 "$OUT"
