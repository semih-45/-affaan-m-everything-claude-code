#!/bin/bash
# Encodage final : ./outils/encoder.sh  ->  rendus/Vendez-moi-ce-stylo-9x16-1080p.mp4 (avec son) et ...-sans-son.mp4
set -e
cd "$(dirname "$0")/.."
DIR=${1:-rendus/images}
n=$(ls $DIR/*.png | wc -l); [ "$n" -ge 1050 ] || { echo "il manque des images ($n/1050)"; exit 1; }
python3 outils/audio.py
ffmpeg -y -v error -framerate 30 -i $DIR/%05d.png -i rendus/audio/son.wav -map 0:v -map 1:a \
  -c:v libx264 -preset slow -crf 16 -profile:v high -pix_fmt yuv420p -movflags +faststart -c:a aac -b:a 192k -t 35 rendus/Vendez-moi-ce-stylo-9x16-1080p.mp4
ffmpeg -y -v error -framerate 30 -i $DIR/%05d.png -c:v libx264 -preset slow -crf 16 -profile:v high -pix_fmt yuv420p -movflags +faststart rendus/Vendez-moi-ce-stylo-9x16-1080p-sans-son.mp4
ls -la rendus/*.mp4
