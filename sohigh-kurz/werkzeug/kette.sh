#!/bin/bash
# kette.sh <folge> <nr>: wartet, bis die drei Render-Jobs a, b, c der Folge fertig sind und jedes Bild da ist, und stellt dann Schnitt + Endkontrolle an
S=/tmp/claude-0/s/893064892206/scratchpad; F=$1; N=$2; cd /home/user/Websites/sohigh-kurz
until [ "$(cat $S/z33/voll_${F}_a.log $S/z33/voll_${F}_b.log $S/z33/voll_${F}_c.log 2>/dev/null | grep -c 'VOLL FERTIG')" -ge 3 ]; do sleep 3; done
SOLL=$(python3 -I -c "import json; print(round(json.load(open('folgen/$F/build/shots.json'))[-1]['t1']*30))")
IST=$(ls folgen/$F/build/frames | grep -c '^f_')
echo "$(date +%H:%M:%S) $F: $IST von rund $SOLL Bildern" | tee $S/z35/kette_$F.txt
if [ "$IST" -ge "$((SOLL-1))" ]; then bash $S/z35/auf.sh ${N}_y_schnitt_$F "bash \$S/z33/schnitt.sh $F && bash \$S/z35/kontrolle.sh $F"; else echo "FEHLER: Bilder fehlen" | tee -a $S/z35/kette_$F.txt; fi
