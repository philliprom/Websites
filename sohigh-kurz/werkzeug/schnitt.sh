#!/bin/bash
# schnitt.sh <folge>: drei Teile gleichzeitig zusammensetzen, verbinden, Lautheit, Titelbild
S=/tmp/claude-0/s/893064892206/scratchpad; cd /home/user/Websites/sohigh-kurz; export FOLGE=$1; B=folgen/$1/build
$S/vx/bin/python -B sound.py
for i in 0 1 2; do $S/vx/bin/python -B assemble.py $B/frames teil $i 3 & done; wait
$S/vx/bin/python -B assemble.py $B/frames fertig 3
V=$(ls folgen/$1/out/*_ohne_musik.mp4 | head -1)
$S/vx/bin/python -B lautheit.py $V $B/mix_ohne_musik.wav -14.0
echo "SCHNITT FERTIG $V"
