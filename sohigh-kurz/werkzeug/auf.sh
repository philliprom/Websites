#!/bin/bash
# auf.sh <name> <befehl>: Auftrag hinten anstellen; Name vorn mit Zahl = Reihenfolge (kleiner = früher)
Q=/tmp/claude-0/s/893064892206/scratchpad/z35/q
printf '%s\n' "S=/tmp/claude-0/s/893064892206/scratchpad; cd /home/user/Websites/sohigh-kurz; export EGL_PLATFORM=surfaceless" "$2" > $Q/.neu_$1 && mv $Q/.neu_$1 $Q/wartet/$1.sh && echo "angestellt: $1"
