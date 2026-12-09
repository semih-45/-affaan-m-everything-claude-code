#!/bin/bash
# Produit les vidéos finales d'un format : ./outils/livrables.sh h|v
#   4K + 1080p avec BRODYAGA FUNK (si présent) ; mêmes images avec la musique originale libre de droits
set -e; cd "$(dirname "$0")/.."
F=${1:-h}; IMG=rendus/images-$F; A=rendus/audio
if [ "$F" = v ]; then NOM=vertical-9x16; SC=1080:1920; else NOM=16x9; SC=1920:1080; fi
N=$(ls $IMG/*.jpg | wc -l); echo "$F : $N images"
PRINC=$A/burtos-3d-mix-brodyaga.wav; [ -f "$PRINC" ] || PRINC=$A/burtos-3d-mix.wav
COMMUN="-color_primaries bt709 -color_trc bt709 -colorspace bt709 -pix_fmt yuv420p -profile:v high -movflags +faststart"
ffmpeg -v error -y -framerate 30 -i "$IMG/%05d.jpg" -i $PRINC -map 0:v -map 1:a -c:v libx264 -preset slow -crf 23 -level 5.2 $COMMUN -c:a aac -b:a 320k -shortest rendus/BURTOS-3D-$NOM-4K.mp4
ffmpeg -v error -y -framerate 30 -i "$IMG/%05d.jpg" -i $PRINC -map 0:v -map 1:a -vf scale=$SC:flags=lanczos -c:v libx264 -preset slow -crf 18 $COMMUN -c:a aac -b:a 256k -shortest rendus/BURTOS-3D-$NOM-1080p.mp4
if [ -n "$AUSSI_MUSIQUE_LIBRE" ] && [ "$PRINC" != "$A/burtos-3d-mix.wav" ]; then   # version musique originale seulement sur demande
  for R in 4K 1080p; do
    ffmpeg -v error -y -i rendus/BURTOS-3D-$NOM-$R.mp4 -i $A/burtos-3d-mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart rendus/BURTOS-3D-$NOM-$R-musique-libre.mp4
  done
fi
rm -f rendus/BURTOS-3D-$NOM-*-sans-musique.mp4
for f in rendus/BURTOS-3D-$NOM-*.mp4; do echo "$f  $(du -h $f | cut -f1)  $(ffprobe -v error -show_entries stream=width,height,nb_frames,duration -of csv=p=0 $f | tr '\n' ' ')"; done
