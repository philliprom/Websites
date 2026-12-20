# KI-Videoclips lokal und kostenlos: Test vom 20.12.

Die Frage war, ob wir Clips im Stil der KI-„Squishy-Dramen“ günstig selbst erzeugen können. Dafür lief ein freies
Videomodell hier im Container auf der CPU, ohne Grafikkarte, ohne Konto und ohne Kosten.

**Modell:** FastWan2.2-TI2V-5B (FastVideo-Team, Lizenz Apache 2.0, kommerziell nutzbar). Es ist eine schnelle Version
von Wan 2.2 5B und braucht nur 3 statt 50 Rechenschritte. Es kann Text-zu-Video und Bild-zu-Video.

**Test:** Eine eigene Figur, der Gamer aus SO HIGH mit einem glänzenden lila Wackelpudding-Kopf. Er gähnt, grinst und
tippt. Keine fremden Figuren.

## Ergebnis

| | kleiner Probelauf | richtiger Clip |
|---|---|---|
| Format | 480×832, 33 Bilder (1,4 s) | 704×1280, 121 Bilder (5 s, 24 fps) |
| Text verarbeiten | 12 s | 12 s |
| Videomodell, 3 Schritte | je ca. 30 s | 385 + 429 + ca. 430 s (≈ 21 min) |
| In Bilder umwandeln (VAE) | 216 s | 1.452 s (≈ 24 min) |
| **gesamt** | **ca. 5 min** | **ca. 45 min** |

- Die Bildqualität ist gut: glänzender 3D-Look, saubere Hände und Augen, und die Figur bleibt innerhalb des Clips
  gleich. An das Hochglanz-Niveau der Bezahlmodelle mit vielen Figuren und Kamerafahrten kommt es nicht heran.
- **Für ein tägliches Video ist es hier zu langsam.** 86 s brauchen rund 17 Clips, mit Fehlversuchen etwa 30. Das
  wären 20 Stunden Rechenzeit. Auf einer gemieteten Grafikkarte (z. B. RTX 4090) dauert derselbe Clip nur Sekunden
  bis wenige Minuten.
- Ton erzeugt das Modell nicht. Für unser Erzählerformat reicht das: Die Stimmen kommen weiter kostenlos aus Qwen3-TTS.
- Ein Clip zeigt immer nur eine Szene. Damit die Figur in allen Clips gleich aussieht, nimmt man ein festes Startbild
  (Bild-zu-Video, `gen … <startbild.png>`).

## Einrichtung (einmalig, ca. 25 GB)

```
S=<werkzeugordner aus setup.sh>   # mit qw/ (torch) und models/
HF_HUB_DISABLE_XET=1 $S/qw/bin/python -I -c "from huggingface_hub import snapshot_download as d; \
  d('FastVideo/FastWan2.2-TI2V-5B-FullAttn-Diffusers', local_dir='$S/models/fastwan22_5b', max_workers=4)"
$S/qw/bin/python -I -m pip install --target $S/vidlib --no-deps "diffusers==0.35.2" ftfy wcwidth
```

- **Xet ausschalten:** `HF_HUB_DISABLE_XET=1` ist nötig, sonst will der Download über einen Server, den das Netz hier
  nicht erlaubt.
- **diffusers 0.35.2:** Neuere Versionen brauchen ein neueres huggingface_hub als die Stimmen-Umgebung. Deshalb liegt
  diffusers in einem eigenen Ordner (`VIDLIB`).

## Ablauf

```
M=$S/models/fastwan22_5b; W=<arbeitsordner>
export VIDLIB=$S/vidlib
$S/qw/bin/python -I ki_clip.py text   $M $W "<englischer Prompt>"
$S/qw/bin/python -I ki_clip.py gen    $M $W 1280 704 121 <seed> [startbild.png]   # Höhe, Breite, Bilder
$S/qw/bin/python -I ki_clip.py decode $M $W $W/clip.mp4
python3 -I ki_demo.py $W/clip.mp4 <folgenordner> <zeilen-id> <start_s> <out.mp4> <tmp-ordner>
```

Mit `ki_demo.py` wird aus dem Clip ein 1080×1920-Video. Darunter liegt eine Erzählerzeile aus einer fertigen Folge,
dazu kommen Wort-Untertitel im SO-HIGH-Stil. Im Test war das p02 aus „In dieser Stadt“ ab 0,9 s.

**Jede Stufe läuft als eigener Prozess**, damit 15 GB Arbeitsspeicher reichen. Der Textencoder braucht 11 GB, das
Videomodell 10 GB, der VAE 1,4 GB.

## Stolperfallen

- **VAE mit Kacheln** (`enable_tiling`): In diffusers 0.35.2 bricht der Wan-2.2-VAE damit ab. Ungekachelt dekodiert
  er Latent-Bild für Latent-Bild, und das passt in den Speicher.
- **VAE in fp32:** auf dieser CPU sehr langsam (über 5 min für 9 Latent-Bilder). In bf16 mit `channels_last_3d`
  dauert ein Latent-Bild bei 480×832 etwa 19 s und bei 704×1280 etwa 47 s.
- **Prompt:** „marshmallow head“ ergab einen flauschigen Kopf. Mit „smooth, shiny, squishy jelly ball like a squishy
  toy“ wurde er glänzend.
- **Sampler:** wie FastVideo (DMD): Schritte 1000, 757, 522 mit sigma = t/1000. Nach jedem Schritt wird x0 mit
  frischem Rauschen auf den nächsten Schritt gebracht. Ohne CFG gibt es nur einen Durchlauf pro Schritt.
