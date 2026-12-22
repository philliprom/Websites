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
| Lautstärke Beat | Spitze −15,5 dB | Spitze −13 dB (zuerst −9: „zu laut“), alles über 250 Hz +6 dB; weicht nur in lauten Silben kurz aus |
| Geräusche | Wisch, Aufschlag, Tippen, Zählwerk, Pling | **keine** (nur der Beat mit seinen drei Einschlägen) |
| Tempo | Pausen 0,26 s | Stimme 12 % schneller, Pausen im Satz höchstens 0,13 s, zwischen Zeilen 0,04 s, jede Zeile setzt auf einer 16tel ein |
| Schnitte | ein Bild je Zeile | **57 Schnitte in 79 s** (alle 1,4 s): innerhalb jeder Karte im Takt auf Nah-Ausschnitte; das Bild pumpt mit der Kick |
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
| `stimmbild.py` | Takes nach Stimmbild wählen (Klarheit, Formanten, Klangfarbe, Tonhöhe, Tempo der Zahlwörter); `zeilen` misst die fertige Stimmspur je Zeile |
| `timeline.py` | Takes schneiden, Pausen im Satz kürzen, 12 % schneller, Tonhöhe, Tonhöhenumfang und Formanten angleichen (Praat-PSOLA), Zahlwörter straffen, Klangfarbe und Pegel angleichen, Wortzeiten, Zeilen auf 16teln des Beats (158 BPM) anlegen |
| `szenen.py` | 19 gezeichnete Hintergründe (Skyline, Nebel, Schornsteine, Kraftwerk, Inversion, Straße mit Doppeldecker, Polizist mit Fackel, Zimmer, Theater, Menge, Bericht, Labor, Tropfen, Parlament …) |
| `karten.py` | je Zeile: Hintergrund, Kamerafahrt, Schrift, Balken, Fadenkreuz, Kurve, Stempel, Symbole, Zeitanker |
| `plan.py` | Karten mit absoluten Zeiten; Einstellungen je Karte (Schnitte auf dem Schlag, Nah-Ausschnitte `NAH` je Bild); Kick-Zeiten und Beat-Aussetzer (gemeinsam für Bild und `beat.py`) |
| `video.py` | Bilder 1080×1920, 30 fps: Feld, unscharfer Hintergrund, Einstellungen mit eigener Fahrt und Ruck beim Schnitt, Pumpen auf der Kick, Hintergrundwörter, Balken, Fadenkreuz, Kurve, Stempel, Aufflackern bei jedem Schnitt, Korn |
| `belebung.py` | Bewegung in den Bildern: ziehender Smog in zwei Ebenen und vorbeiziehende Schwaden, aufsteigender Rauch, Rußflocken und Glut, flackernde Lichter (Kick), Funken, Blasen, Tropfen, Lichtschimmer |
| `beat.py` | eigener Acid-Techno: Kick mit Mitten-„Knack“ fürs Handy, Rumble, Clap, Hats, Acid-Bass (unter der Sprache leiser, in Pausen offen), Stabs, Einschläge, Riser, Aussetzer |
| `ton.py` | Mischung: Stimme (Präsenz +3,5 dB, De-Esser), Beat in 4 Bändern mit Silben-Sidechain (20 ms Vorlauf); Geräusche sind aus (`GERAEUSCHE=1` schaltet Wisch, Aufschlag, Balken-Schlag, Einrasten, Zählwerk, Schreibmaschine, Pling wieder ein) |
| `cover.py` | Titelbild |
| `pruefen.py` | Endkontrolle: jede Zeile im fertigen Video per Whisper |
| `machen.sh` | alles nach dem Vertonen in einem Lauf |
| `out/beschreibung.txt`, `out/kommentar.txt` | Text für TikTok und den angepinnten Kommentar |

## Prüfung der fertigen Fassung (21.12.2026, dritte Fassung)

| Punkt | Ergebnis |
|---|---|
| Länge, Format | 79,3 s (vorher 98,2 s), 2.378 Bilder, 1080×1920, 30 fps, H.264, je ca. 82 MB |
| Lautheit | mit Beat −14,2 LUFS / −2,1 dBTP, ohne Beat (nur Stimme) −14,0 LUFS / −1,8 dBTP |
| Aussprache (`pruefen.py`, Fassung mit Beat) | **27 von 27 Zeilen exakt erkannt** (Whisper medium), im fertigen MP4 mit schnellerer Stimme |
| Takes | 2 je Zeile, alle 54 ohne Erkennungsfehler; l19 und l23 mit schwächster Wortsicherheit nur bei Ziffern („4.000“, „2016“) |
| Beat ab Sekunde 0 | im Handy-Band (über 500 Hz) Spitze −4,8 dBFS auf dem ersten Schlag, danach jeder Schlag −7 bis −9 dBFS |
| Beat auf dem Handy | siehe zweite Nachbesserung: unter der Stimme 8,4 dB leiser als die Stimme, in Pausen 4,5 dB |
| Karten | Kontaktbogen aller 58 Einstellungen: keine Schrift rechts von x 905 (TikToks Knöpfe), Schrift nicht auf dunklen Formen |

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

## Zweite Nachbesserung (21.12.2026, spät): „zu langweilig, alles so langsam gezogen“, Beat zu laut

Rückmeldung: Beat besser, aber zu laut; Anfang in Ordnung, danach fehlt das Tempo. Gemessen:

| Messung | Referenz | vorher | jetzt |
|---|---|---|---|
| Sprechtempo (Silben/s, Whisper-Wortzeiten) | 3,9 | 3,7 | **4,4** |
| Pausen über 0,15 s | 16 in 62 s | 37 in 96 s | 29 in 77 s, im Schnitt 0,31 s statt 0,41 s |
| Bildwechsel | 67 Schnitte in 86 s (alle 1,3 s) | 26 in 98 s (alle 3,8 s) | **57 in 79 s (alle 1,4 s)** |
| Länge | 86 s | 98,2 s | 79,3 s |

Geändert:

- **Stimme:** jede Zeile 12 % schneller bei gleicher Tonhöhe (ffmpeg `atempo`, WSOLA; ein Phasenvocoder klingt bei
  Sprache hallig). Nur „Zwölftausend Tote.“ bleibt wie es war. Pausen im Satz höchstens 0,13 s, zwischen den Zeilen
  0,04 s statt 0,12 s plus Achtelraster; längere Pausen nur noch nach dem Einstieg, dem Titel und den großen Zahlen.
- **Schnitte im Takt:** Jede Karte schneidet nach spätestens 1,1 s auf einem Schlag auf einen Nah-Ausschnitt (Laterne,
  Turm, Kuppel, Bus, Polizist, Bühne, Gesichter, „Grippe?“ …), jeder mit eigener schneller Fahrt, einem kurzen Ruck
  und leichtem Glitch. Beim Fadenkreuz auf Bilddetails (Fackel, Tropfen) erst nah, dann zurück zur Originalfahrt.
- **Pumpen:** Das Bild wird auf jeder Kick kurz 1,4 % größer (auf der Eins 2,8 %); in den Beat-Aussetzern steht es still.
- **Schrift schneller:** Schreibmaschine 48 statt 30 Zeichen/s, Wisch 0,14 statt 0,2 s, Kurve 1,4 statt 2,0 s.
- **Beat 4 dB leiser** (`BEAT_DB` −13 statt −9). Im Handy-Band (Hochpass 300 Hz) liegt er während der Sprache
  8,4 dB unter der Stimme (zu laut: 3,5 dB, „kein Beat“: 11 dB), in Pausen 4,5 dB darunter (zu laut: 1,4 dB darüber).

## Dritte Nachbesserung (22.12.2026): Stimmfarbe, langsame Zahlen, Aufflackern, bewegter Hintergrund

Rückmeldung: Die Stimme ändert teilweise die Stimmfarbe und spricht hier und da wieder langsam, vor allem Zahlen. Der
Hintergrund ist zu langweilig, mehr Animation. Beim Beat fehlen die Effekte, „dieses Aufflackern“ (zweite Referenz,
„Rote Fakten“, 39,7 s). Gemessen:

| Messung | vorher | jetzt |
|---|---|---|
| Tonhöhe je Zeile (Median) | 75–104 Hz, Streuung 7,2 Hz | **86–94 Hz, Streuung 2,0 Hz** |
| Tonhöhensprung von Zeile zu Zeile | im Mittel 8,2 Hz | **2,4 Hz** |
| „Zwölftausend“ (Einstieg) | 1,14 s | **0,72 s** |
| „neunzehnhundertzweiundfünfzig“ (l04, l06) | 1,60 / 1,64 s | 1,30 / 1,28 s |
| „fünf“ (Meter), „Vier“ (Jahre) | 0,48 / 0,46 s | 0,32 / 0,34 s |
| Sprechtempo | 4,4 Silben/s | 4,65 Silben/s, 31 Pausen über 0,15 s (Ø 0,23 s) |
| Schnitte | 58 in 79,3 s | 59 in 76,1 s (alle 1,29 s; Referenz: alle 1,3 s) |

Die Stimmfarbe sprang, weil die Takes je Zeile verschieden hoch lagen (der Sprecher-Fingerabdruck ist mit 0,98–1,00
Ähnlichkeit überall derselbe). Geändert:

- **Stimme:** Tempo und Tonhöhe jetzt in einem Schritt mit Praat (PSOLA) statt ffmpeg `atempo`. Jede Zeile wird
  70 % des Weges zu 88 Hz gezogen (Faktor 0,86–1,16, Sprachmelodie bleibt). Zahlwörter bekommen eine Zieldauer
  (0,15 s + 0,135 s je Silbe, höchstens auf 62 % gekürzt). Das Langzeitspektrum jeder Zeile wird halb an den Median
  aller Zeilen angeglichen (Oktavbänder, höchstens ±2,5 dB). Auch „Zwölftausend Tote.“ läuft jetzt im Grundtempo.
  Vier Zeilen nutzen die zweite Aufnahme (l03, l09, l12, l18), l20 die erste, weil sie näher an 88 Hz liegen. Bei l14
  bleibt die erste: Die zweite wird im Mix mit Beat als „leiden“ statt „leiten“ erkannt.
- **Aufflackern bei jedem Schnitt**, wie in der Referenz gemessen (30 Blitze in 39,7 s, meist ein Bild lang): Bild 0
  hell ausgewaschen, fast einfarbig rot, das neue Bild schimmert durch; Bild 1 waagerecht verschmiert mit Geisterbild;
  Bild 2 versetzte Streifen und Farbversatz; dann ruhig. Auf der Eins ohne Schnitt in der Nähe flackert es schwächer
  (42 %). Höchstens etwa 1,5 Blitze pro Sekunde, unter der Grenze von 3 pro Sekunde für Lichtempfindliche.
- **Hintergrundwörter:** 13 Karten haben ein riesiges, halb durchsichtiges dunkelrotes Wort hinter der Schrift (TOTE,
  NEBEL, TÖTEN, 1952, KOHLE, SMOG, SICHT, STILLSTAND, HUSTEN, 4.000, 12.000, SÄURE, BIS HEUTE). Es zieht langsam
  zur Seite.
- **Bewegter Hintergrund** (`belebung.py`, im selben Ausschnitt wie die Kamerafahrt, also in Nahaufnahmen größer):
  Smog in zwei Ebenen (40 und 110 px/s) und dunkle Schwaden, die schnell vorne vorbeiziehen; Rauch steigt aus den
  Schornsteinen und staut sich unter dem Deckel der Inversion; Rußflocken und Glutteilchen treiben; Laternen, Sonne,
  Bühne, Busscheinwerfer und Fackel flackern und leuchten auf jeder Kick auf; Funken an der Fackel, Blasen im Labor,
  treibende Tropfen, Smog durchs Fenster, Lichtschimmer über dem Bericht. Bei „Der Smog zieht ab“ zieht er sichtbar
  ab.

Prüfung dieser Fassung:

| Punkt | Ergebnis |
|---|---|
| Länge, Format | 76,1 s, 2.284 Bilder, 1080×1920, 30 fps, H.264, je ca. 79 MB |
| Lautheit | mit Beat −14,1 LUFS / −1,7 dBTP, ohne Beat −14,1 LUFS / −1,9 dBTP |
| Aussprache (`pruefen.py`) | **27 von 27 Zeilen exakt erkannt**, in der Mischung und im fertigen MP4 |
| Beat auf dem Handy | Hochpass 300 Hz: während der Sprache 7,9 dB unter der Stimme, in Pausen −28,9 dB |
| Aufflackern | Blitzbild an allen 58 Schnitten; erst ein Fehler gefunden: Lag der Schlag zwischen zwei Bildern, fiel das Blitzbild weg (gerundet statt abgerundet) |
| Bewegung | jede der 19 Szenen mit Rand-Ausschnitten und langen Karten durchgerechnet; PIL bricht bei Ausschnitten außerhalb des Felds ab, deshalb werden die Versätze begrenzt |

## Vierte Nachbesserung (22.12.2026): Stimmbild gleichmäßig

Rückmeldung: „Schon besser. Jedoch ist die Erzählstimme irgendwie zu ungleichmäßig immer noch … die schwankt immer
noch, die Stimme vom Stimmbild her.“ Jede Zeile der Stimmspur wurde mit Praat vermessen. An der Tonhöhe allein lag es
nicht mehr: Die Zeilen unterschieden sich in Klarheit (heisere, knarrende Takes), Stimmgröße (Formanten F3/F4),
Helligkeit und Lautstärke. Dazu hob die Pegelautomatik in der Mischung knarrende Satzenden an.

| Messung je Zeile, Spanne über alle 27 Zeilen | vorige Fassung | jetzt |
|---|---|---|
| Klarheit (HNR) der schlechtesten Zeile | 6,7 dB | **8,1 dB** |
| Stimmgröße (F4) | 501 Hz | **298 Hz** |
| Helligkeit (1–4 kHz gegen 0,1–1 kHz) | 7,6 dB | **2,2 dB** |
| Tonhöhe (Median je Zeile) | 7,7 Hz | **2,4 Hz** |
| Lautstärke vor der Mischung | 5,7 dB | **0,0 dB** |
| Abweichung der Klangfarbe vom Mittel (Terzbänder) | Ø 1,9 dB | **Ø 1,2 dB** |
| in der fertigen Mischung: Lautstärke / Helligkeit / Tonhöhe | 2,1 dB / 6,2 dB / 7,7 Hz | **0,8 dB / 2,2 dB / 3,9 Hz** |
| in der fertigen Mischung: Klarheit der schlechtesten Zeile | 6,0 dB | **7,2 dB** |

Geändert:

- **Mehr Aufnahmen, ruhiger gesprochen:** je Zeile zwei weitere Takes mit niedrigerer Temperatur (0,6 und 0,65 statt
  0,8 und 0,9), für l01 und l10 drei weitere; 114 Takes, alle 60 neuen fehlerfrei erkannt.
- **Auswahl nach Stimmbild** (`stimmbild.py`, ersetzt `stimme.py wahl`): misst jeden Take (Klarheit, Jitter, Shimmer,
  F3/F4, Tonhöhe, Klangfarbe der stimmhaften Stellen, Tempo der Zahlwörter) und nimmt je Zeile den klaren Take nahe der
  Mitte. Was sich später nicht reparieren lässt (Heiserkeit, Zittern, langsame Zahlwörter), zählt voll; was
  `timeline.py` angleicht (Tonhöhe, Klangfarbe, Formanten bis ±5 %), nur über das Korrigierbare hinaus. 21 Zeilen nutzen
  jetzt einen anderen Take, 10 davon einen der neuen. Klarheit des schlechtesten gewählten Takes: 5,5 → 8,7 dB. l14
  bleibt bei der ersten Aufnahme (die zweite wird im Mix als „leiden“ erkannt).
- **Angleichen in `timeline.py`:** Tonhöhe 92 % des Weges zu 88 Hz (vorher 70 %; Faktor 0,80–1,22), Tonhöhenverlauf
  geglättet (gegen Zittern), Tonhöhenumfang halb zum Median. Formanten (Stimmgröße) 60 % zum Median, höchstens ±5 %,
  über Umrechnen der Abtastrate; Dauer und Tonhöhe stellt PSOLA zurück. Klangfarbe nur aus stimmhaften Stellen in
  Terzbändern (90 %, höchstens ±7 dB; vorher Oktavbänder, 50 %, ±2,5 dB). Jede Zeile auf denselben Sprechpegel.
- **Zahlwörter:** kurze höchstens auf 70 % gestrafft (62 % machte „Zwölftausend“ hörbar rau, −0,9 dB Klarheit), lange ab
  6 Silben weiter auf 62 % (kostet bei „neunzehnhundertzweiundfünfzig“ nur 0,2–0,5 dB). Die Auswahl meidet Takes, deren
  Zahlwörter so nicht auf ihre Zieldauer kommen; deshalb wechseln l12 („fünf Meter“) und l25 („Vier Jahre“). Dauer jetzt:
  „Zwölftausend“ 0,72 s, „1952“ 1,26 / 1,30 s, „fünf“ 0,28 s, „Vier“ 0,34 s (vorher 0,72 / 1,28 / 1,28 / 0,32 / 0,34 s).
- **Mischung (`ton.py`):** Pegelautomatik der Stimme sanfter (Fenster 120 ms, Glättung 200 ms, höchstens ±3 dB; vorher
  50 / 80 ms und ±6 dB). Die alte Einstellung hob knarrende Satzenden an (Klarheit im Mittel −0,5 dB).
- **AAC ohne Rauschersatz** (`lautheit.py`, `machen.sh`: `-aac_pns 0`): Der Kodierer ersetzte rauschige Bänder durch
  eigenes Rauschen; bei 68,7 s (Kick auf dem „t“ von „Luft“) stieg die Spitze dadurch auf −0,2 dBTP, obwohl der
  Begrenzer bei −4 dBTP lag. Ohne PNS schwingt die Kodierung höchstens 1,4 dB über.

Prüfung dieser Fassung:

| Punkt | Ergebnis |
|---|---|
| Länge, Format | 77,4 s, 2.321 Bilder, 1080×1920, 30 fps, H.264, je ca. 80 MB |
| Lautheit | mit Beat −14,1 LUFS / −2,5 dBTP, ohne Beat −14,1 LUFS / −1,8 dBTP |
| Aussprache (`pruefen.py`) | **27 von 27 Zeilen exakt erkannt**, in der Mischung und im fertigen MP4 |
| Beat auf dem Handy | Hochpass 300 Hz: während der Sprache 7,4 dB unter der Stimme |
| Aufflackern | Blitzbild an allen 58 Schnitten (alle 1,33 s), zwei davon auf ohnehin hellen Bildern |
| Titelbild | Bild bei 51,75 s, Kurve fertig gezeichnet |

## TikTok

- Beschreibung und angepinnter Kommentar: `out/beschreibung.txt`, `out/kommentar.txt`.
- Titelbild: `out/titelbild.png` (Bild bei 51,75 s: Kurve „TODESFÄLLE IN LONDON“, Schlagzeile „12.000 TOTE / DER TÄTER:
  NEBEL“).
- Wer lieber einen Sound aus TikToks Bibliothek nimmt: Fassung **ohne Beat** hochladen und den Sound in der App
  leise darunterlegen.

## Ablauf

`S` = Werkzeugordner (`.claude/skills/unbekannte-nummer/scripts/setup.sh`).

```bash
REF=kramer QWEN_DTYPE=bf16 $S/qw/bin/python stimme.py klon $S/models/Qwen3-TTS-Base
REF=kramer QWEN_DTYPE=bf16 VAR="6:0.6,7:0.65" $S/qw/bin/python stimme.py klon $S/models/Qwen3-TTS-Base   # ruhigere Takes
bash machen.sh $S          # messen, Auswahl nach Stimmbild, Zeitleiste, Beat, Ton, Bilder (4 Prozesse), beide Fassungen, -14 LUFS
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python pruefen.py out/alte_akten_london.mp4
$S/vx/bin/python stimmbild.py zeilen       # Stimmbild je Zeile der fertigen Stimmspur (Streuung und Spanne)
$S/vx/bin/python cover.py 51.75
```

Beat-Pegel zum Ausprobieren ohne Codeänderung, zum Beispiel `BEAT_OBEN=8 $S/vx/bin/python ton.py` (Mitten und Höhen
des Beats) oder `BEAT_DB=-8` (alles); weitere Schalter: `DUCK_TIEF`, `DUCK_TIEF_SILBE`, `DUCK_MITTE`, `DUCK_PRAES`,
`DUCK_HOCH`, `ACID_SPRACHE_DB` (in `beat.py`), `GERAEUSCHE=1`. Danach den Ton ins Video legen
(`lautheit.py out/alte_akten_london.mp4 build/mix.wav -14.0`) und `pruefen.py` laufen lassen.
