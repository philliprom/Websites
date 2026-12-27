#!/bin/bash
# Alle Kulissen in zwei Spuren nebeneinander rechnen: rechnen.sh <versatz 0|1> [faeden je spur]
#   PY=<Blender-Python> bash rechnen.sh 0     erst jedes zweite Bild (Video ist damit vollständig, 15 Bilder je Sekunde)
#   PY=<Blender-Python> bash rechnen.sh 1     danach die Zwischenbilder (30 Bilder je Sekunde)
#   MITTE=1 PY=… bash rechnen.sh 0            vorab nur ein Bild je Einstellung, zum Prüfen in voller Größe
# Beide Spuren helfen bei allem, was noch offen ist (dreh.py sperrt jedes Bild, das gerade gerechnet wird).
# Gemessen auf vier Kernen, Sekunden je Bild: 2 Spuren × 2 Fäden 3,7 (Büro) und 4,2 (Platz), 1 × 4 3,5 und 4,5, 4 × 1 4,0 (Büro).
cd "$(dirname "$0")"; export EGL_PLATFORM=surfaceless FAEDEN=${2:-2} PROBEN=${PROBEN:-6} SCHRITT=2 VERSATZ=$1; mkdir -p build/roh build/log; rm -f build/roh/*.sperre build/roh/*.neu.jpg
spur() { export SPUR=_$1; shift; for w in "$@"; do ${PY:-python3} -W ignore dreh.py film $w build/roh ${BREITE:-810} >> build/log/spur${SPUR}_$VERSATZ.log 2>&1; done; }
spur 1 platz morgen gala wohn buero studio haustuer bundestag kueche & spur 2 buero wohn gala kueche studio haustuer bundestag morgen platz & wait; echo "FERTIG $1 $(date -u +%T)" > build/log/fertig$1
