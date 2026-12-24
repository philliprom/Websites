#!/bin/bash
# Endkontrolle am fertigen Video: Wörter (Whisper), Buchstaben, Laute, Klangfarbe je Satz, dazu der Vergleich mit der Stimme eines früheren Videos.
#   bash stimme/werkzeug/video_pruefen.sh <werkzeugordner S> [früheres Projekt] [dessen fertiges Video ohne Beat]
S=${1:?Werkzeugordner}; ALT=${2:+$(realpath "$2")}; ALTV=${3:+$(realpath "$3")}
cd "$(dirname "$0")/../.."; P=$PWD; B=$P/build; V=$(ls "$P"/out/*.mp4 | head -1); export WERKZEUG=$S; mkdir -p "$B"; rm -f "$B"/v_*.txt
wav() { ffmpeg -nostdin -loglevel error -y -i "$1" -vn -ac 1 -ar 44100 "$2"; }                      # die Erkenner lesen kein mp4
wav "$V" "$B/ton_video.wav"
THREADS=1 $S/zn/bin/python -W ignore stimme/werkzeug/buchstaben.py "$P" "$B/ton_video.wav" > "$B/v_buchstaben.txt" 2>&1 &
THREADS=1 $S/zn/bin/python -W ignore stimme/werkzeug/satzfarbe.py "$P:$B/ton_video.wav" > "$B/v_satzfarbe.txt" 2>&1 &        # klingt ein Satz anders?
THREADS=1 $S/zn/bin/python -W ignore stimme/werkzeug/endstimme.py "$P" "$B/ton_video.wav" > "$B/v_laute.txt" 2>&1 &
QA_WHISPER=$S/models/whisper-medium OMP_NUM_THREADS=2 $S/vx/bin/python pruefen.py "$V" > "$B/v_whisper.txt" 2>&1 &
wait
if [ -n "$ALTV" ]; then
  wav "$ALTV" "$B/ton_frueher.wav"
  $S/vx/bin/python stimme/werkzeug/stimmbild.py "$ALT:$B/ton_frueher.wav" "$P:$B/ton_video.wav" > "$B/v_stimmbild.txt" 2>&1
fi
for f in whisper buchstaben laute satzfarbe stimmbild; do [ -f "$B/v_$f.txt" ] && { echo "== $f"; grep -v "Loading weights" "$B/v_$f.txt"; }; done; true
