#!/bin/bash
# still.sh <folge> <shot:t> <ziel.png>: ein Standbild in halber Größe
S=/tmp/claude-0/s/893064892206/scratchpad; cd /home/user/Websites/sohigh-kurz; export FOLGE=$1 EGL_PLATFORM=surfaceless
$S/bl/bin/python -W ignore -B render_shot.py standbild $2 folgen/$1/build $3 2>&1 | grep -v "EGL\|WARN" | tail -2
