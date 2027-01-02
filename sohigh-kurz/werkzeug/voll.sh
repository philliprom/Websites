#!/bin/bash
# voll.sh <folge> <prozess> <id,id,…>: Endbilder einer Gruppe rechnen
S=/tmp/claude-0/s/893064892206/scratchpad; cd /home/user/Websites/sohigh-kurz; export FOLGE=$1 GUETE=1080:FXAA EGL_PLATFORM=surfaceless
mkdir -p folgen/$1/build/frames
$S/bl/bin/python -W ignore -B render_shot.py "$3" folgen/$1/build folgen/$1/build/frames > $S/z33/voll_$1_$2.log 2>&1; echo "VOLL FERTIG $2" >> $S/z33/voll_$1_$2.log
