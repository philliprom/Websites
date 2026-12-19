# SO HIGH · Staffel 2, Folge 4 („Der Aufzug“)

Vierte Folge der zweiten Staffel im bewährten Format:
- Ein Erzähler spricht dich direkt an („Du …“), und jeder Satz hat einen eigenen Schnitt.
- Die Untertitel laufen Wort für Wort.
- Der Refrain **„Du bist so fucking high.“** kommt viermal (Anfang, nach „Starkes Rätsel.“, nach „Du nimmst alle.“,
  Schluss), jedes Mal mit Ranzoom und gelbem HIGH.
- Am Ende steht ein **Aufruf zum Folgen**, gesprochen von einer Figur der Geschichte.

Format und Stil sind von einem TikTok-Vorbild inspiriert. Geschichte, Figuren, Bilder und Geräusche sind eigen.
**Diese Folge gibt es nur ohne Musik:** Den Sound legt der Kanal in TikTok darunter.

**Inhalt:** Tag achtzehn ohne Schlaf. Du willst nur Energydrinks holen, da bleibt der Aufzug stecken. Mit drin sind
ein Mann im Anzug und eine Oma mit Plätzchen. Für dich ist das endlich mal wieder ein Escape Room, und zwar ohne
Eintritt.

Der Mann ruft: „Wir stecken fest!“ Du suchst Hinweise und findest auf der Plakette „zwanzig neunzehn“: der Code! Du
tippst ihn ein, aber nichts passiert. Starkes Rätsel.

Der Mann drückt den Notrufknopf. Anfänger, denn Hinweise kosten Punkte (−500 PUNKTE). Die Zentrale meldet: „Der
Techniker ist in zwei Stunden da.“ Zwei Stunden Zeitlimit, du brauchst höchstens zehn Minuten. Sein Handy hat kein
Netz, wie in jedem Horrorspiel.

Die Oma fragt: „Möchtest du ein Plätzchen, Junge?“ Plus fünfzig Leben, du nimmst alle. Du steigst auf seinen Koffer.
In der Decke ist eine Luke, abgeschlossen. Kostet bestimmt extra.

Nach zwei Stunden geht die Tür auf: knapp geschafft. Du fragst nach der Bestenliste. Der Techniker sagt: „Junge… das
war kein Escape Room. Der Aufzug war kaputt.“ Dabei tippt er auf den Aushang „Wartung am 18.12., bitte die TREPPE
benutzen!“. Du gibst trotzdem fünf Sterne und fährst nochmal: Level zwei.

Zum Schluss dreht sich der Techniker zur Kamera: „Und ihr? Folgt ihm. Aber nehmt die Treppe.“ Hinter ihm gehen die
Oma und der Mann die Treppe hoch.

Keine Drogen, kein Alkohol: „high“ kommt nur vom Schlafmangel und den Energydrinks. Der Gamer bleibt ohne Namen.

## Rezept

- **Ohne Vorwissen verständlich:** Keine Fortsetzung ist nötig. Der Refrain kommt ab Sekunde 0: ihr drei eng im
  Aufzug, Aufzug-Schweigen, dann reißt du die roten Augen auf. Danach folgen das Uhr-Schild „432 STUNDEN“ und der
  RUMMS.
- **Der Witz geht auf dich, die Zuschauer wissen es früher:**
  - Der Aufzug bleibt sichtbar mit einem Schlag stecken.
  - Der Mann ist wirklich in Panik, die Oma bleibt freundlich.
  - Auf dem Aushang in der Kabine steht „Wartung heute, bitte die TREPPE benutzen“.
  - Die Plakette ist einfach die Prüfplakette (2019).

  Du spielst Escape Room bis zum Schluss.
- **In jedem Satz ein greifbares Bild:** 2-0-1-9 leuchtet im Tableau, aber nichts passiert. Dazu kommen
  Notrufglocke und „−500 PUNKTE“, Uhr „2:00:00“, „KEIN NETZ“ auf dem Handy und das Flackerlicht beim „Horrorspiel“.
  Es folgen „+50 HP“, die ganze Dose im Arm, die rappelnde Luke „NOTAUSSTIEG“ und die Kasse bei „Kostet bestimmt
  extra“.
- **Pointe spät** („Junge… das war kein Escape Room. Der Aufzug war kaputt.“, mit Plattenkratzer davor). Die zweite
  Pointe kommt danach: fünf Sterne auf dem Handy, und du fährst nochmal, Level zwei.
- **Aufruf zum Folgen in der Geschichte:** Der Techniker spricht ihn („Und ihr? Folgt ihm. Aber nehmt die Treppe.“).
  Dazu erscheint die gelbe „FOLGEN“-Pille mit wippendem Pfeil zum Profilbild in der rechten Knopfspalte. Die
  Beschreibung gibt einen Grund zum Folgen („Folg ihm für Level 2“).
- **Länge über 60 s** (63,9 s, Creator Rewards).
- **Endkontrolle:** 17 von 17 Zeilen werden im fertigen Video exakt erkannt. Die Lautheit liegt bei −14,2 LUFS mit
  einer echten Spitze von −1,8 dBTP (`lautheit.py`). Format: 1080×1920, 30 Bilder/s. Die Untertitel stehen je
  Einstellung so, dass sie weder Gesichter noch Plakette, Tasten, Handy oder Aushang verdecken.

## Ergebnis

ERGEBNIS_ZAHLEN

## Ablauf (Befehle aus diesem Ordner)

`S` ist der Ordner mit den Werkzeugen aus `.claude/skills/unbekannte-nummer/scripts/setup.sh`.

```
$S/vx/bin/python tex_s2f4.py                                              # Plakette, Aushänge, Tableau, Handybilder
REF=erzaehler_11 QWEN_DTYPE=bf16 $S/qw/bin/python stimmen.py klon $S/models/Qwen3-TTS-Base
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python stimmen.py messen
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python stimmen.py wahl
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python timeline.py
EGL_PLATFORM=surfaceless $S/bl/bin/python build_base.py aufzug build/aufzug.blend
EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py liste build build/test
EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py <ids> build build/frames   # zwei Prozesse
$S/vx/bin/python sound.py                                                 # build/mix_ohne_musik.wav
python3 assemble.py build/frames                                          # out/so_high_s2_folge4_ohne_musik.mp4
python3 make_cover.py <bildnummer>                                        # out/titelbild.png
```

Prüfhilfen:
- `ORTE=a,b` vor `render_shot.py standbild …` druckt die Weltlage aller Objekte mit diesen Namensanfängen.
- `MATRIX=1` druckt zusätzlich ihre Drehmatrix.

So wurden die Handys in 10a und 16a ausgerichtet: Der Bildschirm zeigt zur Kamera, und die Schrift steht aufrecht.

## Dateien, die sich gegenüber Staffel 2, Folge 3 geändert haben

- `story.py`: 17 Zeilen, nämlich 12 Erzähler, 1 Mann im Anzug, 1 Oma, 1 Zentrale und 2 Techniker.
  - Schilder: 432 STUNDEN, RUMMS, −500 PUNKTE, 2:00:00, +50 HP, ★★★★★.
  - Gelbe Wörter, Refrain viermal.
  - „Endlich mal wieder Escape Room“ statt „Endlich mal ein Escape Room“, weil die Stimme sonst „eine Escape Room“
    sagte.
- `stimmen.py`: Stimmen geklont aus vorhandenen Referenzen:

  | Figur | Referenz |
  |---|---|
  | Mann im Anzug | Kramer |
  | Oma | Oma |
  | Zentrale | Radio |
  | Techniker | Müllmann aus Folge 2 |

  Für die Pointe ist der trockenere, tiefere Take fest gewählt. `asr.py`: Zahlen 18, 2019 und 50.
- `tex_s2f4.py` (neu):
  - Prüfplakette 2019, Wartungs-Aushang mit „HEUTE!!!“, Tableau mit Tasten 0–9 und Notrufglocke
  - Schilder 630 kg und NOTAUSSTIEG
  - Handybilder „KEIN NETZ“ und Bewertung mit fünf Sternen
  - Noppenboden, Stahl, Etagenschild
- `set_aufzug.py` (neu):
  - Kabine: Stahlwände, Spiegel, Handlauf, Lichtfeld, Luke, Tableau
  - Flur: Fliesen, Wohnungstür, Treppe mit Geländer, Ruftaste, Aushang
  - Bewegliche Teile: Türflügel, Luke, Notruftaste, leuchtende Tastenringe, drei Finger für Nahaufnahmen von
    Tastendrücken, Rollkoffer
- `figur.py`, `cast.py`, `build_base.py`:
  - Anzug (Hemd, Krawatte, Revers, Einstecktuch)
  - Mann im Anzug mit Brille, Techniker in blauer Jacke mit Mütze
  - Set `aufzug`
- `render_shot.py`: Plätzchendose mit Deckel, Keks und Werkzeugkiste als Requisiten, Farbstimmung `aufzug`.
- `shots.py`: 35 Einstellungen. Die Tastendrücke (2-0-1-9, Notruf, Tippen auf den Aushang) macht ein Finger-Requisit
  statt des Arms, damit sie genau sitzen.
- `timeline.py`: Pausen nach „neunzehn.“, „ein.“, „Notrufknopf.“, „Netz.“, „Leben.“, „Luke.“, „auf.“, „Junge…“,
  „nochmal.“ und „Und ihr?“.
- `sound.py`:
  - Fahrender Aufzug, RUMMS mit ausgehendem Motor, flackerndes Licht (gleiches Muster wie im Bild)
  - Tastentöne genau auf den Fingerdrücken, Grillen bei „Nichts passiert“
  - Notrufglocke, Fehler-Summer, Lautsprecher-Knacken um die Zentrale
  - „Kein Netz“-Ton, Horror-Brummen, Power-up
  - Keksbisse, knarzender Koffer, rappelnde Luke, Kasse
  - Aufzug-Ding und Türen, Plattenkratzer vor „Junge…“, Tippen auf den Aushang
  - Sterne-Plings, Schritte auf der Treppe, FOLGEN-Pling

  Glocke, „Kein Netz“, Kasse, Kratzer und Pling sitzen in den echten Sprechpausen der Stimmspur.
- `assemble.py`:
  - Kabine in kühlem Neonlicht, Flur wärmer
  - Sprecherfarben: Mann im Anzug orange, Oma rosa, Zentrale grün, Techniker hellblau
  - Neue Schilder: rote Pille „−500 PUNKTE“, „+50 HP“ mit Herz, fünf Sterne nacheinander
  - Flackern beim RUMMS und bei „Horrorspiel“
  - FOLGEN-Pille in der Pause nach „Und ihr?“
