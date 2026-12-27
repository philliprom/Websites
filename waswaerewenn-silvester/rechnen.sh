#!/bin/bash
# Alle Kulissen in vier Spuren nebeneinander rechnen: rechnen.sh <versatz 0|1> [faeden je spur]
#   PY=<Blender-Python> bash rechnen.sh 0     erst jedes zweite Bild (Video ist damit vollständig, 15 Bilder je Sekunde)
#   PY=<Blender-Python> bash rechnen.sh 1     danach die Zwischenbilder (30 Bilder je Sekunde)
cd "$(dirname "$0")"; export EGL_PLATFORM=surfaceless FAEDEN=${2:-1} PROBEN=${PROBEN:-6} SCHRITT=2 VERSATZ=$1; mkdir -p build/roh build/log
spur() { for w in "$@"; do ${PY:-python3} -W ignore dreh.py film ${w%%:*} build/roh ${BREITE:-810} $([[ $w == *:* ]] && echo ${w#*:}) > build/log/$(echo $w | tr ':/' '__')_$VERSATZ.log 2>&1; done; }
spur platz:0/2 haustuer & spur platz:1/2 & spur buero bundestag kueche & spur wohn gala studio morgen & wait; echo "FERTIG $1 $(date -u +%T)" > build/log/fertig$1
