# Produktion: vom Skript zum fertigen Video

Pfade: `F` = Folgenordner (mit `scripts/neue_folge.py` angelegt), `Z` = Umgebungsordner aus `scripts/setup.sh`
(Blender `Z/bl`, Ton/Whisper `Z/vx`, Qwen `Z/qw`, Modelle `Z/models`). Blender immer mit `EGL_PLATFORM=surfaceless`.

## Inhalt
1. Dateien im Folgenordner und was je Folge anzupassen ist
2. Ablauf mit Befehlen
3. Einstellungen schreiben (`shots.py`)
4. Rendern
5. Ton und Schnitt
6. Prüfen und abliefern
7. Stolperfallen (schon gelöst, nicht wieder einbauen)

## 1. Dateien

| Datei | Inhalt | Je Folge anpassen? |
|---|---|---|
| `story.py` | `TITLE`, `PART`, `VOICES` (Figur → Stimmbeschreibung), `LINES` (id, who, sub, say, rot, emo, kind regel/zeile/durchsage, n), `ENDKARTE` | **immer** |
| `cast.py` | Aussehen der Figuren (Ben, Lina, Sander, Pohl, Mitschüler), POV-Hand mit Handy | neue Figuren ergänzen |
| `figur.py` | Figurenbaukasten (Kopf, Augen, Frisuren: kurz, stachel, lang, zopf, locken, dutt, bob, grau; Kleidung: hoodie, jacke, blazer, arbeit) | selten |
| `set_klasse.py`, `set_flur.py`, `tex.py` | Sets (Klassenzimmer + Schulhof, Flur, Keller) und deren Texturen (Tafel, Uhr, Schilder) | neue Orte als neue `set_*.py` |
| `build_base.py` | baut je Set eine `.blend` (Raum + eingefrorene Mitschüler zu einer Mesh, Hauptfiguren je Gelenk) | Set-Liste und welche Figuren je Set |
| `shots.py` | alle Einstellungen: Kamera, Figuren, Blicke, Gesten, Sprechen, Handy | **immer** |
| `render_shot.py` | rendert Einstellungen (`liste`, `alle`, `<id,id>`, `test`, `standbild`), Farbe/Licht je Set (`SETLOOK`) | `SETLOOK` für neue Sets |
| `anim.py` | Figuren-Animation (Blick, Lippen, Blinzeln, Gesten `ARM`, Brauen `BRAUE`, Gehen) und POV-Kamera | neue Gesten |
| `voices.py`, `voices2.py`, `qwen3_engine.py`, `asr.py` | Stimmen (siehe `stimmen.md`) | `REFS` in `voices2.py` |
| `timeline.py` | Pausen vor jeder Zeile (`GAP`), Ereignisse (Vibration, Gong, Türen) | **immer** (`GAP`, Ereignisse) |
| `phone.py` | Sperrbildschirm-Texturen mit Regel-Mitteilungen (`TIMES` = Uhrzeiten) | Uhrzeiten |
| `sound.py` | Ton: Stimmen je Ort, Alarm, Ereignisse, Musik-Akzente, Herzschlag | **immer** (Ereignis-Abschnitt) |
| `assemble.py` | Schnitt: Hochskalieren, Farbe je Set (`grade`), Untertitel, Banner, Endkarte | Farbe neuer Sets |
| `make_cover.py`, `make_matcap.py` | Titelbild, Toon-Lichtkugel | nein |

## 2. Ablauf mit Befehlen

```bash
cd F
python3 tex.py && python3 phone.py && python3 make_matcap.py
# Stimmen (Hintergrund, ~1 h; siehe stimmen.md)
QWEN_DTYPE=bf16 QA_WHISPER=Z/models/whisper-medium Z/qw/bin/python voices.py gen Z/models/Qwen3-TTS-VoiceDesign 2
Z/qw/bin/python voices2.py refs            # vorher REFS anpassen
QWEN_DTYPE=bf16 Z/qw/bin/python voices2.py klon Z/models/Qwen3-TTS-Base 2
QWEN_DTYPE=bf16 Z/qw/bin/python voices2.py wahl Z/models/Qwen3-TTS-Base Z/models/whisper-medium
QA_WHISPER=Z/models/whisper-medium Z/qw/bin/python timeline.py
# Szenen
EGL_PLATFORM=surfaceless Z/bl/bin/python build_base.py klasse <base>/klasse.blend   # je Set
EGL_PLATFORM=surfaceless Z/bl/bin/python render_shot.py liste <base> <frames>        # schreibt build/shots.json
EGL_PLATFORM=surfaceless Z/bl/bin/python render_shot.py alle <base> <test> test      # 3 Bilder je Einstellung, halbe Größe
# Vollrendern (2 Prozesse, je 2 Threads; ~1 Bild/s gesamt)
LP_NUM_THREADS=2 EGL_PLATFORM=surfaceless nohup Z/bl/bin/python render_shot.py <ids_a> <base> <frames> &
LP_NUM_THREADS=2 EGL_PLATFORM=surfaceless nohup Z/bl/bin/python render_shot.py <ids_b> <base> <frames> &
# Ton, Schnitt, Titelbild
Z/vx/bin/python sound.py
python3 assemble.py <frames>                     # ~15 min; Probe: python3 assemble.py <frames> teil 6
EGL_PLATFORM=surfaceless Z/bl/bin/python render_shot.py standbild <shot>:<sekunde> <base> <bild.png>
python3 make_cover.py <bild.png>
```

Die Stimmen laufen auf der CPU und blockieren die Kerne. Währenddessen nur leichte Arbeit erledigen (Sets bauen,
Testbilder mit `nice -n 10`). Die beiden Renderprozesse teilt man nach Länge auf: längste Einstellung zuerst, immer
dem Prozess mit weniger Gesamtzeit zuteilen.

## 3. Einstellungen schreiben (`shots.py`)

Jede Einstellung ist eine Funktion mit `@shot(id, set, start)`. Der Start ist ein Ausdruck über die Zeitleiste:
`c.S('l05')` = Beginn, `c.E('l05')` = Ende einer Zeile. Das Ende einer Einstellung ist der Start der nächsten.

```python
@shot("07_sander_kommt", "klasse", lambda c: c.S("l07") - 0.25)
def s07(c):
    sander = c.a["Sander"]                         # Figuren aus der Grund-Szene
    sander.place((-0.9, 4.1, 0), heading((-0.9, 4.1, 0), NOAH))
    sander.move(c.t0, c.t0 + 2.3, (-1.48, 1.15, 0), walk=True, rot=...)
    sander.look(c.t0, "cam", 0.01)                 # Weltpunkt, "cam" oder None
    sander.brow(c.t0, "skeptisch", 0.3)            # neutral, boese, sorge, schreck, skeptisch
    sander.arm(c.t0, "beide", "verschraenkt", 0.4) # Gesten in anim.ARM
    sander.say(c.S("l07"), c.env("l07"))           # Lippen nach Lautstärke
    c.pov.at(c.t0, pos=NOAH, target=(-1.0, 3.6, 1.6), dur=0.01, lens=18)
    c.phone(None, lower_at=c.t0)                   # Handy: state "r1".."r5", raise_at, lower_at, low
```

Figuren schauen lokal nach −Y. `heading(von, nach)` liefert den Drehwinkel. Arme: Euler ZXY (drehen, heben, abspreizen),
neue Posen in `anim.ARM` erst numerisch prüfen (Handposition ausgeben), dann rendern.
Nicht platzierte Figuren werden automatisch weggeräumt. Requisiten: `c.list_prop = True` (Liste in Sanders Hand),
`c.phone_prop = "Sander"` (Handy am Ohr).

Vor dem Vollrendern **immer** `render_shot.py alle … test` und den Kontaktbogen ansehen: Ist die sprechende Figur zu sehen?
Verdeckt jemand die Sicht? Ist der Täter groß genug?

## 4. Rendern

- Blender Workbench (Matcap-Toon, Konturen per Geometry Nodes, Schatten). EEVEE läuft auf Mesa nicht sauber.
- 720×1280, FXAA, JPEG 95; `assemble.py` skaliert auf 1080×1920 (das Vorbild war selbst nur 576×1024).
- Grund-Szenen einmal bauen (`build_base.py`): Raum und Mitschüler werden zu einer Mesh verschmolzen, das spart den Großteil
  der Renderzeit (7–9 s → ~1,9 s je Bild). Hauptfiguren bleiben je Gelenk getrennt.
- Bei einem Neustart des Containers laufen Hintergrundprozesse nicht weiter: Fortschritt prüfen und neu starten
  (`voices2.py klon` überspringt Vorhandenes, beim Rendern nur fehlende Einstellungen neu).

## 5. Ton und Schnitt

- `sound.py`: Abschnitt „Ereignisse“ an die Folge anpassen (Schlüssel, Schritte mit Zeiten aus `build/shots.json`,
  Türen, Rennen, Akzente bei Wendungen). Die Seitenketten-Absenkung hält den Hintergrund ≥ 12 dB unter der Stimme;
  danach ausgeben lassen, welche Zeilen am knappsten sind.
- Lautheit: `assemble.py` normalisiert auf −14 LUFS (TikTok).
- Nur Ton geändert? Nicht neu schneiden, nur neu verbinden:
  `ffmpeg -i build/video_ohne_ton.mp4 -i build/mix.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -c:v copy -c:a aac -b:a 192k -shortest out/<name>.mp4`

## 6. Prüfen und abliefern

1. Kontaktbogen alle 3 s (`scripts/kontaktbogen.sh`): Banner, Untertitel, Hand, Ende.
2. Lautheit (`ffmpeg … -af ebur128`): etwa −14 LUFS, Spitze ≤ −1 dBFS.
3. `scripts/aussprache_endmix.py`: jede Zeile im Endmix.
4. Abliefern: Video (SendUserFile), `out/titelbild.png`, `out/beschreibung.txt`, `out/kommentar.txt`, README der Folge.
   Commit und Push, das Video selbst nicht ins Repo (zu groß).

## 7. Stolperfallen (gelöst, nicht wieder einbauen)

- `look_at` braucht vorher `view_layer.update()`, sonst zielt die Kamera vom Ursprung aus.
- Meshes per eigenem bmesh-Code zusammenführen → Depsgraph-Absturz. Blender-Befehle `object.convert` + `object.join`
  verwenden (`toon.merge_children`).
- Beim Verbinden gehen UVs verloren: texturierte Flächen (Tafel, Uhr, Schilder, Handy-Bildschirm) bleiben einzeln.
- Nach `open_mainfile` ist das zwischengespeicherte Kontur-Material ungültig (`toon.black()` fängt das ab).
- Schulter-Euler XYZ ließ verschränkte Arme nach außen zeigen → ZXY.
- Sichtlinie zur Tür war durch sitzende Schüler verdeckt → Plätze in `FREI`.
- Alte Handhaltung (zwei Fäustlinge über dem Bildschirm) sah seltsam aus → eine Hand, Bildschirm frei.
- Kamera-Schwenk über Pohls Bauch wirkte wirr → harter Schnitt aufs Gesicht.
- Toon-Figuren haben große Köpfe: Im Auto ragten Fahrer und Ben durchs Dach. Kopfhöhen vor dem Rendern messen
  (Bounding Box der Kopf-Meshes) und Innenräume danach bauen (Auto: Himmel innen ≥ 1,7 m, Sitze tief).
- Dunkle Sitze + Fahrer in Schwarz = nicht lesbar → Innenraum hell (Sitze #77716a).
- Von der Rückbank sieht man den Fahrer nur von hinten → er dreht Kopf **und** Schultern (`look("cam")` + `bend((0, -32))`).
- Texturierte Flächen an beweglichen Teilen (Nummernschilder) brauchen `parent=` und müssen beim Verbinden in `keep`,
  sonst schweben sie am Ursprung bzw. werden weiß.
- Handy-Bildschirm eines anderen (z. B. Anruf „SANDER“) nur mit Teleobjektiv lesbar: Brennweite ~100 statt 30.
- Ampel von innen nicht sichtbar, wenn das Auto direkt an der Haltelinie steht → wartendes Auto davor, eigenes Auto
  hält ~12 m vor der Ampel, Noah duckt sich (Kamera tiefer).
- 1-Bild-Sprung am Anfang einer Einstellung: Das erste Bild liegt auf dem Bildraster und kann vor `t0` liegen; dort galt
  die Grundhaltung (z. B. Kopf oben statt gesenkt). `render_shot.py` setzt `c.t0` deshalb knapp vor das erste Bild.
- **Einstellungen außerhalb der Zeitreihenfolge** (z. B. eine Vorschau, die in `shots.py` weiter unten steht): Früher endete
  jede Einstellung beim Start der nächsten *in der Datei* und überschrieb dann fremde Bilder. `shot_times()` sortiert jetzt
  nach Startzeit. Nach `liste` trotzdem kurz `build/shots.json` prüfen (t0 < t1, lückenlos).
- **Nur den Anfang ändern:** Verschiebt sich alles danach um eine feste Zeit, die GAP davor so wählen, dass der Versatz
  ein ganzes Vielfaches von 1/30 s ist. Dann die alten Bilder umbenennen (f → f + k) und nur den Anfang neu rendern.
- Untertitel blinkten zwischen zwei Sätzen kurz aus (Lücke < 0,35 s) oder wechselten bei Überlappung zu spät:
  `assemble.py` lässt jetzt jeden Untertitel bis zum Beginn des nächsten stehen.
- Sitzender POV sieht über volle Bankreihen nicht zur Tür (Lehrer an der Tür, Türfenster verdeckt): Leon springt halb
  auf / steht auf (`STEH`: Kamera +0,32 m). Für Leute, die wieder sitzen, mit `pos=LEON` zurück (setzt sich).
- Gesicht im Türfenster (Stromausfall): Das Fenster ist 0,28 × 0,6 m. Aus 7 m Entfernung braucht es Brennweite 110–125
  und wenig Wackeln (`shake` 0,25). Figuren hinter der Tür um den Blickwinkel versetzen (bei 0,3 m Tiefe ~0,22 m zur Seite)
  und in der Höhe verschieben (Tür verdeckt alles unter dem Fenster: Lehrer absenken, Sitz-Figur anheben).
- Schreie (Vorahnung, Fassung 5): Menschenmengen- und Spielplatz-Aufnahmen („CrowdPanic“, „Children screaming …“) hört
  ein AudioSet-Erkenner (AST, `MIT/ast-finetuned-audioset-10-10-0.4593`) als Reden oder Jubel. Besser: einzelne
  Angstschreie (CC0) mit dem Erkenner prüfen (Screaming ≥ 0,4, Lachen/Jubel/Sprache < 0,15) und zu einer Menge
  schichten (`menge()` in `vorahnung-teil1/sound.py`: Tonhöhe −3…+2 Halbtöne, Seite, Pegel zufällig). Schreie nicht
  durch die normale Absenkung schicken (unter Zeilen unhörbar), sondern mit eigener schneller Absenkung: während der
  Wörter ≥ 15 dB unter der Stimme, in den Wortpausen voll. Herunterladen von Hugging Face hier mit `HF_HUB_DISABLE_XET=1`.
- Zeitlupe in einer Einstellung (Vorahnung, Fassung 6): `c.zeit = funktion` (Ausgabezeit → Animationszeit). Das
  `render_shot.py` dieser Folge wertet dann alle Schlüssel zur Animationszeit aus. Geräusche auf `ausgabe(t_anim)`
  legen (`vorahnung-teil1/zeitlupe.py`); die Länge bleibt gleich, wenn das Tempo danach schneller wird.
- Geländer oder Leitplanke beim Durchbruch nicht verschwinden lassen, das wirkt wie Durchglitschen. Stattdessen um die
  Kante kippen und abreißen (`abreissen()` in `vorahnung-teil1/shots.py`). Die Kontaktecke des Fahrzeugs vorher genau an
  die Leitplanke legen, sonst steckt sie schon vor dem Aufprall darin.
- Lichtschein (Vorahnung Teil 2: Zuglichter, Blinklichter, Schrankenlampen) nicht in Blender, sondern im Schnitt:
  `render_shot.py` schreibt je Bild die Bildposition jeder Lampe nach `glanz_<shot>.json` (verdeckte per Strahltest
  raus), `assemble.py` legt den Schein additiv drauf (`vorahnung-teil2/glanz.py`, Radius wächst mit der Nähe). Den
  Lampen-Punkt knapp **vor** die Geometrie legen: Liegt er in der Stirnwand, gilt er als verdeckt und der Schein fehlt.
- Geräusche einer Vision in einen eigenen Puffer legen und beim Schnitt ins Weiß/Schwarz hart abschneiden
  (`vis` in `vorahnung-teil2/sound.py`), sonst hallen Hupe, Horn oder Schreie in die nächste Szene.
- `look()` ist auf ±110° begrenzt (Rumpf 20 %, Hals 30 %, Kopf 50 %). Soll eine Figur hinter sich schauen (z. B. Lara
  im Gleis zu Finn), erst den Körper drehen (`move(t0, t1, ort, walk=False, rot=…)`), sonst schaut sie nur zur Seite.
- Rendern nach Kosten verteilen: Haken in voller Auflösung mit 8×AA ≈ 10 s/Bild, der Rest 0,5–1 s/Bild. Ein Prozess
  nur für den Haken, die übrigen Einstellungen nach Bildzahl auf die anderen Prozesse.
- **Dichte Szene mit Rufen (Vision): nicht je Wort absenken.** Mit gehaltenem Bezug, 22 dB Abstand und Wortpausen-Schwelle
  lag die ganze Kulisse bei −40 dB, zwischen den Rufen war fast Stille, der Knall ging unter. Rückmeldung: „abgehackt,
  unflüssig“. Lösung in `vorahnung-teil3/mischung.py`: je Zeile absenken (Zeitleiste), nur das Sprachband voll, Bässe
  zu 30 %, in den Lücken schnell zurück; Knall und Aufschlag auf eigener Akzent-Spur. Prüfen: Mix in den Lücken etwa
  auf Rufpegel, nirgends unter −32 dB, alle Rufe im Endmix exakt. Testen ohne Neuberechnung: `VORMISCH=…`/`MISCH=…`.
  Knall und Aufschlag in Pausen legen (Zeile verschieben, Ende gleich lassen, dann nur die Vision neu rendern).
- `/tmp` lief voll (115 liegengebliebene Temp-Ordner, `lautheit.py` je Lauf ~40 MB), ffmpeg brach mit „No space left
  on device“ ab. Temp-Ordner immer wieder löschen (`atexit` + `shutil.rmtree`).
- **Drop oder Schlag nicht auf ein kurzes Schlüsselwort legen** (SO HIGH Folge 3): Tiefbass, der nach dem Wort
  weiterbrummt, machte im Endmix aus „high“ ein „heil“. Drop ans Wortende legen und den Tiefbass-Boom des Schlags zur
  Musik, nicht zu den Geräuschen, sonst bleibt das „heil“ in der Fassung ohne Musik (siehe `stimmen.md`). Eine Endstufe
  (Stimme verdichten, Lautheit linear in zwei Durchgängen) half dagegen nicht und machte mit Musik andere Zeilen
  undeutlicher. Bei der bewährten Kette `loudnorm` + `alimiter` bleiben.

## 8. Fortsetzungen (Teil 2, 3 …)

- Kommentare entscheiden: `scripts/tiktok_stats.py` liest nur öffentliche Zahlen. Die Kommentare selbst liest der
  Nutzer und nennt das Ergebnis (nicht über inoffizielle Schnittstellen abrufen).
- Rückblick ≤ 2,5 s (Regel-Banner der letzten Regel + Pille „TEIL n · Ihr habt gewählt: …“ unter dem Banner),
  dann sofort Bedrohung. Teil 1 hatte Ø 51 s Wiedergabe bei 130 s Länge → Teil 2 auf ~80 s gekürzt.
- Vorlage für Fahrzeuge und Außen-Sets: `feueralarm-teil2/` (`set_hof.py`: Hof, Straße, Auto mit Innenraum;
  `anim.py` `follow`; `render_shot.py` `car_y_fn`, `c.ampel`, `c.glas_aus`, `c.fahrerhandy`).
- Während die Stimmen laufen, mit einer **vorläufigen Zeitleiste** (geschätzte Zeilenlängen, Platzhalter-Hüllkurven)
  Testbilder aller Einstellungen rendern; die echte `timeline.py` überschreibt später alles.
- Cliffhanger-Einstellung nach der letzten Zeile (z. B. Ampel springt auf Rot-Gelb): `END_PAUSE` entsprechend verlängern.

### Rückmeldung zu Teil 2, Fassung 1 (umgesetzt in Fassung 2)

- **Anfang zu ruhig:** Ein statischer Blick aufs Handy im Keller ist kein Hook. Fortsetzungen **mitten in der Bewegung**
  beginnen (rennen, Tür knallt, Musik-Schlag), die Bedrohung im ersten Bild zeigen (Fahrer am Auto, Lichthupe),
  Regel-Banner und „Ihr habt gewählt“ liegen darüber. Keine Aufblende aus Schwarz: Das erste Bild muss knallen.
- **Wege ziehen sich:** Mehr als ~3 s Laufen über leeren Platz wirkt lang. Ziele nah ran (Auto 8 m statt 13 m),
  Figuren warten schon am Ziel statt hinzulaufen, Einsteigen per hartem Schnitt.
- **Figur „im“ Auto:** Stehende Figuren nie innerhalb einer Karosserie platzieren. Positionen relativ zum Fahrzeug
  rechnen (`hof_welt(lx, ly)`) und gegen die Fahrzeugmaße prüfen (Auto ±0,87 m breit, ±2,25 m lang).
- **Schwarzes Bild:** Steht die Kamera in einer Figur (z. B. Pohl in der Tür, Kamera auch dort), sieht man nur die
  schwarze Kontur von innen. Figuren erst auftreten lassen, wenn die Kamera weg ist (`place` hinter der Wand, dann `move`).
- **Kamera-Schlüssel überschreiben sich:** Später gesetzte `pov.at`-Ziele gewinnen. Ruck beim Anfahren und Schwenk auf
  eine Figur zeitlich trennen.
- **Übersteuerung am Anfang:** `loudnorm` (dynamisch) übersteuerte bei lautem Start (+1,5 dBTP). Lösung im Schnitt:
  `loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.75:level=0`.
- Rückblick-Sätze aus früheren Folgen wiederverwenden (Stimme bleibt gleich, keine neue Aussprache-Prüfung nötig),
  aber **in der Stille vor dem Wort** schneiden, nicht am Whisper-Zeitstempel (der lag 0,2 s zu spät: aus „Raus“
  wurde „Aus“). Kein Handy-Summen über das erste Wort legen.
- Teil 3 (`feueralarm-teil3/`): Sets `strasse` (draußen, Figuren stehend) und `turnhalle` (Abend), Gestalt mit Kapuze,
  Ende mit halber Kopfdrehung (Gesicht bleibt verborgen) als Cliffhanger.
- **Fortsetzungen nicht kürzen.** Der wichtigste Fehler der Serie: Aus „Ø 51 s bei 130 s“ wurde „zu lang“ gelesen,
  jede Fortsetzung wurde halb so lang (66 → 39 → 27 s) und verlor, was Teil 1 trägt: Regel-Rhythmus (alle 15–25 s eine
  neue Regel, 4–5 pro Folge), Schule als Ort, Bösewicht aktiv im Bild, viele Figuren, viele kleine Enthüllungen.
  51 s Wiedergabe ist stark (TikTok belohnt Gesamt-Wiedergabezeit). Richtwert je Folge: 80–130 s, 24–37 Zeilen,
  5 Regeln, 3+ Orte in der Schule, 15+ Einstellungen. Noah liest die Regeln vor (wie in Teil 1), nicht eine andere Stimme.
- **Beste Momente zum Teilen** sind kleine Tests/Fallen, die der Zuschauer sofort versteht (Teil 4: „Wie hieß unser
  Hund?“ – „Bruno.“ – „Ihr hattet NIE einen Hund.“). Solche Momente gehören ins Titelbild und in die Beschreibung.
- **Stimme ab der ersten Sekunde.** Ein Catcher nur als Text mit Effekt-Tönen („Schlag, Whoosh, Rascheln“) wirkte stumm
  und komisch. Noah flüstert den Catcher-Text selbst (`kind="catcher"`: kein zusätzlicher Untertitel, Text-Zeiten kommen
  aus der Zeitleiste), am Anfang nur leiser Regen, ein einziger Schlag bei der Enthüllung.
- **Catcher für Fortsetzungen** (ab Teil 4): Teil 2/3 blieben bei ~1.000 Aufrufen stehen, Teil 1 hatte 11.900. In
  `story.py` `CATCHER = [(text, farbe), …]` setzen: großer Text in den ersten 3 s, der ohne Vorwissen funktioniert
  („Mein Vater ist tot.“ / „Aber er steht vor mir.“), dazu den Cliffhanger der letzten Folge sofort auflösen. Jede Aussage
  in **eine** Zeile (88 px, Breite vorher messen), „Ihr habt gewählt“ erst danach. Umsetzung: `feueralarm-teil4/assemble.py`.
- Kurze Wörter in Rufen sind riskant: „Noah! JETZT!“ wurde zu „Nur… jetzt“, „Du lebst?!“ im Mix zu „liebst“. Lieber
  etwas längere, eindeutige Sätze („Komm jetzt, Noah! SCHNELL!“, „Du lebst noch?!“). Wird eine Zeile länger, die Pause
  danach (`GAP`) um genau die Differenz kürzen: dann bleiben die gerenderten Bilder synchron.
- Spannung ohne Mehrlänge: jede Szene braucht eine neue Information oder Eskalation (Tür verriegelt, Telefonat
  „Ich hab beide“, Fenster fährt von selbst herunter). Zeilen ohne neue Info streichen.
- **Bewegliche Requisiten** (ab Teil 5, `feueralarm-teil5/`): Was sich bewegen soll (Matte, Türen, Stuhl), **nach**
  `T.flatten_static()` bauen, an einem Drehpunkt (`T.empty`) mit `T.merge_children(piv, recursive=True)`; im Set-Code den
  statischen Zwilling weglassen (`turnhalle_innen(teil5=True)`). In `shots.py`: `c.dreh(name, achse, [(t, grad), …],
  ease)`, `c.schieb(name, [(t, (x, y, z)), …])`, `c.wackel(name, achse, t0, t1, amp)`. Ein einzelner Schlüssel setzt den
  Zustand für die ganze Einstellung (z. B. umgerissene Matte in der nächsten Einstellung). Tür nach innen/außen: Vorzeichen
  am Scharnier vorher ausrechnen (Blatt-Richtung × Drehung).
- **Zwei Nachrichten mit derselben Regel-Nummer** (Teil 5, Regel 17 a/b): Zeilen-IDs `r17a`/`r17b`, `timeline.py` legt
  eine zweite Vibration 0,45 s nach der ersten, `assemble.py` stapelt das zweite Banner darunter, `phone.py` erzeugt je
  Regel-Zeile einen Bildschirm (`handy_r17b.png` zeigt beide als „jetzt“). Der Bildschirmwechsel braucht einen Schnitt
  (zwei Einstellungen mit gleicher Kamera).
- **Figuren im Gang**: Beim Laufen in −Y ist „vorn“ kleineres y und rechts im Bild −x. Begleiter etwas vor und neben die
  Kamera setzen (`y − 1.0`), sonst stehen sie hinter ihr und die Kamera dreht sich um.
- **Fernen Bösewicht zeigen**: auf 12–16 m mit Brennweite 70–85 heranzoomen (sonst ist die Figur winzig).
- **Abstimmung läuft noch, Folge soll schon fertig sein** (Finale, `feueralarm-teil6/`): zwei Fassungen bauen, die sich
  nur in einem kurzen Block (~15 s) unterscheiden. `story.py`: `VARIANTE` (Umgebungsvariable), `ANFANG + ZWEIG[A|B] +
  GEMEINSAM`; `timeline.py` macht den Zweig-Block in beiden Fassungen gleich lang (Start des gemeinsamen Teils =
  Zweig-Beginn + längerer Block), dadurch sind alle Bilder außerhalb des Blocks identisch: Fassung A komplett rendern,
  für B die Bilder kopieren (echte Kopie, keine Links – Blender überschreibt sonst A) und nur die Zweig-Einstellungen
  neu rendern. Ton und Schnitt je Fassung (`VARIANTE=B python3 sound.py` usw.).
- **Finale**: Endkarte `ENDKARTE = dict(typ="ende", …)` mit „ENDE“ und Hinweis auf die neue Serie; letzte Nachricht mit
  `absender="PAPA"`, `titel="LETZTE NACHRICHT"` (die unbekannte Nummer bekommt einen Namen).
