# WER WAR'S? – „Wer hat Omas Plätzchen gegessen?“

Ein eigenständiger Krimi zum Mitraten (64 s) im SO-HIGH-Stil: 3D-Toon, derselbe Erzähler, Wort-für-Wort-Untertitel,
ohne Musik (der Sound kommt in TikTok dazu). **Keine Serie:** keine Folgennummer, keine Tag-Zählung, keine Rückgriffe.
Man versteht das Video beim ersten Sehen.

**Mit dem SO-HIGH-Catch** (Rückmeldung zur ersten Fassung: „Ohne den Spruch ist es eine 0815-Story“): Der vierte
Verdächtige bist DU, der SO-HIGH-Typ (rote Augen, Headset, Energydose), und der Refrain „Du bist so fucking high.“
kommt zweimal, mit Ranzoom, großem gelbem HIGH und Schlag.

## Geschichte

1. Oma hält dir die leere Dose hin: „Meine Plätzchen!“ Vier Verdächtige stehen vor der Messlatte.
   „Alle weg. Einer von diesen vier hat sie gegessen. Und einer davon bist du.“ (Kamera fährt auf dich)
   „Pass genau auf. Die Lösung ist im Bild versteckt.“
2. Fairer Fakt: Draußen schneit es seit Stunden. (Die Sepia-Rückblende „Vor zehn Minuten …“ ist für die
   Refrain-Fassung rausgeflogen, damit das Video unter 65 s bleibt.)
3. Fahndungsfoto und Aussage je Verdächtigem:
   - **#1 Bernd** (Mütze, Schal): „Ich war die ganze Zeit draußen. Lichterkette aufhängen.“
   - **#2 Gabi** (Handy): „Ich hab in der Küche telefoniert. Mit Tante Inge.“
   - **#3 Lena** (Schokolade im Gesicht, Goldpapier in der Hand): „Ich hab nur gemalt!“ Auf ihrem Bild: PAPA mit blauer Dose.
   - **#4 Du** (rote Augen, Headset, Energydose, auf dem Sofa): „Du sagst: Ich hab geschlafen. Ganz tief.“
     Dann ganz nah: „Drei Tage durchgezockt. Null Schlaf. Du bist so fucking high.“ (Refrain 1)
4. „Na? Wer war's? Schreib's in die Kommentare. Drei. Zwei. Eins.“ (Namensschilder über den Köpfen)
5. Auflösung mit Rückspulen und roten Kreisen: Es war Bernd. Auf seiner Mütze liegt keine einzige Flocke,
   und die Lichterkette liegt noch im Karton. Bernd: „Die waren halt so lecker.“
6. Falsche Fährten fair aufgelöst: Lenas Schokolade ist vom Nikolaus (Papier in der Hand), Gabi telefoniert immer
   noch mit Tante Inge.
7. Pointe: „Und das allerletzte Plätzchen? Das hat der Dackel.“ – „Hatte.“ Du sitzt auf dem Sofa und stemmst den
   Zimtstern wie einen Pokal hoch, der Dackel guckt hoch und knurrt (GRRR). „Du bist so fucking high.“ (Refrain 2)
   Am Ende: „RICHTIG GERATEN?“

Keine Drogen, kein Alkohol.

## Stimmen

Erzähler: Klon `tts_cache/entwurf/erzaehler_11.wav`. Figuren als Klone vorhandener Referenzen (`tts_cache/refs/`):
Oma = `omas-mondmission-tag1/voice/oma_ref.wav`, Bernd = papa, Gabi = mama_f4, Lena = lina. Du hast (wie in
SO HIGH) keine eigene Stimme, der Erzähler zitiert dich („Du sagst: …“). „high“ wird als „hai“ gesprochen.
Alle 22 Zeilen werden von Whisper (medium) fehlerfrei erkannt (WER 0). Alte Takes der ersten Fassung:
`tts_cache/takes_alt/vor_refrain/`.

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
EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py <ids> build build/frames_refrain   # zwei Prozesse
cp build/frames_refrain/punkte_*.json build/punkte/
$S/vx/bin/python sound.py
$S/vx/bin/python assemble.py build/frames_refrain
python3 make_cover.py <bildnummer>
```

`NUR_PUNKTE=1` berechnet nur die Bildpositionen (Namensschilder, rote Kreise) für alle Bilder, ohne zu rendern.

## Neu gegenüber SO HIGH

- Set `krimi` (`set_eltern.py`, `KRIMI = True`): echtes Westfenster mit Schneefall dahinter, Messlatte an der Südwand,
  Karton mit Lichterkette auf der Fensterbank, Lenas Bild und Wachsmalstifte auf dem Tisch, Energydosen am Sofa,
  volle Dose (Rückblende), Dackel mit Zimtstern im Maul.
- Figuren: Wollmütze, Schal, Schokolade im Gesicht (`figur.py`), Besetzung in `cast.py`.
- Schnitt (`assemble.py`): Sprecherfarben der Aussagen, Fahndungsfoto-Tafeln („#4 DU“), Namensschilder,
  VHS-Rückspulen mit „◀◀ ZURÜCK“, rote Kreise (Mütze, Karton, Goldpapier), Refrain-Effekt aus SO HIGH, Endschild.
- Handrequisite `keks` (`render_shot.py`): Zimtstern mit Zuckerguss auf beiden Seiten, Größe `s`.
- Ton (`sound.py`): Raumton, Kerzen, Wind hinter der Scheibe, tickende Uhr beim Mitraten, Auslöser bei den
  Fahndungsfotos, Countdown-Schläge mit Herzschlag, großer Schlag bei „Bernd“, Rückspulen, Pling bei jedem Kreis,
  Tante Inge aus dem Handy, kauender und knurrender Dackel, Schluck aus der Dose, Schlag am Ende jedes „high“.

## Prüfung (fertiges Video `out/wer_wars_omas_plaetzchen.mp4`, nicht im Repo)

Fassung mit SO-HIGH-Refrain (14.12.):
- Länge 64,1 s (über 60 s für Creator Rewards), 1080×1920, 30 fps, ohne Musik
- Lautheit −14,7 LUFS
- `aussprache_endmix.py`: 21 von 22 Zeilen exakt erkannt; die 22. („Und Nummer vier: du.“) schreibt Whisper als
  „und Nr. 4 Du.“, also dieselben Wörter in anderer Schreibweise
- Verdeckung: 0 von 165 Wörtern
- Kontaktbogen alle 2,5 s geprüft; „GRRR“ links über dem Dackel, Endpille „RICHTIG GERATEN?“ auf dem Hoodie (oben
  der hochgestemmte Zimtstern)
- Titelbild `out/titelbild.png`: Bild 151, du vor der Messlatte mit roten Augen, „Und einer davon bist du.“
  (`HOCH=0 TEXT_Y=1235 PILL_Y=330 python3 make_cover.py 151`); Alternative mit Oma: `out/titelbild_oma.png` (Bild 20)
- Erste Fassung ohne Refrain (62,97 s): `out/wer_wars_omas_plaetzchen_erste_fassung.mp4`
