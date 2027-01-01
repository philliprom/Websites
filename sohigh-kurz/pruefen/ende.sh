#!/bin/bash
# FOLGE=x VX=<vx>/bin/python WHISPER=<whisper-medium> BLITZE=<blitze.py> bash pruefen/ende.sh <video> : Endkontrolle, Protokolle in folgen/x/build/ende/
cd "$(dirname "$0")/.." || exit 1
V=$1; F=folgen/$FOLGE; O=$F/build/ende; mkdir -p $O; rm -f $O/*.log $O/bogen_*.jpg
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,nb_frames,sample_rate,channels,pix_fmt:format=duration,size,bit_rate -of default=nw=1 "$V" > $O/format.log 2>&1 &
ffmpeg -nostdin -hide_banner -i "$V" -af ebur128=peak=true -vn -f null - 2>&1 | tail -14 > $O/laut.log &
$VX -B $BLITZE "$V" > $O/blitze.log 2>&1 &
ffmpeg -nostdin -v error -y -i "$V" -vf "fps=2,scale=380:-2,tile=8x3" -q:v 3 $O/bogen_%02d.jpg &
wait
QA_WHISPER=$WHISPER $VX -B pruefen/aussprache.py "$V" > $O/aussprache.log 2>&1
echo FERTIG >> $O/aussprache.log
