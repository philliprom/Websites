#!/bin/bash
# bauen.sh <folge> <set> …: Kulissen nacheinander bauen, danach Einstellungsliste
S=/tmp/claude-0/s/893064892206/scratchpad; cd /home/user/Websites/sohigh-kurz; F=$1; shift; export FOLGE=$F EGL_PLATFORM=surfaceless
mkdir -p folgen/$F/build
for s in "$@"; do $S/bl/bin/python -W ignore -B build_base.py $s folgen/$F/build/$s.blend 2>&1 | grep -v "EGL\|WARNING\|^$" | tail -6; echo "== $s $(date +%H:%M:%S)"; done
$S/bl/bin/python -W ignore -B render_shot.py liste . . 2>&1 | grep -v "EGL\|WARNING" | tail -24
echo "BAUEN FERTIG $(date +%H:%M:%S)"
