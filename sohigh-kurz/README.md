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
- Keine Musik (den Sound legt TikTok darunter), nur wenige Geräusche, die man im Bild sieht. Pegel wie in den gut gelaufenen Folgen
  vom Dezember: insgesamt um −47 dB, Akzente um −30 dB je Zehntelsekunde (Stimme −21 dB). Unter −50 dB hört man am Handy nichts.
- Was schon groß auf einem Schild steht, kommt nicht noch einmal als Untertitel darüber (`OHNE`, `CAP_X_AB` in `schnitt.py`).
- Untertitel liegen nie auf Augen, Mund oder einem Schild, das zum Witz gehört. Vor dem Schnitt mit `pruefen/vorschau.py` ansehen und je
  Einstellung verschieben (`CAP_Y_AB`). Trifft die Spracherkennung eine Wortgrenze nicht, hilft `WORTZEIT` in `story.py` (Kurve: `werkzeug/huelle.py`).
- Keine Drogen, kein Alkohol („high“ kommt nur vom Schlafmangel), keine Marken, keine echten Personen, keine fremden Figuren.
- Am Ende jede Einstellung einmal groß ansehen: Erinnert jemand an eine bekannte Figur (das Nachbarskind trug zuerst rote Jacke und
  blau-gelbe Bommelmütze)? Wirkt eine Armhaltung zum gesprochenen Wort unfreiwillig komisch?

## Folgen

| Ordner | Titel | Für | Pointe |
|---|---|---|---|
| `folgen/umtausch/` | „Du hast gerade deine Oma umgetauscht“ | 2.1., 13 Uhr | Oma kostet 28 €, der Gutschein ist 40 € wert: „Zwölf Euro Gewinn.“ „Und Montag bringen wir Opa!“ |
| `folgen/schneemann/` | „Du hast einem Fremden das Leben gerettet“ | 2.1., gegen 18:30 Uhr | Der Fremde ist der Schneemann der Nachbarskinder, und du isst gerade seine Nase |
| `folgen/schule/` | „Du bist gerade in eine Schule eingebrochen“ | 3.1., 13 Uhr | Es ist Sonntag, es sind Ferien, und deinen Abschluss hast du seit zwei Jahren: „Egal. Du bleibst sitzen.“ |
| `folgen/kamin/` | „Du hast gerade eine ganze Familie aus den Flammen gerettet“ | 3.1., gegen 18:30 Uhr | Gebrannt hat nur das Kaminfeuer im Fernseher: „Hey! Ich guck das noch!“ |
| `folgen/chef/` | „Du hast gerade deinen Chef gefeuert“ | 4.1., 13 Uhr | Du arbeitest hier gar nicht, du musstest nur aufs Klo |
| `folgen/gassi/` | „Du gehst gerade mit dem Staubsauger Gassi“ | 4.1., gegen 18:30 Uhr | Der echte Dackel steht auf der Ladestation, achtzig Prozent |
| `folgen/paket/` | „Du hast dich gerade selbst verschickt“ | 5.1., 13 Uhr | Oma fragt beim Nachbarn nach ihrem Paket: „Nö.“ |
| `folgen/bank/` | „Du hast aus Versehen eine Bank überfallen“ | 5.1., gegen 18:30 Uhr | Zwei Löcher in die Mütze geschnitten, schon packt die Bank alles ein. Und draußen wartet „dein Taxi. Mit Blaulicht.“ |
| `folgen/koenige/` | „Du hast gerade drei Könige ausgeraubt“ | 6.1., 13 Uhr | Der Segen an der Tür ist für dich das WLAN-Passwort |
| `folgen/baum/` | „Du hast gerade deinen Papa aus dem Fenster geworfen“ | 6.1., gegen 18:30 Uhr | „Wo ist denn Papa?“ „Der bringt den Müll raus.“ |

Endkontrolle am fertigen Video (`werkzeug/kontrolle.sh`, Stand 2.1.2027). „Sätze“ = von der Spracherkennung wortgenau verstanden;
Abweichungen sind nur andere Schreibweisen von Zahlen, wenn nichts anderes dabeisteht. Blitze: größter Bildanteil, Grenze 25 %.
Fehlende Texturen: in allen Folgen 0 Bilder.

| Folge | Länge, Bilder | Sätze | Pausen im Satzfluss | Lautheit, Spitze | Geräusche (Stimme) | Blitze |
|---|---|---|---|---|---|---|
| Umtausch | 28,97 s, 869 | 10 von 10 | 0,22 bis 0,27 s | −14,1 LUFS, −1,9 dBTP | −47,1 dB (−20,4) | 3,6 % |
| Schneemann | 29,23 s, 877 | 9 von 9 | 0,23 bis 0,30 s | −14,1 LUFS, −1,8 dBTP | −46,9 dB (−21,9) | 4,9 % |
| Schule | 27,00 s, 810 | 7 von 9 | 0,22 bis 0,24 s | −14,1 LUFS, −1,8 dBTP | −47,4 dB (−20,2) | 11,2 % |
| Kamin | 25,47 s, 764 | 5 von 7 (einmal „Dann“ statt „Da“) | 0,22 bis 0,29 s | −14,1 LUFS, −1,8 dBTP | −45,9 dB (−23,1) | 16,6 % |
| Chef | 26,23 s, 787 | 7 von 8 | 0,23 bis 0,27 s | −14,2 LUFS, −1,7 dBTP | −45,3 dB (−20,5) | 16,6 % |
| Gassi | 24,87 s, 746 | 6 von 8 | alle bis 0,22 s | −14,2 LUFS, −1,7 dBTP | −45,3 dB (−20,4) | 14,1 % |
| Paket | 24,10 s, 723 | 7 von 7 | 0,25 bis 0,29 s | −14,2 LUFS, −2,0 dBTP | −43,5 dB (−21,4), am lautesten ist die Paketlawine nach dem letzten Wort | 10,4 % |
| Bank | 24,98 s, 749 | 7 von 7 | 0,27 bis 0,35 s | −14,1 LUFS, −1,7 dBTP | −45,4 dB (−20,2) | 6,9 % |
| Drei Könige | 24,36 s, 731 | 7 von 7 | 0,22 bis 0,23 s | −14,2 LUFS, −1,8 dBTP | −45,2 dB (−21,1) | 9,8 % |
| Papa aus dem Fenster | 22,83 s, 685 | 7 von 7 | 0,23 s | −14,2 LUFS, −1,9 dBTP | −45,4 dB (−20,2) | 3,6 % |

## Eine neue Folge

`folgen/<name>/` anlegen mit:

| Datei | Inhalt |
|---|---|
| `story.py` | Zeilen, Sprecher, Hervorhebungen, Schilder; `FEST` legt einzelne Aufnahmen von Hand fest, `TEMPO = {"p02": 1.07}` zieht eine zu langsame Zeile an (Tonhöhe bleibt), `ENDE` = Standzeit nach dem letzten Wort |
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

`QA_WHISPER` braucht auch `timeline.py`. Skripte für Warteschlange, Testbilder, Schnitt und Endkontrolle in einem Rutsch liegen in `werkzeug/`
(Beschreibung in `werkzeug/LIESMICH.md`). Titelbild von einem eigenen Standpunkt: `KAMERA="x,y,z,zielx,ziely,zielz,brennweite"` vor
`render_shot.py standbild <shot:t> folgen/$FOLGE/build <bild.png>`, danach `make_cover.py <bild.png>`.

## Was beim Bauen zählt

**Kulissen (`kulissen.py`)**
- Fertige Bausteine: `bild`, `wand` (mit Löchern für Türen und Fenster), `rahmen`, `tuerblatt`, `haus`, `schneeland`, `himmel_rund`, `deckenlampe`,
  `wimpel`, `scherben`, `sitzbank`.
- Alles aus `bauen()` wird fest verschmolzen. Was sich bewegt oder blinkt, muss `beweglich()` zurückgeben, auch Unterteile wie Blaulichter.
- `SETLOOK[set]["licht"] = "kamera"`: Das Licht geht mit der Kamera mit, Gesichter sind in jeder Einstellung hell. Helle Decken brauchen Farbwerte über 1,
  zum Beispiel `(1.50, 1.46, 1.37)`. Flächen, die keinen Schatten werfen sollen, stehen in `OHNE_SCHATTEN`.
- Zwei Flächen auf gleicher Höhe flackern: Bilder mindestens 1 cm vor ihr Brett setzen, Rahmen tiefer als die Wand.
- Ferne Bilder klein und mit großen Formen zeichnen (340 bis 620 Pixel breit), sonst flimmern sie.
- `T.mat(name, farbe)` mit einem schon benutzten Namen färbt alles um, was diesen Namen trägt.

**Einstellungen (`regie.py`)**
- `figur()` setzt Blick, Mund, Augen, Brauen und Arme bei `c.t0`. Eigene Schlüssel müssen ebenfalls bei `c.t0` oder später liegen, sonst gehen sie unter.
- `extra` einer Figur ist eine Liste: anhängen, nie überschreiben. Gelenke heißen `<Figur>_schulter_l`, `_ellbogen_r`, `_kopf`, `_torso`.
- Dinge in der Hand: `c.halte(…, "objekt", name=…, welt=dict(vorn="kamera", griff=…))` richtet sie einmal zur Kamera aus, danach hängen sie fest an der Hand.
- Fallende und liegende Figuren: `lage()` und `schraeg()` in `folgen/baum/shots.py` und `folgen/paket/shots.py`.
- Seitliche Kamerafahrten vor Fassaden mit Fenstern blitzen zu stark (Grenze 25 % des Bildes). Besser vor der Figur herfahren, mit halbem Tempo.
- Hände immer messen (`HAENDE=1 ORTE=<Name>` bei `standbild`) und im Testbild ansehen: Liegt eine Hand ungewollt auf jemand anderem?

## Prüfen (`pruefen/`)

| Werkzeug | Was es zeigt |
|---|---|
| `vorschau.py <ziel.jpg> <spalten> <zeiten\|alle:0.5\|test>` | fertige Bilder mit Schrift, Blasen und den Linien der sicheren Zone; `test` nimmt Probebilder |
| `laute.py [aufnahme …]` | Aussprache Laut für Laut |
| `aussprache.py <video>` | jede Zeile im fertigen Video mit Spracherkennung |
| `tonhoehe.py <folge> …` | mittlere Tonhöhe jeder Erzählzeile und Abstand zum Mittel der Folge: Ausreißer über 3 Halbtöne klingen „verstellt“ |
| `stille.py` | alle Pausen über 0,22 s |
| `geraeuschpegel.py` | wie laut die Geräusche gegen die Stimme sind, mit Zeitpunkt |
| `koepfe.sh` | ob Untertitel auf einem Gesicht liegen |
| `pink.py` | fehlende Texturen in allen Bildern |
| `ende.sh <video>` | Format, Lautheit, Blitze, Kontaktbogen und Aussprache in einem Lauf |
