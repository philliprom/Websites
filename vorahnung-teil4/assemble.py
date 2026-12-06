"""Schnitt DIE VORAHNUNG · Teil 4 · FINALE: Farbstimmung (Vision kühler), Lichtschein von Funken und Blinklichtern
(glanz.py), Untertitel (weiß, Schlüsselwörter rot), Catcher, Hinweis „FINALE · Ihr habt gewählt: …“, Regel-Banner
(Regel 12 von der unbekannten Nummer, Regel 13 von FINN (ICH), Regel 1 an FINN (ICH) mit „Zugestellt 07:42“),
weißer Blitz am Ende der Vision, ENDE-Karte, Ton.
Ergebnis: out/vorahnung_teil4_<Zweig>_tiktok.mp4

  python3 assemble.py <frames-ordner> [vorschau]   (vorschau: nur Standbilder an Prüfzeiten nach build/check_*.png)
"""
import json
import math
import os
import re
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, "build")
OUT = os.path.join(HERE, "out")
FONT = os.path.join(HERE, "assets", "fonts", "Nunito-Black.ttf")
W, H, FPS = 1080, 1920, 30
TL = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
SHOTS = json.load(open(os.path.join(BUILD, "shots.json"), encoding="utf-8"))
TOTAL = TL["total"]
ENDK = [e["t"] for e in TL["events"] if e["kind"] == "endkarte"][0]
TIMES = {1: "07:42", 2: "08:05", 3: "08:05", 4: "08:06", 5: "08:07", 6: "08:20", 7: "08:21", 8: "08:22", 9: "08:22",
         10: "08:23", 11: "08:23", 12: "08:24", 13: "08:25"}
YELLOW = (255, 204, 0)
_LN0 = {l["id"]: l for l in TL["lines"]}
RED = (255, 59, 48)

sys.path.insert(0, HERE)
from story import CATCHER, ENDKARTE, INTRO, TITLE, PART, ZWEIG, UHR  # noqa: E402
import glanz as GL  # noqa: E402
EV = {e["kind"]: e["t"] for e in TL["events"]}
T_AUFPRALL = EV.get("weiss_v", EV.get("aufprall_v", -1.0))   # Teil 3: Vision bis zum Weiß
GLANZ = {}


def font(sz):
    return ImageFont.truetype(FONT, sz)


# ---------------------------------------------------------------- Untertitel
def chunks(line):
    """Zeile in Sätze teilen; Zeit nach Zeichenzahl verteilen."""
    text = line["sub"]
    parts = [p.strip() for p in re.split(r"(?<=[.!?…:])\s+", text) if p.strip()]
    merged = []
    for p in parts:  # kurze Stücke und klein beginnende Satzreste an das vorige hängen
        if merged and ((len(p) < 8 and not p.endswith("?")) or p[0].islower() or merged[-1].endswith("…")):
            merged[-1] += " " + p
        else:
            merged.append(p)
    total = sum(len(p) for p in merged)
    words = line.get("words") or []
    nwords = [len(p.split()) for p in merged]
    if words and len(words) >= sum(nwords) - 1:
        out, k = [], 0
        for p, nw in zip(merged, nwords):
            seg = words[k:k + nw] or words[-1:]
            out.append((line["start"] + seg[0][0], line["start"] + seg[-1][1], p))
            k += nw
        return out
    t = line["start"]
    out = []
    for p in merged:
        d = line["dur"] * len(p) / total
        out.append((t, t + d, p))
        t += d
    return out


def render_sub(text, red_words, size=54, maxw=860):
    f = font(size)
    words = text.split()
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    lines, cur = [], []
    for w in words:
        test = " ".join(cur + [w])
        if tmp.textlength(test, font=f) > maxw and cur:
            lines.append(cur)
            cur = [w]
        else:
            cur.append(w)
    if cur:
        lines.append(cur)
    lh = int(size * 1.18)
    img = Image.new("RGBA", (maxw + 80, lh * len(lines) + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    reds = set()
    for rw in red_words:
        for x in rw.split():
            reds.add(re.sub(r"[^\wÄÖÜäöüß]", "", x).lower())
    for k, ln in enumerate(lines):
        lw = tmp.textlength(" ".join(ln), font=f)
        x = (img.width - lw) / 2
        y = 20 + k * lh
        for w in ln:
            key = re.sub(r"[^\wÄÖÜäöüß]", "", w).lower()
            col = RED if key in reds else (255, 255, 255)
            d.text((x, y), w, font=f, fill=col, stroke_width=7, stroke_fill=(10, 10, 12))
            x += tmp.textlength(w + " ", font=f)
    shadow = Image.new("RGBA", img.size, (0, 0, 0, 0))
    shadow.putalpha(img.getchannel("A").filter(ImageFilter.GaussianBlur(6)).point(lambda v: int(v * 0.5)))
    base = Image.new("RGBA", img.size, (0, 0, 0, 0))
    base.alpha_composite(shadow, (0, 4))
    base.alpha_composite(img)
    return base


SUBS = []
for l in TL["lines"]:
    if l["kind"] in ("regel", "catcher"):   # Catcher-Sätze stehen schon groß im Bild
        continue
    for a, b, txt in chunks(l):
        SUBS.append(dict(t0=a - 0.05, t1=b + 0.12, img=render_sub(txt, l.get("rot", []))))
SUBS.sort(key=lambda s_: s_["t0"])
for _cur, _nxt in zip(SUBS, SUBS[1:]):   # nahtlos: kein Blinken zwischen Sätzen, kein verspäteter Wechsel bei Überlappung
    if _nxt["t0"] - _cur["t1"] < 0.35:
        _cur["t1"] = _nxt["t0"] - 1e-3


# ---------------------------------------------------------------- Regel-Banner
def wrap(d, text, f, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


ICH_BLAU = (52, 120, 246)        # wie in phone.py: Finns eigene Nummer (FINN (ICH))


def render_banner(n, text, absender="UNBEKANNTE NUMMER", zeit=None, avatar=None, fuss=None):
    """Regel-Banner. avatar: None = graues „?“, sonst (Buchstabe, Farbe). fuss: Zusatzzeile [(text, farbe), …]."""
    bw = 860
    f_h, f_r, f_t = font(30), font(64), font(46)
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    lines = wrap(tmp, text, f_t, bw - 80)
    bh = 60 + 78 + 58 * len(lines) + 34 + (70 if fuss else 0)
    img = Image.new("RGBA", (bw + 40, bh + 40), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((20, 26, 20 + bw, 26 + bh), 34, fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    img.alpha_composite(sh)
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((20, 20, 20 + bw, 20 + bh), 34, fill=(18, 18, 22, 238), outline=YELLOW, width=5)
    # Kopfzeile: Symbol, Absender, Uhrzeit
    if avatar is None:
        d.rounded_rectangle((50, 44, 92, 86), 10, fill=(90, 90, 100))
        d.text((62, 44), "?", font=font(34), fill=(255, 255, 255))
    else:
        d.ellipse((50, 44, 92, 86), fill=avatar[1])
        fa = font(30)
        d.text((71 - d.textlength(avatar[0], font=fa) / 2, 46), avatar[0], font=fa, fill=(255, 255, 255))
    d.text((108, 50), absender, font=f_h, fill=(185, 185, 195) if avatar is None else (225, 232, 255))
    zeit = TIMES[n] if zeit is None else zeit
    tw = d.textlength(zeit, font=f_h)
    d.text((20 + bw - 34 - tw, 50), zeit, font=f_h, fill=(185, 185, 195))
    d.text((50, 100), f"REGEL {n}", font=f_r, fill=YELLOW)
    for k, ln in enumerate(lines):
        y = 100 + 82 + 58 * k
        x = 50
        for w in ln.split():  # Großgeschriebenes (NICHT, DICH) gelb hervorheben
            col = YELLOW if (len(w) > 2 and re.sub(r"[^A-ZÄÖÜ]", "", w) == re.sub(r"[^\wÄÖÜäöüß]", "", w)) else (
                245, 245, 245)
            d.text((x, y), w, font=f_t, fill=col)
            x += d.textlength(w + " ", font=f_t)
    if fuss:   # Teil 4: „Zugestellt · 07:42“ unter der gesendeten Regel 1
        y = 100 + 82 + 58 * len(lines) + 10
        d.line((50, y - 6, 20 + bw - 30, y - 6), fill=(70, 70, 80), width=2)
        x = 50
        for txt, col in fuss:
            d.text((x, y + 4), txt, font=f_t, fill=col)
            x += d.textlength(txt, font=f_t)
    return img


BANNERS = []
_regeln = [l for l in TL["lines"] if l["kind"] == "regel"]
for l in _regeln:
    zweite = l["id"].endswith("b") and any(m["n"] == l["n"] and m["id"] != l["id"] for m in _regeln)
    buzz = [e["t"] for e in TL["events"] if e["kind"] == "buzz" and e.get("regel") == l["n"]
            and bool(e.get("zweite")) == zweite]
    gleiche = [m for m in _regeln if m["n"] == l["n"]]
    if len(gleiche) > 1:   # Teil 5: zwei Nachrichten „Regel 17“ – beide stehen, bis die zweite vorgelesen ist
        t1 = max(m["end"] for m in gleiche) + 0.7
    else:
        t1 = l["end"] + 0.7
    art = dict()
    if l["who"] == "ich":          # Teil 4 A: Regel 12 kommt gesprochen, im Anruf der unbekannten Nummer
        t0 = l["start"] - 0.1
        art = dict(absender="UNBEKANNTE NUMMER · ANRUF", zeit=UHR["r12"])
    elif l["n"] == 13 and "rutsch" in EV:   # Teil 4: Regel 13 kommt von Finns eigener Nummer
        t0 = buzz[0] + 0.3
        t1 = l["end"]                        # ausgeblendet (0,25 s) genau beim Schnitt auf Laras Gesicht
        art = dict(absender="FINN (ICH)", avatar=("F", ICH_BLAU), zeit=UHR["r13"])
    elif l["n"] == 1 and "zugestellt" in EV:   # Teil 4: Finn schickt Regel 1 an sich selbst
        t0 = EV["tippen"] + 0.35
        t1 = ENDK - 0.05
        art = dict(absender="AN: FINN (ICH)", avatar=("F", ICH_BLAU), zeit=UHR["r13"])
    else:
        t0 = buzz[0] + 0.3
    b_ = dict(t0=t0, t1=t1, img=render_banner(l["n"], l["sub"], **art), zweite=zweite)
    if l["n"] == 1 and "zugestellt" in EV:   # ab „Zugestellt“: Fußzeile mit der roten Uhrzeit
        b_["img2"] = render_banner(l["n"], l["sub"], **art, fuss=[("Zugestellt · ", (200, 200, 210)), (UHR["r1"], RED)])
        b_["t2"] = EV["zugestellt"]
    BANNERS.append(b_)
for b in BANNERS:   # die zweite Nachricht schiebt sich unter die erste
    b["y"] = 290
    if b["zweite"]:
        erste = [x for x in BANNERS if not x["zweite"] and x["t0"] < b["t0"] <= x["t1"]]
        b["y"] = 290 + (erste[-1]["img"].height - 30 if erste else 0)


# ---------------------------------------------------------------- Entscheidungskarte
def icon_auto(sz, col):
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = sz / 100
    d.rounded_rectangle((8 * s, 42 * s, 92 * s, 72 * s), int(10 * s), fill=col)
    d.polygon([(24 * s, 44 * s), (34 * s, 24 * s), (68 * s, 24 * s), (80 * s, 44 * s)], fill=col)
    d.polygon([(38 * s, 42 * s), (42 * s, 30 * s), (52 * s, 30 * s), (52 * s, 42 * s)], fill=(200, 230, 255))
    d.polygon([(56 * s, 42 * s), (56 * s, 30 * s), (65 * s, 30 * s), (72 * s, 42 * s)], fill=(200, 230, 255))
    for cx in (28, 72):
        d.ellipse(((cx - 11) * s, 62 * s, (cx + 11) * s, 84 * s), fill=(25, 25, 30))
        d.ellipse(((cx - 5) * s, 68 * s, (cx + 5) * s, 78 * s), fill=(170, 170, 180))
    return im


def icon_muetze(sz, col):
    """Hausmeister-Mütze mit Schlüssel."""
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = sz / 100
    d.pieslice((14 * s, 14 * s, 86 * s, 86 * s), 180, 360, fill=col)
    d.rounded_rectangle((12 * s, 46 * s, 96 * s, 58 * s), int(5 * s), fill=col)
    d.ellipse((28 * s, 66 * s, 46 * s, 84 * s), outline=(255, 255, 255), width=int(5 * s))
    d.rectangle((44 * s, 72 * s, 80 * s, 78 * s), fill=(255, 255, 255))
    d.rectangle((70 * s, 78 * s, 75 * s, 86 * s), fill=(255, 255, 255))
    return im


def icon_nicht_pohl(sz, col):
    """Hausmeister-Mütze, durchgestrichen (NICHT zu Pohl)."""
    im = icon_muetze(sz, col)
    d = ImageDraw.Draw(im)
    s = sz / 100
    d.line([(10 * s, 90 * s), (90 * s, 10 * s)], fill=(255, 255, 255, 255), width=int(10 * s))
    return im


def icon_tuer_auf(sz, col):
    """Offene Tür (Stromausfall: TÜR AUFMACHEN)."""
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = sz / 100
    d.rectangle((22 * s, 8 * s, 78 * s, 94 * s), outline=col, width=int(7 * s))          # Rahmen
    d.polygon([(26 * s, 12 * s), (58 * s, 20 * s), (58 * s, 98 * s), (26 * s, 90 * s)], fill=col)   # Blatt schräg auf
    d.ellipse((48 * s, 52 * s, 55 * s, 59 * s), fill=(255, 255, 255, 255))                # Klinke
    return im


def icon_person(sz, col, n=1):
    """Eine oder zwei Personen (allein / mit Ben)."""
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = sz / 100
    xs = (50,) if n == 1 else (34, 66)
    for k, x in enumerate(xs):
        c = col if k == 0 else (255, 255, 255, 255)
        d.ellipse(((x - 11) * s, 14 * s, (x + 11) * s, 36 * s), fill=c)
        d.rounded_rectangle(((x - 17) * s, 40 * s, (x + 17) * s, 74 * s), int(10 * s), fill=c)
        d.rectangle(((x - 12) * s, 70 * s, (x - 3) * s, 92 * s), fill=c)
        d.rectangle(((x + 3) * s, 70 * s, (x + 12) * s, 92 * s), fill=c)
    return im


def icon_allein(sz, col):
    return icon_person(sz, col, 1)


def icon_mit_ben(sz, col):
    return icon_person(sz, col, 2)


def icon_handy(sz, col):
    """Handy mit Nachricht (Regel 9)."""
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = sz / 100
    d.rounded_rectangle((28 * s, 6 * s, 72 * s, 94 * s), int(10 * s), fill=col)
    d.rounded_rectangle((33 * s, 16 * s, 67 * s, 82 * s), int(4 * s), fill=(20, 20, 24, 255))
    f = font(int(44 * s))
    d.text((50 * s - d.textlength("9", font=f) / 2, 22 * s), "9", font=f, fill=(255, 204, 0, 255))
    return im


def icon_schloss(sz, col):
    """Vorhängeschloss (Handy behalten)."""
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = sz / 100
    d.arc((30 * s, 10 * s, 70 * s, 58 * s), 180, 360, fill=col, width=int(9 * s))
    d.line([(30 * s, 34 * s), (30 * s, 46 * s)], fill=col, width=int(9 * s))
    d.line([(70 * s, 34 * s), (70 * s, 46 * s)], fill=col, width=int(9 * s))
    d.rounded_rectangle((20 * s, 44 * s, 80 * s, 92 * s), int(8 * s), fill=col)
    d.ellipse((44 * s, 58 * s, 56 * s, 70 * s), fill=(20, 20, 24, 255))
    d.rectangle((47 * s, 66 * s, 53 * s, 80 * s), fill=(20, 20, 24, 255))
    return im


def icon_fenster(sz, col):
    """Autofenster mit Pfeil nach draußen."""
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = sz / 100
    d.polygon([(10 * s, 78 * s), (10 * s, 40 * s), (30 * s, 18 * s), (88 * s, 18 * s), (88 * s, 78 * s)], fill=col)
    d.polygon([(18 * s, 70 * s), (18 * s, 43 * s), (34 * s, 26 * s), (80 * s, 26 * s), (80 * s, 70 * s)],
              fill=(200, 230, 255, 255))
    # Scheibe halb unten (Fenster geht auf)
    d.rectangle((18 * s, 52 * s, 80 * s, 70 * s), fill=col)
    d.line([(40 * s, 60 * s), (72 * s, 34 * s)], fill=(255, 255, 255), width=int(8 * s))
    d.polygon([(76 * s, 28 * s), (58 * s, 30 * s), (72 * s, 46 * s)], fill=(255, 255, 255))
    return im


def icon_sitz(sz, col):
    """Autositz von der Seite (sitzen bleiben)."""
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = sz / 100
    d.rounded_rectangle((30 * s, 8 * s, 50 * s, 22 * s), int(5 * s), fill=col)                     # Kopfstütze
    d.polygon([(26 * s, 26 * s), (46 * s, 26 * s), (40 * s, 70 * s), (20 * s, 70 * s)], fill=col)   # Lehne
    d.rounded_rectangle((20 * s, 62 * s, 80 * s, 76 * s), int(6 * s), fill=col)                    # Sitzfläche
    d.rectangle((44 * s, 76 * s, 52 * s, 90 * s), fill=col)
    d.rectangle((30 * s, 88 * s, 66 * s, 93 * s), fill=col)
    return im


def icon_rennen(sz, col):
    """Rennende Figur (zu Lara rennen)."""
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = sz / 100
    w = int(11 * s)
    d.ellipse((54 * s, 6 * s, 74 * s, 26 * s), fill=col)                                   # Kopf
    d.line([(60 * s, 30 * s), (46 * s, 58 * s)], fill=col, width=int(14 * s))              # Rumpf, vorgebeugt
    d.line([(58 * s, 36 * s), (78 * s, 46 * s), (88 * s, 36 * s)], fill=col, width=w, joint="curve")   # Arm vorn
    d.line([(56 * s, 36 * s), (36 * s, 40 * s), (26 * s, 52 * s)], fill=col, width=w, joint="curve")   # Arm hinten
    d.line([(46 * s, 58 * s), (64 * s, 74 * s), (60 * s, 94 * s)], fill=col, width=w, joint="curve")   # Bein vorn
    d.line([(46 * s, 58 * s), (30 * s, 76 * s), (12 * s, 78 * s)], fill=col, width=w, joint="curve")   # Bein hinten
    for k in range(3):                                                                     # Tempo-Striche
        d.line([(4 * s, (40 + 10 * k) * s), (16 * s, (40 + 10 * k) * s)], fill=col, width=int(4 * s))
    return im


def icon_schranke(sz, col):
    """Geschlossene Schranke (stehen bleiben)."""
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = sz / 100
    d.rectangle((8 * s, 30 * s, 20 * s, 92 * s), fill=col)                                 # Pfosten
    d.rectangle((2 * s, 86 * s, 26 * s, 94 * s), fill=col)
    for k in range(5):                                                                     # Baum rot-weiß
        x0 = 20 + k * 15.5
        d.rectangle((x0 * s, 42 * s, (x0 + 15.5) * s, 54 * s), fill=col if k % 2 == 0 else (255, 255, 255, 255))
    d.ellipse((50 * s, 30 * s, 60 * s, 40 * s), fill=(255, 59, 48, 255))                  # Lampe
    d.ellipse((6 * s, 12 * s, 22 * s, 28 * s), fill=(255, 59, 48, 255))                   # Blinklicht
    return im


def icon_liste(sz, col):
    """Handy mit Liste (LISTE ZEIGEN)."""
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = sz / 100
    d.rounded_rectangle((26 * s, 4 * s, 74 * s, 96 * s), int(10 * s), fill=col)
    d.rounded_rectangle((32 * s, 14 * s, 68 * s, 84 * s), int(4 * s), fill=(20, 20, 24, 255))
    for k in range(4):
        y = (22 + 15 * k) * s
        d.text((36 * s, y - 4 * s), str(k + 1), font=font(int(11 * s)), fill=(255, 204, 0, 255))
        d.line([(46 * s, y + 3 * s), (63 * s, y + 3 * s)], fill=(235, 235, 240, 255), width=max(1, int(4 * s)))
    return im


def icon_hoerer(sz, col, ab=False):
    """Telefonhörer im runden Knopf (Teil 3: RANGEHEN grün und schräg, WEGDRÜCKEN rot und waagrecht aufgelegt)."""
    s = 4
    S_ = sz * s
    img = Image.new("RGBA", (S_, S_), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.ellipse((S_ * 0.04, S_ * 0.04, S_ * 0.96, S_ * 0.96), fill=col)
    h = Image.new("RGBA", (S_, S_), (0, 0, 0, 0))
    dh = ImageDraw.Draw(h)
    w = (255, 255, 255, 255)
    cx, cy, R = S_ * 0.5, S_ * 0.36, S_ * 0.27          # Griff: Bogen nach unten, Muscheln an den Enden
    dh.arc((cx - R, cy - R, cx + R, cy + R), start=10, end=170, fill=w, width=int(S_ * 0.1))
    for ang in (10, 170):
        x, y = cx + R * math.cos(math.radians(ang)), cy + R * math.sin(math.radians(ang))
        r = S_ * 0.085
        dh.rounded_rectangle((x - r * 1.15, y - r * 1.5, x + r * 1.15, y + r * 0.35), int(r * 0.6), fill=w)
    h = h.rotate(180 if ab else 40, resample=Image.BICUBIC, center=(S_ / 2, S_ / 2))
    img.alpha_composite(h, (0, int(S_ * (0.06 if ab else -0.02))))
    return img.resize((sz, sz), Image.LANCZOS)


def icon_annehmen(sz, col):
    return icon_hoerer(sz, col, ab=False)


def icon_ablehnen(sz, col):
    return icon_hoerer(sz, col, ab=True)


def endcard_ende():
    """Teil 4 (FINALE): großes ENDE, Dank, Frage an die Kommentare (gelbe Pille), Serientitel; alles in der sicheren
    Zone (y 288–1248)."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    t = ENDKARTE["titel"]
    f = font(230)
    tw = d.textlength(t, font=f)
    d.text(((W - tw) / 2, 360), t, font=f, fill=(255, 255, 255), stroke_width=14, stroke_fill=(8, 8, 10))
    d.rounded_rectangle((W / 2 - 170, 672, W / 2 + 170, 684), 6, fill=RED + (255,))
    ft = font(50)
    zeilen = wrap(d, ENDKARTE["text"], ft, 900)
    for k, ln in enumerate(zeilen):
        d.text(((W - d.textlength(ln, font=ft)) / 2, 720 + k * 64), ln, font=ft, fill=(255, 255, 255), stroke_width=6,
               stroke_fill=(8, 8, 10))
    y = 720 + 64 * len(zeilen) + 46
    p_ = ENDKARTE["pille"]
    fp = font(52)
    wp = d.textlength(p_, font=fp)
    d.rounded_rectangle(((W - wp) / 2 - 40, y, (W + wp) / 2 + 40, y + 92), 46, fill=YELLOW + (255,))
    d.text(((W - wp) / 2, y + 12), p_, font=fp, fill=(20, 20, 20))
    fu = ENDKARTE["fuss"]
    ff = font(32)
    d.text(((W - d.textlength(fu, font=ff)) / 2, y + 128), fu, font=ff, fill=(220, 220, 228), stroke_width=4,
           stroke_fill=(8, 8, 10))
    return img


def endcard():
    if ENDKARTE.get("typ") == "ende":      # Teil 4: Finale – ENDE statt Abstimmung
        return endcard_ende()
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x0, x1 = 120, 960
    # Frage
    d.rounded_rectangle((x0, 330, x1, 450), 26, fill=(22, 40, 92, 245))
    q = ENDKARTE["frage"]
    f = font(76)
    d.text(((W - d.textlength(q, font=f)) / 2, 340), q, font=f, fill=(255, 255, 255))
    # zwei Kacheln
    if ENDKARTE["a"][0] == "RANGEHEN":   # Teil 3: Anruf der unbekannten Nummer
        tiles = [(ENDKARTE["a"], (52, 199, 89), icon_annehmen), (ENDKARTE["b"], (255, 59, 48), icon_ablehnen)]
    else:
        tiles = [(ENDKARTE["a"], (36, 122, 220), icon_rennen), (ENDKARTE["b"], (214, 64, 52), icon_schranke)]
    tw = (x1 - x0 - 30) // 2
    for k, ((title, sub), col, ic) in enumerate(tiles):
        tx = x0 + k * (tw + 30)
        d.rounded_rectangle((tx, 480, tx + tw, 900), 30, fill=(16, 16, 20, 238), outline=col + (255,), width=6)
        img.alpha_composite(ic(220, col + (255,)), (tx + (tw - 220) // 2, 510))
        ft = font(50 if len(title) < 12 else 40)
        words = title.split()
        lines = [title] if d.textlength(title, font=ft) < tw - 30 else [" ".join(words[:-1]), words[-1]]
        for j, ln in enumerate(lines):
            d.text((tx + (tw - d.textlength(ln, font=ft)) / 2, 745 + j * 52 - (26 if len(lines) > 1 else 0)), ln,
                   font=ft, fill=(255, 255, 255))
        fs = font(30)
        d.text((tx + (tw - d.textlength(sub, font=fs)) / 2, 845), sub, font=fs, fill=(200, 200, 210))
    # Teil 2 entscheidet ihr
    t2 = ENDKARTE["teil2"]
    f2 = font(54)
    w2 = d.textlength(t2, font=f2)
    d.rounded_rectangle(((W - w2) / 2 - 40, 940, (W + w2) / 2 + 40, 1030), 45, fill=YELLOW + (255,))
    d.text(((W - w2) / 2, 950), t2, font=f2, fill=(20, 20, 20))
    cta = ENDKARTE.get("cta")      # Aufforderung zum Kommentieren (Kommentare bringen Reichweite)
    if cta:
        fc = font(44)
        d.text(((W - d.textlength(cta, font=fc)) / 2, 1050), cta, font=fc, fill=(255, 255, 255), stroke_width=5,
               stroke_fill=(10, 10, 12))
    ttl = f"{TITLE} · {PART}"
    ft = font(30)
    d.text(((W - d.textlength(ttl, font=ft)) / 2, 1125 if cta else 1065), ttl, font=ft, fill=(210, 210, 220))
    return img


ENDCARD = endcard()


def intro_pill():
    """„TEIL 2 · Ihr habt gewählt: AUTO“ als Pille unter dem Regel-Banner (erste Sekunden)."""
    teil, rest = [x.strip() for x in INTRO.split("·", 1)]
    f1, f2 = font(36), font(36)
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    w1, w2 = tmp.textlength(teil, font=f1), tmp.textlength(rest, font=f2)
    ic = 58
    pw = int(w1 + w2 + ic + 34 + 3 * 26 + 30)
    img = Image.new("RGBA", (pw + 30, 130), (0, 0, 0, 0))
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((15, 22, 15 + pw, 112), 45, fill=(0, 0, 0, 140))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((15, 15, 15 + pw, 105), 45, fill=(16, 16, 20, 240), outline=(36, 122, 220), width=5)
    x = 15 + 26
    d.rounded_rectangle((x, 30, x + w1 + 34, 90), 30, fill=YELLOW)
    d.text((x + 17, 33), teil, font=f1, fill=(20, 20, 20))
    x += w1 + 34 + 26
    d.text((x, 33), rest, font=f2, fill=(255, 255, 255))
    x += w2 + 18
    if "anruf" in EV and "rutsch" in EV:   # Teil 4: RANGEHEN / WEGDRÜCKEN
        ic_fn, ic_col = (icon_annehmen, (52, 199, 89, 255)) if ZWEIG == "A" else (icon_ablehnen, (255, 59, 48, 255))
        img.alpha_composite(ic_fn(ic, ic_col), (int(x), 22))
    else:
        img.alpha_composite(icon_liste(ic, (36, 122, 220, 255)), (int(x), 22))
    return img


INTRO_IMG = intro_pill() if INTRO else None


def _badge():
    f = font(40)
    t = f"{TITLE} · {PART}"
    tw = ImageDraw.Draw(Image.new("RGB", (10, 10))).textlength(t, font=f)
    img = Image.new("RGBA", (int(tw) + 60, 70), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((0, 0, img.width - 1, 69), 22, fill=(214, 40, 40, 235))
    d.text((30, 10), t, font=f, fill=(255, 255, 255))
    return img


BADGE = _badge()
_CD = {}


def countdown_img(rest):
    """„ABFAHRT IN 0:SS“ – Ziffern rot, sobald es knapp wird."""
    if rest not in _CD:
        img = Image.new("RGBA", (560, 96), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((0, 0, 559, 95), 26, fill=(15, 15, 18, 215))
        f1, f2 = font(44), font(64)
        d.text((28, 24), "ABFAHRT IN", font=f1, fill=(255, 255, 255))
        d.text((330, 10), f"0:{rest:02d}", font=f2, fill=(255, 59, 48) if rest <= 10 else (255, 214, 10))
        _CD[rest] = img
    return _CD[rest]


_RISS = []


def riss_img():
    """Zersplitterte Frontscheibe über den ganzen Bildschirm: Einschlag mit Splitterkern, Spinnennetz-Ringe,
    Hauptrisse mit Verästelungen bis über die Ränder (hell mit dunkler Kante), leichter Glasschleier."""
    if not _RISS:
        import random
        r = random.Random(9)
        img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        d = ImageDraw.Draw(img)
        cx, cy = 450, 760
        n = 30
        winkel = sorted(k / n * 2 * math.pi + r.uniform(-0.08, 0.08) for k in range(n))
        haupt, aeste = [], []
        for a0 in winkel:
            pts, x, y, a = [(cx, cy)], cx, cy, a0
            while -200 < x < W + 200 and -200 < y < H + 200:
                step = r.uniform(40, 110)
                a += r.uniform(-0.22, 0.22)
                x, y = x + step * math.cos(a), y + step * math.sin(a)
                pts.append((x, y))
                if len(pts) > 3 and r.random() < 0.18:          # Verästelung
                    bp, bx, by, ba = [(x, y)], x, y, a + r.choice((-1, 1)) * r.uniform(0.35, 0.8)
                    for _ in range(r.randint(3, 9)):
                        st = r.uniform(30, 90)
                        ba += r.uniform(-0.3, 0.3)
                        bx, by = bx + st * math.cos(ba), by + st * math.sin(ba)
                        bp.append((bx, by))
                    aeste.append(bp)
            haupt.append(pts)
        ringe = []
        for rad in (55, 115, 190, 290, 430, 620):
            for k in range(n):
                if r.random() < (0.12 if rad < 300 else 0.35):    # Lücken im Netz
                    continue
                a1, a2 = winkel[k], winkel[(k + 1) % n] + (2 * math.pi if k == n - 1 else 0)
                rr = rad * r.uniform(0.9, 1.1)
                seg = []
                for q in range(5):                                 # leicht nach innen durchhängend
                    u = q / 4
                    aa = a1 + (a2 - a1) * u
                    rq = rr * (1 - 0.08 * math.sin(math.pi * u))
                    seg.append((cx + rq * math.cos(aa), cy + rq * math.sin(aa)))
                ringe.append(seg)
        dunkel, hell = (14, 18, 24, 120), (236, 244, 250, 235)
        for linien, b in ((haupt, 7), (aeste, 5), (ringe, 5)):
            for pts in linien:
                d.line(pts, fill=dunkel, width=b, joint="curve")
        for linien, b in ((haupt, 3), (aeste, 2), (ringe, 2)):
            for pts in linien:
                d.line(pts, fill=hell, width=b, joint="curve")
        for k in range(18):                                        # Splitterkern
            a1 = r.uniform(0, 2 * math.pi)
            rr = r.uniform(18, 70)
            pts = [(cx + rr * math.cos(a1 + u) * r.uniform(0.6, 1.0), cy + rr * math.sin(a1 + u) * r.uniform(0.6, 1.0))
                   for u in (0.0, 0.35, 0.7)]
            d.polygon(pts + [(cx, cy)], fill=(245, 250, 255, r.randint(60, 140)))
        d.ellipse((cx - 16, cy - 16, cx + 16, cy + 16), fill=(250, 252, 255, 230))
        schleier = Image.new("L", (W, H), 0)
        ds = ImageDraw.Draw(schleier)
        for rr in range(700, 0, -35):                              # Glasschleier zum Einschlag hin
            ds.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=int(70 * (1 - rr / 700) ** 1.5))
        img = Image.alpha_composite(Image.merge("RGBA", (Image.new("L", (W, H), 235),) * 3 + (schleier,)), img)
        _RISS.append(img)
    return _RISS[0]


def zeitsprung_img(text, k):
    """Schwarze Karte: erste Zeile (Uhrzeit) groß und weiß, zweite Zeile rot."""
    img = Image.new("RGBA", (W, H), (0, 0, 0, int(255 * k)))
    d = ImageDraw.Draw(img)
    zeilen = text.split("\n")
    f1, f2 = font(130), font(70)
    y = H * 0.36
    d.text(((W - d.textlength(zeilen[0], font=f1)) / 2, y), zeilen[0], font=f1, fill=(255, 255, 255, int(255 * k)))
    if len(zeilen) > 1:
        d.text(((W - d.textlength(zeilen[1], font=f2)) / 2, y + 165), zeilen[1], font=f2, fill=RED + (int(255 * k),))
    return img


def catcher_text(text, col, size=88, maxw=1000):
    """Großer Catcher-Text (weiß/rot, dicke Kontur), ggf. zweizeilig."""
    f = font(size)
    tmp = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    words, lines, cur = text.split(), [], ""
    for w in words:
        t_ = (cur + " " + w).strip()
        if tmp.textlength(t_, font=f) <= maxw:
            cur = t_
        else:
            lines.append(cur)
            cur = w
    lines.append(cur)
    lh = int(size * 1.12)
    img = Image.new("RGBA", (W, lh * len(lines) + 40), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for k, ln in enumerate(lines):
        d.text(((W - tmp.textlength(ln, font=f)) / 2, 10 + k * lh), ln, font=f, fill=col, stroke_width=12,
               stroke_fill=(8, 8, 10))
    return img


CATCH = [catcher_text(t, c, size=78 if max(len(x) for x, _ in CATCHER) > 22 else 88) for t, c in CATCHER]   # Stromausfall Teil 1: leer (kein Catcher-Text)
_LN = {l["id"]: l for l in TL["lines"]}
if "c01" in _LN and "v01" not in _LN:   # Text erscheint genau, wenn Noah ihn flüstert, bis nach dem zweiten Satz
    _ende = _LN["c02"]["end"] + 0.45
    CATCH_T = [(max(0.0, _LN["c01"]["start"] - 0.08), _ende), (_LN["c02"]["start"] - 0.08, _ende)]
else:
    CATCH_T = [(0.0, 2.6), (1.1, 2.6)]          # Vorahnung: Text-Haken über der Vorschau
CATCH_Y = [320, 432]       # über Papas Kopf, jede Aussage in einer Zeile (88 px)
if "start_r" in EV:   # Teil 3: direkt nach dem Weiß, zurück in der Wirklichkeit
    INTRO_T = (EV["start_r"] + 0.1, EV["start_r"] + 2.7)
    INTRO_Y = 300
elif "anruf" in EV and "rutsch" in EV:   # Teil 4: nach dem Weiß, wenn Finn rangeht bzw. wegdrückt
    INTRO_T = (EV["weiss"] + 0.6, EV["weiss"] + 3.3)
    INTRO_Y = 300
elif "w01" in _LN:   # Teil 2: genau dann, wenn Finn die Liste zeigt
    INTRO_T = (_LN["w00"]["start"] + 0.4, _LN["w01"]["end"] + 0.4)
    INTRO_Y = 300
else:
    INTRO_T = (CATCH_T[0][1] + 0.1, CATCH_T[0][1] + 2.1)   # erst nach dem Catcher
    INTRO_Y = 700   # unter dem Banner von Regel 7


# ---------------------------------------------------------------- Regen (nur im Hof)
def regen_layer(seed, n, length, alpha, width):
    rs = np.random.RandomState(seed)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for _ in range(n):
        x, y = rs.randint(-100, W), rs.randint(0, H)
        L = length * (0.7 + 0.6 * rs.rand())
        d.line([(x, y), (x + 0.18 * L, y + L)], fill=(215, 225, 240, alpha), width=width)
    return im


REGEN = [(regen_layer(3, 420, 46, 95, 2), 1900), (regen_layer(4, 160, 80, 120, 3), 2600)]


def regen(img, t):
    for lay, v in REGEN:
        off = int(v * t) % H
        img.alpha_composite(lay, (int(-0.18 * off) % 60 - 30, off - H))
        img.alpha_composite(lay, (int(-0.18 * off) % 60 - 30, off))


# ---------------------------------------------------------------- Farbe je Ort
def set_at(t):
    cur = SHOTS[0]
    for s in SHOTS:
        if s["t0"] <= t:
            cur = s
    return cur


VIG = None


def vignette(strength):
    global VIG
    if VIG is None:
        y, x = np.mgrid[0:H, 0:W]
        r = np.sqrt(((x - W / 2) / (W / 2)) ** 2 + ((y - H / 2) / (H / 2)) ** 2)
        VIG = np.clip(r - 0.55, 0, 1) ** 1.6
    return 1 - strength * VIG[..., None]


# ---------------------------------------------------------------- Stromausfall: Nacht, Handylicht, Blitze, schwarz
_L = {l["id"]: l for l in TL["lines"]}
_SW = [e for e in TL["events"] if e["kind"] == "schwarz"]       # alle Handys aus (timeline.py)
T_SCHWARZ = (_SW[0]["t"], _SW[0]["t1"]) if _SW else (1e9, 1e9)
BLITZE = [e["t"] for e in TL["events"] if e["kind"] == "blitz"]   # Gewitter (timeline.py): Anfang, Jonas' Platz,
#                                                                   Kopfheben, Mo vor der Tür
LICHTKEGEL = None


def lichtkegel():
    global LICHTKEGEL
    if LICHTKEGEL is None:
        y, x = np.mgrid[0:H, 0:W]
        r = np.sqrt(((x - W * 0.5) / (W * 0.62)) ** 2 + ((y - H * 0.52) / (H * 0.42)) ** 2)
        LICHTKEGEL = np.exp(-r ** 2 * 1.6)[..., None]
    return LICHTKEGEL


def nacht(a, t):
    """Klassenzimmer ohne Strom: dunkel, kühl, heller Kegel vom Handylicht; sehr Helles (Bildschirme, die weißen Augen)
    leuchtet weiter. Blitz: kurz alles hell und bläulich."""
    a = a / 255.0
    lum = a.mean(axis=2, keepdims=True)
    dunkel = a * np.array([0.78, 0.9, 1.15]) * (0.17 + 0.62 * lichtkegel())
    leucht = np.clip((lum - 0.82) / 0.13, 0, 1)                   # Bildschirme / weiße Augen bleiben hell
    out = dunkel * (1 - leucht) + a * leucht
    blitz = 0.0
    for tb in BLITZE:
        if tb <= t < tb + 0.45:
            u = t - tb
            blitz = max(blitz, 1.0 if u < 0.07 else (0.35 if 0.11 < u < 0.16 else max(0.0, 0.6 - u * 1.4)))
    if blitz > 0:
        hell = a * np.array([0.88, 0.95, 1.12]) * 1.12
        out = out * (1 - blitz) + hell * blitz
    if T_SCHWARZ[1] <= t < T_SCHWARZ[1] + 0.45:                   # Licht flackert zurück
        if int((t - T_SCHWARZ[1]) * 30) % 3 == 1:
            out = out * 0.15
    return np.clip(out * 255, 0, 255)


def grade(arr, t):
    s = set_at(t)
    a = arr.astype(np.float32)
    if T_SCHWARZ[0] <= t < T_SCHWARZ[1] and not s["set"].startswith("nacht"):   # Vorahnung: Absturz – schwarz
        return np.zeros_like(arr)
    if s["set"] == "bus":   # Tageslicht, leicht warm; nach dem Schwarz kurz aufblenden (Finn wacht auf)
        a = a * np.array([1.02, 1.0, 0.97]) * vignette(0.3)
        if T_SCHWARZ[1] <= t < T_SCHWARZ[1] + 0.35:
            a = a * ((t - T_SCHWARZ[1]) / 0.35)
        return np.clip(a, 0, 255).astype(np.uint8)
    if s["set"] == "nacht":
        if T_SCHWARZ[0] <= t < T_SCHWARZ[1]:                       # alle Handys aus: komplett schwarz
            return np.zeros_like(arr)
        return nacht(a, t).astype(np.uint8)
    if s["set"] == "flur5":       # Schulflur mit roten Alarm-Blitzlichtern (wie Teil 1)
        puls = (0.5 + 0.5 * math.sin(2 * math.pi * 1.25 * t)) ** 2
        red = np.array([255.0, 30.0, 25.0])
        a = a * (1 - 0.22 * puls) + red * 0.22 * puls
        a = a * vignette(0.45 + 0.2 * puls)
    elif s["set"] == "klasse5":   # leeres Klassenzimmer: etwas kühler, rotes Alarmlicht schimmert leicht herein
        puls = (0.5 + 0.5 * math.sin(2 * math.pi * 1.25 * t)) ** 2
        a = a * np.array([0.97, 0.98, 1.0]) * 0.95
        a = a * (1 - 0.06 * puls) + np.array([255.0, 40.0, 30.0]) * 0.06 * puls
        a = a * vignette(0.35)
    elif s["set"] in ("halle", "geraete"):   # dunkle Turnhalle, nur Notlicht: sehr dunkel, kalt-grünlich, starke Vignette
        a = a * np.array([0.7, 0.8, 0.86]) * 0.84 * vignette(0.75)   # etwas heller, damit es auf dem Handy lesbar bleibt
    elif s["set"] == "turnhalle":   # Abend hinter der Turnhalle: dunkel, bläulich, starke Vignette
        a = a * np.array([0.78, 0.84, 1.0]) * 0.78 * vignette(0.7)
    elif s["set"] in ("hof", "strasse"):    # Regen: kühl, etwas dunkler
        grau = a.mean(axis=2, keepdims=True)
        a = (a * 0.8 + grau * 0.2) * np.array([0.92, 0.97, 1.05]) * 0.93 * vignette(0.4)
    elif s["set"] == "auto":
        a = a * np.array([1.0, 0.99, 0.97]) * vignette(0.35)
    elif s["set"] == "bahn" and t < T_AUFPRALL:   # Vision: kühler, etwas entsättigt, harte Vignette
        grau = a.mean(axis=2, keepdims=True)
        a = (grau + (a - grau) * 0.86) * np.array([0.95, 0.99, 1.07]) * vignette(0.5)
    elif s["set"] in ("bahn", "schule"):          # Wirklichkeit: klarer Morgen, leicht warm
        a = a * np.array([1.025, 1.0, 0.97]) * vignette(0.3)
    else:  # Keller
        a = a * np.array([1.0, 0.93, 0.82]) * 0.86 * vignette(0.6)
    return np.clip(a, 0, 255).astype(np.uint8)


def ease(x):
    x = min(1.0, max(0.0, x))
    return 1 - (1 - x) ** 3


_VOR = [None, None]
HAKEN = T_AUFPRALL if ("start_r" in EV or "rutsch_v" in EV) else 2.64   # Vision: Unschärfe, mehr Kontrast


def compose(frame, t):
    arr = np.asarray(frame.resize((W, H), Image.LANCZOS))
    f_nr = int(round(min(t, ENDK) * FPS)) + 1          # Bildnummer (ab der Endkarte steht das Bild)
    if GLANZ.get(f_nr):                                 # Lichtschein der Züge und Blinklichter
        arr = GL.anwenden(arr.astype(np.float32), GLANZ[f_nr]).astype(np.uint8)
        frame = Image.fromarray(arr)
    if t < HAKEN:
        roh = arr.astype(np.float32)
        if _VOR[0] is not None and abs(_VOR[1] - (t - 1 / FPS)) < 1e-6:
            roh = 0.8 * roh + 0.2 * _VOR[0]
        _VOR[0], _VOR[1] = arr.astype(np.float32), t
        grau = roh.mean(axis=2, keepdims=True)
        roh = grau + (roh - grau) * 1.15
        arr = np.clip((roh - 128) * 1.08 + 128, 0, 255).astype(np.uint8)
    if t >= ENDK:  # Endkarte: Bild abdunkeln und weichzeichnen
        k = ease((t - ENDK) / 0.5)
        blur = frame.resize((W, H), Image.BILINEAR).filter(ImageFilter.GaussianBlur(4 * k))
        arr = (np.asarray(blur).astype(np.float32) * (1 - 0.7 * k)).astype(np.uint8)
    else:
        arr = grade(arr, t)
    img = Image.fromarray(arr).convert("RGBA")
    if t < ENDK and set_at(t)["set"] in ("hof", "strasse", "turnhalle"):
        regen(img, t)
    for e_ in TL["events"]:
        if e_["kind"] == "countdown" and e_["t"] <= t <= e_["t1"] + 0.7:
            rest = max(0, math.ceil(e_["t1"] - t - 1e-6))
            img.alpha_composite(countdown_img(rest), ((W - 560) // 2, 300))
        if e_["kind"] == "riss" and "t1" in e_ and e_["t"] <= t <= e_["t1"]:   # Teil 3: „riss“ = Fahrdraht, ohne t1
            img.alpha_composite(riss_img())
        if e_["kind"] == "weiss" and -0.12 <= t - e_["t"] < 0.6:     # Aufprall: Licht flutet, weiß, Schule taucht auf
            u = t - e_["t"]
            al = 0.85 * (1 + u / 0.12) if u < 0 else (1.0 if u < 0.2 else 1 - (u - 0.2) / 0.4)
            img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(255 * max(0.0, min(1.0, al))))))
        if e_["kind"] == "zeitsprung" and e_["t"] <= t <= e_["t1"]:
            k_ = min(1.0, (t - e_["t"]) / 0.15, (e_["t1"] - t) / 0.15)
            img.alpha_composite(zeitsprung_img(e_["text"], k_))
    for k, (a, b) in enumerate(CATCH_T[:len(CATCH)]):   # Catcher: Text „poppt“ rein (kurz größer), am Ende weg
        if a <= t <= b + 0.15:
            ov = CATCH[k]
            sc = 1.0 + 0.18 * max(0.0, 1 - (t - a) / 0.14)
            al = 1.0 if t <= b else max(0.0, 1 - (t - b) / 0.15)
            if sc > 1.001:
                ov = ov.resize((int(ov.width * sc), int(ov.height * sc)), Image.BILINEAR)
                cx = (ov.width - W) // 2                 # auf Bildbreite zuschneiden (keine negativen Koordinaten)
                ov = ov.crop((cx, 0, cx + W, ov.height))
            if al < 1:
                ov = ov.copy()
                ov.putalpha(ov.getchannel("A").point(lambda v: int(v * al)))
            img.alpha_composite(ov, (0, max(0, CATCH_Y[k] - (ov.height - CATCH[k].height) // 2)))
    if INTRO_IMG is not None and INTRO_T[0] <= t <= INTRO_T[1] + 0.3:
        k_in = ease((t - INTRO_T[0]) / 0.3)
        k_out = 1 - ease((t - INTRO_T[1]) / 0.3) if t > INTRO_T[1] else 1
        ov = INTRO_IMG.copy()
        ov.putalpha(ov.getchannel("A").point(lambda v: int(v * k_in * k_out)))
        img.alpha_composite(ov, ((W - ov.width) // 2, INTRO_Y + int(30 * (1 - k_in))))
    for b in BANNERS:
        if b["t0"] <= t <= b["t1"] + 0.25:
            k_in = ease((t - b["t0"]) / 0.28)
            k_out = 1 - ease((t - b["t1"]) / 0.25) if t > b["t1"] else 1
            alpha = k_in * k_out
            y = int(b["y"] - 50 * (1 - k_in))
            neu_ = "img2" in b and t >= b["t2"]
            ov = (b["img2"] if neu_ else b["img"]).copy()
            ov.putalpha(ov.getchannel("A").point(lambda v: int(v * alpha)))
            if neu_ and t < b["t2"] + 0.16:     # „Zugestellt“ ploppt kurz auf
                sc = 1.0 + 0.06 * (1 - (t - b["t2"]) / 0.16)
                ov = ov.resize((int(ov.width * sc), int(ov.height * sc)), Image.BILINEAR)
            img.alpha_composite(ov, ((W - ov.width) // 2, y))
    if t < ENDK:
        for s in SUBS:
            if s["t0"] <= t <= s["t1"]:
                k = ease((t - s["t0"]) / 0.12)
                ov = s["img"]
                y = 1225 - ov.height + int(10 * (1 - k))
                img.alpha_composite(ov, ((W - ov.width) // 2, y))
                break
    if t >= ENDK:
        k = ease((t - ENDK - 0.2) / 0.45)
        ov = ENDCARD.copy()
        ov.putalpha(ov.getchannel("A").point(lambda v: int(v * k)))
        img.alpha_composite(ov, (0, int(40 * (1 - k))))
    return img.convert("RGB")


def frame_path(fdir, f):
    p = os.path.join(fdir, f"f_{f:05d}.jpg")
    return p if os.path.exists(p) else os.path.join(fdir, f"f_{f:05d}.png")


def main():
    fdir = sys.argv[1]
    GLANZ.update(GL.laden(fdir))
    nf = int(round(TOTAL * FPS))
    if len(sys.argv) > 2 and sys.argv[2] == "vorschau":
        for tt in [float(x) for x in sys.argv[3].split(",")]:
            f = min(nf, int(tt * FPS) + 1)
            p = frame_path(fdir, f)
            if os.path.exists(p):
                compose(Image.open(p).convert("RGB"), (f - 1) / FPS).save(os.path.join(BUILD, f"check_{tt:06.2f}.png"))
        return
    os.makedirs(OUT, exist_ok=True)
    name = f"vorahnung_teil4_{ZWEIG}_tiktok.mp4"
    if len(sys.argv) > 3 and sys.argv[2] == "teil":  # Probe: nur die ersten N Sekunden
        nf = int(float(sys.argv[3]) * FPS)
        name = f"probe_{sys.argv[3]}s.mp4"
    tmp = os.path.join(BUILD, "video_ohne_ton.mp4")
    enc = subprocess.Popen(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                            "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                            "-crf", "21", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    last = None
    for f in range(1, nf + 1):
        p = frame_path(fdir, f)
        if os.path.exists(p):
            last = Image.open(p).convert("RGB")
        if last is None:
            raise SystemExit(f"Bild {f} fehlt")
        enc.stdin.write(compose(last, (f - 1) / FPS).tobytes())
        if f % 300 == 0:
            print(f"{f}/{nf}", flush=True)
    enc.stdin.close()
    enc.wait()
    out = os.path.join(OUT, name)
    subprocess.run(["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-i", tmp, "-i", os.path.join(BUILD, "mix.wav"),
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.75:level=0", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
                    "-shortest", "-movflags", "+faststart", out], check=True)
    print("fertig:", out)


if __name__ == "__main__":
    main()
