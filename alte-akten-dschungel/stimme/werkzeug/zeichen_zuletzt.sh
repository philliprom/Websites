#!/bin/bash
# zeichen_zuletzt.sh <Werkzeugordner> <projekt> <aufnahme ohne Zeichen.wav> : setzt das unhörbare KI-Wasserzeichen erst auf die fertige Mischung.
# Nötig, wenn siegel_pruefen.py im fertigen Ton Abschnitte unter 0,5 findet: Der Begrenzer in ton.py kann das Zeichen der Aufnahme schwächen.
# Baut Zeitleiste und Mischung in einem Nebenordner aus der unmarkierten Aufnahme nach (Wortzeiten: stimme/aufnahmen/b_ganz.json), vergleicht die Zeitleiste,
# setzt das Zeichen genau einmal und legt das Ergebnis als build/mix_ohne_beat.wav ab. Die unmarkierte Zwischenstufe wird danach gelöscht.
set -e
S=${1:?Werkzeugordner}; P=/home/user/Websites/${2:?Projekt}; U=${3:?Aufnahme ohne Zeichen}; Q=$(mktemp -d "$S/zeichen_XXXX"); W=/home/user/Websites/stimmproben/neue-modelle/werkzeug
mkdir -p $Q/stimme/aufnahmen $Q/build; cp $P/*.py $P/timeline.json $Q/; cp $P/stimme/*.json $Q/stimme/; cp $P/stimme/aufnahmen/b_ganz.json $Q/stimme/aufnahmen/; cp $U $Q/stimme/aufnahmen/b_ganz.wav; cp $P/build/plan.json $Q/build/ 2>/dev/null || true
cd $Q; $S/vx/bin/python zeit.py > zeit.txt; $S/vx/bin/python - $P/timeline.json $Q/timeline.json <<'PY'
import json, sys
a, b = (json.load(open(p)) for p in sys.argv[1:3]); d = max(abs(u - v) for z in a["zeilen"] for x, y in zip(a["zeilen"][z]["woerter"], b["zeilen"][z]["woerter"]) for u, v in zip(x[1:3], y[1:3]))
print(f"Zeitleiste: größte Verschiebung {d * 1000:.0f} ms, Dauer {a['dauer']} / {b['dauer']} s"); sys.exit(d > .02 or abs(a["dauer"] - b["dauer"]) > .02)
PY
$S/vx/bin/python ton.py; WERKZEUG=$S $S/zn/bin/python -W ignore $W/siegel.py build/mix_ohne_beat.wav 2>&1 | tail -1; WERKZEUG=$S $S/zn/bin/python -W ignore $W/siegel_pruefen.py build/mix_ohne_beat.wav 2>&1 | tail -1
$S/vx/bin/python -c "
import sys; sys.dont_write_bytecode = True; sys.path.insert(0, '.'); import ton; l, t = ton.lufs('build/mix_ohne_beat.wav'); print(f'mit Zeichen {l:.1f} LUFS, Spitze {t:.1f} dBTP')"
cp build/mix_ohne_beat.wav $P/build/mix_ohne_beat.wav; cd /; rm -r $Q
