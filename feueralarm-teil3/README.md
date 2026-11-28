# DER FEUERALARM · TEIL 3

Folge im Format „Unbekannte Nummer“ (Skill `unbekannte-nummer`). Fortsetzung von `feueralarm-teil2/`.
Die Zuschauer haben unter Teil 2 **FENSTER** gewählt (Regel 7 folgen und an der Ampel raus).

## Geschichte (ca. 39 s + 4 s Endkarte)

1. **Rückblick in Action:** Ampel rot-gelb, Papas Stimme „Raus, wenn es grün wird.“ (aus Teil 2 geschnitten), Regel-7-Banner.
   Bei „grün“ springt die Ampel um. Ben: „Grün! Noah, JETZT!“ – Noah hechtet durchs offene Fenster.
2. Landung auf der Straße, hinten wird gehupt. Der Fahrer springt raus: „Hey! Stehen bleiben!“
3. Verfolgung über den Gehweg („Da lang! Schnell!“ – „Er kommt hinterher!“), Versteck hinter Altglascontainern.
4. Der Fahrer bleibt direkt vor der Lücke stehen und telefoniert: „Sie sind weg. Keine Sorge. Ich weiß, wo sie hinwollen.“
5. **Regel 8 (Papa):** „Turnhalle. Hintereingang. Komm ALLEIN. Sag Ben NICHTS.“ – Ben: „Was schreibt er?“ – Noah lügt: „Nichts.“
6. **Hinter der Turnhalle:** Eine Gestalt mit Kapuze steht mit dem Rücken zu ihnen am offenen Hintereingang.
   „Noah… da steht jemand.“ – „Papa…?“ – die Gestalt dreht langsam den Kopf. Endkarte: **ALLEIN HINGEHEN** oder **MIT BEN**.

Lehren aus Teil 2 umgesetzt: Start mitten in der Action, Regel-Banner erklärt die Lage auch neuen Zuschauern, Hinweis
„Ihr habt gewählt“ kleiner und erst nach 0,8 s, kurz (39 s), Beschreibung beginnt mit „POV:“ und nutzt den stärksten
Haken der Serie (der Vater ist laut Teil 1 tot, schreibt aber trotzdem).

## Neu gegenüber Teil 2

| Datei | Neu |
|---|---|
| `set_hof.py` | `glascontainer()`, Altglascontainer und hupendes Auto in `strasse()`, `turnhalle_hinten()` (Rückseite am Abend) |
| `build_base.py` | Sets `strasse` (draußen, Figuren stehend, Auto steht mit offenem Fenster) und `turnhalle` |
| `cast.py`, `figur.py` | Gestalt mit Kapuze (`kapuze_auf`) |
| `render_shot.py` | `c.auto_steht` (Auto steht an der Ampel), Looks für `strasse` und `turnhalle` |
| `timeline.py` | Wortzeiten auch für Regel-Zeilen (Ampel springt genau bei „grün“ um) |
| `sound.py` | Hupen, Hechtsprung, Verfolgung, Schritte am Versteck, Lampe brummt |
| `assemble.py` | Endkarte mit Personen-Symbolen (allein / mit Ben), Abendlook, Regen draußen |

Stimmen: „Raus, wenn es grün wird.“ aus Teil 2 (r7) geschnitten, „Papa…?“ aus Teil 1 (l29, geprüft) übernommen,
11 Zeilen neu geklont und per Whisper ausgewählt (alle exakt erkannt). Ben in t10: Take mit seiner üblichen Tonlage
gewählt (234 Hz statt 144 Hz).

## Prüfung (fertiges Video)

- 1080×1920, 39,2 s, −14,6 LUFS, Spitze −2,2 dBTP
- Aussprache im Endmix: 13 von 13 Zeilen exakt erkannt
- Stimme überall ≥ 12 dB über Hintergrund (knappste Zeile t02 mit 12,4 dB)
- Stolperfalle: Beim ersten Schnitt von „Raus, wenn es grün wird.“ fehlte das „R“ (Schnitt nach Whisper-Zeitstempel
  zu spät, plus Handy-Summen darüber). Lösung: in der Stille vor dem Wort schneiden, Summen beim Rückblick weglassen.

## Ausgabe

- `out/feueralarm_teil3_tiktok.mp4` (nicht im Repo), `out/titelbild.png`
- `out/beschreibung.txt`, `out/kommentar.txt`
