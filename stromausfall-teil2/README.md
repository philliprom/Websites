# DER STROMAUSFALL · TEIL 2

Fortsetzung von `stromausfall-teil1/` (Format „Unbekannte Nummer“, Skill `unbekannte-nummer`). Die Abstimmung unter Teil 1
(TÜR AUFMACHEN / ZU LASSEN) lief noch, deshalb gibt es **zwei Fassungen**, die sich nur im Zweig nach dem Einstieg
unterscheiden (Technik wie beim Feueralarm-Finale):

- `VARIANTE=A` → `out/stromausfall_teil2_tuer_auf.mp4` (TÜR AUFMACHEN)
- `VARIANTE=B` → `out/stromausfall_teil2_zu_lassen.mp4` (ZU LASSEN)

Geplant als **vorletzte Folge**: Teil 3 wird das Finale der Staffel (kürzere Staffel, danach neue Serie).

## Geschichte (68,4 s inkl. Endkarte)

0. **Alarm-Anfang (ab Bild 1)**: groß und rot „MACH NICHT AUF!“ (Regel 5 aus Teil 1) mit pulsierendem roten Alarm-Rand,
   0–1,35 s, danach „Mo steht vor der Tür. / Wer ist dann da drin?“. Ersetzt den ersten Versuch (Vorspann mit den weißen
   Augen, `teaser.py`, nicht mehr benutzt) – der wirkte laut Rückmeldung komisch. Grund für beides: Bei Teil 1 sprangen
   laut TikTok-Analyse die meisten bei 0:01 ab (Ø 30,6 s gesehen, 7 % ganz).
1. **Einstieg**: Blitz, Mos Gesicht hämmert ans Türfenster („Leon! Mach endlich auf!“) – gleichzeitig ruft es aus dem
   Nebenraum hinter dem Pult („Leon… ich bin hier drin…“). Groß oben: „Mo steht vor der Tür. / Wer ist dann da drin?“.
   Sophie: „Wenn Mo da draußen ist… wer ist dann da drin?!“ Pille „TEIL 2 · Ihr habt gewählt: …“.
2. **Zweig A** (Tür auf): Leon schließt auf, „Mo“ stolpert rein, Kramer ist weg, Regel 6 „Zu spät. Er ist drin.“,
   es starrt schweigend – weiße Augen: „Danke fürs Reinlassen, Leon.“
   **Zweig B** (zu lassen): „Nein. Die Tür bleibt zu.“, Mo bettelt, dann Stille, Regel 6 „Gut gemacht. Aber er kennt
   noch einen Weg rein.“, weiße Augen tauchen im Türfenster auf: „Schade, Leon.“
3. Blitz, schwarz. Im Nebenraum fleht der echte Mo. Regel 7: „Stell ihm eine Frage, die nur Mo kennt.“ –
   „Was hab ich dir gestern in Mathe geliehen?“ – „Deinen Taschenrechner. Und du willst ihn immer noch zurück.“
4. Tür auf, Mo kommt raus: „Er hat mein Gesicht genommen.“ Regel 8: „Er weiß alles, was ihr wisst. Er ist einer von
   euch zweien.“ Mo beschuldigt Sophie, Sophie beschuldigt Mo. „Leon… wem glaubst du?“
5. Endkarte **WEM GLAUBST DU?** MO / SOPHIE · „Teil 3 entscheidet ihr.“ · „Schreib's in die Kommentare!“

## Neu gegenüber Teil 1

| Datei | Neu |
|---|---|
| `story.py` | `VARIANTE`, `ANFANG` / `ZWEIG[A/B]` / `GEMEINSAM`, `ALLE` (für die Vertonung), Zeilen mit `fake=True` |
| `timeline.py` | Zweige gleich lang (gemeinsamer Teil beginnt in beiden Fassungen gleich), Blitz + Schwarz am Zweig-Ende, Probe-Modus `PROV=1` |
| `set_klasse.py`, `build_base.py` | Set „nacht2“: Tür zum Nebenraum beweglich, dunkler Raum dahinter; alle Figuren stehen |
| `cast.py` | `MOFAKE`: Mo mit weißen Augen ohne Pupille |
| `shots.py` | 15 gemeinsame + je 4 Zweig-Einstellungen; Gesichter im Türfenster (Augenhöhe stehend 1,67 m gemessen) |
| `sound.py` | Mo dumpf durch die Klassentür / noch dumpfer aus dem Nebenraum, das Ding tief und monoton (Praat „Change gender“, gleiche Länge), echte CC0-Geräusche |
| `teaser.py` | Vorspann: schlimmster Moment der Fassung vorweg |

## Prüfung

- beide Fassungen 1080×1920, 68,4 s, −14,7 / −14,6 LUFS, Spitze −2,0 / −1,9 dBFS
- Aussprache im fertigen Video: je 19/20 wörtlich; Regel 8 klingt eher „einer von euch zwei“
- Stimme überall ≥ 15,4 dB über dem Hintergrund
- Stimmen: drei Figuren aus Teil 1 (Referenzen gleich), Tonhöhe je Figur ohne Ausreißer (Sophies „Hörst du das?“ getauscht)

## Ausgabe

- `out/stromausfall_teil2_tuer_auf.mp4`, `out/stromausfall_teil2_zu_lassen.mp4` (nicht im Repo), `out/titelbild.png`
- `out/beschreibung_A_tuer_auf.txt`, `out/beschreibung_B_zu_lassen.txt`, `out/kommentar.txt`
