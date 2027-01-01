"""Schnitt einer SO-HIGH-Kurzfolge: Farbstimmung, Wort-für-Wort-Untertitel (Schlüsselwörter gelb, kleine Wörter kleiner), Schilder,
Sprechblasen, Refrain-Effekt. Was nur eine Folge braucht, steht in schnitt.py der Folge (Name, Schilder, Blasen, Farbe, Zusatzbilder).

  FOLGE=<name> vx/bin/python assemble.py <frames-ordner> vorschau t1,t2,…    Standbilder nach <folge>/build/check_<t>.png
  FOLGE=<name> vx/bin/python assemble.py <frames-ordner> teil <i> <n>        Teil i von n (ab 0) nach <folge>/build/teil_<i>.mkv
  FOLGE=<name> vx/bin/python assemble.py <frames-ordner> fertig <n>          Teile aneinanderhängen, Ton dazu -> <folge>/out/
"""
import math
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw

from grafik import (BLASEN, BUILD, FPS, GELB, H, LINE, OUT, SHOTS, TL, TOTAL, W, WEISS, WORT_MAX, ease, frame_path, legen, norm, set_at, set_ende,
                    stern, text_bild, vignette)
import schnitt as F  # noqa: E402  (schnitt.py der Folge)

CAP_Y = getattr(F, "CAP_Y", 1180)            # Mitte der Untertitel (in der sicheren Zone, unter den Gesichtern: koepfe.py prüft das)
CAP_X_AB = getattr(F, "CAP_X_AB", {})        # {Einstellung: Mitte x}: hier steht in der Bildmitte ein Schild, das man lesen soll
CAP_Y_AB = getattr(F, "CAP_Y_AB", {})        # {Einstellung: (ab Zeit, Höhe)}: hier läge der Text sonst auf einem Gesicht
OHNE = getattr(F, "OHNE", set())             # {(Zeile, Wort)}: steht schon groß im Bild
ZIFFERN = getattr(F, "ZIFFERN", {})          # Zahlwort -> Ziffer: schneller zu lesen als das lange Wort
KLEIN = {"du", "so", "ist", "die", "der", "den", "am", "es", "er", "in", "im", "und", "da", "mit", "zu", "dir", "ein",
         "eine", "einen", "für", "das", "wie", "alle", "auf", "dein", "dich", "an", "was", "seit", "zum", "mal", "sind",
         "dann", "doch", "wenn", "sich", "als", "wär", "hat", "bist", "von", "um", "aus", "ihn", "haben", "also", "sie", "ihm", "auch"}


# ---------------------------------------------------------------- Wort-Untertitel
def anzeige(w):
    w = w.replace("…", "").strip()
    w = re.sub(r"[.,:;]+$", "", w)
    return w.upper()


WORTE = []      # dict(t0, t1, img, high)
for nr, l in enumerate(TL["lines"]):
    if l.get("sprechblase"):
        continue
    danach = TL["lines"][nr + 1] if nr + 1 < len(TL["lines"]) else None
    schluss = danach["start"] - 0.06 if danach and danach.get("sprechblase") else 1e9      # weg, sobald die Sprechblase kommt
    gelb = {norm(g) for g in l["gelb"]}
    ws, rk = l["words"], l.get("refrain")
    for i, (a, b, w) in enumerate(ws):
        if (l["id"], i) in OHNE:
            continue
        t0 = l["start"] + a
        t1 = l["start"] + (ws[i + 1][0] if i + 1 < len(ws) else b + 0.18)
        key = norm(w).replace("hai", "high")
        high = rk is not None and i == rk + 4
        if high:
            img = text_bild(anzeige(w), 176, GELB, stroke=13, maxb=WORT_MAX)
        elif key in ZIFFERN:
            img = text_bild(ZIFFERN[key], 176, GELB, stroke=13, maxb=WORT_MAX)
        elif key in gelb or key.strip("-") in gelb:
            img = text_bild(anzeige(w), 128, GELB, maxb=WORT_MAX)
        elif key in KLEIN:
            img = text_bild(anzeige(w), 92, WEISS, maxb=WORT_MAX)
        else:
            img = text_bild(anzeige(w), 118, WEISS, maxb=WORT_MAX)
        WORTE.append(dict(t0=t0 - 0.03, t1=min(t1, schluss), img=img, high=high))
WORTE.sort(key=lambda x: x["t0"])
for cur, nxt in zip(WORTE, WORTE[1:]):
    cur["t1"] = min(cur["t1"], nxt["t0"]) if nxt["t0"] - cur["t1"] < 0.4 else cur["t1"]

# ---------------------------------------------------------------- Schilder (schnitt.py: Text -> (Bild, dx, y-Mitte, Winkel))
SCHILDER = []
for e in [e for e in TL["events"] if e["kind"] == "schild"]:
    mach, dx, y, winkel = F.SCHILD_ART[e["text"]]
    bild = mach(e["text"]).rotate(winkel, resample=Image.BICUBIC, expand=True)
    dauer = min(1.35, max(0.35, set_ende(e["t"]) - 0.02 - e["t"]))       # jedes Schild endet am Schnitt
    SCHILDER.append(dict(t0=e["t"], t1=e["t"] + dauer, img=bild, cx=W / 2 + dx, cy=y))
REFRAINS = [e for e in TL["events"] if e["kind"] == "refrain"]


def zoom(t, shot):
    """Refrain: beim Wort „high“ kurz heranzoomen; fx „punch“: Stoß am Schnitt; Folge: eigene Stöße."""
    for e in REFRAINS:
        u = t - e["high"]
        if -0.02 <= u < 1.0:
            if u < 0.1:
                return 1.0 + 0.08 * ease(u / 0.1)
            return 1.08 - 0.04 * ease((u - 0.1) / 0.4) - 0.04 * ease((u - 0.6) / 0.4)
    if "punch" in (shot.get("fx") or []):
        return 1.0 + 0.10 * (1 - ease((t - shot["t0"]) / 0.22))
    for t0 in getattr(F, "STOESSE", ()):
        if t0 <= t < t0 + 0.3:
            return 1.0 + 0.10 * (1 - ease((t - t0) / 0.3))
    return 1.0


def funkeln(img, t, cap_y):
    """Kleine Sterne kreisen um das HIGH."""
    for e in REFRAINS:
        u = t - e["high"]
        if 0 <= u < 1.0:
            d = ImageDraw.Draw(img)
            al = int(255 * min(1.0, u / 0.12, (1.0 - u) / 0.25))
            for k in range(7):
                a = 2 * math.pi * k / 7 + u * 3.2
                rx, ry = 330 + 25 * math.sin(u * 7 + k), 150 + 18 * math.cos(u * 6 + k)
                s = 16 + 9 * math.sin(u * 12 + k * 1.7)
                stern(d, W / 2 + rx * math.cos(a), cap_y + ry * math.sin(a), s, (255, 236, 120, al) if k % 2 else (190, 255, 200, al))


# ---------------------------------------------------------------- Bild zusammensetzen
def farbe(frame, t, shot):
    """Bild auf 1080×1920 in der Farbstimmung des Schauplatzes, ohne Schrift."""
    a = np.asarray(frame.resize((W, H), Image.LANCZOS) if frame.size != (W, H) else frame, dtype=np.float32)
    return Image.fromarray(np.clip(F.grade(a, shot, t), 0, 255).astype(np.uint8))


def farbbild(fdir, nr):
    """Bild nr (ab 1) wie im Schnitt, ohne Schrift (für make_cover.py)."""
    t = (nr - 1) / FPS
    return farbe(Image.open(frame_path(fdir, nr)).convert("RGB"), t, set_at(t))


def compose(frame, t, fdir):
    shot = set_at(t)
    img = farbe(frame, t, shot).convert("RGBA")
    z = zoom(t, shot)
    if z > 1.0005:
        zw, zh = int(W * z), int(H * z)
        img = img.resize((zw, zh), Image.BILINEAR).crop(((zw - W) // 2, (zh - H) // 2, (zw - W) // 2 + W, (zh - H) // 2 + H))
    if hasattr(F, "darueber"):                # Zusatzbilder der Folge, unter Schildern und Untertiteln
        F.darueber(img, t, shot, fdir)
    for s in SCHILDER:
        if s["t0"] <= t <= s["t1"]:
            v = t - s["t0"]
            legen(img, s["img"], s["cx"], s["cy"], sc=1.0 + 0.3 * max(0.0, 1 - v / 0.1))
    ab, hoehe = CAP_Y_AB.get(shot["id"], (1e9, CAP_Y))
    cap_y = hoehe if t >= ab else CAP_Y
    for w in WORTE:
        if w["t0"] <= t < w["t1"]:
            v = t - w["t0"]
            sc = 1.0 + 0.22 * max(0.0, 1 - v / 0.08)
            rot = 0.0
            if w["high"]:
                sc *= 1.0 + 0.06 * math.sin(v * 14)
                rot = 5.0 * math.sin(v * 9)
            legen(img, w["img"], CAP_X_AB.get(shot["id"], W / 2), cap_y, sc=sc, rot=rot)
            break
    funkeln(img, t, cap_y)
    for b in BLASEN:
        if b["t0"] <= t <= b["t1"]:
            v = t - b["t0"]
            legen(img, b["img"], b["cx"], b["cy"], sc=0.6 + 0.4 * ease(v / 0.15), rot=b["rot"],
                  al=min(1.0, (b["t1"] - t) / 0.1) if b["t1"] < set_ende(b["t0"] + 0.08) - 0.06 else 1.0)
    return img.convert("RGB")


NF = int(round(TOTAL * FPS))


def teil(fdir, i, n):
    """Bilder dieses Teils zusammensetzen und verlustarm zwischenspeichern (parallel in n Prozessen)."""
    a, b = NF * i // n, NF * (i + 1) // n
    ziel = os.path.join(BUILD, f"teil_{i}.mkv")
    enc = subprocess.Popen(["ffmpeg", "-nostdin", "-y", "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt",
                            "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "pipe:0", "-c:v", "libx264", "-preset", "ultrafast",
                            "-qp", "8", "-pix_fmt", "yuv420p", "-threads", "2", ziel], stdin=subprocess.PIPE)
    last = None
    for f in range(a + 1, b + 1):
        p = frame_path(fdir, f)
        if os.path.exists(p):
            last = Image.open(p).convert("RGB")
        if last is None:
            raise SystemExit(f"Bild {f} fehlt")
        enc.stdin.write(compose(last, (f - 1) / FPS, fdir).tobytes())
        if (f - a) % 150 == 0:
            print(f"Teil {i}: {f - a}/{b - a}", flush=True)
    enc.stdin.close()
    if enc.wait():
        raise SystemExit("FEHLER beim Kodieren")
    print(f"Teil {i} fertig", flush=True)


def fertig(n):
    os.makedirs(OUT, exist_ok=True)
    liste = os.path.join(BUILD, "teile.txt")
    open(liste, "w").write("".join(f"file 'teil_{i}.mkv'\n" for i in range(n)))
    out = os.path.join(OUT, F.NAME)
    subprocess.run(["ffmpeg", "-nostdin", "-y", "-hide_banner", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", liste,
                    "-i", os.path.join(BUILD, "mix_ohne_musik.wav"), "-c:v", "libx264", "-preset", "medium", "-crf", "17",
                    "-pix_fmt", "yuv420p", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-shortest", "-movflags", "+faststart", out], check=True)
    print("fertig:", out)


if __name__ == "__main__":
    fdir, was = sys.argv[1], sys.argv[2]
    if was == "vorschau":
        for tt in [float(x) for x in sys.argv[3].split(",")]:
            f = min(NF, int(tt * FPS + 1e-6) + 1)
            p = frame_path(fdir, f)
            if os.path.exists(p):
                compose(Image.open(p).convert("RGB"), (f - 1) / FPS, fdir).save(os.path.join(BUILD, f"check_{tt:06.2f}.png"))
            else:
                print("fehlt:", p)
    elif was == "teil":
        teil(fdir, int(sys.argv[3]), int(sys.argv[4]))
    elif was == "fertig":
        fertig(int(sys.argv[3]))
