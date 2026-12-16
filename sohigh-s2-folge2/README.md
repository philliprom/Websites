# SO HIGH · Staffel 2, Folge 2 („Der Follower“)

Zweite Folge der zweiten Staffel im bewährten Format: Ein Erzähler spricht dich direkt an („Du …“), jeder Satz hat
einen eigenen Schnitt, die Untertitel laufen Wort für Wort, der Refrain **„Du bist so fucking high.“** kommt viermal
(Anfang, beim Aussteigen, bei „Fans sind Familie“, Schluss) mit Ranzoom und gelbem HIGH. Neu ist ein **Aufruf zum
Folgen** am Ende, gesprochen von einer Figur der Geschichte. Format und Stil sind von einem TikTok-Vorbild inspiriert.
Geschichte, Figuren, Bilder und Geräusche sind eigen. **Diese Folge gibt es nur ohne Musik:** den Sound legt der Kanal
in TikTok darunter.

**Inhalt:** Tag sechzehn ohne Schlaf. Du streamst seit drei Jahren, sieben Zuschauer, einer davon ist Mama. Heute im
Bus kommt ein Mann direkt auf dich zu und zeigt dir seinen „Fanausweis“ (PRÜFDIENST). Die Oma neben dir hält ihm
einen Zettel hin, auch ein Fan, er will aber nur dich. „Haben Sie was zum Vorzeigen?“ Du zeigst ihm deinen Stream,
er ist sprachlos. „Sie steigen jetzt mit mir aus.“ Er will dich privat treffen. Er geht hinter dir her, überallhin:
dein erster echter Follower. Ausweis, Name (Nachtfalke 77, er schreibt mit), Adresse (er will dich besuchen, Fans
sind Familie). „Hier unterschreiben.“ Dein erstes Autogramm, mit Herzchen. „Das macht sechzig Euro.“ Er will dir
sechzig Euro schenken. Nein, für Fans ist alles gratis. „Junge… ich bin Kontrolleur. Du bist schwarzgefahren.“ Du bist
doch gar nicht gefahren, der Bus ist gefahren (hinter euch fährt er vorbei). Abends im Stream: Zuschauer Nummer acht.
Er ist geblieben, er sitzt bei dir auf dem Bett. Zum Schluss schaut er in die Kamera: „Und Sie? Folgen Sie ihm
schon? Ich kontrolliere das.“

Keine Drogen, kein Alkohol: „high“ kommt nur vom Schlafmangel und den Energydrinks. Der Gamer bleibt ohne Namen (auf
dem Ausweis steht „M. Mustermann“).

## Rezept

- **Ohne Vorwissen verständlich:** keine Fortsetzung nötig. Refrain ab Sekunde 0, rote Augen ganz nah im Bus,
  Uhr-Schild „384 STUNDEN“, dann das Handy mit „LIVE 7“ und Mamas Chat.
- **Der Witz geht auf dich, die Zuschauer wissen es früher:** Dienstausweis „PRÜFDIENST“, die Oma hält sofort ihren
  Fahrschein hoch, an der Tür klebt „Ohne gültigen Fahrschein: 60 €“, sein Prüfgerät. Du merkst es bis zum Schluss
  nicht.
- **Pointe spät** („Junge… ich bin Kontrolleur.“), zweite Pointe danach („Der Bus ist gefahren.“), dritte im Zimmer
  (er ist wirklich dein achter Zuschauer).
- **Aufruf zum Folgen in der Geschichte:** Der Kontrolleur spricht ihn („Folgen Sie ihm schon? Ich kontrolliere
  das.“), dazu eine gelbe „FOLGEN“-Pille mit wippendem Pfeil zum Profilbild in der rechten Knopfspalte. Die
  Beschreibung gibt den Grund zum Folgen („Folg für Tag 17“).
- **Länge über 60 s** (Creator Rewards), kurze Pausen auf den Pointen statt mehr Text.

## Ergebnis

ERGEBNIS_ZAHLEN

## Ablauf (Befehle aus diesem Ordner)

`S` ist der Ordner mit den Werkzeugen aus `.claude/skills/unbekannte-nummer/scripts/setup.sh`.

```
python3 tex_s2f2.py                                                       # Bus-Schilder, Ausweise, Fahrschein, Gerät, Handy
REF=erzaehler_11 QWEN_DTYPE=bf16 $S/qw/bin/python stimmen.py klon $S/models/Qwen3-TTS-Base
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python stimmen.py messen
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python stimmen.py wahl
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python timeline.py
EGL_PLATFORM=surfaceless $S/bl/bin/python build_base.py bus build/bus.blend
EGL_PLATFORM=surfaceless $S/bl/bin/python build_base.py zimmer2 build/zimmer2.blend
EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py liste build build/test
EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py <ids> build build/frames   # zwei Prozesse
$S/vx/bin/python sound.py                                                 # build/mix_ohne_musik.wav
python3 assemble.py build/frames                                          # out/so_high_s2_folge2_ohne_musik.mp4
python3 make_cover.py <bildnummer>                                        # out/titelbild.png
```

Prüfhilfe: `HAENDE=1` vor `render_shot.py … test` druckt Lage, Handfläche und Fingerrichtung jeder Hand. Damit sind
Ausweis, Fahrschein und Gerät so gedreht, dass das Bild zum Gegenüber bzw. zur Kamera zeigt.

## Dateien, die sich gegenüber Staffel 2, Folge 1 geändert haben

- `story.py`: 23 Zeilen (14 Erzähler, 9 Kontrolleur), Schilder (384 STUNDEN, 7 ZUSCHAUER, 1 FOLLOWER, 8 ZUSCHAUER),
  gelbe Wörter, Refrain viermal. „Fanausweis“ statt „Fankarte“ (jeder Take klang nach „Fangkarte“), „Zuschauer Nummer
  acht“ statt „acht Zuschauer“ (das t ging im Z verloren).
- `stimmen.py`: Kontrolleur als Klon der Müllmann-Stimme. `asr.py`: Zahlen 16, 60, 77 und 384.
- `tex_s2f2.py` (neu): Anzeige „Nächster Halt: Marktplatz“, Türaufkleber „Ohne gültigen Fahrschein: 60 €“, Linie
  „7 Marktplatz“, Haltestellenschild, Dienstausweis PRÜFDIENST, dein Ausweis (Augenfarbe: rot), Fahrschein der Oma,
  Prüfgerät (Name, Unterschrift mit Herz), Handy und Monitor mit Stream und Chat.
- `set_bus.py` (neu): Stadtbus innen (Viererplatz, Haltestangen, STOP-Knöpfe, Entwerter, vorbeiziehende Häuser) und
  Haltestelle draußen (Bus mit öffnenden Türen, Wartehäuschen, Schneehaufen, Häuser gegenüber).
- `set_zimmer.py`: Monitorbilder einstellbar (`BILD_MONI`), Set `zimmer2` für den Abend.
- `cast.py`, `build_base.py`: Kontrolleur mit Mütze und Schnurrbart; Sets `bus` und `zimmer2`.
- `render_shot.py`: Prüfgerät in der Hand (gelber Griff, Bildschirm zu ihm oder zu dir), Prüfhilfe `HAENDE=1`.
- `shots.py`: 30 Einstellungen.
- `timeline.py`: Pausen nach „Fan.“, „Nachtfalke 77“, „schenken.“, „Junge…“, „gefahren.“ und „schon?“.
- `sound.py`: Busmotor, Schritte im Bus und im Schnee, Türzischen, STOP-Ding, Gerätepiepen und Tippen, Rascheln,
  Kasse, Plattenkratzer und Blech auf der Pointe, vorbeifahrender Bus (links nach rechts), Stream-Pling, abends
  Raumton und PC-Lüfter.
- `assemble.py`: Schild mit Augen-Symbol für Zuschauerzahlen, Kontrolleur hellblau, im Bus klares Tageslicht, an der
  Haltestelle kalter Wintertag, FOLGEN-Pille mit Pfeil zum Profilbild ab „Folgen Sie ihm schon?“.
