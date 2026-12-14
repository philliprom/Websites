# SO HIGH · Folge 8 („Der dritte Advent“)

Achte Folge im Format von Folge 1–7. Ein Erzähler spricht dich direkt an („Du …“), jeder Satz hat einen eigenen
Schnitt, die Untertitel laufen Wort für Wort, der Refrain **„Du bist so fucking high.“** kommt dreimal (Anfang, Mitte,
Ende). Format und Stil sind von einem TikTok-Vorbild inspiriert. Geschichte, Figuren, Bilder und Geräusche sind eigen.
**Diese Folge gibt es nur ohne Musik:** den Sound legt der Kanal in TikTok darunter. Tag = Datum: Folge 8 ist Tag 13
und erscheint am 13. Dezember, dem dritten Advent.

**Inhalt:** Tag dreizehn ohne Schlaf. Dritter Advent: Kaffee und Kuchen bei Oma. Mama hat geschrieben: 15 Uhr,
Hausnummer 31. Du bist pünktlich, zum ersten Mal. Eine Frau macht auf, Tante Gabi. Sie freut sich so, sie kriegt kein
Wort raus. Du drückst sie ganz fest, sie wird ganz steif. Gerührt. Am Tisch die Kleinen, echt gewachsen, und irgendwie
neue Gesichter. Onkel Bernd fragt: „Wer sind Sie denn?“ Jedes Jahr derselbe Witz. Du lachst, er nicht. An der Wand
Familienfotos, du bist auf keinem mehr drauf. Enterbt. Oma hat sich einen Dackel geholt, der knurrt dich an. Tante
Gabi telefoniert ganz leise und guckt dich an, bestimmt mit Mama. Dann klingelt dein Handy: Mama. „Schatz… wo bleibst
du denn? Wir sitzen alle bei Oma.“ Du sagst: Ich sitz doch bei Oma, sie bringt gerade den Kaffee. „Schatz… Oma sitzt
neben mir.“ Oma wohnt in der 31. Du bist in der 13. Und Tante Gabi hat nicht mit Mama telefoniert (Blaulicht). Du
nimmst noch ein Stück, für den Weg. Du bist so fucking high.

Keine Drogen, kein Alkohol: „high“ kommt nur vom Schlafmangel und den Energydrinks.

## Rezept (aus der Auswertung von Folge 3–7)

- **Die ersten 20 Sekunden versteht man ohne Vorwissen:** Refrain ab Sekunde 0, Uhr-Schild „312 STUNDEN“, die
  Kaffeetafel von oben, Mamas Nachricht mit „Hausnummer 31!“. Kein Rückgriff am Anfang.
- **Der Witz geht auf dich:** Du deutest jede Reaktion falsch (Gabi erstarrt = gerührt, „Wer sind Sie denn?“ = Witz,
  keine Fotos von dir = enterbt). Bestes Format aus Folge 3.
- **Wendung spät, mit fairen Hinweisen:** Dass du im falschen Haus sitzt, kommt erst mit Mamas „Oma sitzt neben mir.“
  Die Hinweise:
  - die Nachricht „Hausnummer 31!“ und groß die 13 neben der Klingel (02a, 02b);
  - Gabi erschrickt an der Tür, wird bei der Umarmung steif, „neue Gesichter“ am Tisch, „Wer sind Sie denn?“;
  - auf allen Familienfotos ist dieselbe fremde Familie, eins davon vor der Tür mit der 13;
  - der Dackel knurrt, Gabi telefoniert heimlich in der Küchentür.
- **Zweite Pointe nach der Wendung:** Gabi hat nicht mit Mama telefoniert, sondern mit der Polizei (Sirene,
  Blaulicht), und du nimmst noch ein Stück Torte für den Weg.
- **Rückgriff nur als Bonus am Ende:** Die fremde Oma mit der Kaffeekanne ist die Oma aus den früheren Folgen, die sich
  immer bekreuzigt (sie tut es auch hier).
- **Länge über 60 s** (Creator Rewards): kurze Pausen auf den Pointen statt mehr Text.
- **Beschreibung mit „Markier jemanden“-Aufruf** und angepinntem Kommentar als Auswahlfrage („Ab wann wusstest du es?“).

## Ergebnis

| Datei | Inhalt |
|---|---|
| `out/so_high_folge8_ohne_musik.mp4` | fertiges Video, Ton nur Stimmen und Geräusche (nicht im Repo) |
| `out/titelbild.png` | Titelbild („KEINER ERKENNT IHN.“, verrät die Wendung nicht) |
| `out/beschreibung.txt` | Beschreibung mit „Markier jemanden“-Aufruf und Hashtags |
| `out/kommentar.txt` | angepinnter Kommentar als Auswahlfrage |

- 63,9 s, 1080×1920, 30 fps, H.264 und AAC. 29 Einstellungen, 1.916 Einzelbilder.
- Lautheit −14,7 LUFS, Spitze −1,7 dBTP (wie Folge 3 bis 7).
- Whisper-Endkontrolle (`aussprache_endmix.py`): **14 von 14 Zeilen exakt**.
- Maskierungsprüfung: kein Geräusch näher als 10 dB an der Stimme. Gemeldet wird nur „Und“ in p11: Whisper lässt das
  Wort schon in der eingefügten Pause nach „13.“ beginnen, dort liegt der kurze Tusch. Gesprochen wird „Und“ erst
  danach (Pegel der Stimme gemessen); die Sirene setzt nach dem Wort ein.
- Kontaktbogen alle 2 s geprüft: Untertitel lassen Gesichter, Handy, Hausnummer und Dackel frei (eigene Höhe je
  Einstellung), „GRRR“ am Dackelkopf, „TATÜTATA“ über dem blauen Fenster, alles im sicheren Bereich y 288–1248.

## Ablauf (Befehle aus diesem Ordner)

`S` ist der Ordner mit den Werkzeugen aus `.claude/skills/unbekannte-nummer/scripts/setup.sh`.

```
python3 tex_folge8.py                                                     # Hausnummer 13, Handy (Nachricht, Anruf)
REF=erzaehler_11 QWEN_DTYPE=bf16 $S/qw/bin/python stimmen.py klon $S/models/Qwen3-TTS-Base
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python stimmen.py messen
REF=erzaehler_11 QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python stimmen.py wahl
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python timeline.py
EGL_PLATFORM=surfaceless $S/bl/bin/python build_base.py nachbarn build/nachbarn.blend
EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py liste build build/test
for k in 1 2 3 4 5; do FOTOS=1 EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py standbild foto_$k:$((99+k)).5 build build/foto_$k.png; done
python3 fotos_schneiden.py                                                # assets/foto_1..5.png (Fotowand)
EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py <ids> build build/frames   # zwei Prozesse
$S/vx/bin/python sound.py                                                 # build/mix_ohne_musik.wav
python3 assemble.py build/frames                                          # out/so_high_folge8_ohne_musik.mp4
HOCH=150 TEXT_Y=1090 python3 make_cover.py 1210                           # out/titelbild.png
```

## Dateien, die sich gegenüber Folge 7 geändert haben

- `story.py`: 14 Zeilen (12 Erzähler, 2 Mama am Telefon), Schilder (312 STUNDEN, GRRR, MAMA, TATÜTATA), gelbe Wörter,
  Refrain dreimal.
- `stimmen.py`: Mama als Klon ihrer Stimme aus Folge 4; `FEST` legt bei „Schatz… Oma sitzt neben mir.“ die Aufnahme mit
  hörbarer Pause nach „Schatz“ fest (die schnellste klang wie „Schatzoma“). `asr.py`: Zahlen 15 und 31.
- `tex_folge8.py`: Hausnummernschild 13, Handy mit Mamas Nachricht („Hausnummer 31!“), Anruf-Bildschirm.
- `set_eltern.py`: Variante `nachbarn` (Haus Nr. 13): grüne Haustür, Kaffeetafel mit Tischdecke, Torte, Tassen und
  Kuchenstücken, Adventskranz mit drei brennenden Kerzen, Fotowand, geschmückter Baum, Küche hinter der Ostwand,
  Dackel, Blaulicht vor dem Westfenster. Flächen an der Westwand zeigen jetzt in den Raum (sonst werden sie wegen der
  Rückseiten-Ausblendung nicht gezeichnet).
- `props.py`: Kuchenstück, Torte auf Etagere, Kaffeetasse, Kaffeekanne, Plätzchenteller.
- `cast.py`, `build_base.py`: Tante Gabi, Onkel Bernd, Oma, drei Kinder; Set `nachbarn`.
- `anim.py`: Posen „steif“ und „zeigen_hinten“; `render_shot.py`: Kuchenstück und Kaffeekanne als Requisiten,
  `ORTE=…`/`MATRIX=1` geben beim Standbild Weltlagen aus (zum Ausrichten von Handy und Kamera).
- `shots.py`: 29 Einstellungen und fünf Familienfotos (`FOTOS=1`); `fotos_schneiden.py` schneidet sie für die Rahmen zu.
- `timeline.py`: Pausen vor Mamas Pointe und nach „Du bist in der 13.“ (63,9 s).
- `sound.py`: Mama mit Telefonfilter, Türklingel, Klinke, Knurren und Wuff, Handyvibration und Klingelton, Gluckern,
  Plattenkratzer, Tusch auf die 13, Sirene von draußen; drinnen Wanduhr und Kerzenknistern, draußen Wind.
- `assemble.py`: Untertitelhöhen je Einstellung, Mamas Wörter rosa, Blaulicht-Flackern im Takt des Fensters,
  draußen kalter Wintertag.
