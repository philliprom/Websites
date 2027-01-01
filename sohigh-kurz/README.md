# SO HIGH · Kurzfolgen (25 bis 30 Sekunden)

Gemeinsamer Werkzeugkasten für kurze Folgen der Serie. Anlass (1.1.2027): „Wir müssen die Videos aktuell noch gar nicht über
1 Minute machen … in der Nische bleiben und vielleicht auch so 2 Videos mal am Tag posten“. Ab 10.000 Followern geht es wieder
auf gut eine Minute. Zahlen und Entscheidung stehen in `../KANAELE.md`, Abschnitt „Kürzer, in der Nische, zwei am Tag“.

Look, Figuren und Erzählstimme sind die der langen Folgen (zuletzt `../sohigh-neujahrsmorgen/`). Jede Folge ist ein eigener Ordner
unter `folgen/`, alle Werkzeuge liegen hier und werden nicht mehr kopiert.

## Rezept der kurzen Folge

- **Eine** Idee, **eine** fiese Pointe. Sekunde 0: „Du bist so fucking high, du hast gerade …“ und das absurde Bild dazu.
- Danach „Tag N ohne Schlaf“, dann ein Irrtum, den man vor der Hauptfigur durchschaut. Die Pointe ist der letzte Satz.
- 75 bis 85 Wörter, 20 bis 22 Einstellungen, im Schnitt 1,4 s. Kein Aufruf zum Folgen, keine Fortsetzung.
- Keine Musik (den Sound legt TikTok darunter), nur wenige, leise Geräusche, die man im Bild sieht.
- Keine Drogen, kein Alkohol („high“ kommt nur vom Schlafmangel), keine Marken, keine echten Personen, keine fremden Figuren.

## Folgen

| Ordner | Titel | Für | Pointe |
|---|---|---|---|
| `folgen/umtausch/` | „Du hast gerade deine Oma umgetauscht“ | 2.1., 13 Uhr | Oma kostet 28 €, der Gutschein ist 40 € wert: „Zwölf Euro Gewinn.“ „Und Montag bringen wir Opa!“ |
| `folgen/schneemann/` | „Du hast einem Fremden das Leben gerettet“ | 2.1., gegen 18:30 Uhr | Der Fremde ist der Schneemann der Nachbarskinder, und du isst gerade seine Nase |

## Eine neue Folge

`folgen/<name>/` anlegen mit:

| Datei | Inhalt |
|---|---|
| `story.py` | Zeilen, Sprecher, Hervorhebungen, Schilder; `FEST` legt einzelne Aufnahmen von Hand fest |
| `tex.py`, `assets/` | gezeichnete Oberflächen (Schilder, Teppich, Zettel) |
| `set_*.py`, `kulisse.py` | Schauplatz, bewegliche Teile, zusätzliche Figuren |
| `shots.py` | Einstellungen (`from regie import *`), Zeiten hängen an den gesprochenen Wörtern |
| `schnitt.py` | Sprechblasen, Schilder, Farbe, Extras im Schnitt, `TITELBILD` |
| `geraeusche.py` | Räume der Sprecher, Geräusche |

Befehle (`S` = Ordner mit den Umgebungen `qw` Sprachmodell, `vx` Whisper und Ton, `zn` Lautprüfung, `bl` Blender-Python und `models`):

```
export FOLGE=<name> QA_WHISPER=$S/models/whisper-medium EGL_PLATFORM=surfaceless
QWEN_DTYPE=bf16 $S/qw/bin/python -B stimmen.py klon $S/models/Qwen3-TTS-Base [zeile …]   # VAR="5:0.9,6:0.8" = weitere Aufnahmen
$S/vx/bin/python -B stimmen.py messen && $S/vx/bin/python -B stimmen.py wahl
WERKZEUG=$S $S/zn/bin/python -W ignore -B pruefen/laute.py                              # Laut für Laut
$S/vx/bin/python -B timeline.py                                                          # PROV=1 = Schätzung ohne Stimmen
$S/bl/bin/python -W ignore -B render_shot.py liste . .
$S/bl/bin/python -W ignore -B build_base.py <set> folgen/$FOLGE/build/<set>.blend
GUETE=1080:FXAA $S/bl/bin/python -W ignore -B render_shot.py <id,id,…> folgen/$FOLGE/build folgen/$FOLGE/build/frames   # in 2–3 Prozessen
$S/vx/bin/python -B sound.py
$S/vx/bin/python -B assemble.py folgen/$FOLGE/build/frames teil <0|1|2> 3   # drei Teile gleichzeitig, danach: fertig 3
$S/vx/bin/python -B lautheit.py <video.mp4> folgen/$FOLGE/build/mix_ohne_musik.wav -14.0
$S/vx/bin/python -B make_cover.py <bildnummer|standbild.png>
```

## Prüfen (`pruefen/`)

| Werkzeug | Was es zeigt |
|---|---|
| `vorschau.py <ziel.jpg> <spalten> <zeiten\|alle:0.5\|test>` | fertige Bilder mit Schrift, Blasen und den Linien der sicheren Zone; `test` nimmt Probebilder |
| `laute.py [aufnahme …]` | Aussprache Laut für Laut |
| `aussprache.py <video>` | jede Zeile im fertigen Video mit Spracherkennung |
| `stille.py` | alle Pausen über 0,22 s |
| `koepfe.sh` | ob Untertitel auf einem Gesicht liegen |
| `pink.py` | fehlende Texturen in allen Bildern |
| `ende.sh <video>` | Format, Lautheit, Blitze, Kontaktbogen und Aussprache in einem Lauf |
