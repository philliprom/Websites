# ALTE AKTEN · Fall 06: Das Mädchen, das vom Himmel fiel

Neues Video vom 24.12.2026, eigenständig: Heiligabend 1971 zerbricht ein Flugzeug im Gewitter über dem Regenwald von Peru. Ein
17-jähriges Mädchen fällt rund 3.000 Meter tief, angeschnallt in seiner Sitzreihe, und überlebt als Einzige von 92 Menschen.

Auftrag: „Ich finde Stimme b aus dem Video klingt super verwende die fürs neue Video“. Von den Vorbildern sind weiter **nur Format und
Stil** übernommen (rote Tönung, schmale große Schrift, Stempel, schwarze Balken, Fadenkreuz, Aufflackern beim Schnitt). Text, Bilder
und 3D-Modelle sind eigen.

## Was gleich bleibt, was neu ist

| Punkt | Fall 06 |
|---|---|
| Stimme | **Stimme B** aus den Hörproben (`stimmproben/neue-modelle/`): KugelAudio-0-Open (MIT-Lizenz), eine künstliche Stimme ohne echtes Vorbild |
| ein Guss | Das Modell bricht nach rund 55 Sekunden ab und wird nach hinten immer hastiger. Deshalb vier Abschnitte: Die beiden mittleren bekommen eigene, ruhig gesprochene Sätze als Klangrahmen und sprechen direkt dahinter weiter (`weiter.py`), der Schluss ist frisch angesetzt wie der Anfang. Alle Rahmen zusammen werden in einem Zug in Ton umgewandelt (`zusammen.py`) |
| Bearbeitung der Stimme | nur das, was auch die Hörprobe hatte: Hochpass bei 60 Hz, sanfter Pegelausgleich, −15 LUFS. Nicht schneller gemacht, nicht umgestimmt |
| Einstieg | große Zahl ab dem ersten Bild, dahinter der freie Fall: Der Dschungel dreht sich und kommt endlos näher |
| neue 3D-Filme | viermotoriges Flugzeug im Gewitter, das Zerbrechen mit Trümmern und Feuer, die Sitzreihe im freien Fall von oben und von schräg hinten: Sie kippt nach hinten, bis das Mädchen kopfüber hängt, Haare und Gurte wehen im Wind |
| neue Grafik | Höhenmesser, Sitzplan (92 Plätze gehen aus), Klapptafel wie am Flughafen, Strichliste, Flugroute auf der Karte |
| Beat und Soundeffekte | keine, wie gewünscht (`MIT_BEAT=1` legt die Schnitte wieder auf 158 BPM) |

## Fakten und Quellen (geprüft am 24.12.2026)

Grundlage sind Suchergebnisse und deren Zusammenfassungen; die Seiten selbst ließen sich aus dieser Umgebung nicht öffnen.

| Aussage im Video | Beleg |
|---|---|
| Heiligabend 1971, Peru, 92 Menschen, eine Überlebende | Flug LANSA 508 von Lima nach Pucallpa; 91 Tote. Wikipedia, Aviation Safety Network, Spektrum |
| rund 3.000 Meter Sturz, angeschnallt in der Sitzreihe | Spektrum, aeroTELEGRAPH, BBC |
| siebzehn, Tochter deutscher Forscher, Abschluss am Tag davor | web.de/dpa, Wikipedia |
| Fensterplatz neben der Mutter | mehrere Berichte; „vorletzte Reihe“ nennt nur eine Quelle |
| Der Vater warnte vor dieser Fluglinie | Explorersweb, Spektrum. „Nehmt jede andere“ ist sinngemäß |
| Gewitter, Blitz, das Flugzeug zerbricht | überall. Welche Tragfläche der Blitz traf, geben die Quellen verschieden an. Der amtliche Bericht nennt den Flug in das Unwetter und die Überlastung der Maschine, deshalb sagt der Text nicht, der Blitz habe das Flugzeug zerrissen |
| „Jetzt ist alles aus“ | so gibt dpa die Worte der Mutter wieder, andere Quellen ähnlich. Im Bild steht „so erinnert sich die Tochter“ |
| kopfüber, plötzlich nur noch Wind, der Dschungel dreht sich | eigene Schilderung, mehrere Berichte |
| Schlüsselbein, Schnittwunden, Brille und ein Schuh weg | Wikipedia, BBC, web.de |
| Suchflugzeuge sehen nichts durch die Baumkronen | mehrere Berichte |
| Rat des Vaters: dem Wasser folgen | web.de/dpa, MiGFlug, Historic Mysteries |
| ein Schuh, dünnes Kleid, eine Tüte Bonbons | Wikipedia, BBC |
| nach zehn Tagen Boot und Hütte, Benzin für die Wunde wie beim Hund | mehrere Berichte; Wikipedia nennt neun Tage bis zur Hütte, für den Hund schreiben manche Kerosin |
| Waldarbeiter halten sie für eine Wassergöttin | eigene Schilderung im BBC-Gespräch |
| elf Tage | überall |
| Biologin, zurück in genau diesem Dschungel | leitet seit 2000 die Forschungsstation ihrer Eltern; Panguana, NYT, Berliner Zeitung |

Bewusst weggelassen: Namen (die Überlebende lebt), Tote, Maden in der Wunde und alles Unbelegte (Geschenke in der Kabine, Piranhas,
Kaimane, weitere Überlebende). Das Mädchen ist nur von hinten oder als 3D-Figur ohne Gesicht zu sehen. Im Bild steht immer, was es ist:
„SYMBOLBILD · KI“, „3D-MODELL“ oder „KARTE · VEREINFACHT“. Beim Benzin steht „Nicht nachmachen!“.

Quellen:
[Wikipedia, die Überlebende](https://en.wikipedia.org/wiki/Juliane_Koepcke),
[Wikipedia, LANSA 508](https://en.wikipedia.org/wiki/LANSA_Flight_508),
[Spektrum](https://www.spektrum.de/news/flug-lansa-508-die-frau-die-aus-3000-metern-stuerzte/1963879),
[web.de](https://web.de/magazine/panorama/menschen-schicksale/fiel-himmel-ueberlebte-juliane-koepcke-trotzte-tage-tod-43074260),
[web.de/dpa](https://web.de/magazine/panorama/menschen-schicksale/juliane-koepcke-tage-tod-trotzte-43074260),
[aeroTELEGRAPH](https://www.aerotelegraph.com/geschichte/als-eine-17-jaehrige-deutsche-aus-3000-metern-in-den-urwald-fiel-und-ueberlebte/d2m323p),
[BBC](https://bbc.in/2HqSMU4),
[hvg.hu zum BBC-Gespräch](https://hvg.hu/vilag/20120324_repulogepbaleset_tulelo),
[Irish Times](https://www.irishtimes.com/life-and-style/people/she-fell-3km-out-of-the-sky-and-walked-away-1.4600329),
[Explorersweb](https://explorersweb.com/juliane-koepckes-impossible-peruvian-survival/),
[NZ Herald](https://nzherald.co.nz/travel/how-german-teenager-juliane-koepcke-become-the-sole-survivor-of-a-fatal-plane-crash/C6M3KFEMEFAWWS4IBZUQW6LCD4),
[HowStuffWorks](https://history.howstuffworks.com/historical-figures/juliane-koepcke.htm),
[MiGFlug](https://migflug.com/jetflights/de/?p=2556247),
[Historic Mysteries](https://www.historicmysteries.com/history/juliane-koepcke/36634/),
[Berliner Zeitung](https://www.berliner-zeitung.de/article/verschollen-im-dschungel-die-geschichte-der-juliane-diller-357941),
[Snopes](https://www.snopes.com/fact-check/juliane-koepcke-plane-crash/),
[Vice](https://vice.com/sv/article/the-woman-who-fell-to-earth-508-v17n9),
[Aviation Safety Network](https://cdn.aviation-safety.net/wikibase/330639),
[planecrashinfo](https://planecrashinfo.com/1971/1971-59.htm),
[Panguana](https://en.wikipedia.org/wiki/Panguana),
[NYT bei panguana.de](https://panguana.de/wp-content/uploads/2023/09/Panguana-and-Juliane-Diller-in-NYT.pdf),
[El Comercio](https://elcomercio.pe/lima/ocurrio-1971-avion-lansa-cae-selva-peruana-317604-noticia/);
zum Kommentar: [Wikipedia, Dokumentarfilm](https://en.wikipedia.org/wiki/Wings_of_Hope_(film)),
[Deutsche Kinemathek](https://www.deutsche-kinemathek.de/en/node/2358).
Kartendaten: [Natural Earth](https://www.naturalearthdata.com/), gemeinfrei; Berge frei gerechnet.

## Dateien

| Datei | Inhalt |
|---|---|
| `story.py` | Sprechtext (15 Zeilen, vier Abschnitte), Vor- und Nachsatz, die wieder weggeschnitten werden |
| `stimme/aufnahmen/`, `stimme/wahl.json` | die verwendete Aufnahme mit Wasserzeichen und den Wortzeiten |
| `stimme/werkzeug/kugel.py` | Vertonung mit KugelAudio. Neu ist `vorspann`: Das Modell bekommt eigene Klangrahmen und spricht direkt dahinter weiter |
| `stimme/werkzeug/weiter.py`, `zusammen.py` | Auftrag für den nächsten Abschnitt; alle Abschnitte zu einer Aufnahme verbinden |
| `stimme/werkzeug/kombi.py` | probiert alle Kombinationen der Abschnitts-Fassungen durch und nennt die, in der keine Zeile anders klingt |
| `stimme/werkzeug/teil_pruefen.py`, `lautzeiten.py`, `satzfarbe.py` | Fassungen vergleichen, Wortzeiten, Klangfarbe je Satz. Mit `PROJEKT=<ordner>` arbeiten sie auch für ein anderes Video |
| `../stimmproben/neue-modelle/werkzeug/gleich.py`, `siegel.py` | Vergleich mit der Hörprobe, unhörbares Wasserzeichen |
| `zeit.py`, `ton.py` | Vor- und Nachsatz abschneiden, `timeline.json` schreiben; sanfte Bearbeitung der Stimme |
| `plan.py` | Schnittliste, Einblendungen, Untertitel; Anker sind Wörter |
| `video.py`, `wirkung.py` | Bilder 1080×1920 mit 30 fps: Tiefenfahrt, rote Farbkurve, Regen, Blitze, Wasser, Glühwürmchen, Aufflackern, Korn |
| `sturz.py` | der freie Fall: 3D-Film vor Wolken und dem Blätterdach, das endlos näher kommt |
| `grafik.py` | Schrift und Grafik: Höhenmesser, Sitzplan, Klapptafel, Flugroute, Stempel, Balken |
| `raum/modelle.py`, `film.py`, `karte.py`, `packen.py` | Flugzeug, Sitzreihe, Zerbrechen und Karte von Peru in Blender |
| `bilder/prompts.py`, `ki_text.py`, `ki_bild.py`, `fertig.py` | Bildbeschreibungen, Erzeugung (FLUX.2-klein-4B, Apache-2.0), Zuschnitt und Tiefenkarten (Depth-Anything-V2-Small, Apache-2.0) |
| `pruefen.py`, `technik.py`, `lautheit.py` | jede Zeile per Whisper, Format, Lautheit, Standbilder, Aufflackern an jedem Schnitt |
| `machen.sh` (`bilder.sh`, `schnitt.sh`), `cover.py` | alles nach Vertonung und Bildern; Titelbild |
| `out/beschreibung.txt`, `out/kommentar.txt` | Texte für TikTok und den angepinnten Kommentar |

Nicht im Repo: Videos, Modelle und die Einzelbilder der 3D-Filme (`raum/film/`, neu rechnen mit `raum/film.py <name> 20`).

## Prüfung

Gemessen am fertigen Video vom 24.12.2026, nicht an der Rohspur. Wiederholen mit
`bash stimme/werkzeug/video_pruefen.sh <S> ../alte-akten-blackout <dessen mp4>` und `python technik.py`.

**Bleibt die Stimme gleich, und klingt sie wie die Hörprobe?**

| Messung | Ergebnis |
|---|---|
| Zeilen, die anders klingen als der Rest (ab 0,4 dB, `satzfarbe.py`) | keine von 15 |
| Ähnlichkeit der Sprecherstimme mit der Hörprobe, in fünf Stücken | 0,96 / 0,95 / 0,93 / 0,93 / 0,94 (dieselbe Stimme liegt bei rund 0,95, verschiedene Stimmen höchstens bei 0,70) |
| Ähnlichkeit innerhalb der Aufnahme | mindestens 0,92 (die alte Stimme in Fall 05: 0,88) |
| Natürlichkeit (UTMOS, 1 bis 5), in fünf Stücken | 3,84 / 3,73 / 3,52 / 3,75 / 3,80; die Hörprobe hat 3,73 |
| Tonhöhe und Sprachmelodie | 118 bis 123 Hz und 12,8 bis 13,8 Halbtöne; Hörprobe 122 Hz und 13,5 |
| Schwankung der Tonhöhe von Zeile zu Zeile | 0,74 Halbtöne |
| Sprechtempo | 6,4 Silben/s (Fall 05 mit der alten Stimme: 5,1) |

**Aussprache und Technik**

| Prüfung | Ergebnis |
|---|---|
| Whisper hört jede Zeile im Video | 13 von 15 exakt. In l02 schreibt es nur Ziffern statt Wörter. In l05 schreibt es „in einem Gewitter“; der Erkenner ohne Sprachmodell hört „mitten in ein gewitter“, wie es im Text steht |
| Buchstaben-Erkenner ohne Sprachmodell | 8 kleine Abweichungen, zum Beispiel „bombons“ und „runtherum“ |
| Laut-Erkenner ohne Sprachmodell | 16 kleine Abweichungen in 15 Zeilen |
| Lautrest | Vor „Also“ (Zeile 10) stand noch ein gemurmeltes „aber“ aus der Verbindung zweier Abschnitte. Es ist entfernt (`weg` in `stimme/wahl.json`), dort ist jetzt Stille; alle drei Erkenner hören danach „Also läuft sie los“ |
| Format | 1080×1920, 30 fps, 76,7 s, 80 MB |
| Lautheit | −15,1 LUFS, höchste Spitze −1,5 dBTP (wie in der Hörprobe) |
| Aufflackern | an allen 89 Schnitten. Bei 21 fehlte zuerst durch einen Rundungsfehler das hellste Bild; die Schnitte liegen jetzt genau auf dem Bildraster |
| Stand- oder Schwarzbilder | keine |

Nicht belegt: die Wortbetonung und wie natürlich die Stimme wirkt. Das entscheidet das Ohr.
