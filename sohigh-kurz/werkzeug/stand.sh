#!/bin/bash
# stand.sh: kurzer Überblick über Aufträge, Stimmen, Auslastung
S=/tmp/claude-0/s/893064892206/scratchpad; Q=$S/z35/q
date -u +%H:%M:%S; tail -${1:-6} $Q/verlauf.log 2>/dev/null; echo "laeuft: $(ls $Q/laeuft | tr '\n' ' ')"; echo "wartet: $(ls $Q/wartet | tr '\n' ' ')"
echo "Stimmen: $(grep 'fertig\|ALLES' $S/z34/klon.log | tail -1) | $(grep -o 'p0[0-9]_[a-z_0-9]*: [0-9.]* s in [0-9]* s\|[a-z]01_[a-z_0-9]*: [0-9.]* s in [0-9]* s' $S/z34/klon.log | tail -1)"
uptime | sed 's/.*load/load/'; df -h / | tail -1 | awk '{print "frei:", $4}'
