# ALTE AKTEN · Fall 02: London 1952 (der Große Smog)

Neues Video vom 21.12.2026 nach der Rückmeldung zu Fall 01. Dem Video fehlten zwei Dinge: der **Techno-Beat**, der wie
im Vorbild ab der ersten Sekunde trägt, und ein **Einstieg, der sofort packt** („10.000 Tote oder so was“). Als
zusätzliche Referenz diente ein Nachrichten-Video mit Acid-Techno (ca. 158 BPM, durchgehende Kick, Clap auf 2 und 4).
Von dort sind **nur Format und Stil** übernommen: schwarze Kästen mit heller Schrift, Fadenkreuz über dem Bild,
Verlaufskurve, einfache schwarze Symbole, schnelle Schnitte, schneller Sprecher über lautem Beat.

**Nicht übernommen:** Geschichten, Bilder, Ton und Musik des Vorbilds. Der Beat (`beat.py`) ist komplett synthetisch
und eigen: Acid-Techno mit 158 BPM, eigener Basslinie und eigenen Klängen. Die Fassung ohne Beat ist zum Unterlegen
eines TikTok-Sounds in der App gedacht.

## Was gegenüber Fall 01 anders ist

| Punkt | Fall 01 (Köpenick) | Fall 02 (London) |
|---|---|---|
| Einstieg | „Ein Schuster. Vorbestraft.“ | **„Zwölftausend Tote.“**, die Zahl steht schon im ersten Bild, Einschlag und Kick auf 0,0 s |
| Beat | Trap, 145 BPM, halbes Tempo, unter der Stimme um 8–15 dB abgesenkt | **Acid-Techno, 158 BPM**, Kick auf jedem Schlag ab 0,0 s, unter der Stimme nur −2 dB (Tiefen) / −7 dB (Höhen) |
| Lautstärke Beat | Spitze −15,5 dB | Spitze −9 dB (gesamt etwa so laut wie die Stimme) |
| Tempo | Pausen 0,26 s | Pausen 0,12 s, jede Zeile setzt auf einer Achtel ein |
| Grafik | Schrift, Stempel, Zahlen | zusätzlich schwarze Balken, Fadenkreuz, Todeskurve, 6 neue Symbole |
| Dramaturgie | Aussetzer vor dem Titel | Aussetzer vor „LONDON 1952“, unter der Kurve („das Sterben hört nicht auf“) und einen Schlag vor „rund 12.000“; danach zusätzliche Stabs |

## Fakten und Quellen (geprüft am 21.12.2026)

Aussagen im Video:

- 5.–9. Dezember 1952: kalt, mehr Kohle geheizt, dazu Kraftwerke und Fabriken; windstill, warme Luft liegt wie ein
  Deckel über kalter Luft (Inversion).
- Sicht teils nur wenige Meter, manche sahen ihre eigenen Füße nicht.
- Busse und Autos standen, nur die U-Bahn fuhr; Polizisten leiteten den Verkehr mit Fackeln.
- Im Sadler's Wells Theatre wurde „La Traviata“ abgebrochen, weil das Publikum die Bühne nicht mehr sah.
- Bis zum 9. Dezember rund 4.000 Tote (Zahl der Regierung); spätere Schätzung rund 12.000 (Studie von 2004).
- Ein vorläufiger, nie abgeschlossener Bericht schob die späteren Toten auf eine Grippe.
- 2016 (PNAS): In den Nebeltröpfchen hatte sich Schwefelsäure gebildet.
- 1956 Clean Air Act; gilt als schlimmste Luftverschmutzung in der Geschichte Großbritanniens.

Quellen:
[Wikipedia: Great Smog of London](https://en.wikipedia.org/wiki/Great_Smog_of_London),
[Met Office](https://weather.metoffice.gov.uk/learn-about/weather/case-studies/great-smog),
[London Museum](https://www.londonmuseum.org.uk/collections/london-stories/the-great-smog-of-1952/),
[history.com](https://www.history.com/this-day-in-history/december-5/smog-kills-thousands-in-england),
[Smithsonian](https://www.smithsonianmag.com/smart-news/how-an-extreme-combination-of-fog-and-air-pollution-brought-london-to-a-standstill-and-resulted-in-thousands-of-fatalities-180985515/),
[National Geographic](https://www.nationalgeographic.com/history/article/great-smog-of-london-1952-coal-air-pollution-environmental-disaster),
[National Archives (Blog)](https://blog.nationalarchives.gov.uk/the-great-smog-of-1952/),
[Historic England](https://heritagecalling.com/2022/12/01/the-great-smog-of-london-1952),
[Flashbak (Sadler's Wells)](https://flashbak.com/?p=45579),
[Texas A&M 2016](https://stories.tamu.edu/news/2016/11/14/researchers-solve-mystery-of-historic-1952-london-fog-and-current-chinese-haze/),
[NPR 2016](https://www.npr.org/sections/thetwo-way/2016/11/23/503156414/research-on-chinese-haze-helps-crack-mystery-of-londons-deadly-1952-fog),
PNAS, DOI 10.1073/pnas.1616540113,
[Wikipedia: Clean Air Act 1956](https://en.wikipedia.org/wiki/Clean_Air_Act_1956).

Bewusst **nicht** verwendet, weil in den Quellen nicht bestätigt: stehengebliebene Krankenwagen, ausverkaufte Särge
oder Blumen, Wind als Grund für das Ende (im Text steht „das Wetter schlägt um“). Die **Kurve** in l20 ist
**schematisch** (so beschriftet, ohne Zahlen): normal, steiler Anstieg 5.–9. Dezember, danach bis Februar erhöht.

## Dateien

| Datei | Inhalt |
|---|---|
| `story.py` | Sprechtext (27 Zeilen), Fakten im Kopf |
| `stimme.py` | Sprecher: Klon der Stimme „kramer“ (Qwen3-TTS, lokal), Auswahl per Whisper |
| `timeline.py` | Takes schneiden, Wortzeiten, Zeilen auf Achteln des Beats (158 BPM) anlegen |
| `szenen.py` | 19 gezeichnete Hintergründe (Skyline, Nebel, Schornsteine, Kraftwerk, Inversion, Straße mit Doppeldecker, Polizist mit Fackel, Zimmer, Theater, Menge, Bericht, Labor, Tropfen, Parlament …) |
| `karten.py` | je Zeile: Hintergrund, Kamerafahrt, Schrift, Balken, Fadenkreuz, Kurve, Stempel, Symbole, Zeitanker |
| `plan.py` | Karten mit absoluten Zeiten, Ereignisse für den Ton |
| `video.py` | Bilder 1080×1920, 30 fps: Feld, unscharfer Hintergrund, Balken, Fadenkreuz, Kurve, Stempel, Glitch-Schnitte, Korn |
| `beat.py` | eigener Acid-Techno: Kick, Rumble, Clap, Hats, Acid-Bass (Filter öffnet sich in Sprechpausen), Stabs, Einschläge, Riser, Aussetzer |
| `ton.py` | Mischung: Stimme (Präsenz +3,5 dB, De-Esser), Beat, Wisch, Aufschlag, Balken-Schlag, Einrasten, Zählwerk, Schreibmaschine, Pling |
| `cover.py` | Titelbild |
| `pruefen.py` | Endkontrolle: jede Zeile im fertigen Video per Whisper |
| `machen.sh` | alles nach dem Vertonen in einem Lauf |
| `out/beschreibung.txt`, `out/kommentar.txt` | Text für TikTok und den angepinnten Kommentar |

## Prüfung der fertigen Fassung (21.12.2026)

| Punkt | Ergebnis |
|---|---|
| Länge, Format | 98,2 s, 2.945 Bilder, 1080×1920, 30 fps, H.264, je ca. 101 MB |
| Lautheit | mit Beat −14,0 LUFS / −1,8 dBTP, ohne Beat −14,1 LUFS / −1,9 dBTP |
| Aussprache (`pruefen.py`, Fassung mit Beat) | **27 von 27 Zeilen exakt erkannt** (Whisper medium), auch im fertigen MP4 |
| Takes | 2 je Zeile, alle 54 ohne Erkennungsfehler; l19 und l23 mit schwächster Wortsicherheit nur bei Ziffern („4.000“, „2016“) |
| Beat ab Sekunde 0 | Tiefen-Spitzen im MP4: −3,9 dBFS auf 0,0 s (Einschlag), danach jeder Schlag −8 bis −11 dBFS |
| Klang gegen Referenz | Bandpegel relativ zu 300–500 Hz: Tiefen +7,8 / +8,8 / +5,8 dB (Referenz +7,1 / +6,7 / +5,2), Präsenz 1–4 kHz −4,8 / −6,3 dB (Referenz −2,7 / −5,0) |
| Karten | Kontaktbogen aller Karten: keine Schrift rechts von x 905 (TikToks Knöpfe), nichts verdeckt |

Was beim Bauen auffiel und behoben wurde:

- **Schrift auf dem Inversionsbild** („WARME LUFT“) lag ganz rechts unter TikToks Knöpfen. Sie steht jetzt in der
  Mitte rechts; für die Nahaufnahme in l10 gibt es das Bild ohne Schrift (`deckel_nah`).
- **Mittige Zahlen** durften bis x 952 reichen. Jetzt sind sie auf 710 px Breite begrenzt (bis x 895).
- **Stimme zischte** (4–8 kHz viel stärker als in der Referenz). Ein dynamischer De-Esser senkt nur laute Zischlaute,
  die Präsenz ist angehoben. Die Wisch-Geräusche bei Schnitten sind leiser und oben beschnitten.
- **Kraftwerk, Bus, Fackel, Zimmer:** Rauch sichtbarer, Fenster am Doppeldecker, Fackel heller, Smog im Zimmer.

## TikTok

- Beschreibung und angepinnter Kommentar: `out/beschreibung.txt`, `out/kommentar.txt`.
- Titelbild: `out/titelbild.png` (Bild bei 67,4 s: Kurve „TODESFÄLLE IN LONDON“, Schlagzeile „12.000 TOTE / DER TÄTER:
  NEBEL“).
- Wer lieber einen Sound aus TikToks Bibliothek nimmt: Fassung **ohne Beat** hochladen und den Sound in der App
  leise darunterlegen.

## Ablauf

`S` = Werkzeugordner (`.claude/skills/unbekannte-nummer/scripts/setup.sh`).

```bash
REF=kramer QWEN_DTYPE=bf16 $S/qw/bin/python stimme.py klon $S/models/Qwen3-TTS-Base
bash machen.sh $S          # messen, wählen, Zeitleiste, Beat, Ton, Bilder (4 Prozesse), beide Fassungen, -14 LUFS
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python pruefen.py out/alte_akten_london.mp4
$S/vx/bin/python cover.py 67.4
```

Beat-Pegel zum Ausprobieren ohne Codeänderung: `BEAT_DB=-8 DUCK_TIEF=-2 DUCK_HOCH=-7 $S/vx/bin/python ton.py`
(danach Schnitt und Lautheit wie in `machen.sh`, dann `pruefen.py`).
