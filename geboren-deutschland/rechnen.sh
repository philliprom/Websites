#!/bin/bash
# rechnen.sh <werkzeugordner> : alle Bilder rechnen, vier Spuren mit je einem Faden nebeneinander (Sperrdateien teilen die Arbeit auf;
# das Nachzeichnen läuft ohnehin nur auf einem Kern). SPUREN=2 FAEDEN=2 braucht weniger Speicher.
# Ergebnis: build/roh/f_00000.jpg … (jedes zweite Bild, 15 je Sekunde; video.py macht daraus 30)
S=${1:?Ordner mit bl/}; cd "$(dirname "$0")"; mkdir -p build/roh build/log; export EGL_PLATFORM=surfaceless FAEDEN=${FAEDEN:-1} PROBEN=${PROBEN:-4} ZIELB=1080 OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1; PY="nice -n 6 $S/bl/bin/python -W ignore"
spur() { n=$1; r=$2; shift 2; for w in "$@"; do RUECK=$r $PY dreh.py film "$w" build/roh ${BREITE:-720} > "build/log/$n$w.log" 2>&1; done; }
[ ${SPUREN:-4} -gt 0 ] && spur 0 "" tisch hof himmel heute stube &
[ ${SPUREN:-4} -gt 1 ] && spur 1 1 stube heute himmel hof tisch &
[ ${SPUREN:-4} -gt 2 ] && spur 2 "" hof stube heute himmel tisch &
[ ${SPUREN:-4} -gt 3 ] && spur 3 1 hof stube tisch himmel heute &
wait; echo "FERTIG $(ls build/roh/f_*.jpg | wc -l) Bilder"
