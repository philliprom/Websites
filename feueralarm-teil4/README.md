# DER FEUERALARM · TEIL 4

Folge im Format „Unbekannte Nummer“ (Skill `unbekannte-nummer`). Fortsetzung von `feueralarm-teil3/`.
Die Zuschauer haben unter Teil 3 **MIT BEN** gewählt (Regel 8 brechen).

## Geschichte (27 s inkl. 4 s Endkarte)

1. **Catcher (0–3 s):** großer Text „Mein Vater ist tot.“ – ab 1,3 s rot „Aber er steht vor mir.“ Die Gestalt
   (Rücken zu uns, wie am Ende von Teil 3) dreht sich um: Papa, mit Bart, Kapuze. Erst ab 3 s klein „TEIL 4 · Ihr habt gewählt“.
2. „Papa…?“ – „Du… du lebst noch?!“ – Papa sieht Ben: „Noah. Ich hab gesagt: ALLEIN.“
3. Ben: „Noah… dein Vater ist tot. Das ist er nicht!“ – Papa: „Er gehört zu Sander. Komm mit mir. Schnell.“
4. **Regel 9** (unbekannte Nummer, gleiche Stimme): „Das ist NICHT dein Vater. LAUF.“ – Papas Handy liegt dabei
   unberührt in seiner Hand. Noah: „Wer… schreibt mir dann?“
5. Scheinwerfer: Das blaue Auto rollt durch die Einfahrt. Papa: „Komm jetzt, Noah! SCHNELL!“ – Ben: „Lauf! Lauf!“
6. Endkarte **WEM GLAUBST DU?** – PAPA (mit ihm gehen) / REGEL 9 (mit Ben weglaufen).

## Warum der Catcher

Teil 2 und 3 blieben bei ca. 1.000 Aufrufen stehen (Teil 1: 11.900), obwohl Likes, Kommentare und Speichern gut waren.
Die Fortsetzungen erreichen also kaum neue Zuschauer. Deshalb beginnt Teil 4 mit einem Satz, der ohne Vorwissen funktioniert,
und löst den Cliffhanger von Teil 3 sofort auf (Gesicht nach ~1 s). `assemble.py`: `CATCHER` aus `story.py`, 88 px,
eine Zeile je Aussage, kurzer „Pop“ beim Einblenden.

## Neu gegenüber Teil 3

| Datei | Neu |
|---|---|
| `story.py` | `CATCHER` (Text der ersten Sekunden) |
| `assemble.py` | Catcher-Overlay, Endkarte mit Handy-Symbol (Regel 9), Hinweis „Ihr habt gewählt“ erst ab 3 s |
| `set_hof.py`, `build_base.py` | Einfahrt im Zaun, blaues Auto im Set `turnhalle` |
| `render_shot.py` | `c.auto_bahn` (Auto rollt herein und bremst) |
| `cast.py` | Papa (Gestalt) mit Bart, damit er erwachsen wirkt |

Stimmen: „Papa…?“ aus Teil 1 übernommen, 8 Zeilen geklont. Umformuliert: „Noah! JETZT!“ → „Komm jetzt, Noah! SCHNELL!“
(Name allein im Schrei wurde zu „Nur“), „Du lebst?!“ → „Du lebst noch?!“ (wurde im Mix als „liebst“ gehört).

## Prüfung (fertiges Video)

- 1080×1920, 27,1 s, −15,0 LUFS, Spitze −2,4 dBTP
- Aussprache im Endmix: 9 von 9 Zeilen exakt
- Stimme überall ≥ 12 dB über Hintergrund (knappste Zeile 14,9 dB)

## Ausgabe

- `out/feueralarm_teil4_tiktok.mp4` (nicht im Repo), `out/titelbild.png`
- `out/beschreibung.txt`, `out/kommentar.txt`
