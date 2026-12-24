#!/bin/bash
# Einzelbilder in 4 Prozessen rechnen; alte Bilder vorher weg
S=${1:?Werkzeugordner}; cd "$(dirname "$0")"
N=$($S/vx/bin/python -c "import json;print(int(json.load(open('timeline.json'))['dauer']*30))")
mkdir -p build/frames && find build/frames -name "f_*.jpg" -delete
for k in 0 1 2 3; do
  OMP_NUM_THREADS=1 $S/vx/bin/python video.py $((k*N/4+1)) $(((k+1)*N/4)) > build/video_$k.log 2>&1 &
done
wait
echo "$(ls build/frames | wc -l) von $N Bildern"; grep -h -A3 Traceback build/video_*.log || true
