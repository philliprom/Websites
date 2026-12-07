# SO HIGH · Folge 3 („Die Hose“)

Dritte Folge im Format von Folge 1 und 2: Ein Erzähler spricht dich direkt an („Du …“), schnelle Schnitte auf jeden Satz,
Wort-für-Wort-Untertitel in der Bildmitte, und dreimal der Refrain **„Du bist so fucking high.“** mit Drop im Beat.
Format und Stil sind von einem TikTok-Vorbild inspiriert. Geschichte, Figuren, Bilder, Musik und Geräusche sind eigen.

**Inhalt:** Tag sieben ohne Schlaf, die letzte Dose ist leer. Er muss zum Kiosk, aber inkognito (er ist Streamer, mit
sieben Zuschauern): Hoodie an, Kapuze auf, Sonnenbrille. Draußen minus drei Grad, „komisch frisch. Untenrum.“
Trotzdem erkennt ihn jeder: Eine Oma bekreuzigt sich und hält ihrem Dackel die Augen zu, zwei Kinder lachen sich tot,
ein Typ fotografiert mit Blitz. Er hält das für Fans, winkt wie die Queen und gibt einem Kind ein Autogramm auf die
Stirn; die Mutter ruft die Polizei. Der Kassierer: „Junge… ist dir nicht kalt?“ Kalt? Er hat doch einen Hoodie an.
Rabatt, wenn er sofort geht. Draußen wartet die Polizei („Personenschutz. Endlich.“), die Beamten gucken an ihm
runter. Der Müllmann tippt ihm auf die Schulter und lächelt zum ersten Mal nicht: „Junge… deine Hose.“
Herzchen-Boxershorts, Tennissocken, Badelatschen. Das Blitz-Foto hat zwei Millionen Aufrufe: Jetzt ist er wirklich
ein Star. Keine Drogen: „high“ kommt nur vom Schlafmangel und den Energydrinks.

## Was gegenüber Folge 1 und 2 anders ist

Vor dieser Folge wurde das Vorbild noch einmal angesehen. Übernommen:

- **Versteckte Wendung, Pointe zuletzt.** Der Zuschauer erlebt alles aus seiner Sicht und glaubt mit ihm, dass ihn alle
  erkennen. Die Hinweise sind fair („komisch frisch… untenrum“, „ist dir nicht kalt?“, der Blick der Polizei nach
  unten), aber seine Beine sind bis „Du guckst runter.“ nie im Bild. Das ist eine feste Regel in `shots.py`: die
  Bildunterkante bleibt bei ihm über 1,0 m, die Boxershorts sitzen bei 0,64–0,94 m.
- **Alltag statt Spezialfall** (kurz zum Kiosk), und ein Gag mit konkretem, absurdem Detail in jedem Satz.
- **Übertriebene Gesichter**: Grinsen, Schock-Mund, große Augen, bei Oma, Kindern, Typ, Kassierer und Polizei.
- **Fluchwort-Rhythmus und Refrain dreimal**: am Anfang, in der Mitte und am Ende.
- **Tageslicht statt Nacht**: heller Wintertag auf der Straße, warmer Kiosk, lila Zimmer.
- **Mehr Bildeffekte**: Frostrand bei „-3 °C“ und bei „kalt?“, Kamerablitze, Glitzer um den „Star“, am Ende ein Handy,
  dessen Aufrufzähler von 7 auf 2.000.000 springt.
- **Beschreibung mit „Markier jemanden“-Aufruf** und ein angepinnter Kommentar als Auswahlfrage („Wann hast du's
  gecheckt?“). Die Frage lädt zum zweiten Ansehen ein.

## Ergebnis

| Datei | Inhalt |
|---|---|
| `out/so_high_folge3_tiktok.mp4` | fertiges Video mit eigenem Beat (nicht im Repo) |
| `out/so_high_folge3_ohne_musik.mp4` | gleiches Video, nur Stimme und Geräusche: zum Unterlegen mit einem TikTok-Sound in der App (nicht im Repo) |
| `out/titelbild.png` | Titelbild 1080×1920 (er grinsend mit Kapuze, Sonnenbrille und Glitzer, „TAG 7 OHNE SCHLAF. AB ZUM KIOSK. ER HAT WAS VERGESSEN.“; verrät die Hose nicht) |
| `out/beschreibung.txt`, `out/kommentar.txt` | Beschreibung und angepinnter Kommentar |

Länge 74,7 s, 30 fps, 1080×1920, Lautheit −14,7 LUFS, echte Spitze −1,6 dBTP (beide Fassungen).
Inhalte im sicheren Bereich (y 288–1248).

**Prüfung (Endmix):** Whisper über beide fertigen Videos: mit Musik 16 von 20 Zeilen exakt, ohne Musik 15 von 20.
Alle drei „high“ werden in beiden Fassungen als „high“ erkannt. Die Abweichungen sind nur Schreibweisen oder
verschliffene Wortgrenzen: „Tag 7“ und „Scheißdose“ (`p01`), „incognito“ (`p02`), „gibst deinem“ statt „gibst einem“
(`p09`), „Ergib dir“ statt „Er gibt dir“ (`p13`), ohne Musik zusätzlich „glotz dich“ statt „glotzt dich“ (`p11`).
Die Untertitel zeigen jeweils den richtigen Text.

**Bildgröße:** Die Einzelbilder werden in 720×1280 gerendert (2/3) und erst in `assemble.py` mit LANCZOS auf
1080×1920 hochgerechnet. Jede Messung für den sicheren Bereich gilt in Endkoordinaten: Bildpunkte aus `build/frames`
mal 1,5.

**Korrekturen am sicheren Bereich:**

- `19a_runter`, `19b_total`, `20b_star` neu eingerichtet: Saum der Boxershorts bei y ≈ 540, Badelatschen bei y ≈ 1210
  (Endkoordinaten).
- `20a_viral`: Kameraziel verschoben, damit der lachende Typ links steht und das Handy mit dem Zähler rechts sein Gesicht
  frei lässt.
- `04_draussen`: sanfterer Blick nach unten und tieferes Ziel, damit das Gesicht sichtbar bleibt.
- Schilder, die sonst auf Gesichtern lägen, haben feste Plätze (`SCHILD_POS`); in der Enthüllung stehen die Wörter
  oben (`CAP_Y_SHOT`), damit Shorts, Socken und Latschen frei bleiben.

## Ablauf (Befehle)

```bash
S=<scratchpad>; export EGL_PLATFORM=surfaceless; W=$S/models/whisper-medium
python3 tex_high.py && python3 tex_augen.py && python3 tex_folge3.py    # Bildschirme, Handy, rote Augen, Boxershorts, POLIZEI
REF=erzaehler_11 QWEN_DTYPE=bf16 $S/qw/bin/python stimmen.py klon $S/models/Qwen3-TTS-Base     # Erzähler, Müllmann
QWEN_DTYPE=bf16 $S/qw/bin/python stimmen.py design $S/models/Qwen3-TTS-VoiceDesign             # Kassierer
QA_WHISPER=$W $S/vx/bin/python stimmen.py messen && REF=erzaehler_11 QA_WHISPER=$W $S/vx/bin/python stimmen.py wahl
QA_WHISPER=$W $S/vx/bin/python timeline.py                         # Wortzeiten -> timeline.json (im Folgenordner)
for s in zimmer strasse kiosk; do $S/bl/bin/python build_base.py $s build/$s.blend; done
$S/bl/bin/python render_shot.py liste build build/test             # build/shots.json
$S/bl/bin/python render_shot.py <ids> build build/frames           # Einzelbilder 720×1280 (zwei Prozesse: Liste teilen)
$S/vx/bin/python sound.py                                          # build/mix.wav, build/mix_ohne_musik.wav
python3 assemble.py build/frames                                   # out/*.mp4 (Bild und Ton)
python3 assemble.py build/frames ohne_musik                        # nur den Ton neu anlegen (Bild aus build/video_ohne_ton.mp4)
python3 make_cover.py 871                                          # out/titelbild.png (Bild aus 08_star)
```

Testbilder: `render_shot.py alle build build/test test` (3 Bilder je Einstellung, halbe Größe). Einzelbild:
`render_shot.py standbild <einstellung>:<t> build <bild.png>`. Vorschau einzelner Zeitpunkte mit allen Effekten:
`python3 assemble.py build/frames vorschau 15.1,48.1` (-> `build/check_<t>.png`). Endkontrolle der Aussprache:
`QA_WHISPER=$W $S/vx/bin/python -I .claude/skills/unbekannte-nummer/scripts/aussprache_endmix.py verstrahlt-folge3 <video>`.

## Dateien

- `story.py`: 20 Abschnitte (18 Erzähler, Kassierer, Müllmann), gelbe Wörter, Schilder und Geräuschwörter,
  Refrain-Positionen. Im Sprechtext wird „high“ als „hai“ geschrieben, sonst liest Qwen es deutsch.
- `stimmen.py`: Erzähler als Klon von `erzaehler_11` (dieselbe Stimme wie in Folge 1 und 2), Kassierer per VoiceDesign
  wie in Folge 1, Müllmann als Klon der Nikolaus-Stimme aus Folge 2 (er war der Nikolaus). Auswahl: Whisper erkennt
  jede Zeile exakt (WER 0), Deutsch-Wahrscheinlichkeit ≥ 0,85, dann das flüssigste Tempo. Ausnahmen: `p02`
  (WER 0,07, nur „incognito“ statt „inkognito“) und `m01` (kurzer Satz, Deutsch-Wahrscheinlichkeit 0,56, Text exakt).
- `set_zimmer.py`, `set_strasse.py`, `set_kiosk.py`: Zimmer mit Stream-Bildschirm (sieben Zuschauer), Straße als
  Wintertag (Schnee, Laternen aus, keine Stiefel), neuer Kiosk (Theke mit Kasse, Regale, Kühlschrank, Glastür mit
  Glöckchen, zwölf Dosen erst ab „zwölf Dosen“ sichtbar).
- `figur.py`, `cast.py`: Gamer mit Hoodie, Kapuze, Sonnenbrille, roten Augen und Herzchen-Boxershorts, Tennissocken,
  Badelatschen; Oma mit Dackel, Kinder, Mutter, Typ mit Handy, Kassierer, Polizist und Polizistin, Müllmann aus
  Folge 1 und 2. `anim.py`: Posen (Bekreuzigen, Queen-Winken, Foto, Schulter-Tippen, mit beiden Daumen auf den Hoodie
  zeigen, Hände in die Hüften), Gesichter (Grinsen, Schock-Mund).
- `shots.py`: 35 Einstellungen (Zimmer 8, Straße 21, Kiosk 6), etwa eine je Satz. `render_shot.py`: rendert.
- `sound.py`: eigener Electro-Beat (Shaker statt Schellen, 6–9 dB unter der Stimme). **Drop wie im Meme-Schnitt:**
  Musik und Rauschen enden auf „high“, das Wort steht frei, Drop und Schlag setzen am Wortende ein. Lag der Drop auf
  dem Wort, brummten Bass und Schlag nach dem „ai“ weiter, und Whisper hörte im fertigen Video beim zweiten Refrain
  „heil“ (bzw. „halb“ ohne Musik); Stimme allein: „high“. Der Tiefbass-Boom des Schlags gehört zum Drop und liegt bei
  der Musik. In der Fassung ohne Musik bleiben nur Crash und Snap, sonst wurde dort aus „high“ wieder „heil“ (ein
  leiserer Schlag ergab „heif“, ein weich eingeblendeter Boom weiter „heil“). Im Kiosk auf „Lange.“ Plattenkratzer und Grillen bis „Kalt?“, vor
  „Junge… deine Hose.“ Stille, in der Auflösung drei absteigende Blech-Stiche, auf „Zwei Millionen“ Beat mit Pings.
  Geräusche synthetisch, das Martinshorn ist eine CC0-Aufnahme (`assets/sfx/QUELLEN.md`).
  Getestet und wieder verworfen: eine Endstufe (Stimme verdichten, Lautheit linear in zwei Durchgängen). Sie half beim
  „high“ nicht (die Ursache war der Drop auf dem Wort), und mit Musik wurden zwei andere Zeilen undeutlicher
  (mittlere Whisper-Sicherheit `p07` 0,93 → 0,84, `p15` 0,94 → 0,81).
- `assemble.py`: Farbstimmung je Set (Zimmer lila, Straße Tageslicht, Kiosk warm) mit Leuchten, Frostrand,
  Kamerablitze, Glitzer, Handy mit Aufrufzähler, Wort-Untertitel (Schlüsselwörter gelb), Refrain-Effekt (Ranzoom,
  Funkeln), Schilder (Uhr, Kälte-Pille, Handy „110“, „-50 %“, „VIP“), Geräuschwörter, Sprechblasen (Kassierer,
  Müllmann). Beim Zusammensetzen bringt `loudnorm` beide Fassungen in einem Durchgang auf −14 LUFS, danach begrenzt
  `alimiter` die Spitzen (dieselbe Kette wie in Folge 1 und 2).
- `make_cover.py`: Titelbild aus einem Bild von `08_star`, mit Farbstimmung, Leuchten und Glitzer wie im Schnitt.
