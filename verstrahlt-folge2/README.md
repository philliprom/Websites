# SO HIGH · Folge 1 („Die Sonne“)

Testfolge eines neuen Formats: Ein Erzähler spricht dich direkt an („Du …“), schnelle Schnitte auf jeden Satz,
Wort-für-Wort-Untertitel in der Bildmitte, und immer wieder der Refrain **„Du bist so fucking high.“** mit Drop im Beat.
Format und Stil sind von einem TikTok-Vorbild inspiriert. Geschichte, Figuren, Bilder, Musik und Geräusche sind eigen.

**Inhalt:** 72 Stunden durchgezockt, kein Schlaf, nur Energy. Er muss raus und hält die Sonne für einen Atomunfall.
Die Vögel greifen an, der Müllmann lächelt (verdächtig), im Kiosk sind alle gut drauf wie eine Sekte, und Mama sagt
am Telefon: „Schatz… das ist die Sonne.“ Rollladen runter, Tag 4. Das Ende läuft in den Anfang zurück.
Keine Drogen: „high“ kommt nur vom Schlafmangel und den Energydrinks. Seine Augen sind rot wie im Vorbild
(72 Stunden wach): rosa Augenweiß, rote Äderchen, roter Rand unten.

## Ergebnis

| Datei | Inhalt |
|---|---|
| `out/so_high_folge1_tiktok.mp4` | fertiges Video mit eigenem Beat (nicht im Repo) |
| `out/so_high_folge1_ohne_musik.mp4` | gleiches Video, nur Stimme + Geräusche: zum Unterlegen mit einem TikTok-Sound in der App |
| `out/titelbild.png` | Titelbild 1080×1920 |
| `out/beschreibung.txt`, `out/kommentar.txt` | Beschreibung und angepinnter Kommentar |

Länge 65 s, 30 fps, 1080×1920, Lautheit −14 LUFS. Inhalte im sicheren Bereich (y 288–1248).

**Prüfung (Endmix):** Whisper erkennt alle 18 Zeilen wortgleich; die 3 Abweichungen der Skill-Prüfung sind nur
Schreibweisen von Zusammensetzungen (Neon-Weste/Neonweste, Drecks-Sekte/Dreckssekte, Drecks-Feuerball/Drecksfeuerball).
Alle vier Refrains einzeln angehört: „Du bist so fucking high!“ (englisches „high“, mit Beat darunter).
Lautheit −14,6 LUFS (ohne Musik −14,7), Spitze −1,5 dBFS. Kontaktbogen jede Sekunde geprüft; lange Wörter werden auf
höchstens 840 px verkleinert (frei von den TikTok-Knöpfen rechts).

## Ablauf (Befehle)

```bash
S=<scratchpad>; export EGL_PLATFORM=surfaceless; W=$S/models/whisper-medium
python3 tex_augen.py                                               # rote Augen: assets/augen_rot.png
QWEN_DTYPE=bf16 $S/qw/bin/python stimme_erzaehler.py entwurf $S/models/Qwen3-TTS-VoiceDesign   # Stimmentwürfe
QA_WHISPER=$W $S/vx/bin/python stimme_erzaehler.py messen        # Erzähler 11 gewählt
REF=erzaehler_11 QWEN_DTYPE=bf16 $S/qw/bin/python stimmen.py klon $S/models/Qwen3-TTS-Base     # Erzähler-Takes
QWEN_DTYPE=bf16 $S/qw/bin/python stimmen.py design $S/models/Qwen3-TTS-VoiceDesign             # Kassierer, Mama
QA_WHISPER=$W $S/vx/bin/python stimmen.py messen && REF=erzaehler_11 QA_WHISPER=$W $S/vx/bin/python stimmen.py wahl
QA_WHISPER=$W $S/vx/bin/python timeline.py                         # Wortzeiten -> timeline.json
for s in zimmer strasse kiosk; do $S/bl/bin/python build_base.py $s build/$s.blend; done
$S/bl/bin/python render_shot.py liste build build/frames           # build/shots.json
$S/bl/bin/python render_shot.py alle build build/frames            # Einzelbilder (zwei Prozesse: Liste teilen)
$S/vx/bin/python sound.py                                          # build/mix.wav, build/mix_ohne_musik.wav
python3 assemble.py build/frames                                   # out/*.mp4
python3 make_cover.py build/frames/f_00028.jpg                     # out/titelbild.png
```

Testbilder: `render_shot.py alle build build/test test` (3 Bilder je Einstellung, halbe Größe).

## Dateien

- `story.py`: 18 Abschnitte (16 Erzähler, Kassierer, Mama), gelbe Wörter, Schilder, Refrain-Positionen.
  Im Sprechtext wird „high“ als „hai“ geschrieben, sonst liest Qwen es deutsch.
- `stimmen.py`: Erzähler als Klon von `tts_cache/entwurf/erzaehler_11.wav` (Qwen3-TTS Base), Kassierer und Mama
  per VoiceDesign. Auswahl: Whisper erkennt jede Zeile exakt (WER 0), Deutsch-Wahrscheinlichkeit ≥ 0,85.
  Wortzusammensetzungen („Neon-Weste“/„Neonweste“) zählen nicht als Fehler (`asr.py`).
- `set_zimmer.py`, `set_strasse.py`, `set_kiosk.py`: Sets. `figur.py`, `cast.py`: Figuren (Gamer mit Headset,
  Augenringen, Lidern und roten Augen; Müllmann, Kassierer, Oma, Joggerin). `anim.py`: Posen, Augen-Zustände.
- `tex_augen.py`: Augapfel-Textur für den Gamer (rosa, Äderchen zur Pupille, roter Rand unten); `figur.py` legt sie
  von vorn auf den Augapfel (`augen_tex` in `cast.py`).
- `shots.py`: 32 Einstellungen, etwa eine je Satz. `render_shot.py`: rendert, schreibt Sonnenposition je Bild
  (`punkte_<einstellung>.json`) für den Glanz im Schnitt.
- `sound.py`: eigener Electro-Beat (128 BPM, a-Moll), setzt beim ersten „high“ ein. Bei jedem Refrain wird er
  ab „Du bist so …“ dumpf, Rauschen steigt, Drop mit Schlag auf „high“. Bei „Mama ist still.“ nur Grillen.
  Geräusche synthetisch (Knarzen, Zischen, Geigerzähler, Vögel, Glöckchen, Plattenkratzer, Dosen, Rollladen,
  Freizeichen), Haustür-Knall als CC0-Aufnahme (`assets/sfx/QUELLEN.md`).
- `assemble.py`: Farbstimmung je Set, Sonnenglanz mit Strahlen, Wort-Untertitel (Schlüsselwörter gelb),
  Refrain-Effekt (Ranzoom, wackelndes HIGH, Funkeln), Schilder und Geräuschwörter, Sprechblasen, „TAG 4“.
- `make_cover.py`: Titelbild aus einem Bild der ersten Einstellung.
