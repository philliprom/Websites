# DIE VORAHNUNG · TEIL 4 · FINALE

Letzte Folge der Serie im Format „Unbekannte Nummer“ (Skill `unbekannte-nummer`), Fortsetzung von `vorahnung-teil3/`.
Abgestimmt wurde über den Anruf am Ende von Teil 3: **RANGEHEN** (`ZWEIG=A`) oder **WEGDRÜCKEN** (`ZWEIG=B`). Beide
Zweige sind fertig. Statt einer neuen Abstimmung steht am Ende **ENDE**: Alles wird aufgelöst. Die Geschichte ist eigen,
es gibt keinen Filmnamen und kein Blut. Die Vision wird vor der Berührung weiß geschnitten.

## Geschichte (Zweig A 53,9 s, Zweig B 52,8 s)

0. **Haken = Vision (0–5,3 s, für beide Zweige gleich).** Der Fahrdraht knistert auf Wolffs Motorhaube (Funken,
   Überschläge). Emil: „Der Draht rutscht runter!“ Das Ende rutscht über die Haube, schlägt auf den Asphalt (Blitz), und
   Funkenfinger kriechen über die Straße. Lara: „Finn! Lauf! Lauf!“ Finn rennt, ein Finger überholt ihn, ein Bogen
   springt hoch, dann wird es weiß. Catcher: „Emil hat überlebt…“ / „…jetzt bin ICH dran.“ (rot).
1. **Wirklichkeit, direkt nach Teil 3:** Das Handy klingelt, UNBEKANNTE NUMMER. Die Einstellung ist dieselbe wie das
   letzte Bild von Teil 3: Emil sitzt links auf dem Asphalt. Einblendung „FINALE · Ihr habt gewählt: …“ mit grünem bzw.
   rotem Hörer.
   - **A (RANGEHEN):** „Hallo…?“ Am Telefon ist Finns eigene Stimme (Handylautsprecher): „Hör zu, Finn. Gleich rutscht
     der Draht runter.“ **Regel 12** kommt gesprochen: „Wenn der Draht den Boden berührt: NICHT rennen. Kleine
     Schritte.“ Das Gespräch bricht ab (Besetztzeichen). Lara: „Wer war das?“ Finn: „Das… war meine Stimme.“
   - **B (WEGDRÜCKEN):** „Nein. Ich geh nicht ran.“ Regel 12 kommt trotzdem als Nachricht. Emil: „Wer schreibt dir
     das?“ Finn: „Ich weiß es nicht…“
2. **Gemeinsam:** Der Draht rutscht wirklich, genau wie in der Vision (Emil ruft denselben Satz). Er schlägt auf, und
   Funken kriechen auf die drei zu. Lara: „Finn! Lauf! Lauf!“ Finn: „Nein! Keiner rennt! Kleine Schritte!“ Emil und
   Lara drehen dem Draht den Rücken zu und schieben sich mit kleinen Schritten zu Finn, der selbst rückwärts trippelt:
   „Füße zusammen… kleine Schritte…“ So verhält man sich wirklich bei einer heruntergefallenen Leitung (Schrittspannung).
   Dann ist der Strom weg: Funken, Brummen, Läutewerk und Blinklichter erlöschen. Wolff: „Der Strom ist weg! Es ist
   vorbei!“
3. **Auflösung:** **Regel 13** kommt von **FINN (ICH)**: „Alle leben. Jetzt schick Regel 1 ab.“ Lara: „Finn… das ist
   deine Nummer.“ Finn: „Ich war das. Die ganze Zeit.“ Er tippt **Regel 1** aus Teil 1 („Steig aus. Bevor die Türen
   zugehen.“) an sich selbst und schickt sie ab. Sie wird **zugestellt um 07:42**, also vor der Busfahrt. Das Handy
   rückt heran. ENDE-Karte: „Danke, dass ihr mitentschieden habt!“ / „Hattet ihr eine Vorahnung?“

## Technik (neu in Teil 4)

| Datei | Neu |
|---|---|
| `draht.py` | `rutsch`: Das Haubenende rutscht über die Kante auf den Asphalt (Dehnung beim Fallen, Dämpfung danach); Kollision mit der Haube trennt Punkte oben und an der Seite (vorher ploppten seitliche Punkte hoch und peitschten) |
| `fahrt.py` | Bewegungsplan Teil 4: Rutschen und Aufschlag (Vision und Wirklichkeit), Funkenfinger (`Finger`: gezackte Bahnen, wachsen exponentiell auf die Füße zu), in der Vision ein Jäger-Finger, der Finn beim Rennen überholt, Bogen und Blitz vor Finn. Ab Sekunde 0 knistert die Haube (Funken, bläulicher Schein, kleine Überschläge). `ton_ereignisse()` für den Ton, Strom weg (`licht_r`) |
| `shots.py` | 17 Einstellungen je Zweig. Der Anruf ist so gefilmt wie das letzte Bild von Teil 3. Gesichter liegen unter der TikTok-Leiste. Die Schritte-Szene zeigt beide Figuren ganz (15 mm), Wolff wird aus einem Schritt seitlich gezeigt. Das Handy rückt für Regel 13 und „Zugestellt 07:42“ heran |
| `render_shot.py` | Display wechselt innerhalb einer Einstellung (`phone([(ab_zeit, bild), …])`), Handy heranholen (`nah=(ab, hoch, näher)`) |
| `anim.py` | Ich-Kamera `trippeln` (kleine Schritte: leichtes Wippen) |
| `phone.py` | Anruf, Gespräch (Lautsprecher), Anruf beendet, verpasster Anruf, Regel 12 (B), Regel 13 von FINN (ICH) über den alten Regeln, Chat mit Tastatur (Regel 1 tippen), gesendet, zugestellt 07:42 (mittig, damit der Daumen es nicht verdeckt) |
| `assemble.py` | Banner mit Absender: Regel 12 „UNBEKANNTE NUMMER · ANRUF“ (A), Regel 13 „FINN (ICH)“ mit blauem F, Regel 1 „AN: FINN (ICH)“ mit Fußzeile „Zugestellt · 07:42“ (ploppt auf). ENDE-Karte statt Abstimmung, Intro-Pille mit Hörer-Symbol |
| `timeline.py` | Ereignisse rutsch_v, weiss_v, anruf, ran/aufgelegt (A), weg (B), rutsch, schritte, strom_weg, tippen, senden, zugestellt. Pause vor der Endkarte 2,5 s, damit 07:42 wirkt |

## Ton (`sound.py`)

- Vision: Läutewerk, Brummen und Knistern auf der Haube, Metallkratzen beim Rutschen, Zischen beim Fall, Überschlag und
  Schlag beim Aufschlag, Strom im Asphalt (wird lauter), Laufschritte, Riser, Überschlag beim Bogen, Laras Schrei, Finns
  Schrei. Harter Schnitt beim Weiß, dann Entladung, Schlag und Pfeifton.
- Wirklichkeit: Wind, Läutewerk, Brummen und Knistern (nach dem Aufschlag näher), einzelne Überschläge. Handy: Klingelton
  mit Vibration bis zum Annehmen bzw. Wegdrücken, Klick. In A spricht die eigene Stimme aus dem Handylautsprecher (Band
  330–3400 Hz, leicht verzerrt), dann kommt das Besetztzeichen (425 Hz). Dazu Vibration und Ping bei jeder Nachricht,
  Tippen, Senden (Woosh) und Ping bei „Zugestellt“.
- Kleine Schritte: schleifende Sohlen (Emil links, Lara rechts, Finn mittig). Strom weg: Maschine fährt herunter, dann
  Stille und später Vögel.
- Musik: Spannungsfläche, Herzschlag, Schläge an den Wendepunkten, Riser vor „Zugestellt“, ein letzter Schlag mit Fläche
  auf der ENDE-Karte.
- Mischung in `mischung.py` wie in Teil 3. Die Lautheit wird auf −14 LUFS gebracht.

## Befehle

```bash
S=<ordner mit bl/, vx/, models/>
ZEITLEISTE_FEST=1 S=$S bash ablauf.sh A B      # beide Zweige: Liste, Rendern (2 Prozesse), Ton, Schnitt, Prüfungen
NUR_TON=1 S=$S bash ablauf.sh A               # nur Ton und Schnitt neu (Bilder liegen schon)
ZWEIG=A $S/bl/bin/python render_shot.py alle build build/test_A test   # Testbilder (3 je Einstellung)
ZOOM=1.15 OBEN=60 KREIS="190,830,790,1290" python3 make_cover.py build/frames_A/f_00066.jpg build/frames_A 66  # Titelbild
```

`ZEITLEISTE_FEST=1` nimmt die gespeicherten `build/timeline_A.json` und `build/timeline_B.json`. Ohne den Schalter läuft
`timeline.py` mit Whisper neu (etwa 4 Minuten je Zweig, gleiches Ergebnis).

## Ausgabe

- `out/vorahnung_teil4_A_tiktok.mp4`, `out/vorahnung_teil4_B_tiktok.mp4` (nicht im Repo)
- `out/titelbild.png`, `out/beschreibung_A.txt`, `out/beschreibung_B.txt`, `out/kommentar.txt`
