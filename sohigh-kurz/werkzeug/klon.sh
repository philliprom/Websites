#!/bin/bash
# klon.sh <threads> <folge> [<folge> …]: Stimmen der Folgen nacheinander aufnehmen
S=/tmp/claude-0/s/893064892206/scratchpad; cd /home/user/Websites/sohigh-kurz; export QWEN_DTYPE=bf16 QWEN_THREADS=$1 OMP_NUM_THREADS=$1 OMP_WAIT_POLICY=PASSIVE; shift
for f in "$@"; do FOLGE=$f $S/qw/bin/python -B stimmen.py klon $S/models/Qwen3-TTS-Base; echo "== $f fertig $(date -u +%H:%M:%S)"; done
echo "== ALLES FERTIG"
