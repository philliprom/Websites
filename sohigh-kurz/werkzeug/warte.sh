#!/bin/bash
# warte.sh <sekunden> [datei muster] …: wartet höchstens so lange, endet früher, sobald in einer der Dateien das Muster steht; danach ein kurzer Stand
S=/tmp/claude-0/s/893064892206/scratchpad; E=$((SECONDS+$1)); shift; A=("$@")
while [ $SECONDS -lt $E ]; do
  for ((i=0;i<${#A[@]};i+=2)); do grep -q "${A[i+1]}" "${A[i]}" 2>/dev/null && { echo "DA: ${A[i+1]}"; break 2; }; done; sleep 1
done
F=/home/user/Websites/sohigh-kurz/folgen; echo "$(date -u +%H:%M:%S) läuft: $(ls $S/z35/q/laeuft | tr '\n' ' ')| wartet: $(ls $S/z35/q/wartet | tr '\n' ' ')"
for f in paket bank koenige baum; do printf "%s %s  " $f $(ls $F/$f/build/frames 2>/dev/null | grep -c '^f_'); done; echo
tail -1 $S/z34/klon.log | cut -c1-80; tail -1 $S/z35/kette_koenige.txt | cut -c1-110; uptime | sed 's/.*load/load/'; df -h --output=avail / | tail -1
