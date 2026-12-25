#!/bin/bash
# Video aus Einzelbildern und Stimme auf −15 LUFS (wie in der Hörprobe); liegt build/mix.wav vor, zusätzlich eine Fassung mit Beat
set -e
S=${1:?Werkzeugordner}; cd "$(dirname "$0")"
N=$($S/vx/bin/python -c "import json;print(int(json.load(open('timeline.json'))['dauer']*30))")
[ "$(find build/frames -name 'f_*.jpg' | wc -l)" = "$N" ] || { echo "Es fehlen Einzelbilder ($N erwartet)"; exit 1; }
ffmpeg -nostdin -loglevel error -y -framerate 30 -i build/frames/f_%05d.jpg -c:v libx264 -preset medium -crf 20 -maxrate 8M \
  -bufsize 16M -pix_fmt yuv420p -an build/bild.mp4
for v in "" _mit_beat; do
  m=build/mix_ohne_beat.wav; [ -n "$v" ] && m=build/mix.wav; [ -f $m ] || continue
  ( ffmpeg -nostdin -loglevel error -y -i build/bild.mp4 -i $m -map 0:v -map 1:a -c:v copy -c:a aac -aac_pns 0 \
      -b:a 192k -shortest -movflags +faststart out/alte_akten_weihnachtsnacht${v}.mp4
    $S/vx/bin/python lautheit.py out/alte_akten_weihnachtsnacht${v}.mp4 $m -15.0 ) &
done
wait
