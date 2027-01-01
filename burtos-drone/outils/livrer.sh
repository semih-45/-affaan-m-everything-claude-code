#!/bin/bash
# Assemble la vidéo complète avec la musique : ./outils/livrer.sh apercu | 4k | 1080p
#   apercu : images rendus/images-x0.6667 -> 720x1280 ; 4k et 1080p : images rendus/images (2160x3840)
#   Couleurs : les JPEG sont en BT.601 pleine échelle, la vidéo en BT.709 : la conversion est demandée explicitement (sinon les rouges virent)
#   Musique : baissée de 1 dB (le morceau touche le maximum : évite la saturation à la lecture) ; début et fondus réglés dans config/contenu.js (le fichier audio n'est pas dans git : donnees/musique/sem-tempo.wav)
set -e; cd "$(dirname "$0")/.."; MUS=${MUSIQUE:-donnees/musique/sem-tempo.wav}; mkdir -p rendus
read -r DEB DUREE N FIN < <(node -e "
  const t = require('fs').readFileSync('config/contenu.js', 'utf8'); const w = {}; new Function('window', t)(w); const c = w.BURTOS, B = 60 / c.musique.bpm, d = c.musique.drop + c.dureeTemps * B;
  console.log(c.musique.debutDansLeMorceau, d.toFixed(5), Math.ceil(d * 30 - 1e-6), (2 * B).toFixed(3));")
C=in_color_matrix=bt601:in_range=pc:out_color_matrix=bt709:out_range=tv:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p
case "$1" in
  apercu) IMG=rendus/images-x0.6667; OUT=rendus/BURTOS-DRONE-apercu-720p.mp4; V="-vf scale=720:1280:$C -preset medium -crf 20";;
  4k) IMG=rendus/images; OUT=rendus/BURTOS-DRONE-9x16-4K.mp4; V="-vf scale=2160:3840:$C -preset slow -crf 20 -level 5.2";;
  1080p) IMG=rendus/images; OUT=rendus/BURTOS-DRONE-9x16-1080p.mp4; V="-vf scale=1080:1920:$C -preset slow -crf 18";;
  *) echo "usage : livrer.sh apercu | 4k | 1080p"; exit 1;;
esac
M=$(ls "$IMG" | grep -c '^[0-9]\{5\}\.jpg$' || true); [ "$M" = "$N" ] || { echo "$IMG : $M images sur $N, rien n'est encodé"; exit 1; }
AF="volume=-1dB,afade=t=in:d=0.02,afade=t=out:st=$(python3 -c "print($DUREE-$FIN)"):d=$FIN:curve=qsin"
ffmpeg -v error -y -framerate 30 -i "$IMG/%05d.jpg" -ss "$DEB" -t "$DUREE" -i "$MUS" -map 0:v -map 1:a -frames:v "$N" -c:v libx264 $V -pix_fmt yuv420p -profile:v high \
  -color_range tv -color_primaries bt709 -color_trc bt709 -colorspace bt709 -af "$AF" -c:a aac -b:a 320k -ar 48000 -movflags +faststart "$OUT"
echo "$OUT  $(du -h "$OUT" | cut -f1)"; ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv=p=0 "$OUT"
