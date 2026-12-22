#!/bin/bash
# Alles nach Vertonung und Bildern: Zeitleiste, Beat, Mischung, Bilder (4 Prozesse), Schnitt, Lautheit, Titelbild.
#   bash machen.sh <werkzeugordner S>      (S/vx = Python mit PIL, scipy, opencv, faster-whisper; S/models/whisper-medium)
set -e
S=${1:?Werkzeugordner}
cd "$(dirname "$0")"
export QA_WHISPER=$S/models/whisper-medium
mkdir -p build out
$S/vx/bin/python zeit.py
$S/vx/bin/python beat.py
STEMS=1 $S/vx/bin/python ton.py
bash bilder.sh "$S"
bash schnitt.sh "$S"
$S/vx/bin/python cover.py
