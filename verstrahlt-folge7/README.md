# SO HIGH · Folge 7 („Die Schlange“)

Siebte Folge im Format von Folge 1–6. Ein Erzähler spricht dich direkt an („Du …“), jeder Satz hat einen eigenen
Schnitt, die Untertitel laufen Wort für Wort, der Refrain **„Du bist so fucking high.“** kommt dreimal (Anfang, Mitte,
Ende). Format und Stil sind von einem TikTok-Vorbild inspiriert. Geschichte, Figuren, Bilder und Geräusche sind eigen.
**Diese Folge gibt es nur ohne Musik:** den Sound legt der Kanal in TikTok darunter. Tag = Datum: Folge 7 ist Tag 12
und erscheint am 12. Dezember.

**Inhalt:** Tag zwölf ohne Schlaf. Du stehst in der längsten Schlange der Stadt. Wofür? Keine Ahnung, aber so lang ist
eine Schlange nur, wenn es die neue Konsole gibt. Vor dir nur Kinder („Die Konkurrenz wird jedes Jahr jünger“), alle
mit einem Zettel voller Wünsche. Du schreibst auch einen, auf deinen Kiosk-Bon: Konsole, zwei Controller, Schlaf. Die
Mütter gucken, du zwinkerst, sie ziehen ihre Kinder an sich. Eine Oma flüstert: „Der ist doch viel zu alt dafür.“ Du
flüsterst zurück: „Für Konsolen ist man nie zu alt.“ Sie bekreuzigt sich. Hinter dem Vorhang: „Ho! Ho! Ho!“ Jedes Kind
kommt mit einem Gratis-Lolli zurück. Dann bist du dran: roter Mantel, weißer Bart, er klopft auf sein Knie. Komische
Kasse. Egal. Du setzt dich drauf, wie alle (Blitz). „Junge … was wünschst du dir denn?“ Eine Konsole. Die bringt er dir
an Heiligabend. Zwölf Tage Lieferzeit. Frechheit. Du bist so fucking high.

Keine Drogen, kein Alkohol: „high“ kommt nur vom Schlafmangel und den Energydrinks (12 × Energy auf dem Bon).

## Rezept (aus der Auswertung von Folge 3–6)

- **Die ersten 20 Sekunden versteht man ohne Vorwissen:** Refrain ab Sekunde 0, Uhr-Schild „288 STUNDEN“, die
  Schlange von oben, „NEUE KONSOLE“. Kein Rückgriff am Anfang.
- **Der Witz geht auf dich:** Du blamierst dich in der Öffentlichkeit und deutest jede Reaktion falsch (Mütter, Oma,
  Weihnachtsmann). Alltag statt Zeichentrick-Logik.
- **Wendung spät, mit fairen Hinweisen:** Wofür die Schlange ist, sieht man erst bei „roter Mantel. Weißer Bart.“.
  Die Hinweise:
  - nur Kinder in der Schlange, „Lieber Weihnachtsmann“ auf den Wunschzetteln (04a);
  - das Schild „NUR HEUTE!“, der geschlossene Vorhang, „Ho! Ho! Ho!“ dahinter, danach Schlittenschellen;
  - die Gratis-Lollis, die Oma („viel zu alt dafür“).
- **Zweite Pointe nach der Wendung:** „Zwölf Tage Lieferzeit. Frechheit.“, er beschwert sich über Heiligabend.
- **Rückgriff nur als Bonus am Ende:** Der Weihnachtsmann hat die Stimme des Kassierers (schwarzer Vollbart unter dem
  weißen, „Junge …“).
- **Länge über 60 s** (Creator Rewards): kurze Pausen auf den Pointen statt mehr Text.
- **Beschreibung mit „Markier jemanden“-Aufruf** und angepinntem Kommentar als Auswahlfrage („Ab wann wusstest du,
  wofür die Schlange ist?“).

## Ergebnis

| Datei | Inhalt |
|---|---|
| `out/so_high_folge7_ohne_musik.mp4` | fertiges Video, Ton nur Stimmen und Geräusche (nicht im Repo) |
| `out/titelbild.png` | Titelbild („ER WEISS NICHT, WOFÜR.“, verrät die Wendung nicht) |
| `out/beschreibung.txt` | Beschreibung mit „Markier jemanden“-Aufruf und Hashtags |
| `out/kommentar.txt` | angepinnter Kommentar als Auswahlfrage |

- 61,9 s, 1080×1920, 30 fps, H.264 und AAC. 30 Einstellungen, 1.856 Einzelbilder.
- Lautheit −14,7 LUFS, Spitze −1,7 dBTP (wie Folge 3 bis 6).
- Whisper-Endkontrolle (`aussprache_endmix.py`): **14 von 14 Zeilen exakt**. Im ersten Mix hörte Whisper in p05
  „Schlag“ statt „Schlaf“: Das Edding-Quietschen lag auf dem „f“. Es sitzt jetzt hinter jedem Wort.
- Maskierungsprüfung: kein Geräusch näher als 10 dB an der Stimme (der Plattenkratzer vor „roter Mantel“ ist leiser
  und früher).
- Kontaktbogen alle 2 s geprüft: Untertitel lassen Gesichter, Wunschzettel und Bon frei (eigene Höhe in 01b, 04a,
  04b, 05b, 08a, 11b, 11c, 12a), Sprechblase des Weihnachtsmanns mit Spitze nach unten zu ihm, alles im sicheren
  Bereich y 288–1248.

## Ablauf (Befehle aus diesem Ordner)

`S` ist der Ordner mit den Werkzeugen aus `.claude/skills/unbekannte-nummer/scripts/setup.sh`.

```
python3 tex_folge7.py                                                     # NUR HEUTE!, Schild, Wunschzettel, Bon
REF=erzaehler_11 QWEN_DTYPE=bf16 $S/qw/bin/python stimmen.py klon $S/models/Qwen3-TTS-Base
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python stimmen.py messen
REF=erzaehler_11 QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python stimmen.py wahl
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python timeline.py
EGL_PLATFORM=surfaceless $S/bl/bin/python build_base.py schlange build/schlange.blend
EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py liste build build/test
EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py <ids> build build/frames   # zwei Prozesse
$S/vx/bin/python sound.py                                                 # build/mix_ohne_musik.wav
python3 assemble.py build/frames                                          # out/so_high_folge7_ohne_musik.mp4
HOCH=60 TEXT_Y=1070 python3 make_cover.py 45                              # out/titelbild.png
```

## Dateien, die sich gegenüber Folge 6 geändert haben

- `story.py`: 14 Zeilen (12 Erzähler, 2 Weihnachtsmann mit der Stimme des Kassierers), Schilder (288 STUNDEN,
  NEUE KONSOLE, GRATIS, KLOPF KLOPF, LIEFERZEIT: 12 TAGE), gelbe Wörter, Refrain dreimal.
- `tex_folge7.py`: Giebelschild „NUR HEUTE!“, Schild „WEIHNACHTSMANN“, drei Wunschzettel in Kinderschrift, Kiosk-Bon
  mit Edding-Wünschen.
- `set_strasse.py`: Set `schlange` (Weihnachtsmann-Hütte mit Vorhang, Thron, Geschenken, Kamera auf Stativ; Schlange
  mit Messingpfosten und roten Kordeln; Waffelbude und Karussell entfallen).
- `cast.py`, `build_base.py`: Weihnachtsmann (Kassierer im Kostüm), zweite Mutter, drei weitere Kinder.
- `anim.py`: Zwinkern (`zwinker`), Pose „fluestern“; `render_shot.py`: Zettel und Riesenlolli als Requisiten (auch frei
  im Raum, `seite="welt"`).
- `shots.py`: 30 Einstellungen; `timeline.py`: kurze Pausen auf den Pointen (61,9 s).
- `sound.py`: Marktgemurmel mit Kinderkichern, „Ho! Ho! Ho!“ dumpf hinter dem Vorhang, Schlittenschellen,
  Edding-Quietschen, Chor-„Aaah“, Plattenkratzer, Klopfen aufs Knie, Thron-Knarzen, Kamera-Auslöser.
- `assemble.py`: Blitz beim Schoß-Foto, warmes Licht in der Hütte, Sprechblase mit Spitze in der Mitte; der
  Handy-Bildschirm aus Folge 6 ist entfernt.
