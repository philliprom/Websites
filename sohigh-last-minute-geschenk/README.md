# SO HIGH · „Das Last-Minute-Geschenk“

Eine Einzelfolge für den 21. Dezember im bekannten Format:
- Ein Erzähler spricht dich direkt an („Du …“), und jeder Satz hat einen eigenen Schnitt.
- Die Untertitel laufen Wort für Wort.
- Der Refrain **„Du bist so fucking high.“** kommt dreimal (Anfang, beim Klebeband, ganz am Schluss), jedes Mal mit
  Ranzoom und gelbem HIGH.
- Am Ende steht ein **Aufruf zum Folgen**, gesprochen von einer Figur der Geschichte (Oma).

Die Geschichte ist abgeschlossen und ohne Vorwissen verständlich: Kurz vor Heiligabend kauft man die Geschenke dort,
wo noch offen ist, und alle anderen hatten dieselbe Idee.
**Diese Folge gibt es nur ohne Musik:** Den Sound legt der Kanal in TikTok darunter.

**Inhalt:**

1. 23. Dezember, 23:41 Uhr. Nur noch die Tankstelle hat offen. Du bist seit drei Tagen wach und hast noch kein
   einziges Geschenk.
2. Du kaufst ein:
   - für Oma Scheibenwischwasser, „damit sie endlich wieder klar sieht“
   - für Mama einen Duftbaum, „ein Weihnachtsbaum, der nicht nadelt“
   - für Papa ein Starthilfekabel, „damit er morgens endlich anspringt“
   - für den Dackel eine Bockwurst, die du auf dem Heimweg selbst isst
   - für dich ein Nackenkissen, für die Schlange
3. An der Kasse steht die halbe Stadt. Der Bürgermeister kauft am 23. einen Adventskalender („NOCH 1 TÜRCHEN“), ganz
   vorne zahlt Oma alles in Kleingeld, und der Kassierer schläft beim Zählen ein.
4. Geschenkpapier gibt es nicht, also wickelst du alles in Klebeband.
5. Heiligabend: Oma kriegt Scheibenwischwasser und schenkt dir Scheibenwischwasser. Mama schenkt dir einen Duftbaum,
   Papa ein Starthilfekabel. Rückblick: Die ganze Familie stand mit dir in der Schlange. Und keiner hat ein Auto
   („AUTOS: 0“).
6. Nur der Dackel freut sich, über die leere Klebebandrolle. Und du schläfst schon im Nackenkissen.
7. Zum Schluss fragt Oma: „Und du? Was war dein schlimmstes Geschenk in letzter Minute? Und folg ihm, sonst kriegst du
   nächstes Jahr wieder Scheibenwischwasser.“ Dabei stemmt sie den Kanister hoch.

Keine Drogen, kein Alkohol: „high“ kommt nur vom Schlafmangel. Keine Marken: Tankstelle, Kanister, Kabel, Duftbaum
und Kasse sind ohne Namen und Logos. Der Gamer bleibt ohne Namen.

## Rezept

- **In jedem Satz ein greifbares Bild:** der Kanister neben deinem Kopf, der Duftbaum unter der Nase, das
  Starthilfekabel mit den Polzangen, der Biss in die Bockwurst, das Nackenkissen, die Schlange quer durch den Laden,
  Omas Münzen auf der Theke, die drei silbernen Klebeband-Klumpen, die Familie auf dem leeren Vorplatz.
- **Doppelte Pointe:** Erst sieht man, dass alle dieselben Geschenke haben, dann im Rückblick, warum.
- **Kommentar-Frage:** Oma fragt nach dem schlimmsten Geschenk in letzter Minute. Der angepinnte Kommentar gibt
  Antworten vor.
- **Aufruf zum Folgen in der Geschichte:** Oma spricht ihn. Die gelbe FOLGEN-Pille mit wippendem Pfeil zum
  Profilbild erscheint in der Pause vor „Und folg ihm“.
- **Länge über 60 s** (76,3 s, Creator Rewards).

## Ergebnis

| Datei | Inhalt |
|---|---|
| `out/so_high_last_minute_geschenk_ohne_musik.mp4` | fertiges Video, Ton nur Stimmen und Geräusche (nicht im Repo) |
| `out/titelbild.png` | Titelbild „ALLE GESCHENKE VON DER TANKE“ |
| `out/beschreibung.txt` | Beschreibung mit Kommentar-Frage, Aufruf zum Folgen und Hashtags |
| `out/kommentar.txt` | angepinnter Kommentar mit Antworten zur Auswahl |

## Prüfung der fertigen Fassung (21.12.2026)

- **Bilder:** 2289 von 2289 (76,3 s bei 30 fps), keine Lücken.
- **Lautheit:** −14,1 LUFS, echte Spitze −1,8 dBTP (`lautheit.py … -14.0`).
- **Aussprache im Endmix** (`aussprache_endmix.py`): 16 von 18 Zeilen exakt. Die beiden Abweichungen sind nur
  Schreibweisen der Erkennung („23. Dezember“ statt „Dreiundzwanzigster Dezember“, „am 23.“ statt „Am dreiundzwanzigsten“),
  gesprochen ist es richtig.
- **Kontaktbogen** (alle 2 s) und Einzelbilder an den Schildern: „NOCH 1 TÜRCHEN“ über dem Kopf des Bürgermeisters,
  „KLIMPER“ auf Brusthöhe des Kassierers, „AUTOS: 0“ oben über der Familie. Kein Schild verdeckt ein Gesicht.
- **Korrekturen nach dem Vollrendern:** 10a/10b neu gerendert (größere Münzen, Kamera links von Oma, damit die Münzen
  sichtbar sind). Titelbild mit `RUNTER=120` (Kopf ganz unter der Schlagzeile).

## Ablauf (Befehle aus diesem Ordner)

`S` ist der Ordner mit den Werkzeugen aus `.claude/skills/unbekannte-nummer/scripts/setup.sh`.

```
REF=erzaehler_11 QWEN_DTYPE=bf16 $S/qw/bin/python stimmen.py klon $S/models/Qwen3-TTS-Base
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python stimmen.py messen
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python stimmen.py wahl
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python timeline.py
EGL_PLATFORM=surfaceless $S/bl/bin/python build_base.py tanke build/tanke.blend   # ebenso zimmerpack, bescherung
EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py liste build build/test
EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py <ids> build build/frames   # drei Prozesse
$S/vx/bin/python sound.py                                                 # build/mix_ohne_musik.wav
$S/vx/bin/python assemble.py build/frames                                 # out/so_high_last_minute_geschenk_ohne_musik.mp4
$S/vx/bin/python lautheit.py out/so_high_last_minute_geschenk_ohne_musik.mp4 build/mix_ohne_musik.wav -14.0
$S/vx/bin/python make_cover.py <bildnummer>                               # out/titelbild.png
```

Prüfhilfen:
- `HAENDE=1` vor `render_shot.py standbild …` druckt je Bild Lage, Handfläche und Fingerrichtung beider Hände und,
  für Requisiten mit `welt=…`, den Griffpunkt und den Drehpunkt.

## Dateien, die sich gegenüber „In dieser Stadt schläft keiner“ geändert haben

- `story.py`: 18 Abschnitte, 17 Erzähler und 1 Oma (188 Wörter).
- `timeline.py`: Pausen je Zeile und nach einzelnen Wörtern (76,3 s). Schilder „23:41 UHR“, „NOCH 1 TÜRCHEN“,
  „KLIMPER“, „AUTOS: 0“.
- `set_tanke.py`, `tex_tanke.py`, `build_base.py`: neues Set `tanke`:
  - Shop mit Theke, Kasse, Rollgrill, Duftbaum-Ständer, Adventskalendern und Wandregal mit Autozubehör
  - Vorplatz mit Tankdach, Zapfsäulen-Inseln und Leuchtschild „SHOP · 24 h“
  - Schlange aus elf Figuren quer durch den Laden
  - Münzen, die einzeln auf der Theke erscheinen
  - dazu `zimmerpack` (dein Zimmer bei Nacht) und `bescherung` (Omas Wohnzimmer an Heiligabend mit
    Klebeband-Klumpen unter dem Baum, `set_eltern.TAPE`)
- `props.py`: Kanister, Starthilfekabel mit Polzangen, Bockwurst (vordere Hälfte abbeißbar), Nackenkissen,
  Klebebandrolle (voll oder leer), Klebeband-Klumpen, Münze, Rollgrill.
- `render_shot.py`:
  - neue Requisiten in der Hand
  - Requisiten an Set-Objekten (`obj:<name>`, z. B. die leere Rolle um die Dackelschnauze)
  - **Ausrichtung in Weltlage** (`welt=…`): Die Requisite steht zur gewählten Zeit aufrecht, die Vorderseite zeigt
    zur Kamera, und ein gewählter Punkt sitzt im Griff der Hand. So steht der Kanister wie ein Pokal neben dem Kopf,
    egal wie die Hand gedreht ist.
- `shots.py`: 27 Einstellungen; zwei Requisiten werden mitten in der Einstellung getauscht (`swap`), z. B.
  Duftbaum an der Nase, dann hochgehalten.
- `sound.py`: neue Geräusche:
  - Atmosphäre: kalter Wind und Neon auf dem Vorplatz, Kühlregal im Shop, PC-Lüfter, Wanduhr
  - Schiebetür und Ladenklingel, Kanister schwappt, Schnuppern, Funke bei „anspringt“
  - Rollgrill, Biss in die Bockwurst und Kauen
  - Gemurmel in der Schlange, Scanner, Münze für Münze, Klebeband-Ratschen, Schlittenschellen und Aufreißen
  - Womp, Rückblick-Wusch, Schritte auf dem Vorplatz, Fehler-Summer bei „AUTOS: 0“, Dackel bellt, Schnarchen
  - FOLGEN-Pling
- `assemble.py`: Farbstimmung je Set (draußen kalt, im Shop warm, Rückblick ausgebleicht mit Vignette), Leuchten von
  Tankdach, Lichterketten und Kerzen, FOLGEN-Pille in der Pause vor „Und folg ihm“.
- `make_cover.py`: Titelbild mit dem Kanister und der Schlagzeile oben.
