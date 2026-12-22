#!/bin/bash
# Alles nach dem Vertonen: Auswahl, Zeitleiste, Beat, Ton, Bilder (4 Prozesse), Schnitt, Lautheit, Titelbild.
#   bash machen.sh <werkzeugordner S>
set -e
S=${1:?Werkzeugordner}
cd "$(dirname "$0")"
export QA_WHISPER=$S/models/whisper-medium
REF=${REF:-kramer} $S/vx/bin/python stimme.py messen takes
REF=${REF:-kramer} $S/vx/bin/python stimmbild.py messen
REF=${REF:-kramer} $S/vx/bin/python stimmbild.py wahl     # Auswahl nach Stimmbild (statt stimme.py wahl)
$S/vx/bin/python timeline.py
$S/vx/bin/python beat.py
$S/vx/bin/python ton.py
N=$($S/vx/bin/python -c "import json;print(int(json.load(open('timeline.json'))['dauer']*30))")
mkdir -p build/frames && find build/frames -name "f_*.jpg" -delete
for k in 0 1 2 3; do
  $S/vx/bin/python video.py $((k*N/4+1)) $(((k+1)*N/4)) > build/video_$k.log 2>&1 &
done
wait
for v in "" _ohne_beat; do
  mix=build/mix${v}.wav
  ffmpeg -nostdin -loglevel error -y -framerate 30 -i build/frames/f_%05d.jpg -i $mix -c:v libx264 -preset medium \
    -crf 20 -maxrate 8M -bufsize 16M -pix_fmt yuv420p -c:a aac -aac_pns 0 -b:a 192k -shortest -movflags +faststart out/alte_akten_london${v}.mp4
  $S/vx/bin/python lautheit.py out/alte_akten_london${v}.mp4 $mix -14.0
done
echo "fertig: $N Bilder"
