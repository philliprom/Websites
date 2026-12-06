#!/bin/bash
# Teil 4 (FINALE): beide Zweige nacheinander: Zeitleiste (echte Stimmen) -> Handybilder -> Einstellungsliste -> Rendern
# (2 Prozesse) -> Ton -> Schnitt -> Lautheit. Die Vision (00a-00c) wird nur in Zweig A gerendert und für B kopiert, wenn
# die Zeiten gleich sind.
# Aufruf: S=<ordner> bash ablauf.sh [A B]   (Standard: A B); NUR_TON=1: nur Ton, Schnitt, Prüfung (Bilder liegen schon);
# ZEITLEISTE_FEST=1: gespeicherte build/timeline_<Zweig>.json nehmen statt timeline.py (Whisper) neu laufen zu lassen
set -eo pipefail
S=${S:?S auf den Ordner mit bl/, vx/, models/ setzen}
cd "$(dirname "$0")"
export EGL_PLATFORM=surfaceless
ZWEIGE=${*:-A B}
LOGS=${LOGS:-build/logs}; mkdir -p "$LOGS"
log() { echo "[$(date +%T)] $*"; }

for Z in $ZWEIGE; do
  export ZWEIG=$Z
  log "== Zweig $Z =="
  FR=build/frames_$Z
  if [ -n "$NUR_TON" ]; then   # nur Ton/Schnitt neu (Bilder liegen schon): gespeicherte Listen des Zweigs nehmen
    cp build/timeline_$Z.json timeline.json; cp build/shots_$Z.json build/shots.json; cp build/ton_$Z.json build/ton.json
  else
  if [ -n "$ZEITLEISTE_FEST" ] && [ -f build/timeline_$Z.json ]; then
    cp build/timeline_$Z.json timeline.json
    log "Zeitleiste $Z: gespeicherte Fassung"
  else
    QA_WHISPER=$S/models/whisper-medium python3 timeline.py > $LOGS/tl_$Z.log 2>&1
    tail -3 $LOGS/tl_$Z.log
    cp timeline.json build/timeline_$Z.json
  fi
  python3 phone.py > $LOGS/phone_$Z.log 2>&1
  # Bezug für die Vision: die zuletzt in frames_A gerenderte Fassung (vor dem Überschreiben sichern)
  rm -f build/haken_ref.json; [ -f build/shots_A.json ] && cp build/shots_A.json build/haken_ref.json
  $S/bl/bin/python render_shot.py liste build build > $LOGS/liste_$Z.log 2>&1
  cp build/shots.json build/shots_$Z.json; cp build/ton.json build/ton_$Z.json
  FR=build/frames_$Z; mkdir -p $FR
  # Vision (00a-00c) nicht neu rendern, wenn ihre Zeiten gleich sind und die Bilder in frames_A liegen (B: kopieren)
  OHNE=""
  if [ -f build/haken_ref.json ] && Z=$Z python3 - <<'EOF'
import json, os, shutil, sys
FPS = 30
a = [s for s in json.load(open("build/haken_ref.json")) if s["id"].startswith("00")]
b = [s for s in json.load(open("build/shots.json")) if s["id"].startswith("00")]
if not a or a != b:
    sys.exit(1)
fr = []
for s in a:
    f0 = int(round(s["t0"] * FPS)) + 1
    fr += list(range(f0, max(f0, int(round(s["t1"] * FPS))) + 1))
quelle = [f"build/frames_A/f_{f:05d}.jpg" for f in fr]
if not all(os.path.exists(q) for q in quelle):
    sys.exit(1)
z = os.environ["Z"]
if z != "A":
    for q in quelle:
        shutil.copy2(q, q.replace("frames_A", f"frames_{z}"))
    for s in a:
        g = f'build/frames_A/glanz_{s["id"]}.json'
        if os.path.exists(g):
            shutil.copy2(g, g.replace("frames_A", f"frames_{z}"))
print(f"Vision ({len(fr)} Bilder) aus frames_A übernommen")
EOF
  then
    OHNE=00
  fi
  # Einstellungen nach Aufwand auf zwei Prozesse verteilen (Haken: volle Auflösung, 8xAA -> 6-fach)
  read -r G1 G2 < <(OHNE=$OHNE python3 - <<'EOF'
import json, os
ohne = os.environ.get("OHNE")
sh = [s for s in json.load(open("build/shots.json")) if not (ohne and s["id"].startswith(ohne))]
w = lambda s: (s["t1"] - s["t0"]) * (6.0 if s["id"].startswith("00") else 1.0)
g = [[], []]; last = [0.0, 0.0]
for s in sorted(sh, key=w, reverse=True):
    k = 0 if last[0] <= last[1] else 1
    g[k].append(s["id"]); last[k] += w(s)
print(",".join(g[0]) or "-", ",".join(g[1]) or "-")
EOF
)
  log "Rendern: P1=$G1 | P2=$G2"
  P=()
  for G in "$G1" "$G2"; do
    [ "$G" = "-" ] && continue
    LP_NUM_THREADS=2 nice -n 5 $S/bl/bin/python render_shot.py "$G" build $FR > $LOGS/render_${Z}_${#P[@]}.log 2>&1 &
    P+=($!)
  done
  for p in "${P[@]}"; do wait $p || { log "RENDER FEHLER ($Z)"; exit 1; }; done
  grep -h "Bilder (" $LOGS/render_${Z}_*.log
  fi
  log "Ton"
  STEMS=1 $S/vx/bin/python sound.py > $LOGS/sound_$Z.log 2>&1
  cp build/mix.wav build/mix_$Z.wav
  log "Schnitt"
  python3 assemble.py $FR > $LOGS/assemble_$Z.log 2>&1
  $S/vx/bin/python lautheit.py out/vorahnung_teil4_${Z}_tiktok.mp4 build/mix.wav -14.5 > $LOGS/lautheit_$Z.log 2>&1
  tail -2 $LOGS/lautheit_$Z.log
  SK=../.claude/skills/unbekannte-nummer/scripts
  bash $SK/kontaktbogen.sh out/vorahnung_teil4_${Z}_tiktok.mp4 build/kontakt_$Z.png 2 || log "Kontaktbogen fehlgeschlagen"
  QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python $SK/aussprache_endmix.py . out/vorahnung_teil4_${Z}_tiktok.mp4 \
    > $LOGS/aussprache_$Z.log 2>&1 || log "Aussprache-Prüfung fehlgeschlagen"
  tail -6 $LOGS/aussprache_$Z.log
  log "Zweig $Z fertig: out/vorahnung_teil4_${Z}_tiktok.mp4"
done
# Arbeitsstand wieder auf A (timeline.json, Handy, Listen), damit Folgeschritte zu A passen
if [ -f build/timeline_A.json ] && [ "$ZWEIG" != A ]; then
  cp build/timeline_A.json timeline.json; cp build/shots_A.json build/shots.json; cp build/ton_A.json build/ton.json
  ZWEIG=A python3 phone.py > /dev/null 2>&1
fi
log "ALLES FERTIG"
