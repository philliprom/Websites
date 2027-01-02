#!/bin/bash
# vormessen.sh <folge>: schon vorhandene Aufnahmen messen, während weitere entstehen; am Ende messwahl.sh, sobald alle da sind
S=/tmp/claude-0/s/893064892206/scratchpad; cd /home/user/Websites/sohigh-kurz; export QA_WHISPER=$S/models/whisper-medium HF_HUB_OFFLINE=1 OMP_NUM_THREADS=2
until grep -q "== $1 fertig" $S/z34/klon.log; do
  FOLGE=$1 nice -n 4 $S/vx/bin/python -B stimmen.py messen; sleep 5
done
nice -n 4 bash $S/z34/messwahl.sh $1
