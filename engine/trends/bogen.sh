#!/bin/bash
# bogen.sh <video> <bild.jpg> <schritt> <spalten> <breite> [von] [bis]: Kontaktbogen mit Zeitstempel
v=$1; o=$2; s=$3; c=$4; w=$5; a=${6:-0}; e=${7:-999}
d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$v"); n=$(python3 -c "import math;print(math.ceil((min($e,$d)-$a)/$s))"); r=$(( (n + c - 1) / c ))
ffmpeg -nostdin -loglevel error -y -ss $a -i "$v" -vf "fps=1/$s,scale=$w:-2,drawtext=text='%{eif\:($a+n*$s)\:d}.%{eif\:mod(($a+n*$s)*10\,10)\:d}':x=6:y=6:fontsize=20:fontcolor=yellow:box=1:boxcolor=black@0.7,tile=${c}x${r}" -frames:v 1 -q:v 3 "$o"
