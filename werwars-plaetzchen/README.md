# WER WAR'S? – „Wer hat Omas Plätzchen gegessen?“

Ein eigenständiger Krimi zum Mitraten (63 s) im SO-HIGH-Stil: 3D-Toon, derselbe Erzähler, Wort-für-Wort-Untertitel,
ohne Musik (der Sound kommt in TikTok dazu). **Keine Serie:** keine Folgennummer, keine Tag-Zählung, keine Rückgriffe.
Man versteht das Video beim ersten Sehen.

## Geschichte

1. Oma hält dir die leere Dose hin: „Meine Plätzchen!“ Vier Verdächtige stehen vor der Messlatte.
   „Pass genau auf. Die Lösung ist im Bild versteckt.“
2. Faire Fakten: Draußen schneit es seit Stunden. Vor zehn Minuten war die Dose noch voll (Rückblende in Sepia).
3. Fahndungsfoto und Aussage je Verdächtigem:
   - **#1 Bernd** (Mütze, Schal): „Ich war die ganze Zeit draußen. Lichterkette aufhängen.“
   - **#2 Gabi** (Handy): „Ich hab in der Küche telefoniert. Mit Tante Inge.“
   - **#3 Lena** (Schokolade im Gesicht, Goldpapier in der Hand): „Ich hab nur gemalt!“ Auf ihrem Bild: PAPA mit blauer Dose.
   - **#4 Nachbar** (rote Augen, Energydose): „Ich hab geschlafen. Ganz tief.“
4. „Na? Wer war's? Schreib's in die Kommentare. Drei. Zwei. Eins.“ (Namensschilder über den Köpfen)
5. Auflösung mit Rückspulen und roten Kreisen: Es war Bernd. Auf seiner Mütze liegt keine einzige Flocke,
   und die Lichterkette liegt noch im Karton. Bernd: „Die waren halt so lecker.“
6. Falsche Fährten fair aufgelöst: Lenas Schokolade ist vom Nikolaus (Papier in der Hand), Gabi telefoniert immer
   noch mit Tante Inge, der Nachbar hat auch gelogen (seit drei Tagen nicht geschlafen, Dosen am Sofa).
7. Pointe: „Und das allerletzte Plätzchen? Das hat der Dackel.“ Am Ende: „RICHTIG GERATEN?“

Keine Drogen, kein Alkohol.

## Stimmen

Erzähler: Klon `tts_cache/entwurf/erzaehler_11.wav`. Figuren als Klone vorhandener Referenzen (`tts_cache/refs/`):
Oma = `omas-mondmission-tag1/voice/oma_ref.wav`, Bernd = papa, Gabi = mama_f4, Lena = lina, Nachbar = noah.
Alle 22 Zeilen werden von Whisper (medium) fehlerfrei erkannt (WER 0).

## Ablauf (Befehle)

```
S=<scratchpad>
python3 tex_krimi.py
QWEN_DTYPE=bf16 $S/qw/bin/python stimmen.py klon $S/models/Qwen3-TTS-Base
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python stimmen.py messen
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python stimmen.py wahl
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python timeline.py
EGL_PLATFORM=surfaceless $S/bl/bin/python build_base.py krimi build/krimi.blend
EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py liste build build/test
EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py <ids> build build/frames      # zwei Prozesse
NUR_PUNKTE=1 EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py 09a_na,11a_muetze,12a_karton,14a_lena_folie,15a_nachbar build build/punkte
$S/vx/bin/python sound.py
python3 assemble.py build/frames
python3 make_cover.py <bildnummer>
```

`NUR_PUNKTE=1` berechnet nur die Bildpositionen (Namensschilder, rote Kreise) für alle Bilder, ohne zu rendern.

## Neu gegenüber SO HIGH

- Set `krimi` (`set_eltern.py`, `KRIMI = True`): echtes Westfenster mit Schneefall dahinter, Messlatte an der Südwand,
  Karton mit Lichterkette auf der Fensterbank, Lenas Bild und Wachsmalstifte auf dem Tisch, Energydosen am Sofa,
  volle Dose (Rückblende), Dackel mit Zimtstern im Maul.
- Figuren: Wollmütze, Schal, Schokolade im Gesicht (`figur.py`), Besetzung in `cast.py`.
- Schnitt (`assemble.py`): Sprecherfarben der Aussagen, Fahndungsfoto-Tafeln, Namensschilder, Sepia-Rückblende mit
  Körnung, VHS-Rückspulen mit „◀◀ ZURÜCK“, rote Kreise (Mütze, Karton, Goldpapier, Dosen), Endschild.
- Ton (`sound.py`): Raumton, Kerzen, Wind hinter der Scheibe, tickende Uhr beim Mitraten, Auslöser bei den
  Fahndungsfotos, Countdown-Schläge mit Herzschlag, großer Schlag bei „Bernd“, Rückspulen, Pling bei jedem Kreis,
  Tante Inge aus dem Handy, kauender Dackel.

## Prüfung (fertiges Video `out/wer_wars_omas_plaetzchen.mp4`, nicht im Repo)

- Länge 62,97 s (über 60 s für Creator Rewards), 1080×1920, 30 fps, ohne Musik
- Lautheit −14,7 LUFS
- `aussprache_endmix.py`: 22 von 22 Zeilen exakt erkannt
- Verdeckung: 0 von 167 Wörtern (Countdown-Schläge knapp vor den Zahlen, großer Schlag nach „Bernd“)
- Titelbild `out/titelbild.png` (Bild 20: Oma mit der leeren Dose)
