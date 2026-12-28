#!/bin/bash
# Einzelbilder (vier Prozesse) und Stimme auf −15 LUFS zu out/geboren_deutschland.mp4:  schnitt.sh <Werkzeugordner> [--nur-ton]
set -e
S=${1:?Werkzeugordner}; cd "$(dirname "$0")"; Z=out/geboren_deutschland.mp4; mkdir -p out; export FRAMES=${FRAMES:-/dev/shm/geboren}
if [ "$2" != "--nur-ton" ]; then
  mkdir -p $FRAMES; rm -f $FRAMES/f_*.jpg; for k in 0 1 2 3; do $S/vx/bin/python video.py $k/4 & done; wait
  N=$($S/vx/bin/python -c "import json;print(json.load(open('build/plan.json'))['ende'])")
  [ "$(find $FRAMES -name 'f_*.jpg' | wc -l)" = "$N" ] || { echo "Es fehlen Einzelbilder ($N erwartet)"; exit 1; }
  ffmpeg -nostdin -loglevel error -y -framerate 30 -i $FRAMES/f_%05d.jpg -c:v libx264 -preset medium -crf 19 -maxrate 10M -bufsize 20M \
    -vf "scale=in_color_matrix=bt601:out_color_matrix=bt709:in_range=pc:out_range=tv,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -an build/bild.mp4
fi
ffmpeg -nostdin -loglevel error -y -i build/bild.mp4 -i build/mix_ohne_beat.wav -map 0:v -map 1:a -c:v copy -c:a aac -aac_pns 0 -b:a 192k \
  -shortest -movflags +faststart $Z
$S/vx/bin/python lautheit.py $Z build/mix_ohne_beat.wav -15.0
