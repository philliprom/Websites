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
| Quittung, unterschrieben mit falschem Namen („v. Malzahn“) | [Wikisource](https://de.wikisource.org/wiki/Der_falsche_Hauptmann_von_K%C3%B6penick,_Wilhelm_Voigt) |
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
| `video.py` | Bilder 1080×1920, 30 fps: Feld, unscharfer Hintergrund, Pops, Stempel mit Aufprall, Glitch-Schnitte, grobes Korn, alter Film |
| `beat.py` | eigener Beat: Kick, 808, Halftime-Clap, Hi-Hats, Glocken-Arpeggio, Fläche; Aussetzer vor Titel und Wendung |
| `ton.py` | Mischung: Stimme, Beat (während jeder Zeile abgesenkt, Höhen stärker als Tiefen), Wisch, Aufschlag, Zählwerk, Schreibmaschine, Pling |
| `cover.py` | Titelbild |
| `pruefen.py` | Endkontrolle: jede Zeile im fertigen Video per Whisper |
| `machen.sh` | alles nach dem Vertonen in einem Lauf (Auswahl bis Lautheit) |

## Prüfung der fertigen Fassung (21.12.2026)

| Punkt | Ergebnis |
|---|---|
| Länge, Format | 100,4 s, 3.011 Bilder, 1080×1920, 30 fps, H.264 (höchstens 8 Mbit/s), je ca. 103 MB |
| Lautheit | beide Fassungen −14,0 LUFS (Spitze −2,1 dBTP mit Beat, −1,7 dBTP ohne Beat) |
| Aussprache (`pruefen.py`, Fassung mit Beat) | **25 von 25 Zeilen exakt erkannt** (Whisper medium) |
| Beat | 145 BPM, Zeilen setzen auf Achteln ein, Aussetzer vor dem Titel „KÖPENICK“ und vor „GIBT ES NICHT“ |
| Kontaktbogen (alle 4 s) | keine Überdeckung von Schrift und Bild, FOLGEN-Knopf mit Pfeil am Ende |

Was beim Prüfen auffiel und behoben wurde:

- **„Köpenick“ in l23 ging im Beat unter** (zuerst 24/25 Zeilen; ohne Beat war die Zeile exakt). Hi-Hats, Clap und
  Glocke waren auf dem leisen Zeilenende so laut wie die Stimme. Jetzt senkt `ton.py` den Beat während jeder Zeile ab:
  die Höhen um 15 dB, Kick und 808 nur um 8 dB. In den Pausen läuft er voll.
- **Datei 705 MB groß** (56 Mbit/s), weil das Filmkorn pixelfein rauschte. Jetzt ist das Korn gröber (2×2) und
  schwächer, die Bitrate auf 8 Mbit/s begrenzt: 103 MB, im Bild kein Unterschied.
- **Vier Karten mit Überdeckungen:** Zellenfenster unter „FÜR EINEN EINBRUCH“, Passamt-Schild an „SEIN ZIEL:“,
  Quittung links angeschnitten mit dem Stempel auf der Unterschrift, Zeitungen unter „DIE WELT LACHT.“. Fenster,
  Schild und Zeitungen sind verschoben, die Quittung zeigt jetzt die falsche Unterschrift „v. Malzahn“ neben dem
  Stempel „FALSCHER NAME“.
- **Sprecher:** Klon der vorhandenen Stimme „kramer“, zwei Takes je Zeile, für l01, l02, l15, l20, l24 und l25 je zwei
  weitere. Alle gewählten Takes werden Wort für Wort richtig erkannt. Die schwächsten Wörter sind Eigenheiten von
  Whisper (erstes Wort „Ein“/„Und“, Ziffern bei „3.500“ und „4“), keine Aussprachefehler. Für l01 ist von Hand der
  abgehackte Take gesetzt („Ein Schuster. Vorbestraft.“, `FEST` in `stimme.py`).
- **Text l25:** „Dann folg dem Kanal“ wurde als „folgt“ erkannt und heißt jetzt „Dann folge dem Kanal“.
- **Titelbild:** Bild bei 9,0 s (Karte „1 TAG / EIN GANZES RATHAUS“) mit der Schlagzeile „EIN SCHUSTER / BESETZT EIN
  RATHAUS“; Schrift im mittleren 3:4-Bereich, den TikTok im Profil zeigt.

## Ablauf

`S` = Werkzeugordner (`.claude/skills/unbekannte-nummer/scripts/setup.sh`).

```bash
REF=kramer QWEN_DTYPE=bf16 $S/qw/bin/python stimme.py klon $S/models/Qwen3-TTS-Base
bash machen.sh $S          # messen, wählen, Zeitleiste, Beat, Ton, Bilder (4 Prozesse), beide Fassungen, -14 LUFS
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python pruefen.py out/alte_akten_koepenick.mp4
$S/vx/bin/python cover.py 9.0
```
