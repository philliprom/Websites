#!/bin/bash
# tl.sh <folge>: Zeitleiste neu bauen und Einstellungen auflisten (Ergebnis: z35/tl_<folge>.txt)
S=/tmp/claude-0/s/893064892206/scratchpad; cd /home/user/Websites/sohigh-kurz; export FOLGE=$1 QA_WHISPER=$S/models/whisper-medium HF_HUB_OFFLINE=1 EGL_PLATFORM=surfaceless OMP_NUM_THREADS=2
$S/vx/bin/python -B timeline.py > $S/z35/tl_$1.txt 2>&1; $S/bl/bin/python -W ignore -B render_shot.py liste . . 2>/dev/null | grep "s$" >> $S/z35/tl_$1.txt; echo "ZEITLEISTE FERTIG $(date -u +%H:%M:%S)" >> $S/z35/tl_$1.txt
