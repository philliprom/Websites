# DER FEUERALARM · TEIL 5 „Zwei Nachrichten“

Folge im Format „Unbekannte Nummer“ (Skill `unbekannte-nummer`). Fortsetzung von `feueralarm-teil4/`.
Die Zuschauer haben unter Teil 4 **BEHALTEN** gewählt (Lina das Handy nicht geben, Regel 13 folgen).
Vorletzte Folge: Teil 6 ist das Finale, danach startet eine neue Geschichte.

## Geschichte (ca. 86 s + 4 s Endkarte, Teil-1-Rezept: 25 Zeilen, 5 Regel-Nachrichten, 3 Orte, 21 Einstellungen)

1. **Catcher (Geräteraum):** Noah flüstert ab Sekunde 0 „Er sieht aus wie Papa.“ / „Und er sucht mich.“ – der falsche
   Papa steht direkt vor der Matte, sein Blick streift das Versteck. „Noah… ich weiß, dass du hier bist.“
2. Lina: „Gib mir das Handy! Schnell!“ – Noah: „Nein. Niemals.“ (die Abstimmung).
3. **Das Handy vibriert laut** (Regel 14: „Notausgang links. Ich hab ihn geöffnet.“) – der Papa hört es, kommt zurück
   und **reißt die Matte weg**: „Da bist du ja.“ – Ben: „Weg hier, Noah! Los!“ – Sprint durch den Notausgang.
4. **Zurück in der leeren Schule** (Flur aus Teil 1, rotes Alarmlicht): „Wir sind wieder in der Schule!“
   Regel 15: „Sie liest ALLES mit, was ich dir schreibe.“ – Ben: „Deshalb wussten die immer, wo wir sind!“ (schaut Lina an).
5. Absätze klacken: **Frau Sander** steht am Ende des Flurs: „Noah. Du bist zu spät zum Unterricht.“
   Lina bricht zusammen: „Es tut mir leid, Noah! Sie hat gesagt, sonst passiert meiner Mama was!“ –
   Sander: „Lina. Du hattest nur eine Aufgabe.“
6. Regel 16: „Raum 204. Unter dem Pult liegt ein Schlüssel.“ – „Unser Klassenzimmer?!“ – Sprint in Raum 204.
7. **Raum 204 (leer):** Tür knallt zu, Ben klemmt einen Stuhl unter die Klinke. Unter dem Pult klebt ein Schlüssel
   mit gelbem Anhänger **K3** – Pohls Raum im Keller (Teil 1). Gong, **Durchsage**: „Hier spricht Herr Pohl, der
   Hausmeister. Komm in den Keller. Ich hab deinen Vater gefunden.“
8. **Zwei Nachrichten gleichzeitig:** Regel 17 „Geh zu Pohl. Er ist auf deiner Seite.“ und Regel 17 „Geh NICHT zu
   Pohl. Ich bin's. Papa.“ – Ben: „Da schreiben zwei Leute!“ – Noah: „Und einer davon lügt.“
9. Die Klinke wird gedrückt, der Stuhl hält. Im Türfenster: Sanders Gesicht. „Noah? Mach auf. Ich will doch nur reden.“
   Endkarte **WEM GLAUBST DU?** – ZU POHL (1. Nachricht) oder NICHT ZU POHL (2. Nachricht). „Das FINALE entscheidet ihr.“

Hinweis zum Mitraten (für das Finale): Die Fallen haben immer mit „Papa“ unterschrieben (Teil 1 Regel 5, Teil 3 Regel 8,
jetzt Regel 17 b). Regel 15 erklärt, warum die Gegenseite immer Bescheid wusste.

## Neu gegenüber Teil 4

| Datei | Neu |
|---|---|
| `set_hof.py` | `turnhalle_innen(teil5=True)`: Notausgang in der Geräteraum-Seitenwand (Loch, Rahmen, helles Treppenhaus, Schild); `geraete_beweglich()`: Matte und Notausgangstür als drehbare Objekte |
| `set_flur.py` | `flur(teil5=True)`: Raum 204 näher an der Treppe (Schilder 206/205/204), Treppenhaustür beweglich (`flur_beweglich`) |
| `set_klasse.py` | `build(leer=True)`: leeres Klassenzimmer (Stühle verschoben, Taschen liegen gelassen), Klassentür mit echtem Fensterschlitz, Flur-Attrappe dahinter, Keil-Stuhl, Schlüssel mit Anhänger K3 unter dem Pult |
| `build_base.py` | Sets `geraete`, `flur5`, `klasse5` |
| `render_shot.py` | `c.dreh` / `c.schieb` / `c.wackel`: beliebige Objekte drehen, verschieben, rütteln (Matte, Türen, Stuhl); `c.buzz(n, zweite)` |
| `timeline.py` | zweite Vibration, wenn eine Regel-Nummer zweimal kommt (Regel 17 a/b) |
| `phone.py` | Bildschirm je Regel-Zeile; `handy_r17b.png` zeigt beide neuen Nachrichten |
| `assemble.py` | zwei Regel-17-Banner untereinander, rotes Alarm-Pulsieren im Flur, Klassenlook, Endkarte mit Mütze / durchgestrichener Mütze, Pille mit Schloss |
| `sound.py` | lautes Vibrieren im Versteck, umgerissene Matte, Panikstange, Treppenhaustür, Feueralarm-Glocke im Flur, Absätze, Stuhl schurrt, Gong + Durchsage, Türklinke |

## Prüfung (fertiges Video)

- 1080×1920, 91,0 s (87 s Handlung + 4 s Endkarte), −14,7 LUFS, Spitze −1,8 dBTP, 21 Einstellungen
- Aussprache im Endmix: 25 von 25 Zeilen richtig (19 wörtlich; 6 nur Schreibweise: Ziffern statt Zahlwörter,
  „Pol“ statt „Pohl“, „Zwei Mal“)
- Stimme überall ≥ 13,8 dB über Hintergrund (knappste Zeile n02, gemessen in den gesprochenen 100-ms-Fenstern)
- Tonhöhe je Figur geprüft (Ben ~300 Hz, Noah ~140 Hz, Lina ~295 Hz, Sander ~170 Hz, Papa ~86 Hz, Pohl ~94 Hz)

Stolperfallen dieser Folge:
- „Hier ist Pohl“ und „Hausmeister Pohl“ hörte Whisper in **allen** Takes als „Paul“, sobald Hall oder
  Lautsprecher-Effekt dazukam. „Hier spricht **Herr Pohl, der Hausmeister**“ war in 4 von 4 Takes richtig, auch mit Effekt.
  Die neue Zeile ist 0,10 s länger: Pause vor Regel 17 um genau das gekürzt, nur die Durchsage-Einstellung neu gerendert.
- Ben klang in b03 tiefer als sonst (191 Hz): Variante in seiner Lage (289 Hz) genommen, Pause davor ausgeglichen.
- Im Flur standen Ben und Lina zuerst *hinter* der Kamera (beim Gehen in −Y ist „vorn“ kleineres y) – im Testbogen
  gesehen und korrigiert; Sander auf 12–16 m mit Brennweite 70–80 herangezoomt.

## Ausgabe

- `out/feueralarm_teil5_tiktok.mp4` (nicht im Repo), `out/titelbild.png`
- `out/beschreibung.txt`, `out/kommentar.txt`
