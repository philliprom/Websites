#!/bin/bash
# teil_neu.sh <folge> <teilnummer>: einen Teil neu zusammensetzen, verbinden, Lautheit
S=/tmp/claude-0/s/893064892206/scratchpad; cd /home/user/Websites/sohigh-kurz; export FOLGE=$1; B=folgen/$1/build
for i in $2; do $S/vx/bin/python -B assemble.py $B/frames teil $i 3 & done; wait
$S/vx/bin/python -B assemble.py $B/frames fertig 3
V=$(ls folgen/$1/out/*_ohne_musik.mp4 | head -1)
$S/vx/bin/python -B lautheit.py $V $B/mix_ohne_musik.wav -14.0
echo "SCHNITT FERTIG $V"
