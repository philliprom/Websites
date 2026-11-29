# DER FEUERALARM · TEIL 4 „Die Turnhalle“ (neu gebaut)

Folge im Format „Unbekannte Nummer“ (Skill `unbekannte-nummer`). Fortsetzung von `feueralarm-teil3/`.
Die Zuschauer haben unter Teil 3 **MIT BEN** gewählt. Die erste Fassung (27 s, 1 Regel, 1 Ort) war zu dünn
und ist nie online gegangen. Diese Fassung folgt wieder dem Rezept von Teil 1.

## Warum neu (Vergleich)

| | Länge | Zeilen | neue Regeln | Sprecher | Orte | Einstellungen | Aufrufe |
|---|---|---|---|---|---|---|---|
| Teil 1 | 130 s | 37 | 5 | 7 | Klasse, Flur, Keller | 33 | 12.800 |
| Teil 2 | 66 s | 20 | 2 | 6 | Hof, Auto | 17 | 1.123 |
| Teil 3 | 39 s | 13 | 1 | 4 | Straße, Turnhalle | 9 | 1.006 |
| Teil 4 alt | 27 s | 9 | 1 | 3 | Turnhalle hinten | 6 | – |
| **Teil 4 neu** | **80 s** | **24** | **5** | **5** | **Turnhalle hinten, Halle, Geräteraum** | **16** | – |

## Geschichte (80 s inkl. 4 s Endkarte)

1. **Catcher (mit Stimme ab Sekunde 0):** Noah flüstert „Mein Vater ist tot.“ … „Aber er steht vor mir.“ – synchron zum
   großen Text; beim zweiten Satz dreht sich die Gestalt um: Papa. „Du… du lebst noch?!“ – „Ich hab gesagt: ALLEIN.“
2. Das blaue Auto biegt in die Einfahrt: „Sie haben uns gefunden. Rein da!“ – Flucht in die **dunkle Turnhalle**
   (Notlicht, Alarm hallt, Regen aufs Dach), Papa verbarrikadiert die Tür, der Fahrer hämmert von außen.
3. **Regel 9** (Noah liest vor, wie in Teil 1): „Das ist NICHT dein Vater. Bleib weg von ihm.“ – Ben: „Ich hab's dir doch gesagt!“
   – Papa: „Wer schreibt dir da? Gib mir dein Handy.“
4. **Regel 10:** „Frag ihn nach eurem Hund.“ – „Papa… wie hieß unser Hund?“ – „Bruno. Warum fragst du?“
5. **Regel 11:** „Ihr hattet NIE einen Hund. LAUF.“ – „Schade. Du warst fast so weit.“ – Flucht quer durch die Halle,
   Sander über die Hallenlautsprecher: „Alle Türen sind abgeschlossen.“
6. **Regel 12:** „Geräteraum. Unter die Matten. Kein Laut.“ – hinter der Weichbodenmatte; der falsche Papa kommt herein:
   „Noah… komm raus. Papa ist doch da.“ – Lina liegt schon dort: „Psst!… Gib mir dein Handy, Noah. Sonst findet er uns.“
7. **Regel 13:** „Gib Lina auf KEINEN Fall dein Handy.“ – seine Füße stehen direkt vor der Matte. Endkarte:
   **HANDY GEBEN** (Lina vertrauen) oder **BEHALTEN** (Regel 13 folgen).

## Neu

| Datei | Neu |
|---|---|
| `set_hof.py` `turnhalle_innen()` | Halle (Hallenboden mit Linien, Prallschutz, Sprossenwand, Seile, Körbe, Bänke, Notausgänge, Dachbinder) und Geräteraum (Rolltor halb offen, Weichbodenmatten, Ballwagen, Kasten) |
| `build_base.py` | Set `halle` mit Ben, Papa (Gestalt), Lina |
| `sound.py` | großer Hallraum, Alarm-Echo, Regen aufs Dach, quietschende Turnschuhe, Hämmern an der Tür, Sander über Lautsprecher, enger Geräteraum |
| `assemble.py` | dunkler Hallen-Look (für Handys etwas aufgehellt), Endkarte Handy/Schloss |

Stimmen: „Papa…?“ (Teil 1), „Du lebst noch?!“, „Ich hab gesagt: ALLEIN.“, „Dein Vater ist tot…“, „Lauf! Lauf!“ aus der
ersten Fassung übernommen, 19 Zeilen neu. Umformuliert: Regel 13 („nicht dein“ wurde zu „nicht ein“) und Lina
(„orten“ wurde im Hall zu „ordnen“). Bei geänderter Länge wurde die Pause danach angepasst, damit die Bilder synchron bleiben.

## Prüfung (fertiges Video)

- 1080×1920, 80,4 s, −14,3 LUFS, Spitze −2,2 dBTP
- Aussprache im Endmix: 25 von 25 Zeilen richtig (3 Abweichungen nur Ziffern statt Zahlwort: „Regel 11“ statt „Regel elf“)
- Stimme überall ≥ 12 dB über Hintergrund (knappste Zeile b06 mit 12,6 dB); in den ersten 2,5 s liegt der Hintergrund
  ~15 dB unter Noahs Stimme
- Stimmen-Check aller Zeilen: kein abgeschnittener Anfang/Ende, Tempo 2–4,5 Silben/s, Tonlage je Figur stabil
  (Papa 81–92 Hz, Ben 211–318 Hz, Noah 114–177 Hz, Lina 262–310 Hz)

Rückmeldung zur ersten Abgabe: „am Anfang keine Stimme und komische Sounds“ – die ersten 1,75 s waren nur Schlag,
Rausch-Whoosh, zweiter Schlag, Rascheln, Lampenbrummen und Herzschlag. Jetzt: Stimme ab 0,1 s, nur Regen leise und
ein tiefer Schlag bei der Enthüllung.

## Ausgabe

- `out/feueralarm_teil4_tiktok.mp4` (nicht im Repo), `out/titelbild.png` („IHR HATTET NIE EINEN HUND.“)
- `out/beschreibung.txt`, `out/kommentar.txt`
