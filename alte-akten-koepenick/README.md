# ALTE AKTEN · Fall 01: Köpenick (Testvideo)

Test vom 21.12.2026: Lässt sich der Stil des True-Crime-Kanals mit den roten Akten (Format „Akte 00X“) mit unseren
Werkzeugen nachbauen? Übernommen sind **nur Format und Stil**: 16:9-Bild mittig im Hochformat, darüber und darunter eine
unscharfe rote Kopie, alles rot getönt, große schmale Schrift (Schlagzeile, Unterzeile), Stempel, große Zahlen,
Sprecher über einem Beat mit 145 BPM, Schnitte im Takt.

**Nicht übernommen:** Geschichten, Fälle, Figuren, Bilder, Ton und Musik des Vorbilds. Deren Ton („Originalton“) enthält
die Stimme des Sprechers und lässt sich nicht nur als Beat verwenden. Deshalb gibt es hier einen **eigenen Beat**
(`beat.py`, komplett synthetisch, gleiches Tempo, eigene Melodie) und eine Fassung ganz ohne Beat zum Unterlegen in TikTok.

Fall: der Hauptmann von Köpenick (1906). Er ist über 100 Jahre her, betrifft keine lebende Person und kam beim Vorbild
nicht vor. Bilder sind gezeichnete Silhouetten und Szenen (`szenen.py`), keine Fotos.

## Fakten und Quellen (geprüft am 21.12.2026)

| Aussage im Video | Quelle |
|---|---|
| 16.10.1906, Schuhmacher Wilhelm Voigt, 57, besetzt in Hauptmannsuniform mit Soldaten das Rathaus Köpenick, Bürgermeister verhaftet | [Bezirksamt Treptow-Köpenick](https://www.berlin.de/ba-treptow-koepenick/ueber-den-bezirk/historisches/hauptmanngeschichte-1695077.php), [Wikipedia (en)](https://en.wikipedia.org/wiki/Wilhelm_Voigt) |
| Uniformteile beim Trödler zusammengekauft | [taz](https://taz.de/!364876), [visitBerlin](https://www.visitberlin.de/de/rathaus-koepenick) |
| zuletzt 15 Jahre Zuchthaus nach Einbruch in die Gerichtskasse | [Wikisource (Friedländer)](https://de.wikisource.org/wiki/Der_falsche_Hauptmann_von_K%C3%B6penick,_Wilhelm_Voigt) |
| Stadtkasse: „über 3.500 Mark“ (Quellen nennen 3.557,45 bzw. 4.002,37 Mark) | [taz](https://taz.de/!364876), [Wikipedia (en)](https://en.wikipedia.org/wiki/Wilhelm_Voigt) |
| Quittung, unterschrieben mit falschem Namen | [Wikisource](https://de.wikisource.org/wiki/Der_falsche_Hauptmann_von_K%C3%B6penick,_Wilhelm_Voigt) |
| Köpenick hatte kein Passamt | [taz](https://taz.de/!364876) |
| 1.12.1906 Landgericht Berlin II: vier Jahre Gefängnis | [LTO](https://www.lto.de/recht/hintergruende/h/rechtsgeschichte-historischer-kassenraub-hauptmann-von-koepenick), [Berliner Zeitung](https://www.berliner-zeitung.de/article/10407613) |
| 16.08.1908 vorzeitig entlassen, vom Kaiser begnadigt | [Bezirksamt, Pressemitteilung](https://www.berlin.de/ba-treptow-koepenick/aktuelles/pressemitteilungen/2021/pressemitteilung.1153348.php), [Wikipedia (en)](https://en.wikipedia.org/wiki/Wilhelm_Voigt) |
| seit 1996 Bronzefigur vor dem Rathaus | [Berliner Zeitung](https://www.berliner-zeitung.de/article/10407613), [visitBerlin](https://www.visitberlin.de/de/rathaus-koepenick) |

„Zehn Tage später gefasst“ (Festnahme am 26.10.1906) steht so in vielen Darstellungen; in den Suchergebnissen war
das Datum nicht wörtlich bestätigt.

## Dateien

| Datei | Inhalt |
|---|---|
| `story.py` | Sprechtext (25 Zeilen), Fakten im Kopf |
| `stimme.py` | Sprecher: Klon einer vorhandenen tiefen Stimme (Qwen3-TTS, lokal), Auswahl per Whisper |
| `timeline.py` | Takes schneiden, Wortzeiten, Zeilen auf Achteln des Beats (145 BPM) anlegen |
| `szenen.py` | 17 gezeichnete Hintergründe (Gasse, Soldaten, Rathaus, Zelle, Trödler, Zug, Amt, Kasse, Quittung, Zeitung …) |
| `karten.py` | je Zeile: Hintergrund, Kamerafahrt, Schrift, Stempel, Symbole, Zeitanker (Wortnummer) |
| `plan.py` | Karten mit absoluten Zeiten, Ereignisse für den Ton |
| `video.py` | Bilder 1080×1920, 30 fps: Feld, unscharfer Hintergrund, Pops, Stempel mit Aufprall, Glitch-Schnitte, Korn |
| `beat.py` | eigener Beat: Kick, 808, Halftime-Clap, Hi-Hats, Glocken-Arpeggio, Fläche; Aussetzer vor Titel und Wendung |
| `ton.py` | Mischung: Stimme, Beat (unter der Stimme abgesenkt), Wisch, Aufschlag, Zählwerk, Schreibmaschine, Pling |
| `cover.py` | Titelbild |

<!-- PRUEFUNG -->

## Ablauf

`S` = Werkzeugordner (`.claude/skills/unbekannte-nummer/scripts/setup.sh`).

```bash
REF=kramer QWEN_DTYPE=bf16 $S/qw/bin/python stimme.py klon $S/models/Qwen3-TTS-Base
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python stimme.py messen takes
QA_WHISPER=$S/models/whisper-medium REF=kramer $S/vx/bin/python stimme.py wahl
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python timeline.py
$S/vx/bin/python beat.py && $S/vx/bin/python ton.py
N=$(python3 -c "import json;print(int(json.load(open('timeline.json'))['dauer']*30)+1)")
for k in 0 1 2 3; do $S/vx/bin/python video.py $((k*N/4+1)) $(((k+1)*N/4)) & done; wait
ffmpeg -framerate 30 -i build/frames/f_%05d.jpg -i build/mix.wav -c:v libx264 -crf 18 -pix_fmt yuv420p \
  -c:a aac -b:a 192k -shortest -movflags +faststart out/alte_akten_koepenick.mp4
$S/vx/bin/python lautheit.py out/alte_akten_koepenick.mp4 build/mix.wav -14.0
```
