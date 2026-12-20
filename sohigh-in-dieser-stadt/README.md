# SO HIGH · „In dieser Stadt schläft keiner“

Eine Einzelfolge für den 21. Dezember, im bewährten Format:
- Ein Erzähler spricht dich direkt an („Du …“), und jeder Satz hat einen eigenen Schnitt.
- Die Untertitel laufen Wort für Wort.
- Der Refrain **„Du bist so fucking high.“** kommt dreimal (Anfang, nach dem Hotspot, ganz am Schluss), jedes Mal mit
  Ranzoom und gelbem HIGH.
- Am Ende steht ein **Aufruf zum Folgen**, gesprochen von einer Figur der Geschichte (Oma).

Die Idee stammt aus der Trend-Recherche vom 20.12. (Platz 1): Das Satzmuster „In dieser Stadt …“ läuft gerade in den
USA („In this town …“) und auf Deutsch kaum. Hier wird daraus eine absurde Stadt, in der niemand schlafen darf,
solange noch einer online ist, und dieser eine bist du.

Format und Stil sind von TikTok-Trends inspiriert. Geschichte, Figuren, Bilder und Geräusche sind eigen.
**Diese Folge gibt es nur ohne Musik:** Den Sound legt der Kanal in TikTok darunter.

**Inhalt:**

1. In dieser Stadt darf niemand schlafen, solange noch einer online ist. Die ganze Stadt steht um 3:12 Uhr auf der
   Straße und starrt zu deinem lila Fenster hoch. Und du bist immer online.
2. Alle sind übermüdet:
   - Der Kioskmann schnarcht im Stehen.
   - Der Kontrolleur kontrolliert sein eigenes Ticket, dreimal.
   - Der Tierarzt hört ein Kuscheltier ab.
   - Oma strickt um vier Uhr morgens den vierzigsten Schal.
   - Sogar der Dackel hat Augenringe.
   - Der Bürgermeister hält seine Rede im Bademantel.
3. Die ganze Stadt beschließt: Du musst offline. Was dann passiert:
   - Oma zieht den Stecker, aber du hast eine Powerbank.
   - Der Bürgermeister schaltet das Internet ab, aber du machst einen Hotspot.
   - Die Nachbarn singen unter deinem Fenster ein Schlaflied, und du drehst lauter.
4. Um fünf Uhr morgens gehst du endlich offline. In derselben Sekunde schläft die ganze Stadt ein, Licht für Licht.
   Der Kioskmann schläft auf der Kasse, der Kontrolleur im Gang, Oma in der Wolle. Nur einer liegt noch wach: du.
5. Zum Schluss schreckt Oma hoch und fragt: „Und du? Wie lange warst du am längsten wach? Und folg ihm, sonst muss die
   ganze Stadt wieder wach bleiben.“ Bei „folg“ zeigt sie zum Folgen-Knopf, danach strickt sie drohend weiter.

Keine Drogen, kein Alkohol: „high“ kommt nur vom Schlafmangel. Keine Marken: Handy, Powerbank, Kasse und Fahrschein
sind ohne Namen. Der Gamer bleibt ohne Namen. Das Schlaflied ist Brahms' „Guten Abend, gut' Nacht“ (1868,
gemeinfrei), nur gesummt auf „la“ und ohne Instrumente.

## Rezept

- **Ohne Vorwissen verständlich:** Es ist eine abgeschlossene Geschichte. Die Regel steht im ersten Satz, der Refrain
  kommt ab Sekunde 5.
- **Bekannte Figuren, neuer Zusammenhang:** Kioskmann, Kontrolleur, Tierarzt, Oma und Dackel kennt man vom Kanal.
  Hier braucht man sie nicht zu kennen, jede bekommt einen Satz und ein Bild.
- **In jedem Satz ein greifbares Bild:**
  - die ganze Stadt starrt zu deinem Fenster hoch
  - der Teddy auf dem Behandlungstisch
  - der Schalberg neben Oma
  - der Bürgermeister im Bademantel mit Amtskette
  - Oma mit dem Stecker in der Hand
  - die Faust auf dem roten Knopf („INTERNET: AUS“)
  - die Nachbarn mit Kerzen unter dem Fenster
  - die Fenster der Straße, die eins nach dem anderen ausgehen
- **Spiegelung als Pointe:** Die Figuren aus dem ersten Teil kommen in derselben Reihenfolge schlafend wieder, nur
  du bist wach.
- **Kommentar-Frage:** Oma fragt, wie lange man am längsten wach war. Der angepinnte Kommentar gibt Stufen vor.
- **Aufruf zum Folgen in der Geschichte:** Oma spricht ihn („Und folg ihm, sonst muss die ganze Stadt wieder wach
  bleiben.“). Die gelbe FOLGEN-Pille mit wippendem Pfeil zum Profilbild erscheint in der Pause vor „Und folg ihm“.
- **Länge über 60 s** (62,3 s, Creator Rewards).

## Ergebnis

| Datei | Inhalt |
|---|---|
| `out/so_high_in_dieser_stadt_ohne_musik.mp4` | fertiges Video, Ton nur Stimmen und Geräusche (nicht im Repo) |
| `out/titelbild.png` | Titelbild „IN DIESER STADT SCHLÄFT KEINER“, die Stadt starrt zu deinem Fenster hoch |
| `out/beschreibung.txt` | Beschreibung mit Kommentar-Frage, Aufruf zum Folgen und Hashtags |
| `out/kommentar.txt` | angepinnter Kommentar mit Stufen nach Stunden |

- 62,3 s, 1080×1920, 30 fps, H.264 und AAC. 28 Einstellungen, 1.868 Einzelbilder.

**Prüfung des fertigen Videos:**
- Lautheit: −14,1 LUFS, Spitze −1,7 dBTP (vorher −14,8 LUFS).
- Aussprache (`aussprache_endmix.py`, Whisper medium): 16 von 17 Zeilen exakt erkannt. Bei der 17., p06, schreibt
  Whisper nur „4 Uhr“ und „40.“ statt „vier Uhr“ und „vierzigsten“. Gesprochen ist sie richtig.
- Kontaktbogen alle 2 s: Alle Bilder sind lesbar. Schilder und Untertitel liegen in der Sicherheitszone, die
  FOLGEN-Pille steht ab 57 s, und Oma zeigt bei 58 s zum Folgen-Knopf.

**Nach den Testbildern korrigiert:**
- Oma hält den Stecker in Einstellung 10a jetzt mit offener Hand nach vorn. Mit erhobenem Arm lief das Kabel durch
  ihr Gesicht, mit der Faust verschwand der Stecker hinter dem Kopf.
- Bei schlafenden Figuren sind jetzt Augen und Pupillen ganz zu. Vorher wurde bei „zu“ nur das Augenweiß gestaucht,
  und die Augen wirkten offen.
- Neue Kameras:
  - 14b: diagonal auf die Häuser gegenüber, damit man das Ausgehen der Fenster sieht
  - 15a: Kioskmann im Profil, die Wange auf der Kasse
  - 15b: Kamera über den Knien des Kontrolleurs
  - 16b: von oben auf dein Gesicht
  - 05: Teddy von vorn links, Bruststück sichtbar
  - 10b und 11b: Handy mehr zur Bildmitte
- Der Dackelkopf sinkt in 07 nach unten.

## Ablauf (Befehle aus diesem Ordner)

`S` ist der Ordner mit den Werkzeugen aus `.claude/skills/unbekannte-nummer/scripts/setup.sh`.

```
REF=erzaehler_11 QWEN_DTYPE=bf16 $S/qw/bin/python stimmen.py klon $S/models/Qwen3-TTS-Base
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python stimmen.py messen
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python stimmen.py wahl
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python timeline.py
$S/vx/bin/python tex_stadt.py                                             # Handy-Bildschirme
EGL_PLATFORM=surfaceless $S/bl/bin/python build_base.py stadt build/stadt.blend   # je Set: stadt, zimmernacht,
                                                                          # kiosknacht, busnacht, praxisnacht, omanacht
EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py liste build build/test
EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py <ids> build build/frames   # zwei bis drei Prozesse
$S/vx/bin/python sound.py                                                 # build/mix_ohne_musik.wav
$S/vx/bin/python assemble.py build/frames                                 # out/so_high_in_dieser_stadt_ohne_musik.mp4
$S/vx/bin/python lautheit.py out/so_high_in_dieser_stadt_ohne_musik.mp4 build/mix_ohne_musik.wav -14.0
$S/vx/bin/python make_cover.py <bildnummer>                               # out/titelbild.png
```

Prüfhilfen:
- `HAENDE=1` vor `render_shot.py standbild …` druckt je Bild Lage, Handfläche und Fingerrichtung beider Hände.
  Daraus rechnet ein kleines Skript die Drehung einer Requisite in der Hand (Handfläche −Y, Finger −Z). So wurden
  Stricknadeln, Kerzen, Handy, Powerbank, Stethoskop und Stecker ausgerichtet.
- Die Straßenszenen mit der ganzen Menge rendern am langsamsten (rund 8 s je Bild bei drei Prozessen). Am besten
  verteilt man sie auf zwei Prozesse.

## Dateien, die sich gegenüber dem Weihnachts-Special („Heiligabend-Bingo“) geändert haben

- `story.py`: 17 Abschnitte, 16 Erzähler und 1 Oma. „Die ganze Stadt beschließt: …“ statt „Die Stadt beschließt“,
  weil die Stimme in allen Takes das „t“ von „beschließt“ verschluckte.
- `stimmen.py`: Omas „Und du?“ ist als Take fest gewählt (hörbare Pause, Frageton).
- `timeline.py`: ohne Stempel- und Bingo-Ereignisse. Pausen je Zeile und nach einzelnen Wörtern, damit das Video über
  60 s kommt und das Schlaflied nach „Schlaflied“ Platz hat (1,3 s).
- `set_strasse.py`, `build_base.py`: Set `stadt`, die Straße bei Nacht:
  - 45 beleuchtete Fenster (dein lila Fenster und 44 weitere), jedes einzeln ausschaltbar
  - Mond, Laternen, Lichterketten, Rednerpult mit Stadtwappen, roter Knopf
  - Dazu die Nacht-Sets `zimmernacht`, `kiosknacht`, `busnacht`, `praxisnacht` (mit Teddy) und `omanacht` (mit
    Schalberg).
- `render_shot.py`: neue Requisiten: Strickzeug mit Schal, Netzstecker mit Kabel, Powerbank, Kerze, Stethoskop-
  Bruststück.
- `anim.py`: Der Rumpf kann sich jetzt auch seitlich neigen (dritter Wert bei `bend`), so kippt Oma in den Schalberg.
- `shots.py`: 28 Einstellungen. Schlafende Figuren haben ganz geschlossene Augen (`augen_zu`). Die Fenster gehen in
  `kaskade()` nach Entfernung zu deinem Fenster aus, mit etwas Zufall.
- `tex_stadt.py`: Handy-Bildschirme (Spiel mit Powerbank, Hotspot an, Handy aus).
- `sound.py`:
  - je Set eigene Atmosphäre: Wind auf der Straße, PC-Lüfter bis zum Stecker, Kühlschrank im Kiosk, Busmotor,
    Neonröhre, Wanduhr bei Oma
  - Uhr bei „3:12 UHR“ und „5:00 UHR“, Tastatur, Schnarchen und Hochschnauben, drei Piepser beim Kontrollieren
  - Quietschtier, Stricknadeln, Dackel winselt, Mikrofon pfeift, blecherne Rede, Hammerschlag bei „offline“
  - Stecker raus und der PC geht aus, Power-up, Faust auf den Knopf mit „kein Netz“, Hotspot-Töne
  - das Schlaflied (nur Stimmen, durchs Fenster gedämpft), Lauter-Piepser und Spielgeräusche aus dem Headset
  - Handy aus, ein Lichtschalter je Fenster (leiser, je weiter weg), Schnarchen in Kiosk, Bus und Wohnzimmer
  - FOLGEN-Pling, zum Schluss ein dunkles Brummen

  Pling und Schlaflied sitzen in den echten Sprechpausen der Stimmspur.
- `assemble.py`:
  - Nachtlook je Set, Fenster und Laternen leuchten
  - Schilder „3:12 UHR“, „ZZZ“, „SCHAL NR. 40“, „INTERNET: AUS“, „5:00 UHR“
  - keine Bingo-Karte mehr
  - FOLGEN-Pille in der Pause vor „Und folg ihm“
- `make_cover.py`: Titelbild mit der starrenden Menge und der Schlagzeile oben.
