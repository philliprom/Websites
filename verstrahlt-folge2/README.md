# SO HIGH · Folge 2 („Der Nikolaus“)

Zweite Folge im Format von Folge 1: Ein Erzähler spricht dich direkt an („Du …“), schnelle Schnitte auf jeden Satz,
Wort-für-Wort-Untertitel in der Bildmitte, und immer wieder der Refrain **„Du bist so fucking high.“** mit Drop im Beat.
Format und Stil sind von einem TikTok-Vorbild inspiriert. Geschichte, Figuren, Bilder, Musik und Geräusche sind eigen.

**Inhalt:** Tag fünf ohne Schlaf, am 6. Dezember. Um halb fünf ist es draußen dunkel („Die Drecks-Sonne hat endlich
aufgegeben“, Rückgriff auf Folge 1). Es klopft dreimal, vor der Tür steht ein Stiefel voller Schokolade: eine Falle.
Auf der Straße schleicht ein alter Mann in Rot mit Bart und riesigem Sack von Haus zu Haus und lässt Sachen da: der
Endgegner. Barrikade aus 40 leeren Energiedosen, gegenüber blinken Lichter Signale (Rot. Grün. Rot. Grün.). Es klingelt,
Blick durch den Türspion: „Na, warst du dieses Jahr auch brav?“ – Brav? BRAV?! Der Bart rutscht: darunter der
Müllmann aus Folge 1. Und er lächelt. Schon wieder. Mama seufzt am Telefon: „Schatz… heute ist Nikolaus.“
Stiefel leer essen, Rollladen runter, Tag 6. Das Ende läuft in den Anfang zurück.
Keine Drogen: „high“ kommt nur vom Schlafmangel und den Energydrinks.

## Ergebnis

| Datei | Inhalt |
|---|---|
| `out/so_high_folge2_tiktok.mp4` | fertiges Video mit eigenem Beat (nicht im Repo) |
| `out/so_high_folge2_ohne_musik.mp4` | gleiches Video, nur Stimme + Geräusche: zum Unterlegen mit einem TikTok-Sound in der App |
| `out/titelbild.png` | Titelbild 1080×1920 (Nikolaus im Türspion, „TAG 5 OHNE SCHLAF. VOR DER TÜR STEHT DER ENDGEGNER.“) |
| `out/beschreibung.txt`, `out/kommentar.txt` | Beschreibung und angepinnter Kommentar |

Länge 73,6 s, 30 fps, 1080×1920, Lautheit −14 LUFS. Inhalte im sicheren Bereich (y 288–1248).

**Prüfung (Endmix):** Whisper erkennt alle 19 Zeilen wortgleich; die 3 Abweichungen der Skill-Prüfung sind nur
Schreibweisen (Nullschlaf/null Schlaf, Dreckssonne/Drecks-Sonne, 40/vierzig). Alle vier Refrains werden als
„Du bist so fucking high!“ erkannt (englisches „high“). Lautheit −14,5 LUFS (ohne Musik −14,6), echte Spitze
−1,7 dBTP (ohne Musik −1,6). Kontaktbogen jede Sekunde geprüft: Stiefel, Gesichter, Schilder und Sprechblasen im
sicheren Bereich; lange Wörter höchstens 840 px breit (frei von den TikTok-Knöpfen rechts). In der Stiefel-Einstellung
(`03b_stiefel`) stehen die Wörter höher (`CAP_Y_SHOT`), damit der Stiefel frei bleibt; Zeiger- und Endgegner-Schild
enden mit ihrer Einstellung.

## Ablauf (Befehle)

```bash
S=<scratchpad>; export EGL_PLATFORM=surfaceless; W=$S/models/whisper-medium
python3 tex_high.py && python3 tex_augen.py                        # Monitor-, Handy-, Kalenderbilder; rote Augen
REF=erzaehler_11 QWEN_DTYPE=bf16 $S/qw/bin/python stimmen.py klon $S/models/Qwen3-TTS-Base     # Erzähler, Mama
QWEN_DTYPE=bf16 $S/qw/bin/python stimmen.py design $S/models/Qwen3-TTS-VoiceDesign             # Nikolaus
QA_WHISPER=$W $S/vx/bin/python stimmen.py messen && REF=erzaehler_11 QA_WHISPER=$W $S/vx/bin/python stimmen.py wahl
QA_WHISPER=$W $S/vx/bin/python timeline.py                         # Wortzeiten -> timeline.json
for s in zimmer strasse flur; do $S/bl/bin/python build_base.py $s build/$s.blend; done
$S/bl/bin/python render_shot.py liste build build/frames           # build/shots.json
$S/bl/bin/python render_shot.py alle build build/frames            # Einzelbilder (zwei Prozesse: Liste teilen)
$S/vx/bin/python sound.py                                          # build/mix.wav, build/mix_ohne_musik.wav
python3 assemble.py build/frames                                   # out/*.mp4
python3 make_cover.py 1351                                         # out/titelbild.png (Bild aus k01_spion)
```

Testbilder: `render_shot.py alle build build/test test` (3 Bilder je Einstellung, ein Drittel der Größe).
Vorschau einzelner Zeitpunkte mit allen Effekten: `python3 assemble.py build/frames vorschau 11.3,24.5`
(-> `build/check_<t>.png`).

## Dateien

- `story.py`: 19 Abschnitte (17 Erzähler, Nikolaus, Mama), gelbe Wörter, rote/grüne Wörter („Rot. Grün. …“),
  Schilder, Refrain-Positionen. Im Sprechtext wird „high“ als „hai“ geschrieben, sonst liest Qwen es deutsch.
- `stimmen.py`: Erzähler als Klon von `tts_cache/entwurf/erzaehler_11.wav` (dieselbe Stimme wie Folge 1), Mama als
  Klon ihres Satzes aus Folge 1, Nikolaus per VoiceDesign (tief, warm, etwas theatralisch). Auswahl: Whisper erkennt
  jede Zeile exakt (WER 0), Deutsch-Wahrscheinlichkeit ≥ 0,85, dann das flüssigste Tempo.
- `set_zimmer.py`, `set_strasse.py`, `set_flur.py`: Sets als Nachtfassung (`nacht.py`: alles dunkler und bläulich,
  Leuchtendes bleibt hell). Straße mit Schnee, Laternen, Mond, Stiefeln vor den Türen und einer rot-grünen
  Lichterkette gegenüber; Flur mit Türspion, Türkette und der Dosen-Barrikade (Pyramide 10-9-8-7-6).
- `props.py`: Nikolausstiefel, Schoko-Nikolaus, Energydose, Lichterkette, Folienpapierchen.
- `figur.py`, `cast.py`: Figuren (Gamer mit Headset und roten Augen; Nikolaus = der Müllmann aus Folge 1: roter
  Mantel über der Warnweste, Zipfelmütze, weißer Kostümbart über seinem Grinsen, weiße Handschuhe, Jutesack; der
  Bart rutscht). `anim.py`: Posen, Augen-Zustände.
- `shots.py`: 41 Einstellungen, etwa eine je Satz. `render_shot.py`: rendert und schreibt Bildpunkte je Bild
  (`punkte_<einstellung>.json`).
- `sound.py`: eigener Electro-Beat (128 BPM, a-Moll) mit Schlittenschellen, setzt beim ersten „high“ ein. Bei jedem
  Refrain wird er ab „Du bist so …“ dumpf, Rauschen steigt, Drop mit Schlag auf „high“. Ab der Türklingel dumpf bis
  „Brav? BRAV?!“, bei „Mama seufzt.“ nur die Uhr im Flur. Geräusche synthetisch (Schellen, Schritte im Schnee,
  Türklingel, Blech-Stich für den Endgegner, Dosen, Lichter-Blips, Morsepiepen, Plattenkratzer, Freizeichen, Seufzer,
  Schokopapier, Kauen, Rollladen, Wind), Klopfen als CC0-Aufnahme (`assets/sfx/QUELLEN.md`).
- `assemble.py`: Nachtstimmung je Set, Leuchten (Laternen, Fenster, Lichterkette), Schnee, Türspion-Fischauge mit
  Messingring, rot-grünes Blinken auf dem Gesicht, Endgegner-Schild mit Lebensbalken, Wort-Untertitel (Schlüsselwörter
  gelb, „Rot. Grün.“ farbig), Refrain-Effekt (Ranzoom, wackelndes HIGH, Funkeln), Schilder und Geräuschwörter,
  Sprechblasen (Nikolaus im Türspion, Mama mit Anruf-Abzeichen), „TAG 6“.
- `make_cover.py`: Titelbild aus einem Bild im Türspion, mit Leuchten, Schnee und Fischauge wie im Schnitt.
