#!/bin/bash
# Video aus Einzelbildern und Mischung, einmal mit und einmal ohne Beat, auf −14 LUFS
set -e
S=${1:?Werkzeugordner}; cd "$(dirname "$0")"
for v in "" _ohne_beat; do
  mix=build/mix${v}.wav
  ffmpeg -nostdin -loglevel error -y -framerate 30 -i build/frames/f_%05d.jpg -i $mix -c:v libx264 -preset medium \
    -crf 20 -maxrate 8M -bufsize 16M -pix_fmt yuv420p -c:a aac -aac_pns 0 -b:a 192k -shortest -movflags +faststart out/alte_akten_gelsenkirchen${v}.mp4
  $S/vx/bin/python lautheit.py out/alte_akten_gelsenkirchen${v}.mp4 $mix -14.0
done
