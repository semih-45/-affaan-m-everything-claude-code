#!/bin/bash
# Encode les images rendues + l'audio : ./outils/encoder.sh h|v [dossier_images] [audio] [sortie]
set -e; cd "$(dirname "$0")/.."
F=${1:-h}; IMG=${2:-rendus/images-$F}; AUD=${3:-rendus/audio/burtos-3d-mix.wav}
NOM=$([ "$F" = v ] && echo vertical-9x16 || echo 16x9); OUT=${4:-rendus/BURTOS-3D-$NOM-4K.mp4}
ffmpeg -v error -y -framerate 30 -i "$IMG/%05d.jpg" -i "$AUD" -map 0:v -map 1:a \
  -c:v libx264 -preset slow -crf 16 -pix_fmt yuv420p -profile:v high -level 5.2 -color_primaries bt709 -color_trc bt709 -colorspace bt709 \
  -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart "$OUT"
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv=p=0 "$OUT"
