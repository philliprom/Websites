#!/bin/sh
# testbilder.sh <folge> [ids…]: je Einstellung drei Probebilder in halber Auflösung, zwei Prozesse; danach Kontaktbogen
F=$1; shift; S=/tmp/claude-0/s/893064892206/scratchpad; cd /home/user/Websites/sohigh-kurz; export FOLGE=$F EGL_PLATFORM=surfaceless
B=folgen/$F/build; mkdir -p $B/test
if [ $# -gt 0 ]; then A=$(echo "$*" | tr ' ' ','); else A=$(python3 -I -c "import json;print(','.join(s['id'] for s in json.load(open('$B/shots.json'))))"); fi
for i in $(echo $A | tr "," " "); do rm -f $B/test/test_${i}_*.png; done      # nur die eigenen alten Probebilder dieser Einstellungen
for k in 0 1; do
  I=$(python3 -I -c "a='$A'.split(',');print(','.join(a[$k::2]))")
  [ -n "$I" ] && $S/bl/bin/python -W ignore -B render_shot.py "$I" $B $B/test test > $S/z33/test_$F$k.log 2>&1 &
done
wait
grep -a -h "Traceback\|Error\|FEHLER" $S/z33/test_${F}0.log $S/z33/test_${F}1.log | sort | uniq -c | head
echo fertig
