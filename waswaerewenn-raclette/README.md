# Was wäre, wenn … du beim Raclette das falsche Pfännchen nimmst?

3D-Komödie im Knet-Look, 66 s, 9:16. Eigene Geschichte im Format der „Was wäre, wenn“-Videos, die Ende Dezember 2026 viral gingen
(Analyse in `../KANAELE.md`, Abschnitt „Was gerade viral geht“). Ein Erzähler (Stimme B), kein Beat, keine Effekte.

**Ablauf der Geschichte:** falsches Pfännchen → Onkel Bernd hat elf Minuten gewartet → Tante Gabi ruft die Polizei → SEK durchs
Fenster → Verhör („Was war da drauf?“) → verpixelt in den Nachrichten → Demo für und gegen Ananas → zwölf Jahre → jedes Jahr eine
Karte von Bernd („Warum?“) → Bernd steht mit dem Grill vor dem Tor → alle feiern Silvester → du nimmst das Pfännchen der Richterin.
Der letzte Satz läuft in den ersten zurück.

## Dateien

| Datei | Zweck |
|---|---|
| `story.py` | Text (26 Zeilen, 251 Wörter) und Sprechfassung |
| `stimme/` | Aufnahme aus den besten Takes (`wahl.json`, `aufnahmen/b_ganz.wav` mit Wasserzeichen) |
| `zeit.py` → `timeline.json` | Pausen, Wortzeiten |
| `einstellungen.py`, `schnittplan.py` → `build/plan.json` | 61 Einstellungen, an Wörter gebunden, im Mittel 1,08 s |
| `bau.py`, `figur.py`, `cast.py`, `dinge.py`, `kulissen.py`, `bilder.py` | Baukasten: Knetformen, bewegliche Figuren, Requisiten, acht Kulissen, gezeichnete Bilder |
| `regie.py` | Was in jeder Einstellung passiert; `HUB` hebt das Bild an, damit Münder über den Untertiteln stehen |
| `dreh.py`, `rechnen.sh` | Probebilder und alle Bilder rechnen (Blender/Cycles auf der CPU) |
| `video.py`, `schnitt.sh` | Untertitel, Titel, Nachrichtengrafik mit Verpixelung, Stoppuhr, Countdown, Schnitt |
| `ton.py`, `lautheit.py` | Stimme auf −15 LUFS |
| `pruefen.py`, `technik.py` | jede Zeile hören, Format, Standbilder, Sprünge, Farben |
| `cover.py` | Titelbild |

## Neu bauen

```
S=<Werkzeugordner>                                   # vx (Ton, Bild), bl (Blender)
$S/bl/bin/python bilder.py                           # Bilder für Schilder, Pullis, Wände
$S/vx/bin/python zeit.py && $S/vx/bin/python schnittplan.py && $S/vx/bin/python ton.py
PY=$S/bl/bin/python bash rechnen.sh 0                # jedes zweite Bild, danach rechnen.sh 1 für die Zwischenbilder
bash schnitt.sh $S && $S/vx/bin/python technik.py
```

Rechenzeit: rund 4 s je Bild bei 810×1440 und vier Kernen. Den Ausschlag gab `use_light_tree = False` mit 6 statt 12 Strahlen je
Bildpunkt: dreimal so schnell, kein sichtbarer Unterschied.

## Zum Posten

- Beschreibung: „Ananas im Pfännchen: ja oder zwölf Jahre? 🍍🧀 #raclette #silvester #waswärewenn #animation #comedy“
- Kommentar zum Anpinnen: „Ehrlich: Wer klaut bei euch immer das Pfännchen? 👀“
- Zeitpunkt: 27.12. „KI-generierte Inhalte“ einschalten.
