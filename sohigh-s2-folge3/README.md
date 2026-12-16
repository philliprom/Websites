# SO HIGH · Staffel 2, Folge 3 („Das Casting“)

Dritte Folge der zweiten Staffel im bewährten Format: Ein Erzähler spricht dich direkt an („Du …“), jeder Satz hat
einen eigenen Schnitt, die Untertitel laufen Wort für Wort, der Refrain **„Du bist so fucking high.“** kommt viermal
(Anfang, im Spiegel, nach „Siebzehn Tage. Ohne Pause.“, Schluss) mit Ranzoom und gelbem HIGH. Wie in Folge 2 endet
sie mit einem **Aufruf zum Folgen**, gesprochen von einer Figur der Geschichte. Format und Stil sind von einem
TikTok-Vorbild inspiriert. Geschichte, Figuren, Bilder und Geräusche sind eigen. **Diese Folge gibt es nur ohne
Musik:** den Sound legt der Kanal in TikTok darunter.

**Inhalt:** Tag siebzehn ohne Schlaf. Heute hast du ein Casting, für die Hauptrolle, keine Erfahrung nötig. Im
Warteraum sitzen nur Leute wie du: graue Haut, rote Augen, alle humpeln. Endlich deine Leute. Die Maskenbildnerin
braucht für jeden zwei Stunden, bei dir: „Bei dir brauche ich nix.“ Natürliche Schönheit, sagt Mama auch immer. Der
Regisseur trägt Sonnenbrille, drinnen, im Dezember. „Zeig mir mal deinen Gang.“ Du gehst ganz normal, er fängt an zu
weinen: „Das kann man nicht lernen.“ „Du hast Hunger.“ Du starrst auf sein Brötchen, er versteckt sich hinter der
Kamera. „Ein Geräusch!“ Du gähnst, zwei Zombie-Komparsen rennen schreiend raus. „Wie lange hast du dafür geübt?“
Siebzehn Tage, ohne Pause. „Junge… du bist unser bester Zombie.“ Zombie? Du bist doch gar nicht geschminkt.
Drehbeginn morgen um fünf, kein Problem, du bist eh noch wach. Zum Schluss schaut der Regisseur in die Kamera: „Und
ihr? Folgt ihm. Jeder Zombie braucht eine Horde.“ Hinter ihm schlurfst du mit dem Drehplan vorbei, vier Zombies
folgen dir.

Keine Drogen, kein Alkohol: „high“ kommt nur vom Schlafmangel und den Energydrinks. Der Gamer bleibt ohne Namen (im
Drehplan steht „Zombie Nr. 1“).

## Rezept

- **Ohne Vorwissen verständlich:** keine Fortsetzung nötig. Refrain ab Sekunde 0, rote Augen ganz nah im Warteraum,
  Uhr-Schild „408 STUNDEN“, dann der Casting-Zettel.
- **Der Witz geht auf dich, die Zuschauer wissen es früher:** Plakat „DIE UNTOTEN“ im Warteraum, alle Komparsen grau
  und humpelnd, die Maskenbildnerin schminkt alle außer dir, auf dem Zettel steht klein „Rolle: Zombie Nr. 1“. Du
  merkst es bis zum Schluss nicht.
- **Pointe spät** („du bist unser bester Zombie“), zweite Pointe danach („Du bist doch gar nicht geschminkt.“), dritte
  beim Drehplan („Du bist eh noch wach.“).
- **Aufruf zum Folgen in der Geschichte:** Der Regisseur spricht ihn („Und ihr? Folgt ihm. Jeder Zombie braucht eine
  Horde.“), die Zombie-Horde läuft dir im Bild hinterher, dazu die gelbe „FOLGEN“-Pille mit wippendem Pfeil zum
  Profilbild in der rechten Knopfspalte. Die Beschreibung gibt den Grund zum Folgen („Folg für Tag 18“).
- **Länge über 60 s** (Creator Rewards), kurze Pausen auf den Pointen statt mehr Text.

## Ergebnis

ERGEBNIS_ZAHLEN

## Ablauf (Befehle aus diesem Ordner)

`S` ist der Ordner mit den Werkzeugen aus `.claude/skills/unbekannte-nummer/scripts/setup.sh`.

```
python3 tex_s2f3.py                                                       # Plakat, Zettel, Schilder, Klappe, Drehplan
REF=erzaehler_11 QWEN_DTYPE=bf16 $S/qw/bin/python stimmen.py klon $S/models/Qwen3-TTS-Base
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python stimmen.py messen
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python stimmen.py wahl
QA_WHISPER=$S/models/whisper-medium $S/vx/bin/python timeline.py
EGL_PLATFORM=surfaceless $S/bl/bin/python build_base.py casting build/casting.blend
EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py liste build build/test
EGL_PLATFORM=surfaceless $S/bl/bin/python render_shot.py <ids> build build/frames   # zwei Prozesse
$S/vx/bin/python sound.py                                                 # build/mix_ohne_musik.wav
python3 assemble.py build/frames                                          # out/so_high_s2_folge3_ohne_musik.mp4
python3 make_cover.py 138                                                 # out/titelbild.png
```

Prüfhilfen: `HAENDE=1` vor `render_shot.py … test` druckt Lage, Handfläche und Fingerrichtung jeder Hand, `ORTE=a,b`
die Weltlage aller Objekte mit diesen Namensanfängen. Damit liegen Casting-Zettel und Drehplan vor der Hand und zeigen
zur Kamera.

## Dateien, die sich gegenüber Staffel 2, Folge 2 geändert haben

- `story.py`: 19 Zeilen (12 Erzähler, 1 Maskenbildnerin, 6 Regisseur), Schilder (408 STUNDEN, 2 STUNDEN, GÄÄÄHN,
  5:00 UHR), gelbe Wörter, Refrain viermal. „brauche“ statt „brauch“ (jeder Take sagte „brauche“).
- `stimmen.py`: Maskenbildnerin als Klon der Radio-Stimme, Regisseur als Klon der Papa-Stimme. `asr.py`: „starrst“,
  „gähnst“, Zahlen 17 und 408.
- `tex_s2f3.py` (neu): Plakat „DIE UNTOTEN“, Casting-Zettel, Banner, Schilder CASTING-RAUM und MASKE, Regiestuhl,
  Filmklappe, Drehplan, X-Marke am Boden, Spiegel.
- `set_casting.py` (neu): Warteraum (Stuhlreihe, Uhr, Plakate, Neonlicht), Maske (Spiegel mit Glühbirnen,
  Schminkstühle), Studio (heller Hintergrund, Filmkamera auf Stativ, Regietisch, Scheinwerfer) und breiter Flur mit
  Türen hinter dem Studio.
- `cast.py`, `build_base.py`: Maskenbildnerin, Regisseur mit Sonnenbrille und Bart, vier Zombie-Komparsen; Set
  `casting`.
- `anim.py`: Armhaltungen „schlurfen“ und „zombie“.
- `render_shot.py`: Pinsel, Brötchen und Tränen als Requisiten, Farbstimmung `casting`.
- `shots.py`: 34 Einstellungen; neu `lippen()`: Maskenbildnerin und Regisseur bewegen beim Sprechen den Mund.
- `timeline.py`: Pausen nach „Schönheit.“, „normal.“, „Brötchen.“, „gähnst.“, „Pause.“, „Junge…“, „fünf.“ und „ihm.“.
  (Eine Pause zwischen „auf“ und „sein“ machte im Endmix „aufs Brötchen“ daraus.)
- `sound.py`: Raumton und Neonröhren, Gemurmel und Stöhnen im Warteraum, Pinselstriche, rasende Uhr bei „2 STUNDEN“,
  Glitzern im Spiegel, Glanz auf der Sonnenbrille, Schlurfen, Schluchzen und Schniefen, leere Dose, Boing, riesiges
  Gähnen, Schreie und Rennen im Flur, Plattenkratzer nach „bester Zombie“, FOLGEN-Pling, die schlurfende Horde und
  ihr Stöhnen am Schluss. Gähnen, Schreie, Kratzer und Pling sitzen in den echten Sprechpausen der Stimmspur.
- `assemble.py`: Spiegelrahmen mit Glühbirnen in der Maske, Maskenbildnerin rosa, Regisseur hellblau, kühles Neonlicht
  im Warteraum und warmes Studiolicht, GÄÄÄHN-Schild, FOLGEN-Pille mit Pfeil zum Profilbild in der Pause nach „Und ihr?“.
