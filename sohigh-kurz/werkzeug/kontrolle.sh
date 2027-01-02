#!/bin/bash
# kontrolle.sh <folge>: Endkontrolle am fertigen Video (Format, Lautheit, Blitze, Kontaktbögen, Aussprache, Pausen, Geräusche, Pink, Köpfe)
S=/tmp/claude-0/s/893064892206/scratchpad; cd /home/user/Websites/sohigh-kurz
export FOLGE=$1 VX=$S/vx/bin/python WHISPER=$S/models/whisper-medium BLITZE=$S/wf/blitze.py QA_WHISPER=$S/models/whisper-medium BL=$S/bl/bin/python HF_HUB_OFFLINE=1
V=$(ls folgen/$1/out/*_ohne_musik.mp4 | head -1)
bash pruefen/ende.sh $V
$VX -B pruefen/stille.py; $VX -B pruefen/geraeuschpegel.py; $VX -B pruefen/pink.py -a; bash pruefen/koepfe.sh
echo "KONTROLLE FERTIG $1 $V"
