"""Demo: KI-Clip im SO-HIGH-Format. Clip auf 1080x1920, Erzählerzeile p02 aus „In dieser Stadt“ darunter,
Wort-Untertitel im Stil von assemble.py (Nunito Black, weiß/gelb, großes gelbes HIGH).

  ki_demo.py <clip.mp4> <folgenordner> <zeilen-id> <start_s> <out.mp4> <arbeitsordner>
"""
import json
import os
import re
import subprocess
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

clip, folge, zid, start, out, arb = sys.argv[1], sys.argv[2], sys.argv[3], float(sys.argv[4]), sys.argv[5], sys.argv[6]
os.makedirs(arb, exist_ok=True)
FONT = os.path.join(folge, "assets", "fonts", "Nunito-Black.ttf")
GELB, WEISS, DUNKEL = (255, 210, 31), (255, 255, 255), (20, 16, 26)
CAP_Y, WORT_MAX = 1180, 840
KLEIN = {"du", "so", "ist", "die", "der", "den", "und", "in", "im", "zu", "das", "ein", "eine"}


def norm(w):
    return re.sub(r"[^\wäöüß-]", "", w.lower())


def text_bild(text, size, col, stroke=None, pad=30):
    d0 = ImageDraw.Draw(Image.new("RGBA", (10, 10)))
    while True:
        f = ImageFont.truetype(FONT, size)
        st = stroke if stroke is not None else max(6, size // 12)
        bb = d0.textbbox((0, 0), text, font=f, stroke_width=st)
        if bb[2] - bb[0] <= WORT_MAX or size <= 40:
            break
        size -= 4
    img = Image.new("RGBA", (bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(img).text((pad - bb[0], pad - bb[1]), text, font=f, fill=col, stroke_width=st, stroke_fill=DUNKEL)
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sh.putalpha(img.getchannel("A").filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * 0.55)))
    o = Image.new("RGBA", (img.width, img.height + 6), (0, 0, 0, 0))
    o.alpha_composite(sh, (0, 6))
    o.alpha_composite(img, (0, 0))
    return o


tl = json.load(open(os.path.join(folge, "timeline.json")))
z = next(l for l in tl["lines"] if l["id"] == zid)
gelb = {norm(g) for g in z["gelb"]}
ws = z["words"]
woerter = []
for i, (a, b, w) in enumerate(ws):
    t0 = start + a - 0.03
    t1 = start + (ws[i + 1][0] if i + 1 < len(ws) else b + 0.5)
    anz = re.sub(r"[.,:;]+$", "", w).upper()
    k = norm(w)
    if z.get("refrain") is not None and i == z["refrain"] + 4:
        img = text_bild(anz, 176, GELB, stroke=13)
    elif k in gelb:
        img = text_bild(anz, 128, GELB)
    elif k in KLEIN:
        img = text_bild(anz, 88, WEISS)
    else:
        img = text_bild(anz, 118, WEISS)
    p = os.path.join(arb, f"w{i:02d}.png")
    img.save(p)
    woerter.append((p, t0, t1, img.width, img.height))

ein = ["-i", clip, "-i", os.path.join(folge, "tts_cache", f"{zid}.wav")]
for p, *_ in woerter:
    ein += ["-i", p]
# 704x1280 -> Breite 1080, Höhe oben/unten auf 1920 beschnitten
fc = ["[0:v]scale=1080:-2:flags=lanczos,crop=1080:1920,setsar=1[v0]"]
for j, (p, t0, t1, w, h) in enumerate(woerter):
    x, y = (1080 - w) // 2, CAP_Y - h // 2
    fc.append(f"[v{j}][{j + 2}:v]overlay={x}:{y}:enable='between(t,{t0:.3f},{t1:.3f})'[v{j + 1}]")
ms = int(start * 1000)
dauer = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", clip],
                            capture_output=True, text=True, check=True).stdout)
fc.append(f"[1:a]adelay={ms}|{ms},apad=whole_dur={dauer:.3f},loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,"
          f"atrim=0:{dauer:.3f}[a]")
cmd = ["ffmpeg", "-nostdin", "-loglevel", "error", "-y"] + ein + [
    "-filter_complex", ";".join(fc), "-map", f"[v{len(woerter)}]", "-map", "[a]", "-t", f"{dauer:.3f}",
    "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", out]
subprocess.run(cmd, check=True)
print("fertig", out)
