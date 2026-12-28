#!/bin/bash
# rechnen.sh <werkzeugordner> : alle Bilder rechnen, zwei Spuren nebeneinander (Sperrdateien teilen die Arbeit auf)
# Ergebnis: build/roh/f_00000.jpg … (jedes zweite Bild, 15 je Sekunde; video.py macht daraus 30)
S=${1:?Ordner mit bl/}; cd "$(dirname "$0")"; mkdir -p build/roh; export EGL_PLATFORM=surfaceless FAEDEN=2 PROBEN=${PROBEN:-4} ZIELB=1080; PY="nice -n 6 $S/bl/bin/python -W ignore"
spur() { r=$1; shift; for w in "$@"; do RUECK=$r $PY dreh.py film "$w" build/roh ${BREITE:-720} > "$S/z28/rechnen_a_$w$r.log" 2>&1; done; }
spur "" tisch hof himmel heute stube & spur 1 stube heute himmel hof tisch & wait; echo "FERTIG $(ls build/roh/f_*.jpg | wc -l) Bilder"
