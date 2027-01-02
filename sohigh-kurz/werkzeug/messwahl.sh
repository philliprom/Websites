#!/bin/bash
# messwahl.sh <folge>: Aufnahmen messen, beste wählen, Laute prüfen, Zeitleiste bauen, Einstellungen auflisten
S=/tmp/claude-0/s/893064892206/scratchpad; cd /home/user/Websites/sohigh-kurz; export FOLGE=$1 QA_WHISPER=$S/models/whisper-medium EGL_PLATFORM=surfaceless OMP_NUM_THREADS=2
echo "-- messen $(date -u +%H:%M:%S)"; $S/vx/bin/python -B stimmen.py messen
echo "-- wahl $(date -u +%H:%M:%S)"; $S/vx/bin/python -B stimmen.py wahl
echo "-- laute $(date -u +%H:%M:%S)"; WERKZEUG=$S $S/zn/bin/python -W ignore -B pruefen/laute.py
echo "-- zeitleiste $(date -u +%H:%M:%S)"; $S/vx/bin/python -B timeline.py
$S/bl/bin/python -W ignore -B render_shot.py liste . . | grep "s$"
echo "MESSWAHL FERTIG $1 $(date -u +%H:%M:%S)"
