#!/bin/bash
# neu_ab.sh <folge> <einstellung>: nach geänderter Aufnahme: wählen, Zeitleiste neu, Bilder ab dieser Einstellung neu rechnen, Schnitt, Endkontrolle
S=/tmp/claude-0/s/893064892206/scratchpad; F=$1; AB=$2; cd /home/user/Websites/sohigh-kurz; B=folgen/$F/build; export FOLGE=$F
cp $B/shots.json $B/shots_alt.json
$S/vx/bin/python -B stimmen.py wahl; bash $S/z35/tl.sh $F; cat $S/z35/tl_$F.txt
IDS=$(python3 -I - $B $AB <<'P'
import json, sys, os, glob
B, ab = sys.argv[1:3]
alt, neu = (json.load(open(f"{B}/{n}.json")) for n in ("shots_alt", "shots"))
ids = [s["id"] for s in neu]; k = ids.index(ab)
for a, n in list(zip(alt, neu))[:k]:
    if a["id"] != n["id"] or abs(a["t0"] - n["t0"]) > .002 or (n is not neu[k - 1] and abs(a["t1"] - n["t1"]) > .002):
        sys.exit(f"FEHLER: {n['id']} hat sich verschoben ({a['t0']}-{a['t1']} -> {n['t0']}-{n['t1']})")
if abs(alt[k]["t0"] - neu[k]["t0"]) > .002: sys.exit("FEHLER: Anfang der neuen Strecke hat sich verschoben")
n0 = int(neu[k]["t0"] * 30) + 2
for f in glob.glob(f"{B}/frames/f_*.jpg"):
    if int(f[-9:-4]) >= n0: os.remove(f)
print(",".join(ids[k:]))
P
) || { echo "$IDS"; exit 1; }
echo "neu: $IDS"; bash $S/z33/voll.sh $F n "$IDS"; grep -c Saved $S/z33/voll_${F}_n.log; grep "Traceback\|Error" $S/z33/voll_${F}_n.log
SOLL=$(python3 -I -c "import json; print(round(json.load(open('$B/shots.json'))[-1]['t1']*30))"); IST=$(ls $B/frames | grep -c '^f_'); echo "$IST von rund $SOLL Bildern"
[ "$IST" -ge "$((SOLL-1))" ] || { echo "FEHLER: Bilder fehlen"; exit 1; }
bash $S/z33/schnitt.sh $F && bash $S/z35/kontrolle.sh $F
