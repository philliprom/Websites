#!/bin/bash
# titel.sh <folge> <shot:t> "x,y,z,zielx,ziely,zielz,brennweite": Titelbild von eigenem Standpunkt (ohne Verschieben)
S=/tmp/claude-0/s/893064892206/scratchpad; cd /home/user/Websites/sohigh-kurz; export FOLGE=$1 EGL_PLATFORM=surfaceless KAMERA="$3"
$S/bl/bin/python -W ignore -B render_shot.py standbild $2 folgen/$1/build $S/z35/titel_$1.png 2>&1 | grep -v "EGL\|WARN" | tail -1
RUNTER=0 $S/vx/bin/python -B make_cover.py $S/z35/titel_$1.png | tail -1
