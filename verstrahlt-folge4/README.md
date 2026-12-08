# SO HIGH · Folge 4 („Heiligabend“)

Vierte Folge im Format von Folge 1–3. Ein Erzähler spricht dich direkt an („Du …“). Jeder Satz hat einen eigenen
Schnitt, die Untertitel laufen Wort für Wort in der Bildmitte, und der Refrain **„Du bist so fucking high.“** kommt
dreimal, jedes Mal mit Drop im Beat. Folge 3 („Die Hose“) kam in 6 Stunden auf 26.400 Aufrufe, deshalb nutzt
diese Folge dasselbe Rezept. Format und Stil sind von einem TikTok-Vorbild inspiriert. Geschichte, Figuren, Bilder,
Musik und Geräusche sind eigen.

**Inhalt:** Tag neun ohne Schlaf. Er hat nachgerechnet (9 × 24 h = 216 h, 216 : 9 = 24): Heute ist Heiligabend. Und er
hat kein einziges Geschenk, nicht mal für Oma. Mission Weihnachten: Mütze, Rentiergeweih, Lichterkette, „und diesmal:
mit Hose“. Draußen hat niemand Weihnachtsstress, alle sind entspannt. Die Kinder gehen zur Schule („an Heiligabend,
krasse Streber“). Im Kiosk kauft er alles, was blinkt: einen singenden Elch und einen Duftbaum für Papa. Der
Kassierer aus Folge 3 erkennt ihn sofort und guckt als Erstes auf seine Hose. Dann fragt er: „Willst du noch einen
Adventskalender?“ („Der Typ ist so verpeilt.“) Draußen öffnet ein Kind Türchen Nummer neun („so im Rückstand“) und
schenkt ihm aus Mitleid seine Schokolade. Er sprintet zu den Eltern, klingelt und singt „Stille Nacht“, alle
Strophen. Mama macht auf, im Bademantel und mit Gurken im Gesicht. Es gibt keinen Baum und kein Essen, und Papa liegt
mit Chips auf dem Sofa. Die Armen haben Weihnachten vergessen, also nimmt er Mama ganz fest in den Arm. Mama: „Schatz…
Heiligabend ist in zwei Wochen.“ Er geht heim, schläft endlich und wacht am 27. Dezember auf: Weihnachten verpennt.
Keine Drogen: „high“ kommt nur vom Schlafmangel und den Energydrinks.

## Rezept aus Folge 3

- **Catcher in den ersten fünf Sekunden:** Der Refrain beginnt bei Sekunde 0. Danach folgen das Uhr-Schild
  „216 STUNDEN“, die absurde Rechnung auf dem Notizzettel und riesige rote Augen mit Grinsen unter dem Haken-Schild
  „HEUTE: 24.12.“.
- **Versteckte Wendung mit fairen Hinweisen, Pointe zuletzt.** Der Zuschauer glaubt mit ihm, dass Heiligabend ist.
  Die Hinweise sind fair, aber sein Blick deutet sie falsch:
  - Alle sind entspannt.
  - Die Kinder gehen zur Schule.
  - Der Kassierer bietet einen Adventskalender an.
  - Ein Kind öffnet Türchen 9.
  - Am Adventskranz brennen erst zwei Kerzen.
  - Es gibt keinen Baum.
  - Der Wandkalender in seinem Zimmer steht noch auf NOVEMBER.

  Das echte Datum ist bis zu Mamas Satz nie im Bild. Danach kommt eine zweite Pointe: Er wacht am 27. Dezember auf,
  auf dem Handy stehen 37 verpasste Anrufe von Mama.
- **Rückgriffe auf Folge 3:**
  - „Und diesmal: mit Hose.“ mit Haken-Schild „MIT HOSE“ und Kameraschwenk auf Jeans und Tennissocken
  - Der Kassierer guckt als Erstes auf die Hose.
  - Das Kind trägt den Autogramm-Kritzel im Gesicht.
  - Oma mit Dackel und der Müllmann sind wieder dabei.
- **Gag in jedem Satz**, übertriebene Gesichter (riesige Augen, Grinsen, Schock-Mund, Hundeblick), Fluchwort-Rhythmus.
- **Refrain dreimal** (Anfang, Mitte, Ende). Das Ende läuft in den Anfang.
- **Beschreibung mit „Markier jemanden“-Aufruf** und angepinntem Kommentar als Auswahlfrage („Wann hast du's
  gecheckt?“).

## Ergebnis

Folgt nach dem Schnitt (Länge, Lautheit, Whisper-Prüfung beider Fassungen).

## Ablauf (Befehle)

```bash
S=<scratchpad>; export EGL_PLATFORM=surfaceless; W=$S/models/whisper-medium
python3 tex_high.py && python3 tex_augen.py && python3 tex_folge3.py && python3 tex_folge4.py   # Bildschirme, Zettel, Kalender, Handy
REF=erzaehler_11 QWEN_DTYPE=bf16 $S/qw/bin/python stimmen.py klon $S/models/Qwen3-TTS-Base     # Erzähler, Kassierer
QWEN_DTYPE=bf16 $S/qw/bin/python stimmen.py design $S/models/Qwen3-TTS-VoiceDesign             # Mama
QA_WHISPER=$W $S/vx/bin/python stimmen.py messen && REF=erzaehler_11 QA_WHISPER=$W $S/vx/bin/python stimmen.py wahl
QA_WHISPER=$W $S/vx/bin/python timeline.py                         # Wortzeiten -> timeline.json (im Folgenordner)
for s in zimmer strasse kiosk eltern; do $S/bl/bin/python build_base.py $s build/$s.blend; done
$S/bl/bin/python render_shot.py liste build build/test             # build/shots.json
$S/bl/bin/python render_shot.py <ids> build build/frames           # Einzelbilder 720×1280 (zwei Prozesse: Liste teilen)
$S/vx/bin/python sound.py                                          # build/mix.wav, build/mix_ohne_musik.wav
python3 assemble.py build/frames                                   # out/*.mp4 (Bild und Ton)
python3 assemble.py build/frames ohne_musik                        # nur den Ton neu anlegen (Bild aus build/video_ohne_ton.mp4)
HOCH=40 TEXT_Y=1120 python3 make_cover.py 355                      # out/titelbild.png (Bild aus 03a_mission)
```

Testbilder: `render_shot.py alle build build/test test` (3 Bilder je Einstellung, halbe Größe). Einzelbild:
`render_shot.py standbild <einstellung>:<t> build <bild.png>`. Vorschau einzelner Zeitpunkte mit allen Effekten:
`python3 assemble.py build/frames vorschau 4.4,68.1` (-> `build/check_<t>.png`). Endkontrolle der Aussprache:
`QA_WHISPER=$W $S/vx/bin/python -I .claude/skills/unbekannte-nummer/scripts/aussprache_endmix.py verstrahlt-folge4 <video>`.

## Dateien

- `story.py`: 17 Abschnitte (15 Erzähler, Kassierer, Mama), gelbe Wörter, Schilder und Geräuschwörter,
  Refrain-Positionen. Im Sprechtext wird „high“ als „hai“ geschrieben, sonst liest Qwen es deutsch.
- `stimmen.py`: Der Erzähler ist ein Klon von `erzaehler_11` (dieselbe Stimme wie in Folge 1–3). Der Kassierer ist ein
  Klon seines Satzes aus Folge 3. Mama ist neu, per VoiceDesign (warme, leicht rauchige Stimme, Anfang fünfzig).
  Auswahl: Whisper erkennt jede Zeile exakt (WER 0), die Deutsch-Wahrscheinlichkeit liegt bei mindestens 0,85, danach
  zählt das flüssigste Tempo. Ausnahme ist `p15` (WER 0,05): Whisper schreibt dort nur „27.“ statt
  „siebenundzwanzigsten“.
- `set_zimmer.py`:
  - Notizzettel mit der Rechnung
  - Wandkalender auf NOVEMBER
  - Rechner „216 : 9 = 24“ auf dem Monitor
  - Kiosk-Tüte mit Elch neben dem Bett
- `set_strasse.py`:
  - Wintertag
  - Adventskalender des Kindes (Türchen 1–8 offen, Klappe 9 beweglich, dahinter die Schokolade)
  - Lichterketten
- `set_kiosk.py`:
  - Weihnachtsware auf der Theke
  - Adventskalender-Aufsteller und Duftbaum-Ständer
  - Lichterkette
  - singender Plüschelch (Kopf, Maul und Nase beweglich)
- `set_eltern.py` (neu): das Haus der Eltern.
  - Verschneiter Vorgarten mit Klingel.
  - Die Haustür mit Türkranz öffnet direkt ins Wohnzimmer.
  - Im Wohnzimmer stehen das Sofa mit Papa, ein Adventskranz mit zwei brennenden Kerzen, ein leerer Esstisch und ein
    leerer Christbaumständer.
- `figur.py`, `cast.py`:
  - Gamer mit Weihnachtsmütze, Rentiergeweih und blinkender Lichterkette (springen nacheinander auf), Jeans und
    Tennissocken
  - Mama mit Bademantel, Handtuch-Turban (mit Innenfutter, sonst schien die Kontur-Hülle schwarz durch), grüner
    Gesichtsmaske und beweglichen Gurkenscheiben
  - Papa im Jogginganzug mit Chips
  - Das Kind aus Folge 3 mit Autogramm-Kritzel
- `anim.py`: neue Posen (Kalender halten, hochhalten, geben, singen, umarmen) und der Hundeblick.
- `shots.py`: 41 Einstellungen (Zimmer 12, Straße 10, Kiosk 8, Eltern 11), etwa eine je Satz. `render_shot.py`: rendert.
- `sound.py`:
  - Eigener Electro-Beat. Der Drop kommt wie im Meme-Schnitt am Ende des Worts „high“, das Wort selbst steht frei
    (Lehre aus Folge 3).
  - Auf „Und singst …“: Plattenkratzer, dann singt er „Stille Nacht“ schief (Kazoo).
  - Bei Mama: peinliche Stille, Grillen und das Plopp der Gurken.
  - „Kein Baum“: traurige Fläche mit Chips-Knistern.
  - Vor Mamas Satz ist es komplett still, danach kommt ein Womp.
  - Heimweg und Schlaf: Spieluhr („Stille Nacht“) und Schnarchen.
  - „Du wachst auf“: Das Handy brummt zweimal, auf „siebenundzwanzigsten“ setzen Schlag und Beat ein.
  - Am Ende singt der Elch „Jingle Bells“.
  - Melodien gemeinfrei: „Stille Nacht“ (Gruber, 1818), „Jingle Bells“ (Pierpont, 1857). Alle Geräusche sind synthetisch.
- `assemble.py`:
  - Farbstimmung je Set (Zimmer lila, Straße Tageslicht, Kiosk warm, Eltern warm gedämpft), Leuchten von Monitoren
    und Kerzen
  - Wort-Untertitel mit gelben Schlüsselwörtern
  - Refrain-Effekt (Ranzoom, Funkeln)
  - Schilder:
    - Uhr „216 STUNDEN“
    - Haken-Pillen „HEUTE: 24.12.“ und „MIT HOSE“ (der Haken ist gezeichnet, die Schrift hat kein ✔)
    - gelbe Pille „TÜRCHEN 9“
    - rotes „0 GESCHENKE“
    - rotes „27.12.“ mit weißem Schlag
  - Geräuschwörter (FLUPP, KLING!, DÜDELDÜ, DING DONG, LA LA LAAA, KNISTER)
  - Sprechblasen (Kassierer, Mama)
  - Beim Zusammensetzen bringt `loudnorm` beide Fassungen in einem Durchgang auf −14 LUFS, danach begrenzt `alimiter`
    die Spitzen.
- `make_cover.py`: Titelbild aus einem Bild der Folge, mit Farbstimmung wie im Schnitt.
