# DIE VORAHNUNG · TEIL 3

Fortsetzung von `vorahnung-teil2/` im Format „Unbekannte Nummer“ (Skill `unbekannte-nummer`). Die Abstimmung zu Teil 2
(**ZU LARA RENNEN** oder **STEHEN BLEIBEN**) steht noch aus, deshalb sind **beide Zweige** vorbereitet:
`ZWEIG=A` = ZU LARA RENNEN, `ZWEIG=B` = STEHEN BLEIBEN. Eigene Geschichte, kein Filmname, kein Blut: Die Vision wird vor
der Berührung weiß geschnitten. Die Staffel ist kurz geplant (3, höchstens 4 Teile); Teil 3 endet mit der Entscheidung
fürs Finale.

## Geschichte (Zweig A ca. 58,6 s, Zweig B ca. 61 s, vorläufig)

0. **Haken = Vision (0–4,3 s, für beide Zweige gleich).** Zug 2 bremst mit Funken durch den Bahnübergang, am
   Stromabnehmer flackert ein Lichtbogen, der Fahrdraht reißt (Blitz) und peitscht herunter auf den linken
   Schrankenbaum, an dem sich Emil mit beiden Händen festhält. Funken laufen über den Baum, die Lampen platzen.
   Lara: „Emil! Der Draht!“ – Emil: „Finn! Hilf mir!“ – Finn: „Emil! Nein!“ – weiß. Catcher: „Lara hat überlebt…“ /
   „…aber jetzt ist Emil dran.“ (rot). Lara trägt in der Vision schon nur noch eine Socke am linken Fuß.
1. **Wirklichkeit, direkt nach Teil 2:** Lara steckt mit dem Schuh im Gleis, Zug 2 kommt.
   - **A:** Finn bricht Regel 8: „Lara! Halt still! Ich komme!“, rennt, Lara: „Mein Fuß steckt fest!“, Finn: „Raus aus
     dem Schuh! Jetzt!“ Beide werfen sich auf die Straßenseite, der Zug donnert vorbei, der Schuh bleibt im Gleis.
     **Regel 9:** „Du hast Regel 8 gebrochen. Dafür zahlt Emil.“
   - **B:** Finn bleibt stehen: „Ich darf nicht. Ich darf nicht zu ihr.“ Emil: „Dann geh ich!“, rennt an ihm vorbei und
     rettet Lara („Raus aus dem Schuh! Jetzt!“). **Regel 9:** „Emil hat für dich die Regel gebrochen. Jetzt ist er dran.“
2. Der Zug kommt hinter dem Übergang zum Stehen. Lara: „Ich lebe noch…“. Über der Schranke hängt der beschädigte
   Fahrdraht durch und knistert, Emil lehnt erschöpft mit beiden Händen auf der Schranke. Finn: „Der Draht… genau das hab
   ich gesehen!“ **Regel 10:** „Wenn der Draht reißt: Fass NICHTS aus Metall an.“
3. Finn: „Emil! Lass die Schranke los!“ – Emil: „Was ist los?“ – Finn reißt ihn an der Kapuze zurück, der Draht reißt,
   schlägt auf die Schranke (Funken, die Lampen platzen) und das andere Ende fällt quer über Wolffs Motorhaube.
   Emil: „Alter… das war knapp.“ Wolff: „Kinder! Seid ihr verletzt?“ Finn: „Bleiben Sie im Auto! Der Draht liegt auf der
   Haube!“
4. **Regel 11:** „Emil ist übersprungen. Jetzt bist DU dran.“ Dann klingelt Finns Handy: **UNBEKANNTE NUMMER** ruft an.
   Emil: „Finn… die Nummer ruft dich an.“
5. Endkarte **RANGEHEN** / **WEGDRÜCKEN** · „Das Finale entscheidet ihr.“

## Technik (neu in Teil 3)

| Datei | Neu |
|---|---|
| `draht.py` | Fahrdraht als Verlet-Seil (20 Teilschritte je Bild, Rot-Schwarz-Gauß-Seidel): durchhängen, knistern, reißen; die Enden fliegen auf Bezierbahnen auf ihr Ziel (Schrankenbaum, Motorhaube) und federn nach; Kollision mit Boden, Schrankenbäumen, Haube und Zugdach. `REAL` und `VISION` sind die beiden Abläufe |
| `funken.py` | Funken als Teilchen (vorab berechnet, feste Zufallszahlen, Vorrat von 300 Objekten), Lichtbögen als springende Zickzack-Linien, Lichtscheine. Am Boden springen Funken kurz und verlöschen |
| `effekte.py` | setzt in Blender je Bild die Schlüsselbilder für Draht, Funken (Farbe nach Alter: weiß → gelb → orange → rot) und Lichtbögen; meldet die Lichtscheine an `glanz.py` |
| `fahrt.py` | Bewegungsplan Teil 3: Zug 2 (zwei Wagen, Stromabnehmer hinten) in Vision und Wirklichkeit, Bremsfunken an den Rädern, alle Funken-/Bogen-/Blitz-Ereignisse, `ton_ereignisse()` für den Ton |
| `set_bahn.py` | Fahrdraht über dem Übergang geteilt (Lücke für den fallenden Draht), Effekt-Objekte (`effekte()`), Schuh im Gleis |
| `glanz.py` | neue Scheinarten `bogen`, `funke`, `blitz`, `funkchen` |
| `shots.py` | 19 Einstellungen (A) bzw. passend für B; der Dekorator `shot(..., zweig=…)` legt Einstellungen nur für ihren Zweig an |
| `phone.py` | Regelbilder r9 (a03/b04), r10, r11 und der Anrufbildschirm `assets/handy_anruf.png` |

Die Hakenbilder (00a–00c) werden in voller Auflösung mit 8×AA gerendert.

## Stand (vor dem Limit-Reset)

- Geschichte, Zeitleiste (vorläufig, 13 Zeichen/s), Set, Effekte, alle Einstellungen beider Zweige: fertig, Testbilder
  geprüft.
- Stimmen: Klon und Auswahl fertig (`tts_cache/auswahl2.json`), emotionale Takes (`tts_cache/emo/`) liefen beim Commit
  noch; danach `emo wahl` laufen lassen (siehe unten).
- Noch offen (nach der Abstimmung): Zeitleiste mit echten Stimmen, Handybilder des Gewinner-Zweigs, Vollrendern,
  `sound.py` (Lichtbogen-Brummen, Knistern, Riss-Knall, Bremsquietschen, Klingelton) und `assemble.py` (Pille, Catcher,
  Weißschnitt, Endkarte) für Teil 3 anpassen, Prüfung, Titelbild, Beschreibung, angepinnter Kommentar.

## Weitermachen

```bash
S=<scratchpad>; cd vorahnung-teil3
export ZWEIG=A            # oder B, je nach Abstimmung
# 1. Stimmen fertig auswählen (falls emo wahl noch fehlt), dann Zeitleiste mit echten Wortzeiten
ZWEIG=alle QA_WHISPER=$S/models/whisper-medium $S/qw/bin/python voices_emo.py wahl $S/models/Qwen3-TTS-Base
QA_WHISPER=$S/models/whisper-medium python3 timeline.py
# 2. Handybilder nur für den Gewinner-Zweig (r10/r11 werden je Zweig überschrieben)
python3 phone.py
# 3. Set neu bauen (build/ ist nicht im Repo) und Testbilder
LP_NUM_THREADS=2 EGL_PLATFORM=surfaceless $S/bl/bin/python build_base.py bahn build/bahn.blend
LP_NUM_THREADS=2 EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py alle build build/test test
# 4. Vollrendern in zwei Prozessen, dann Ton, Schnitt, Lautheit, Prüfung
```
