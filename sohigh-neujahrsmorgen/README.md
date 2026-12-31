# SO HIGH · „Neujahrsmorgen“

Einzelfolge für den 1. Januar im alten Rezept der Serie (Look, Erzählstimme und Aufbau der Folgen aus dem Dezember).
Anlass: „Vielleicht sollten wir auch einfach diese Videos die gut liefen weiter produzieren“ (31.12.2026). Die Zahlen dazu
stehen in `../KANAELE.md`, Abschnitt „Zurück zur Serie SO HIGH?“.

**Diese Folge gibt es nur ohne Musik:** Den Sound legt der Kanal in TikTok darunter.

## Inhalt

1. Tag 32 ohne Schlaf. Um Mitternacht haben alle rückwärts gezählt, dann hat der Himmel gebrannt. Jetzt ist die Straße
   leer, überall Qualm und rote Fetzen. Für dich ist klar: Weltuntergang.
2. Am Kiosk hängt die letzte Nachricht der Menschheit: „Guten Rutsch“. „Wohin sind die alle gerutscht?“
3. Du bist der letzte Mensch der Welt, mit genau einer Dose. Dann findest du einen Dackel und nimmst ihn mit, „für die neue
   Zivilisation“.
4. Im Qualm bewegt sich etwas: blass, Bademantel, ausgestreckte Arme. „Frohes Neueees…“ Zombies!
5. Aus jeder Haustür kommt noch einer. Einer kriegt dich, beißt aber nicht, sondern drückt dich und gähnt. Du gähnst auch:
   „So überträgt sich das also.“
6. Du rufst Mama an, sie muss die Stadt verlassen. Sie sagt: „Frohes Neues, Schatz!“ Also haben sie auch Mama.
7. Hinter dir kommt die Schlimmste, eine Oma. Die schlurft nicht, die sprintet. Sackgasse. Dort fegt der Müllmann.
8. Auflösung: „Junge… heute ist Neujahr. Und das ist ihr Hund.“ Omas Handtasche trifft.
9. Letzter Schlag: Der Kiosk hat den ganzen Tag zu, und deine Dose ist leer. „Jetzt ist die Welt untergegangen. Du bist so
   fucking high.“

Keine Drogen, kein Alkohol („high“ kommt nur vom Schlafmangel), keine Marken, keine echten Personen, keine fremden Figuren.

## Rezept (was aus den Treffern übernommen ist)

- Refrain in Sekunde 0, dann „Tag N ohne Schlaf“, danach noch zweimal (Mitte und letzter Satz).
- Ein großer Irrtum, den der Zuschauer vor der Hauptfigur durchschaut. Aufgelöst mit „Junge…“.
- Thema, das an diesem Tag jeder im Kopf hat. Kein Aufruf zum Folgen (mit Aufruf wurden die alten Folgen seltener geteilt).
- Bekannte Figuren: Dackel, Mama, Oma mit Handtasche, Müllmann.
- 58 Einstellungen, im Schnitt 1,35 s. Untertitel Wort für Wort, Schilder, Sprechblasen für alles, was Figuren sagen.

## Ergebnis

| Datei | Inhalt |
|---|---|
| `out/so_high_neujahrsmorgen_ohne_musik.mp4` | fertiges Video, Ton nur Stimmen und wenige leise Geräusche (nicht im Repo) |
| `out/titelbild.png` | Titelbild |
| `out/beschreibung.txt`, `out/kommentar.txt` | Texte zum Posten |

### Endkontrolle (31.12.2026, am fertigen Video gemessen)

| Prüfung | Ergebnis |
|---|---|
| Format | 1080×1920, 30 Bilder/s, 78,4 s, 58 Einstellungen |
| Lautheit | −14,2 LUFS, Spitze −1,8 dBTP |
| Tempo und Pausen | 169 Wörter je Minute, alle Pausen 0,22 bis 0,45 s, Ausklang 0,55 s |
| Aussprache | jede der 22 Zeilen verstanden; Abweichungen nur in der Schreibweise („32“, „Neues“ statt „Neueees“). „Hundedieb“ einzeln nachgehört: sechsmal richtig |
| Blitze | höchstens 9,7 % der Bildfläche mit mehr als drei Blitzen je Sekunde (Grenze 25 %) |
| Bild | zwei Bilder je Sekunde durchgesehen, alle 2.353 Bilder auf fehlende Texturen geprüft |

Beim Durchsehen verbessert: Oma mit Dutt und Perlen, Ausholen mit der Handtasche frei sichtbar (Blase unter dem Kinn), Dackel über der
Schrift, Gesichter der Horde unter den Blasen, Markise richtig herum und Kiosk-Schild ganz lesbar.

## Neu bauen

`S` = Ordner mit den Umgebungen `vx` (Whisper, Ton), `qw` (Qwen3-TTS), `bl` (Blender-Python) und `models`.

```
QWEN_DTYPE=bf16 $S/qw/bin/python stimmen.py klon $S/models/Qwen3-TTS-Base [ids…]     # Erzähler und Figuren
QWEN_DTYPE=bf16 $S/qw/bin/python stimmen.py chor $S/models/Qwen3-TTS-Base            # Nachbarn für die Horde
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python stimmen.py messen               # Aussprache, Tonhöhe, Tempo
$S/vx/bin/python stimmen.py wahl                                                     # Takes festlegen (FEST)
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python timeline.py                     # timeline.json, Wortzeiten
EGL_PLATFORM=surfaceless $S/bl/bin/python build_base.py neujahr build/neujahr.blend  # ebenso mitternacht, mama
EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py liste build build/test      # build/shots.json
GUETE=1080:FXAA EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py <ids> build build/frames
$S/vx/bin/python sound.py                                                            # build/mix_ohne_musik.wav
$S/vx/bin/python assemble.py build/frames teil <i> <n>    # n Prozesse parallel, danach:
$S/vx/bin/python assemble.py build/frames fertig <n>
$S/vx/bin/python lautheit.py out/so_high_neujahrsmorgen_ohne_musik.mp4 build/mix_ohne_musik.wav -14.0
TITEL=1 EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py standbild 11a_horde:40.50 build build/titel.png
RUNTER=36 $S/vx/bin/python make_cover.py build/titel.png
```

- Fehlt einer Szene eine Textur, bricht `render_shot.py` ab, statt pinke Flächen zu rechnen. Die Pfade in den `.blend`-Dateien
  sind relativ: Szenen deshalb immer direkt nach `build/` bauen und nicht von anderswo hineinkopieren.
- `koepfe.py` prüft, ob ein Mund unter den Untertiteln oder ein Gesicht unter den TikTok-Knöpfen liegt
  (`NURKOEPFE=1 render_shot.py … test` misst nur, ohne zu rechnen).
- `GUETE=Breite:Kantenglättung` erzwingt die Bildgüte. `1080:8` ist etwas sauberer, braucht hier aber rund 20 s je Bild.
- Der Qualm sind Wolken im Bild plus ein Dunst nach Tiefe im Compositor (`c.dunst`, `c.dunst_verlauf`). In 19b klart er mit der
  Auflösung auf, in 22d kommt er zurück.
