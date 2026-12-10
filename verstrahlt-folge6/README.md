# SO HIGH · Folge 6 („Weihnachtsmarkt“)

Sechste Folge im Format von Folge 1–5. Ein Erzähler spricht dich direkt an („Du …“), jeder Satz hat einen eigenen
Schnitt, die Untertitel laufen Wort für Wort in der Bildmitte, der Refrain **„Du bist so fucking high.“** kommt dreimal
(Anfang, Mitte, Ende). Format und Stil sind von einem TikTok-Vorbild inspiriert. Geschichte, Figuren, Bilder und
Geräusche sind eigen. **Diese Folge gibt es nur ohne Musik:** den Sound legt der Kanal in TikTok darunter. Ab jetzt
gilt Tag = Datum: Folge 6 ist Tag 11 und erscheint am 11. Dezember.

**Inhalt:** Tag elf ohne Schlaf. Heute: Weihnachtsmarkt, unter Menschen. Der Baum von gestern steht noch im Zimmer, er
klopft nicht mehr (gutes Zeichen). Mütze, Geweih, Lichterkette, die Hose dreimal kontrolliert. Auf dem Markt verkauft
der Kassierer jetzt Punsch, in seinem Bart hängen noch Nadeln. Er guckt sofort auf deine Hose: alles da. Du bestellst den
größten Punsch. Der Kassierer: „Den größten? Für dich … mache ich ihn mit allem.“ Drei Schlucke, dir wird warm, du bist
dir sicher: so fucking drunk. Du umarmst die Oma (sie bekreuzigt sich), tanzt mit ihrem Dackel (der Dackel führt),
fährst elf Runden Kinderkarussell, eine für jeden Tag ohne Schlaf, und dirigierst den Kinderchor, laut und falsch. Nach
Hause willst du, findest aber den Ausgang nicht: Der Markt hat vier Buden. Dann hält dir der Kassierer sein Handy hin:
du mit dem Dackel, hunderttausend Aufrufe. „Und Junge … das war Kinderpunsch.“ Null Prozent, mit Sahne und Streuseln.
Du bist nicht drunk. Du bist so fucking high.

Kein Alkohol und keine Drogen: „drunk“ glaubt er nur (Kinderpunsch, 0,0 %), „high“ kommt vom Schlafmangel und den
Energydrinks. So bleibt die Folge auch für die TikTok-Empfehlungen sauber (kein Erwachsenen-Trinken im Bild).

## Rezept

- **Catcher in den ersten Sekunden:** Refrain ab Sekunde 0, Uhr-Schild „264 STUNDEN“, Suche „Weihnachtsmarkt“,
  Schreck bei „Unter Menschen.“
- **Versteckte Wendung mit fairen Hinweisen:** Dass es Kinderpunsch war, sagt erst der Kassierer am Ende. Die Hinweise:
  - Schild am Topf „KINDERPUNSCH“ (in 04b schräg, erst in 13a dreht sich der Topf und zeigt „0,0 %“).
  - Riesentasse mit Rentiergesicht, Sahnehaube und Streuseln, „mit allem“.
  - Kinderkarussell und Kinderchor: alles am Markt ist für Kinder.
  - Der Kassierer filmt mit dem Handy, während du die Oma umarmst und mit dem Dackel tanzst.
- **Rückgriffe:** der Baum aus Folge 5 im Zimmer (klopft nicht mehr), Nadeln im Bart des Kassierers, „Hose?
  Dreimal kontrolliert.“, der Kassierer guckt zuerst auf die Hose, Oma mit Dackel, das Kind mit dem Kritzel.
- **Aus deinen Augen:** Bestellung am Stand und das hingehaltene Handy sind aus deiner Sicht gefilmt.
- **Beschreibung mit „Markier jemanden“-Aufruf** und angepinntem Kommentar als Auswahlfrage („Ab wann wusstest du,
  was in dem Punsch war?“).

## Ergebnis

| Datei | Inhalt |
|---|---|
| `out/so_high_folge6_ohne_musik.mp4` | fertiges Video, Ton nur Stimmen und Geräusche (nicht im Repo) |
| `out/titelbild.png` | Titelbild („SO FUCKING DRUNK?“, verrät die Wendung nicht) |
| `out/beschreibung.txt` | Beschreibung mit „Markier jemanden“-Aufruf und Hashtags |
| `out/kommentar.txt` | angepinnter Kommentar als Auswahlfrage |

- 62,3 s, 1080×1920, 30 fps, H.264 und AAC. 31 Einstellungen, 1.869 Einzelbilder.
- Lautheit −14,7 LUFS, Spitze −1,7 dBTP (wie Folge 3 bis 5).
- Nur eine Fassung, ohne Musik (der Sound kommt in TikTok dazu). Karussell-Orgel, Kinderchor und sein falsches
  Kazoo bleiben leise drin, sie gehören zur Handlung. Der Knall nach jedem Refrain (und nach „drunk“) bleibt als
  Geräusch; setzt gleich danach die nächste Zeile ein, klingt er schnell ab.
- Whisper-Endkontrolle (`aussprache_endmix.py`): 12 von 14 Zeilen exakt. Alle drei Refrains werden als „so fucking
  high“ erkannt, beide Kassierer-Zeilen exakt. Die übrigen zwei unterscheiden sich nur in der Schreibweise:
  - `p04`: „Bad“ statt „Bart“ (klingt im Deutschen fast gleich; im Bild die Nadeln im Bart, im Untertitel „Bart“).
    „Punschstand“ wurde zweimal als „Puntstand“ gehört, deshalb heißt der Satz jetzt „… verkauft der Kassierer
    jetzt Punsch.“
  - `p11`: „Hunderttausend“ als Ziffern „100.000“.
- Kontaktbogen alle 2 s geprüft: Untertitel lassen Gesichter, das Handy und das Etikett frei (eigene Höhe in 01c, 02b,
  04b, 05c, 08a, 10a, 11a, 13a), alles im sicheren Bereich y 288–1248.

## Ablauf (Befehle aus diesem Ordner)

`S` ist der Ordner mit den Werkzeugen aus `.claude/skills/unbekannte-nummer/scripts/setup.sh`.

```
python3 tex_folge6.py                                                     # Buden, Schilder, Kalender, Suchseite
REF=erzaehler_11 QWEN_DTYPE=bf16 $S/qw/bin/python stimmen.py klon $S/models/Qwen3-TTS-Base
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python stimmen.py messen
REF=erzaehler_11 QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python stimmen.py wahl
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python timeline.py
EGL_PLATFORM=surfaceless $S/bl/bin/python build_base.py zimmer build/zimmer.blend
EGL_PLATFORM=surfaceless $S/bl/bin/python build_base.py markt build/markt.blend
EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py liste build build/test
EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py <ids> build build/frames   # zwei Prozesse, 11a zuletzt
python3 handy_bild.py <bild aus 07b>                                      # Handy-Bildschirm für 11a
$S/vx/bin/python sound.py                                                 # build/mix_ohne_musik.wav
python3 assemble.py build/frames                                          # out/so_high_folge6_ohne_musik.mp4
HOCH=… TEXT_Y=… python3 make_cover.py <bild>                              # out/titelbild.png
```

## Dateien, die sich gegenüber Folge 5 geändert haben

- `story.py`: 14 Zeilen (12 Erzähler, 2 Kassierer), Schilder (264 STUNDEN, FLUPP, HOSE AN, HICKS, 11 RUNDEN,
  LA LA LAAA, 4 BUDEN, 0,0 %), gelbe Wörter, Refrain dreimal.
- `tex_folge6.py`: Buden-Schilder (Punsch, Lebkuchen, Waffeln, Kerzen), Preistafel, Topf-Etikett „KINDERPUNSCH 0,0 %“,
  Torbogen „WEIHNACHTSMARKT“, Kalender, Suchseite.
- `props.py`: Marktbude, Punschtopf (drehbar), Riesentasse mit Sahne, Tannennadeln, Kinderkarussell (drehbar, Autos
  tangential); `set_strasse.py`: Set `markt` (vier Buden um das Karussell, Torbogen, Tanne, Lichterketten).
- `anim.py`: `drehen` (zusätzliche Drehung, damit er im Karussell mitfährt); `render_shot.py`: Sahnebart, Tasse, Nadeln.
- `shots.py`: 31 Einstellungen; `handy_bild.py`: Handy-Bildschirm aus einem Tanz-Bild.
- `sound.py`: Marktgemurmel, Hicks, Karussell-Orgel („Jingle Bells“, gemeinfrei), Kinderchor und sein falsches Kazoo
  („Stille Nacht“, gemeinfrei), Zähler-Plings, Plattenkratzer vor der Pointe; `assemble.py`: Viral-Zähler bis 100.000.
