# SO HIGH · Folge 5 („Der Baum“)

Fünfte Folge im Format von Folge 1–4. Ein Erzähler spricht dich direkt an („Du …“), jeder Satz hat einen eigenen
Schnitt, die Untertitel laufen Wort für Wort in der Bildmitte, der Refrain **„Du bist so fucking high.“** kommt dreimal
(Anfang, Mitte, Ende). Folge 3 kam auf fast 60.000 Aufrufe, deshalb dasselbe Rezept. Format und Stil sind von einem
TikTok-Vorbild inspiriert. Geschichte, Figuren, Bilder und Geräusche sind eigen. **Diese Folge gibt es nur ohne Musik:**
den Sound legt der Kanal in TikTok darunter.

**Inhalt:** Tag zehn ohne Schlaf, und immer noch kein Weihnachtsbaum. Letztes Jahr gab es einen Kaktus mit Lametta,
dieses Jahr soll es der größte Baum der Stadt sein. Mütze, Geweih, Lichterkette, die Hose zweimal kontrolliert. Vor dem
Kiosk verkauft der Kassierer jetzt Bäume und guckt sofort auf deine Hose: alles da. Du zeigst auf den Riesen, acht
Meter. Der Kassierer: „Der? Moment … ich mach nur schnell das Netz drum.“ Du wartest zehn Sekunden, viel zu lang, legst
fünfzig Euro hin und nimmst den Baum einfach mit. Er ist komisch schwer. Die Oma bekreuzigt sich, ihr Dackel bellt den
Baum an, ein Kind winkt dem Baum, und der Baum winkt zurück. Dann ruft der Baum „Hilfe! Hilfe!“, und du singst einfach
lauter. Zu Hause passt er nicht durch die Tür, du drückst, der Baum flucht. Im Zimmer biegst du die Spitze unter die
Decke und schmückst ihn mit Dosen, Socken und dem Lametta vom Kaktus. Perfekt. Dann klopft es, nicht an der Tür, im
Baum. Der Kassierer, mit Socke auf dem Kopf und Netz um die Schultern: „Junge … ich wollte nur das Netz drummachen.“
Er hing den ganzen Weg in deinem Baum und will noch fünf Euro. Fürs Netz. Keine Drogen: „high“ kommt nur vom
Schlafmangel und den Energydrinks.

## Rezept

- **Catcher in den ersten Sekunden:** Refrain ab Sekunde 0, Uhr-Schild „240 STUNDEN“, Wandkalender mit 1–9
  durchgestrichen, Schild „0 BÄUME“ zum Hundeblick.
- **Versteckte Wendung mit fairen Hinweisen:** Nach seinem Satz am Riesen ist der Kassierer nie mehr ganz im Bild, bis
  er im Zimmer aus dem Baum schaut. Die Hinweise:
  - Der Riese wackelt, während du wartest.
  - Der Baum ist komisch schwer.
  - Eine Hand im roten Ärmel winkt aus der Krone.
  - Der Baum ruft „Hilfe! Hilfe!“ (dumpf).
  - An der Tür flucht der Baum (gedämpft, mit Piep).
  - Es klopft im Baum.
- **Rückgriffe:** Kaktus mit Lametta (letztes Jahr), „Hose? Zweimal kontrolliert.“, der Kassierer guckt zuerst auf die
  Hose, Oma mit Dackel, das Kind mit dem Kritzel.
- **Aus deinen Augen:** Kassierer am Klapptisch und die Oma auf dem Gehweg sind aus deiner Sicht gefilmt.
- **Beschreibung mit „Markier jemanden“-Aufruf** und angepinntem Kommentar als Auswahlfrage („Ab wann wusstest du,
  wo der Kassierer ist?“).

## Ergebnis

| Datei | Inhalt |
|---|---|
| `out/so_high_folge5_ohne_musik.mp4` | fertiges Video, Ton nur Stimmen und Geräusche (nicht im Repo) |
| `out/titelbild.png` | Titelbild aus dem Refrain `10c` (rote Augen, Grinsen, Baum auf der Schulter) |
| `out/beschreibung.txt` | Beschreibung mit „Markier jemanden“-Aufruf und Hashtags |
| `out/kommentar.txt` | angepinnter Kommentar als Auswahlfrage |

- 70,6 s, 1080×1920, 30 fps, H.264 und AAC. 36 Einstellungen, 2.117 Einzelbilder.
- Lautheit −14,6 LUFS, Spitze −1,4 dBTP (wie Folge 3 und 4).
- Nur eine Fassung, ohne Musik (der Sound kommt in TikTok dazu). Kazoo-„O Tannenbaum“ bleibt drin, es gehört zur
  Handlung. Der Knall nach jedem Refrain bleibt als Geräusch.
- Whisper-Endkontrolle (`aussprache_endmix.py`): 15 von 17 Zeilen exakt. Alle drei Refrains werden als „so fucking
  high“ erkannt, alle drei Kassierer-Zeilen exakt. Die übrigen zwei unterscheiden sich nur in der Schreibweise:
  - `p06`: „10 Sekunden“ und „50 Euro“ als Ziffern.
  - `p11`: „Zuhause“ und „Der Baumflucht“ (klingt gleich wie „Der Baum flucht“).
- Kontaktbogen alle 2 s geprüft: Untertitel und Schilder lassen Gesichter frei (eigene Höhe in 02b, 04b, 06a, 09c,
  10b), alles im sicheren Bereich y 288–1248.

## Ablauf (Befehle aus diesem Ordner)

`S` ist der Ordner mit den Werkzeugen aus `.claude/skills/unbekannte-nummer/scripts/setup.sh`.

```
python3 tex_folge5.py                                                     # Schilder, Kalender, Suchseite
REF=erzaehler_11 QWEN_DTYPE=bf16 $S/qw/bin/python stimmen.py klon $S/models/Qwen3-TTS-Base
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python stimmen.py messen
REF=erzaehler_11 QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python stimmen.py wahl
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python timeline.py
EGL_PLATFORM=surfaceless $S/bl/bin/python build_base.py zimmer build/zimmer.blend
EGL_PLATFORM=surfaceless $S/bl/bin/python build_base.py strasse build/strasse.blend
EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py liste build build/test
EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py <ids> build build/frames   # zwei Prozesse
$S/vx/bin/python sound.py                                                 # build/mix_ohne_musik.wav
python3 assemble.py build/frames                                          # out/so_high_folge5_ohne_musik.mp4
HOCH=180 TEXT_Y=1135 python3 make_cover.py 1420                          # out/titelbild.png (Refrain-Augen)
```

## Dateien, die sich gegenüber Folge 4 geändert haben

- `story.py`: 17 Zeilen (14 Erzähler, 3 Kassierer), Schilder, gelbe Wörter, Refrain dreimal.
- `tex_folge5.py`: Banner „WEIHNACHTSBÄUME“, Preisschild XXL, Netzschild, 50-€-Schein, Kalender, Suchseite.
- `props.py`: Riesenbaum (8 m), Netztannen, Netzmaschine, Kaktus mit Lametta, Socken, Kassierer-Arm, Netz,
  Zimmerbaum (unter der Decke umgebogen, Schmuck an eigenem Drehpunkt).
- `set_strasse.py`: Baumverkauf vor dem Kiosk, lila Nachbarhaus; `set_zimmer.py`: Kalender, Kaktus, Zimmerbaum.
- `shots.py`: 36 Einstellungen. `render_shot.py`: Wackeln je Achse (auch um animierte Drehungen).
- `sound.py`: nur Stimme und Geräusche; `assemble.py`: nur die Fassung ohne Musik.
