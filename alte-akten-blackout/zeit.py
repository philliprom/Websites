"""Zeitleiste: der ganze Text aus EINER Aufnahme -> build/stimme.wav und timeline.json.

  QA_WHISPER=<whisper-medium> vx/bin/python zeit.py
Die Stimme wird nicht gedehnt, nicht umgestimmt und nicht aus mehreren Aufnahmen zusammengesetzt (in Fall 04 kippte dort die Klangfarbe).
Geändert werden nur die Pausen: Sie behalten das Verhältnis der Aufnahme, zu lange werden gekürzt.
Mit MIT_BEAT=1 beginnt jede Zeile auf einer Achtel des Beats (wie in Fall 03).
"""
import difflib
import json
import os
import sys

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import asr  # noqa: E402
import story as ST  # noqa: E402

SR = 48000
BEAT = 60.0 / 158.0
ACHTEL = BEAT / 2
MIT_BEAT = os.environ.get("MIT_BEAT") == "1"
START = 0.17                       # erste Silbe
P_KOMMA = 0.15                     # höchste Pause nach einem Komma
P_SATZ = (0.11, 0.29)              # Pause vor einem neuen Satz in derselben Zeile (kleinste, größte)
P_ZEILE = (0.15, 0.33)             # Pause vor einer neuen Zeile
P_TEIL = 0.62                      # von der gesprochenen Pause bleibt dieser Anteil (innerhalb der Grenzen)
LANG = {"l04": 0.36, "l05": 0.44, "l16": 0.42, "l19": 0.34, "l20": 0.42, "l22": 0.44, "l24": 0.46, "l25": 0.40}      # vor diesen Zeilen etwas mehr Luft
LANG_SATZ = {("l16", 5): 0.30, ("l22", 3): 0.26, ("l21", 7): 0.26}                                               # vor diesen Sätzen auch
AUF_SCHLAG = {("l01", 2), ("l03", 0)}         # nur mit Beat: diese Wörter fallen auf einen ganzen Schlag
NACHLAUF = 1.25                    # nach dem letzten Wort (Folgen-Knopf bleibt kurz stehen)


def laden(p):
    x, sr = sf.read(p, dtype="float64")
    x = x.mean(1) if x.ndim > 1 else x
    g = np.gcd(sr, SR)
    return resample_poly(x, SR // g, sr // g) if sr != SR else x


def pegel(x, fenster=0.012, hop=0.004):
    n, h = int(fenster * SR), int(hop * SR)
    e = np.sqrt(np.convolve(x ** 2, np.ones(n) / n, "same"))[::h]
    return 20 * np.log10(e + 1e-9), hop


def hoeren(x, name):
    """Wortzeiten einer Aufnahme: aus den Lauten (stimme/werkzeug/lautzeiten.py, genauer), sonst Whisper (build/worte/)."""
    p = os.path.join(HERE, "stimme", os.path.splitext(name)[0] + ".json")
    if os.path.exists(p):
        return json.load(open(p))
    p = os.path.join(HERE, "build", "worte", os.path.splitext(os.path.basename(name))[0] + ".json")
    if not os.path.exists(p):
        os.makedirs(os.path.dirname(p), exist_ok=True)
        json.dump(asr.words(x.astype(np.float32), SR)[0], open(p, "w"), ensure_ascii=False)
    return json.load(open(p))


def wortzeiten(W, soll, dauer):
    """Sprechwörter (wie geschrieben) mit Zeiten; Whisper-Wörter werden auf die Soll-Wörter abgebildet."""
    if isinstance(W, dict):                          # [Wort, erster Laut, letzter Laut] in derselben Reihenfolge wie im Text
        L = W["woerter"]
        assert len(L) == len(soll.split()), (len(L), len(soll.split()))
        out = [[w, max(0, q[1] - .035), q[2] + .055, q[1], q[2]] for w, q in zip(soll.split(), L)]
        for a, b in zip(out, out[1:]):
            if a[2] > b[1]:
                a[2] = b[1] = (a[4] + b[3]) / 2
        return out
    ist, izeit = [], []
    for w, a, b, _p in W:
        teile = asr.norm(w)
        for k, q in enumerate(teile):
            ist.append(q)
            izeit.append((a + (b - a) * k / len(teile), a + (b - a) * (k + 1) / len(teile)))
    woerter = soll.split()
    sn, wem = [], []
    for i, w in enumerate(woerter):
        for q in asr.norm(w):
            sn.append(q)
            wem.append(i)
    zeit = [None] * len(sn)
    for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, sn, ist, autojunk=False).get_opcodes():
        if op == "delete":
            continue
        for k in range(i1, i2):
            if op == "equal":
                zeit[k] = izeit[j1 + k - i1]
            elif op == "replace":
                u0, u1 = izeit[j1][0], izeit[j2 - 1][1]
                m = i2 - i1
                zeit[k] = (u0 + (u1 - u0) * (k - i1) / m, u0 + (u1 - u0) * (k - i1 + 1) / m)
    for k in range(len(zeit)):                       # Lücken aus den Nachbarn füllen
        if zeit[k] is None:
            vor = next((zeit[j][1] for j in range(k - 1, -1, -1) if zeit[j]), 0.0)
            nach = next((zeit[j][0] for j in range(k + 1, len(zeit)) if zeit[j]), dauer)
            zeit[k] = (vor, nach)
    out = []
    for i, w in enumerate(woerter):
        ks = [k for k, j in enumerate(wem) if j == i]
        out.append([w, zeit[ks[0]][0], zeit[ks[-1]][1]])
    return out


def stille(x, unter=-38.0, mind=0.05):
    """Stille Stellen [(a, b)] in Sekunden, bezogen auf den lauten Teil der Aufnahme."""
    e, h = pegel(x)
    leise = e < np.percentile(e, 95) + unter
    out, i = [], 0
    while i < len(leise):
        if leise[i]:
            j = i
            while j < len(leise) and leise[j]:
                j += 1
            if (j - i) * h >= mind:
                out.append((i * h, j * h))
            i = j
        else:
            i += 1
    return out


def grenze(st, p, q, x):
    """Pause zwischen den Wörtern p und q: die stille Stelle am Übergang; ohne Pause der leiseste Punkt dazwischen.
    Sind die Laute bekannt, liegt der Schnitt immer zwischen dem letzten Laut von p und dem ersten von q."""
    a_ende, b_anfang = p[2], q[1]
    if len(p) > 3:
        lo, hi = p[4] + .012, q[3] - .012
        nah = [(max(u, lo), min(v, hi)) for u, v in st if min(v, hi) - max(u, lo) > .03]
        if nah:
            return max(nah, key=lambda z: z[1] - z[0])
        if lo > len(x) / SR - .04:                   # der Nachsatz wurde nicht mehr gesprochen
            return len(x) / SR - .01, len(x) / SR - .01
        i, j = int(lo * SR), int(max(hi, lo + .012) * SR)
        e = np.sqrt(np.convolve(x[max(0, i - 480):j + 480] ** 2, np.ones(480) / 480, "same"))[480:-480]
        t = (i + int(np.argmin(e))) / SR
        return t, t
    m = (a_ende + b_anfang) / 2
    nah = [(q, r) for q, r in st if r > a_ende - 0.18 and q < b_anfang + 0.18]
    if nah:
        return max(nah, key=lambda z: (z[1] - z[0]) - 0.8 * abs((z[0] + z[1]) / 2 - m))
    i, j = int(max(0, min(a_ende, b_anfang) - .09) * SR), int((max(a_ende, b_anfang) + .09) * SR)
    e = np.sqrt(np.convolve(x[i:j] ** 2, np.ones(480) / 480, "same"))
    t = (i + 240 + int(np.argmin(e[240:-240]))) / SR
    return t, t


def saetze_aus(k, datei, nur):
    """Eine Aufnahme von Abschnitt k in Sätze zerlegen: [(Zeile, Nummer des ersten Worts, Audio, Wörter relativ, Vorlauf, gesprochene Pause davor)]."""
    aus, pad = [], 0.035
    x = laden(os.path.join(HERE, "stimme", datei))
    gehoert = hoeren(x, datei)
    ids = gehoert.get("zeilen") if isinstance(gehoert, dict) else None          # kurze Neuaufnahme: nur ein paar Zeilen
    ids = ids or ST.abschnitt(k)
    W = wortzeiten(gehoert, " ".join(ST.SAY[i] for i in ids) + (" Schluss." if os.path.splitext(datei)[0].endswith(("g", "h", "G")) else " Ende."), len(x) / SR)
    st = stille(x)
    x *= 10 ** (-20 / 20) / np.sqrt(np.mean(x[np.abs(x) > 0.02] ** 2))
    i = 0
    for lid in ids:
        n = len(ST.SAY[lid].split())
        kopf = 0
        for j in range(n):                     # Zeile in Sätze teilen (nach . ! ? :)
            if W[i + j][0][-1] not in ".!?:" and j < n - 1:
                continue
            w = [list(q) for q in W[i + kopf:i + j + 1]]
            davor, danach = i + kopf - 1, i + j + 1
            vor = grenze(st, W[davor], w[0], x) if davor >= 0 else None
            nach = grenze(st, w[-1], W[danach], x)
            a = vor[1] if vor else max(0.0, next((r for q, r in st if q < 0.02), w[0][1] - 0.03))
            b = nach[0] if danach < len(W) - 1 or W[danach][2] - W[danach][1] > .05 else len(x) / SR - .01      # Nachsatz „Ende.“ nicht gesprochen
            ko = min(pad, max(.004, (vor[1] - vor[0]) * .5)) if vor else pad               # ohne Pause kein Vorlauf vom Nachbarwort
            if b <= a + .05:
                a, b = w[0][1], w[-1][2]
            weg = []                           # zu lange Kommapausen
            for p, q in zip(w, w[1:]):
                if p[0][-1] != ",":
                    continue
                g = grenze(st, p, q, x)
                if g and a < g[0] and g[1] < b and g[1] - g[0] > P_KOMMA:
                    weg.append((g[0] + P_KOMMA * .6, g[1] - P_KOMMA * .4))
            teile, t0, f = [], a - ko, int(0.008 * SR)
            for c, d in weg + [(b + (min(pad + .03, (nach[1] - nach[0]) * .5)), None)]:
                t = x[max(0, int(t0 * SR)):int(c * SR)].copy()
                r = np.linspace(0, 1, f)
                t[:f] *= r
                t[-f:] *= r[::-1]
                teile.append(t)
                t0 = d

            def neu(t):
                return t - (a - ko) - sum(min(t, d) - c for c, d in weg if t > c)
            wn = [[q[0], max(ko, neu(q[1])), neu(q[2])] for q in w]
            wn[0][1], wn[-1][2] = ko, neu(b)
            if lid in nur:
                aus.append((lid, kopf, np.concatenate(teile), wn, ko, vor[1] - vor[0] if vor else .3))
            kopf = j + 1
        i += n
    return aus


def main():
    wahl = json.load(open(os.path.join(HERE, "stimme", "wahl.json")))
    ersatz = wahl.get("ersatz", {})                # einzelne Zeilen aus einer anderen Aufnahme desselben Abschnitts
    saetze = []
    for k in ST.ABSCHNITTE:
        ids = ST.abschnitt(k)
        teil = saetze_aus(k, wahl[k], [i for i in ids if i not in ersatz])
        for lid in ids:
            if lid in ersatz:
                teil += saetze_aus(k, ersatz[lid], [lid])
        saetze += sorted(teil, key=lambda q: (ids.index(q[0]), q[1]))
    # auf den Beat legen
    ende, zeilen, spur, luecken = None, {}, [], []
    for lid, kopf, y, w, ko, pause in saetze:
        if ende is None:
            s = START
        elif not MIT_BEAT:
            fest = LANG_SATZ.get((lid, kopf)) if kopf else LANG.get(lid)
            s = ende + (fest or min(max(pause * P_TEIL, (P_SATZ if kopf else P_ZEILE)[0]), (P_SATZ if kopf else P_ZEILE)[1]))
            luecken.append(round(float(s - ende), 2))
        else:
            lo, hi = P_SATZ if kopf else ((LANG[lid] - ACHTEL / 2, LANG[lid] + ACHTEL / 2) if lid in LANG else P_ZEILE)
            raster = BEAT if (lid, kopf) in AUF_SCHLAG else ACHTEL
            s = np.ceil((ende + lo) / raster - 1e-6) * raster - 0.012
            if raster == ACHTEL and s - ende > hi:
                s = ende + hi
            luecken.append(round(float(s - ende), 2))
        d = s - ko
        spur.append((d, y))
        ww = [[q[0], round(q[1] + d, 3), round(q[2] + d, 3)] for q in w]
        if kopf == 0:
            zeilen[lid] = dict(start=round(s, 3), ende=0, text=ST.SAY[lid], woerter=[])
        zeilen[lid]["woerter"] += ww
        ende = zeilen[lid]["ende"] = ww[-1][2]
    dauer = np.ceil((ende + NACHLAUF) / BEAT) * BEAT if MIT_BEAT else np.ceil((ende + NACHLAUF) * 30) / 30
    out = np.zeros(int((dauer + 0.2) * SR))
    for d, y in spur:
        i = int(round(d * SR))
        a = max(0, -i)
        out[max(0, i):max(0, i) + len(y) - a] += y[a:]
    os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
    sf.write(os.path.join(HERE, "build", "stimme.wav"), (out * 0.9 / max(1, np.abs(out).max() / 0.98)).astype(np.float32), SR)
    json.dump(dict(dauer=round(float(dauer), 3), zeilen=zeilen), open(os.path.join(HERE, "timeline.json"), "w"), ensure_ascii=False, indent=1)
    n = sum(len(z["woerter"]) for z in zeilen.values())
    print(f"Dauer {dauer:.2f} s, {n} Wörter, {n / (ende - START):.2f} W/s; Pausen {luecken}")


if __name__ == "__main__":
    main()
