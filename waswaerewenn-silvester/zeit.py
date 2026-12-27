"""Zeitleiste: der ganze Text als eine durchgehende Aufnahme von Stimme B -> build/stimme.wav, timeline.json, build/plan.json, build/laut.npy.

  vx/bin/python zeit.py
Dieselbe Stimme und derselbe Ablauf wie in den Fällen 06 und 07 (Werkzeuge: ../alte-akten-dschungel/stimme/werkzeug/): Das Modell hält nur rund 55 s
am Stück durch, deshalb sprach es in drei Abschnitten, und alle Klangrahmen werden in einem Zug in Ton umgewandelt (zusammen.py).
Hier wird nichts gedehnt und nichts umgestimmt. Weg kommen nur Vorsatz und Nachsatz (Schnitt an der leisesten Stelle) und das Zuviel
in langen stillen Pausen; Atem und Ausklang bleiben stehen, wie in der Hörprobe, die gefallen hat. „weg“ in stimme/wahl.json nennt
Stellen der Aufnahme, an denen ein Rest des Klangrahmens zu hören war; dort steht jetzt ihre eigene Stille.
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
PAUSE = float(os.environ.get("PAUSE", ".36"))           # höchste Stille am Stück (in der Hörprobe .45; Comedy braucht Tempo)
PAUSE_ZEILE = {}                                        # {Zeile: s} engere Stille in einer Zeile und direkt davor
# {(Zeile, Wort): s} Sätze, die ohne Atempause aneinanderstoßen, bekommen Luft; nur dort, wo das Original fast still ist.
# BLENDE {(Zeile, Wort): (aus, ein)}: Ausklang und Einsatz an einer Stelle anders als 30/12 ms.
LUFT = {("l02", 1): .12, ("l02", 2): .08, ("l05", 4): .07, ("l05", 9): .10, ("l07", 13): .10, ("l08", 5): .07, ("l09", 14): .17, ("l10", 4): .07,
        ("l13", 5): .30, ("l14", 17): .10, ("l15", 12): .10, ("l16", 2): .10, ("l16", 3): .10, ("l16", 4): .12, ("l16", 6): .35,     # Schweigeminute; Ruhe vor dem SEK
        ("l17", 5): .10, ("l19", 6): .15, ("l20", 4): .07, ("l20", 11): .05, ("l20", 16): .20, ("l21", 6): .15, ("l21", 9): .40,       # nach „eins!“ knallt es, dann du
        ("l22", 1): .20, ("l22", 3): .30, ("l23", 13): .10, ("l24", 4): .05, ("l24", 13): .30, ("l25", 6): .20,                        # Mond aus, kurz dunkel
        ("l26", 4): .12, ("l26", 8): .15, ("l26", 10): .15}
BLENDE = {k: (.030, .030) for k in (("l02", 2), ("l05", 9), ("l07", 13), ("l13", 5), ("l14", 17), ("l15", 12), ("l16", 6), ("l21", 9), ("l22", 3), ("l25", 6), ("l26", 10))}
# STELLE {(Zeile, Wort): Abstand zum Wortende in s}, wo die leiseste Stelle falsch läge (Verschluss vor dem t, Rest vom f)
# Vor einem hörbaren Einatmen sitzt die Pause gleich hinter dem Wort: Wort, Stille, Atem, nächster Satz.
STELLE = {("l02", 2): .075, ("l05", 9): .105, ("l07", 13): .080, ("l13", 5): .045, ("l14", 17): .065, ("l15", 12): .070, ("l16", 6): .085,
          ("l21", 9): .045, ("l22", 3): .065, ("l25", 6): .085, ("l26", 10): .130}
NACHLAUF = 0.90                                         # nach dem letzten Wort: dein Gesicht, dann Schleife zum Anfang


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


def luft_geben(x, W, erstes):
    """Verlängert Pausen nach einem Wort mit der leisesten Stelle derselben Aufnahme (kein digitales Nichts); das Wort klingt 30 ms weich aus."""
    for (zeile, nr), dauer in LUFT.items():
        aus, ein = (int(b * SR) for b in BLENDE.get((zeile, nr), (.030, .012)))
        ra, re_ = np.linspace(0, 1, aus), np.linspace(0, 1, ein)
        k = erstes[zeile] + nr
        n = int(dauer * SR) + aus + ein
        e, _ = huelle(x)
        g = uniform_filter1d(e, 3)
        a, b = int(W[k][2] * 100) - 1, int(W[k + 1][1] * 100) + 2
        m = int((W[k][2] + STELLE[zeile, nr]) * SR) if (zeile, nr) in STELLE else int((a + np.argmin(g[a:b])) * SR / 100)
        q = np.cumsum(np.r_[0, x ** 2])
        s = min(range(0, len(x) - n, 240), key=lambda i: q[i + n] - q[i] if (q[i + n] - q[i]) / n > 1e-9 else np.inf)
        ruhe = x[s:s + n].copy()
        ruhe[:aus] = ruhe[:aus] * np.sqrt(ra) + x[m - aus:m] * np.cos(ra * np.pi / 2) ** 2
        ruhe[-ein:] = ruhe[-ein:] * np.sqrt(1 - re_) + x[m:m + ein] * np.sqrt(re_)
        x = np.r_[x[:m - aus], ruhe, x[m + ein:]]
        W = [[w, u + dauer * (p > k), v + dauer * (p > k)] for p, (w, u, v) in enumerate(W)]
    return x, W


def main():
    wahl = json.load(open(os.path.join(HERE, "stimme", "wahl.json")))
    p = os.path.join(HERE, "stimme", wahl["aufnahme"])
    x, J = laden(p), json.load(open(os.path.splitext(p)[0] + ".json"))
    W, vor, nach = J["woerter"], J["vorsatz"], J["nachsatz"]
    for c, d in wahl.get("weg", []):
        x = rest_weg(x, c, d)
    lid = [i for i in ST.IDS for _ in ST.SAY[i].split()]
    x, W = luft_geben(x, W, {i: vor + lid.index(i) for i in ST.IDS})
    e, still = huelle(x)
    a = leiseste(e, W[vor - 1][2] + .05, W[vor][1] - .01, True)
    b = leiseste(e, W[-nach - 1][2] + .08, W[-nach][1] - .01, False)
    a = max(a, W[vor][1] - .12)
    T = W[vor:len(W) - nach]
    assert len(lid) == len(T), (len(lid), len(T))
    # stille Stellen im Text, jede mit ihrer Grenze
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
        g = PAUSE_ZEILE.get(lid[k], PAUSE)
        if v - u > g + .03 and u > a + .05:
            weg.append((u + g * .6, v - g * .4))
        i = j
    teile, los = [], a
    for c, d in weg + [(b, None)]:
        teile.append(x[int(los * SR):int(c * SR)].copy())
        los = d
    f = int(.015 * SR)                                   # weiche Übergänge an den Schnitten (mitten in der Stille)
    r = np.linspace(0, 1, f)
    y = teile[0]
    for t in teile[1:]:
        y[-f:] = y[-f:] * np.sqrt(1 - r) + t[:f] * np.sqrt(r)
        y = np.r_[y, t[f:]]
    y[:f] *= r
    g = int(.05 * SR)
    y[-g:] *= np.linspace(1, 0, g)

    def neu(t):
        k = sum(min(t, d) - c for c, d in weg if t > c)
        return t - a - k - sum(.015 for c, d in weg if t > d)
    v0 = START - max(0.0, neu(T[0][1] - .035))
    zeilen = {}
    for q, (w, u, v) in enumerate(T):
        i_ = lid[q]
        u, v = neu(max(a, u - .035)) + v0, neu(v + .055) + v0
        z = zeilen.setdefault(i_, dict(start=round(u, 3), ende=0, text=ST.SAY[i_], woerter=[]))
        if q and T[q - 1][2] + .055 > T[q][1] - .035:    # Nachbarwörter teilen sich die Lücke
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
    print(f"Dauer {dauer:.2f} s, {len(T)} Wörter; {len(weg)} lange Pausen zusammen um {sum(d - c for c, d in weg):.2f} s gekürzt; Abstand zwischen den Zeilen {luecken}")


if __name__ == "__main__":
    main()
