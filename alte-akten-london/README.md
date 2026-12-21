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
| Beat | Trap, 145 BPM, halbes Tempo, unter der Stimme um 8–15 dB abgesenkt | **Acid-Techno, 158 BPM**, Kick auf jedem Schlag ab 0,0 s, auf Handy-Lautsprecher abgestimmt (siehe Nachbesserung) |
| Lautstärke Beat | Spitze −15,5 dB | Spitze −9 dB, alles über 250 Hz +6 dB; weicht nur in lauten Silben kurz aus |
| Geräusche | Wisch, Aufschlag, Tippen, Zählwerk, Pling | **keine** (nur der Beat mit seinen drei Einschlägen) |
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
| `beat.py` | eigener Acid-Techno: Kick mit Mitten-„Knack“ fürs Handy, Rumble, Clap, Hats, Acid-Bass (unter der Sprache leiser, in Pausen offen), Stabs, Einschläge, Riser, Aussetzer |
| `ton.py` | Mischung: Stimme (Präsenz +3,5 dB, De-Esser), Beat in 4 Bändern mit Silben-Sidechain (20 ms Vorlauf); Geräusche sind aus (`GERAEUSCHE=1` schaltet Wisch, Aufschlag, Balken-Schlag, Einrasten, Zählwerk, Schreibmaschine, Pling wieder ein) |
| `cover.py` | Titelbild |
| `pruefen.py` | Endkontrolle: jede Zeile im fertigen Video per Whisper |
| `machen.sh` | alles nach dem Vertonen in einem Lauf |
| `out/beschreibung.txt`, `out/kommentar.txt` | Text für TikTok und den angepinnten Kommentar |

## Prüfung der fertigen Fassung (21.12.2026)

| Punkt | Ergebnis |
|---|---|
| Länge, Format | 98,2 s, 2.945 Bilder, 1080×1920, 30 fps, H.264, je ca. 101 MB |
| Lautheit | mit Beat −14,2 LUFS / −1,8 dBTP, ohne Beat (nur Stimme) −14,0 LUFS / −1,9 dBTP |
| Aussprache (`pruefen.py`, Fassung mit Beat) | **27 von 27 Zeilen exakt erkannt** (Whisper medium), im fertigen MP4 mit dem lauteren Beat |
| Takes | 2 je Zeile, alle 54 ohne Erkennungsfehler; l19 und l23 mit schwächster Wortsicherheit nur bei Ziffern („4.000“, „2016“) |
| Beat ab Sekunde 0 | im Handy-Band (über 500 Hz) Spitze −4,8 dBFS auf dem ersten Schlag, danach jeder Schlag −7 bis −9 dBFS |
| Beat auf dem Handy | siehe Nachbesserung: unter der Stimme 3,5 dB leiser als die Stimme (vorher 11 dB), in Pausen lauter als die Stimme |
| Karten | Kontaktbogen aller Karten: keine Schrift rechts von x 905 (TikToks Knöpfe), nichts verdeckt |

Was beim Bauen auffiel und behoben wurde:

- **Schrift auf dem Inversionsbild** („WARME LUFT“) lag ganz rechts unter TikToks Knöpfen. Sie steht jetzt in der
  Mitte rechts; für die Nahaufnahme in l10 gibt es das Bild ohne Schrift (`deckel_nah`).
- **Mittige Zahlen** durften bis x 952 reichen. Jetzt sind sie auf 710 px Breite begrenzt (bis x 895).
- **Stimme zischte** (4–8 kHz viel stärker als in der Referenz). Ein dynamischer De-Esser senkt nur laute Zischlaute,
  die Präsenz ist angehoben. (Die Geräusche wurden später ganz entfernt, siehe Nachbesserung.)
- **Kraftwerk, Bus, Fackel, Zimmer:** Rauch sichtbarer, Fenster am Doppeldecker, Fackel heller, Smog im Zimmer.

## Nachbesserung (21.12.2026 abends): „Wo ist der Beat?“

Rückmeldung nach dem ersten Anhören: kein Beat zu hören, dafür seltsame Soundeffekte. **Ursache:** Der Beat steckte
fast nur im tiefen Bass (Kick bei ~56 Hz, Rumble). Über volle Lautsprecher war er sogar etwas lauter als die Stimme,
aber Handy-Lautsprecher geben unter ~300–500 Hz kaum etwas wieder. Gemessen durch einen Handy-Filter (Hochpass 300 Hz)
lag er **11 dB unter der Stimme**, und unter der Stimme waren seine Mitten zusätzlich abgesenkt. Hörbar blieben die
Geräusche (Wisch bei jedem Schnitt, Aufschläge, Tippen, Pieptöne).

Vergleich mit der Referenz: Hüllkurve im Handy-Band 500 Hz–7 kHz, Abstand der leisen Stellen (p10, fast nur Musik
zwischen den Silben) zu den Sprachspitzen (p90):

| Fassung | p10 | p25 | p50 | Whisper |
|---|---|---|---|---|
| Referenz (Nachrichten-Video) | −11,5 dB | −8,9 dB | −6,1 dB | (fremde Stimme) |
| erste Fassung | −19,4 dB | −15,5 dB | −10,7 dB | 27/27 |
| Beat auf Referenz-Niveau | −12,3 dB | −8,9 dB | −6,1 dB | **13/27**: Stimme verdeckt |
| **jetzt** | **−15,1 dB** | **−11,6 dB** | **−7,6 dB** | **27/27** |

Geändert:

- **Kick mit „Knack“**: übersteuerter Kick-Körper im Band 250–2500 Hz plus Klick, damit man ihn auf dem Handy hört;
  Sub unter 100 Hz leiser (sonst bestimmt er die Spitze und alles Hörbare muss leiser sein), Biss 0,9–3,5 kHz lauter.
- **Clap, Hi-Hats, offene Hats** deutlich lauter (das „ts“ auf dem Offbeat), Acid-Filter höher (430–1380 Hz statt
  260–1000 Hz), dafür die Acid-Melodie unter der Sprache 6 dB leiser.
- **Silben-Sidechain statt Absenken ganzer Zeilen:** Der Beat weicht nur in lauten Silben aus (Mitten −6 dB,
  Konsonantenbereich 1,5–5 kHz −12 dB, Höhen −4 dB, Tiefen −3 dB), mit 20 ms Vorlauf und 80 ms Rückgang. Zwischen
  den Wörtern ist er sofort wieder voll da. Der Vorlauf war nötig, weil „kriecht“ (l15) genau auf Kick und Clap
  beginnt: Ohne ihn hörte Whisper „riecht“.
- **Geräusche entfernt** (Wisch, Aufschlag, Balken-Schlag, Einrasten, Zählwerk, Schreibmaschine, Pling). Die
  Fassung ohne Beat ist jetzt nur die Stimme.

Ergebnis im Handy-Band (Hochpass 300 Hz): Beat unter der Stimme −28,6 dB gegenüber Stimme −25,1 dB (vorher −36,1),
in Pausen −23,7 dB (vorher −32,2). Werkzeuge für die Messung: `build/stem_*.wav` mit `STEMS=1 … ton.py`.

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

Beat-Pegel zum Ausprobieren ohne Codeänderung, zum Beispiel `BEAT_OBEN=8 $S/vx/bin/python ton.py` (Mitten und Höhen
des Beats) oder `BEAT_DB=-8` (alles); weitere Schalter: `DUCK_TIEF`, `DUCK_TIEF_SILBE`, `DUCK_MITTE`, `DUCK_PRAES`,
`DUCK_HOCH`, `ACID_SPRACHE_DB` (in `beat.py`), `GERAEUSCHE=1`. Danach den Ton ins Video legen
(`lautheit.py out/alte_akten_london.mp4 build/mix.wav -14.0`) und `pruefen.py` laufen lassen.
