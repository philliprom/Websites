#!/bin/sh
# FOLGE=x BL=<bl>/bin/python sh pruefen/koepfe.sh: Gesichter aller Einstellungen vermessen (drei Prozesse), dann Untertitel gegen Münder prüfen
cd "$(dirname "$0")/.." || exit 1
B=folgen/$FOLGE/build; mkdir -p $B/koepfe; rm -f $B/koepfe/gesicht_*.json
for k in 0 1 2; do
  I=$(python3 -I -c "import json;a=[s['id'] for s in json.load(open('$B/shots.json'))];print(','.join(a[$k::3]))")
  NURKOEPFE=1 EGL_PLATFORM=surfaceless $BL -W ignore -B render_shot.py "$I" $B $B/koepfe test > $B/koepfe/log$k.txt 2>&1 &
done
wait
grep -h "Traceback\|Error:" $B/koepfe/log*.txt
python3 -B koepfe.py $B/koepfe
