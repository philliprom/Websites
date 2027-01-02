# Hilfsskripte der Kurzfolgen

Sicherung der Skripte, die sonst nur im Arbeitsordner des Cloud-Rechners liegen. Nach einem Neustart des Rechners dorthin zurückkopieren
(in den Skripten steht der Pfad als `S=…/scratchpad`, bei einem neuen Rechner anpassen):

| Ordner im Arbeitsordner | Skripte |
|---|---|
| `z33/` | `testbilder.sh`, `voll.sh`, `schnitt.sh`, `teil_neu.sh`, `melodie.py`, `woerter.py`, `gerpegel2.py`, `arm_suche.py` |
| `z34/` | `klon.sh`, `messwahl.sh`, `bogen.py`, `arme5.py`, `blitzkarte.py`, `strahl.py` |
| `z35/` | `arbeiter.sh`, `auf.sh`, `stand.sh`, `bauen.sh`, `proj.py`, `tl.sh` (Zeitleiste neu), `kette.sh` (Schnitt und Kontrolle automatisch nach dem Rechnen), `kontrolle.sh` (ganze Endkontrolle), `vormessen.sh` (Aufnahmen schon messen, während weitere entstehen, danach Auswahl und Zeitleiste), `still.sh` (ein Standbild), `titel.sh` (Titelbild aus eigener Kamera), `neu_ab.sh` (nach einer getauschten Aufnahme ab einer Einstellung neu rechnen, schneiden, prüfen), `warte.sh` (höchstens so viele Sekunden auf eine Meldung warten, dann Stand zeigen), `huelle.py` (Lautstärkekurve einer Aufnahme, um Wortgrenzen für `WORTZEIT` zu sehen), dazu die leeren Ordner `q/wartet`, `q/laeuft`, `q/fertig`, `q/log` |
| `wf/` | `blitze.py` |

Umgebungen und Modelle richtet `.claude/skills/unbekannte-nummer/scripts/setup.sh` neu ein.

Ablauf: `auf.sh <name> "<befehl>"` stellt einen Auftrag an, zwei Prozesse `arbeiter.sh 1` und `arbeiter.sh 2` arbeiten sie der Reihe nach ab,
`stand.sh` zeigt, was läuft.
