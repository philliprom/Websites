#!/bin/bash
# alle 3D-Bilder für Fall 07 rechnen und einpacken: raum.sh <Werkzeugordner>
S=${1:?Werkzeugordner}; cd "$(dirname "$0")"; export EGL_PLATFORM=surfaceless
P="nice -n ${NETT:-10} $S/bl/bin/python -W ignore"
$P szenen.py uhr,uhr_h,uhr_m 1080 1920 24
$P szenen.py hausmodell 1296 2304 24
$P karte.py karte 1296 2304 16
$P karte.py karte_nah 1296 2304 16
$P szenen.py tal 1296 2304 20
cp bild/uhr_h.png bild/uhr_m.png ../assets/
$S/vx/bin/python packen.py
echo "RAUM FERTIG $(date -u +%T)"
