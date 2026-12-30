"""Zeitleiste: der ganze Text als eine durchgehende Aufnahme von Stimme B -> build/stimme.wav, timeline.json. Danach: schnittplan.py, ton.py.

  vx/bin/python zeit.py
Das Modell hält nur rund 55 s am Stück durch, deshalb sprach es in drei Abschnitten, und alle Klangrahmen werden in einem Zug in Ton
umgewandelt (Werkzeuge: ../alte-akten-dschungel/stimme/werkzeug/zusammen.py).
Weg kommen Vorsatz und Nachsatz und das Zuviel in stillen Pausen über PAUSE; Atem und Ausklang bleiben stehen. Gedehnt oder umgestimmt wird
nichts. Umgekehrt klebt das Modell manchmal zwei Sätze ohne Luft aneinander: ST.SATZ ist der Mindestabstand an einem Satzende, ST.LUFT der vor
einem bestimmten Wort. Fehlt etwas, kommt an der leisesten Stelle dazwischen eigene Raumruhe der Aufnahme hinein, höchstens so viel wie in einer
natürlichen Sprechpause (die erste Fassung krankte an 17–23 % Stille mit Löchern bis 0,8 s; Grenze jetzt 7 % und 0,40 s).
„weg“ in stimme/wahl.json nennt Stellen, an denen ein Rest des Klangrahmens zu hören war; dort steht dann die eigene Stille der Aufnahme.
"""
import json
import os
import sys

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d
from scipy.signal import resample_poly

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import story as ST  # noqa: E402

SR = 48000
START = 0.08                                            # erste Silbe
PAUSE = float(os.environ.get("PAUSE", ST.PAUSE))        # höchste Stille am Stück
NACHLAUF = ST.NACHLAUF                                  # Bild nach dem letzten Wort


def laden(p):
    x, sr = sf.read(p, dtype="float64")
    x = x.mean(1) if x.ndim > 1 else x
    g = np.gcd(sr, SR)
    return resample_poly(x, SR // g, sr // g) if sr != SR else x


def huelle(x):
    """Pegel in 10-ms-Schritten (30-ms-Fenster) und die stillen Schritte."""
    e = np.sqrt(np.maximum(uniform_filter1d(x ** 2, 1440, mode="constant"), 0))[::480]
    return e, e < .03 * np.percentile(e, 95)


def leiseste(e, a, b, spaet):
    """Leisester Punkt zwischen a und b (s); bei mehreren gleich leisen der späteste oder früheste."""
    i, j = int(a * 100), max(int(b * 100), int(a * 100) + 2)
    g = uniform_filter1d(e, 3)[i:j]
    k = np.where(g <= g.min() * 1.5 + 1e-6)[0]
    return (i + (k[-1] if spaet else k[0])) / 100


def rest_weg(x, c, d):
    """Ersetzt x[c..d] (Sekunden) durch die leiseste gleich lange Stelle derselben Aufnahme: Laut, der von einem Klangrahmen übrig ist."""
    f = int(.012 * SR)
    r = np.linspace(0, 1, f)
    i, n = int(c * SR), int((d - c) * SR)
    q = np.cumsum(np.r_[0, x ** 2])
    s = min(range(f, len(x) - n - f, 240), key=lambda k: q[k + n] - q[k] if (q[k + n] - q[k]) / n > 1e-9 else np.inf)
    ruhe = x[s:s + n].copy()
    ruhe[:f] = ruhe[:f] * np.sqrt(r) + x[i:i + f] * np.sqrt(1 - r)
    ruhe[-f:] = ruhe[-f:] * np.sqrt(1 - r) + x[i + n - f:i + n] * np.sin(r * np.pi / 2) ** 2
    y = x.copy()
    y[i:i + n] = ruhe
    return y


def raumruhe(x, dauer):
    """Eine leise Stelle der Aufnahme mit dieser Länge (s); ist keine so lang, läuft die leiseste vor und zurück."""
    n, k = int(dauer * SR), int(.10 * SR)
    q = np.cumsum(np.r_[0, x ** 2])
    P = [(i, (q[i + k] - q[i]) / k) for i in range(0, len(x) - k, 240)]
    s = min(P, key=lambda w: w[1] if w[1] > 1e-10 else np.inf)[0]
    r = x[s:s + k]
    return np.resize(np.r_[r, r[::-1]], n)


def main():
    wahl = json.load(open(os.path.join(HERE, "stimme", "wahl.json")))
    p = os.path.join(HERE, "stimme", wahl["aufnahme"])
    x, J = laden(p), json.load(open(os.path.splitext(p)[0] + ".json"))
    W, vor, nach = J["woerter"], J["vorsatz"], J["nachsatz"]
    for c, d in wahl.get("weg", []):
        x = rest_weg(x, c, d)
    lid = [i for i in ST.IDS for _ in ST.SAY[i].split()]
    e, still = huelle(x)
    a = leiseste(e, W[vor - 1][2] + .05, W[vor][1] - .01, True)
    b = leiseste(e, W[-nach - 1][2] + .08, W[-nach][1] - .01, False)
    a = max(a, W[vor][1] - .12)
    T = W[vor:len(W) - nach]
    assert len(lid) == len(T), (len(lid), len(T))
    nr = [q - lid.index(i) for q, i in enumerate(lid)]
    # stille Stellen im Text, jede mit ihrer Grenze; ST.ENG = {(Zeile, Wort): s} engere Grenze vor diesem Wort
    weg, i, n = [], int(a * 100), int(b * 100)
    while i < n:
        if not still[i]:
            i += 1
            continue
        j = i
        while j < n and still[j]:
            j += 1
        u, v = i / 100, j / 100
        k = next((q for q, w in enumerate(T) if w[1] > (u + v) / 2), len(T) - 1)
        g = ST.ENG.get((lid[k], nr[k]), PAUSE)
        if v - u > g + .02 and u > a + .05:
            weg.append((u + g * .6, v - g * .4))
        i = j
    # zu enge Stellen: Mindestabstand am Satzende (ST.SATZ) oder vor einem bestimmten Wort (ST.LUFT)
    dazu = {}
    for q in range(1, len(T)):
        soll = ST.LUFT.get((lid[q], nr[q]), ST.SATZ if T[q - 1][0].rstrip("“\"")[-1] in ".!?:" else 0)
        if not soll or (lid[q] in ST.CHOR and lid[q - 1] in ST.CHOR):
            continue
        i, j = int((T[q - 1][2] - .03) * 100), int((T[q][1] + .03) * 100) + 1
        m = i + int(np.argmin(uniform_filter1d(e, 3)[i:j]))
        u, v = m, m
        while u > i - 12 and e[u - 1] < .06 * np.percentile(e, 95):
            u -= 1
        while v < j + 12 and e[v + 1] < .06 * np.percentile(e, 95):
            v += 1
        ist = (v - u) / 100
        c, d = m, m                                      # Atemholen zählt mit: alles, was deutlich leiser ist als Sprache, kurze Lippenlaute (60 ms) überbrückt
        while c > i - 45 and (e[max(0, c - 7):c] < .12 * np.percentile(e, 95)).any():
            c -= 1
        while d < j + 45 and (e[d + 1:d + 8] < .12 * np.percentile(e, 95)).any():
            d += 1
        if (d - c - 8) / 100 >= soll - .02:
            continue
        if ist < soll - .02:
            dazu[q] = ((u + v) / 200 if v - u > 2 else m / 100, soll - ist, ist, e[m] / np.percentile(e, 95))
    f = int(.015 * SR)                                   # weiche Übergänge an den Schnitten (mitten in der Stille)
    r = np.linspace(0, 1, f)
    teile, los = [], a
    for c, d, n_ in sorted([(c, d, 0) for c, d in weg] + [(m, m, n) for m, n, _, _ in dazu.values()]) + [(b, None, 0)]:
        teile.append(x[int(los * SR):int(c * SR)].copy())
        if n_:
            teile.append(raumruhe(x, n_ + .030))
        los = d
    y = teile[0]
    for t in teile[1:]:
        y[-f:] = y[-f:] * np.sqrt(1 - r) + t[:f] * np.sqrt(r)
        y = np.r_[y, t[f:]]
    y[:f] *= r
    g = int(.05 * SR)
    y[-g:] *= np.linspace(1, 0, g)

    def neu(t):
        k = sum(min(t, d) - c for c, d in weg if t > c)
        return t - a - k - sum(.015 for c, d in weg if t > d) + sum(n for m, n, _, _ in dazu.values() if t > m)
    v0 = START - max(0.0, neu(T[0][1] - .035))
    zeilen = {}
    for q, (w, u, v) in enumerate(T):
        i_ = lid[q]
        u, v = neu(max(a, u - .035)) + v0, neu(v + .055) + v0
        z = zeilen.setdefault(i_, dict(start=round(u, 3), ende=0, text=ST.SAY[i_], woerter=[]))
        if q in dazu:                                    # Luft dazwischen: Wort davor endet, Wort danach beginnt an der Einfügung
            m = dazu[q][0]
            u = neu(max(T[q][1] - .035, m + 1e-4)) + v0
            alt = zeilen[lid[q - 1]]["woerter"][-1]
            alt[2] = round(neu(min(T[q - 1][2] + .055, m)) + v0, 3)
        elif q and T[q - 1][2] + .055 > T[q][1] - .035:  # Nachbarwörter teilen sich die Lücke
            m = neu((T[q - 1][2] + .010 + T[q][1] + .010) / 2) + v0
            u = m
            alt = zeilen[lid[q - 1]]["woerter"][-1]
            alt[2] = round(m, 3)
        z["woerter"].append([w, round(u, 3), round(v, 3)])
        if len(z["woerter"]) == 1:
            z["start"] = round(u, 3)
    for z in zeilen.values():
        z["ende"] = z["woerter"][-1][2]
    ende = z["ende"]
    dauer = np.ceil((max(ende, v0 + len(y) / SR - .3) + NACHLAUF) * 30) / 30
    out = np.zeros(int((dauer + .2) * SR))
    i0 = int(round(v0 * SR))
    q0 = max(0, -i0)
    s = y[q0:q0 + len(out) - max(0, i0)]
    out[max(0, i0):max(0, i0) + len(s)] = s
    os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
    sf.write(os.path.join(HERE, "build", "stimme.wav"), (out * .5 / np.abs(out).max()).astype(np.float32), SR, subtype="FLOAT")
    json.dump(dict(dauer=round(float(dauer), 3), zeilen=zeilen), open(os.path.join(HERE, "timeline.json"), "w"), ensure_ascii=False, indent=1)
    Z = list(zeilen.values())
    luecken = [round(q["start"] - p_["ende"], 2) for p_, q in zip(Z, Z[1:])]
    print(f"Dauer {dauer:.2f} s, {len(T)} Wörter; {len(weg)} Pausen zusammen um {sum(d - c for c, d in weg):.2f} s gekürzt; an {len(dazu)} engen Stellen "
          f"zusammen {sum(n for _, n, _, _ in dazu.values()):.2f} s Luft; Abstand zwischen den Zeilen {[float(q) for q in luecken]}")
    for q, (m, n, ist, tief) in dazu.items():
        print(f"   {T[q - 1][0]} | {T[q][0]}: {ist:.2f} s da, {n:.2f} s dazu" + ("   ACHTUNG, dort klingt noch Stimme" if tief > .10 else ""))


if __name__ == "__main__":
    main()
