#!/bin/bash
# arbeiter.sh <nr>: nimmt Aufträge (*.sh) der Reihe nach aus q/wartet, führt sie aus, Protokoll in q/log; endet mit der Datei q/STOP
Q=/tmp/claude-0/s/893064892206/scratchpad/z35/q
while [ ! -e $Q/STOP ]; do
  f=$(ls $Q/wartet 2>/dev/null | head -1)
  if [ -n "$f" ] && mv "$Q/wartet/$f" "$Q/laeuft/$f" 2>/dev/null; then
    echo "$(date -u +%H:%M:%S) [$1] start $f" >> $Q/verlauf.log
    bash "$Q/laeuft/$f" > "$Q/log/${f%.sh}.log" 2>&1
    echo "$(date -u +%H:%M:%S) [$1] ende  $f (Code $?)" >> $Q/verlauf.log
    mv "$Q/laeuft/$f" "$Q/fertig/$f"
  else sleep 3; fi
done
