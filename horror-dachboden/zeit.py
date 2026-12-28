"""Zeitleiste: Erzähler (Stimme B, zwei Abschnitte aus einem Guss) und der Fremde (eigene Aufnahme, eigene Stimme)
-> build/stimme.wav, timeline.json. Danach: schnittplan.py, ton.py.

  vx/bin/python zeit.py
Hier wird nichts gedehnt und nichts umgestimmt. Weg kommen nur Vorsatz und Nachsatz (Schnitt an der leisesten Stelle) und das Zuviel
in langen stillen Pausen. Der Fremde platzt zwischen „… an meinem Bett.“ und „Er zittert.“ hinein."""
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
PAUSE = float(os.environ.get("PAUSE", "1.2"))           # höchste Stille am Stück (die Atempausen unten bleiben ganz)
PAUSE_ZEILE = {}                                        # {Zeile: s} engere Stille in einer Zeile und direkt davor
# zusätzliche Ruhe nach einem Wort: Grusel braucht nach jeder Wendung einen Atemzug
RUHE = dict(l01=(("Mann", .35),), l02=(("nicht", .35),), l03=(("zu", .40),), l04=(("Brot", .15), ("Stufe", .25)), l05=(("rufen", .25), ("koche", .30)), l06=(("hin", .10), ("Torte", .25)), l07=(("leer", .35),),
            l08=(("Besen", .25), ("kommt", .35)), l09=(("Löcher", .40),), l10=(("nichts", .25), ("ihn", .25), ("mich", .45)), l12=(("raus", .10),), l13=(("jemand", .15), ("Tür", .15), ("Nacht", .30)), l15=(("zittert", .20), ("retten", .30)),
            l16=(("ich", .10), ("Frau", .55)), l17=(("verheiratet", .15), ("schwierig", .30)), l18=(("gegessen", .20), ("dünn", .55)), l19=(("Haustür", .20), ("Abgeschlossen", .35)), l20=(("Bauch", .40),), l21=(("Torte", .35), ("Junge", .35)),
            l22=(("auf", .40),), l23=(("Schatz", .35), ("fertig", .60)), l24=(("frei", .40),))
LUFT = {(z, [w.strip(".,!?") for w in ST.SAY[z].split()].index(w)): s for z, q in RUHE.items() for w, s in q}
BLENDE, STELLE = {("l08", 7): (.045, .020)}, {}         # {(Zeile, Wort): (aus, ein)} Blenden, {(…): s} Schnitt nach dem Wortende
VOR_FREMD, NACH_FREMD = .16, .75                        # Ruhe vor „Wachen Sie auf!“ (er platzt hinein) und nach „Jede Nacht.“
NACHLAUF = 1.00                                         # nach dem letzten Wort: der Alte winkt nach oben, dann Schleife zum Anfang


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


def luft_geben(x, W, erstes, name=""):
    """Verlängert Pausen nach einem Wort mit der leisesten Stelle derselben Aufnahme (kein digitales Nichts); das Wort klingt 30 ms weich aus."""
    for (zeile, nr), dauer in LUFT.items():
        if zeile not in erstes:
            continue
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


def strecke(name):
    """eine durchgehende Aufnahme ohne Vorsatz, Nachsatz und Überlänge in den Pausen -> (Ton ab erster Silbe, [[Zeile, Wort, a, b], …])"""
    wahl = json.load(open(os.path.join(HERE, "stimme", "wahl.json")))[name]
    p = os.path.join(HERE, "stimme", wahl["aufnahme"])
    x, J = laden(p), json.load(open(os.path.splitext(p)[0] + ".json"))
    W, vor, nach = J["woerter"], J["vorsatz"], J["nachsatz"]
    for c, d in wahl.get("weg", []):
        x = rest_weg(x, c, d)
    lid = [i for i in wahl["zeilen"] for _ in ST.SAY[i].split()]
    x, W = luft_geben(x, W, {i: vor + lid.index(i) for i in wahl["zeilen"]}, name)
    e, still = huelle(x)
    a = leiseste(e, W[vor - 1][2] + .05, W[vor][1] - .01, True)
    b = leiseste(e, W[-nach - 1][2] + .08, W[-nach][1] - .01, False)
    a = max(a, W[vor][1] - .12)
    T = W[vor:len(W) - nach]
    assert len(lid) == len(T), (len(lid), len(T))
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
    aus = []
    for q, (w, u, v) in enumerate(T):
        s, z = neu(max(a, u - .035)), neu(v + .055)
        if q and T[q - 1][2] + .055 > T[q][1] - .035:    # Nachbarwörter teilen sich die Lücke
            s = neu((T[q - 1][2] + .010 + T[q][1] + .010) / 2)
            aus[-1][3] = s
        aus.append([lid[q], w, s, z])
    print(f"{name}: {len(T)} Wörter, {len(weg)} lange Pausen zusammen um {sum(d - c for c, d in weg):.2f} s gekürzt")
    return y, aus


def pegel(x):
    """Sprachpegel ohne die Pausen"""
    e = np.sqrt(np.maximum(uniform_filter1d(x ** 2, int(.05 * SR), mode="constant"), 0))
    return np.sqrt(np.mean(x[e > .15 * np.percentile(e, 98)] ** 2))


def ersatz(y, W, name, zeile, wort):
    """Tauscht eine Zeile gegen dieselbe Zeile aus einer anderen Aufnahme. Das genannte Wort liegt danach genau da, wo es vorher lag,
    alles davor und dahinter bleibt unverändert; dazwischen steht die leiseste Stelle der Aufnahme."""
    z, V = strecke(name)
    z = z * pegel(y) / pegel(z)
    i, j = ([k for k, w in enumerate(q) if w[0] == zeile] for q in (W, V))
    nr = [w.strip(".,!?") for w in ST.SAY[zeile].split()].index(wort)
    d = W[i[nr]][2] - V[j[nr]][2]
    (ey, _), (ez, _) = huelle(y), huelle(z)
    a = leiseste(ey, W[i[0] - 1][3], W[i[0]][2], False)
    b = leiseste(ey, W[i[-1]][3], W[i[-1] + 1][2], True)
    u = leiseste(ez, V[j[0] - 1][3], V[j[0]][2], True)
    v = leiseste(ez, V[j[-1]][3], V[j[-1] + 1][2], False)
    assert a < u + d and v + d < b, (a, u + d, v + d, b)
    q = np.cumsum(np.r_[0, y ** 2])
    f = int(.015 * SR)
    r = np.linspace(0, 1, f)

    def stille(s):
        n = int(s * SR) + 2 * f
        k = min(range(0, len(y) - n, 240), key=lambda k: q[k + n] - q[k] if (q[k + n] - q[k]) / n > 1e-9 else np.inf)
        return y[k:k + n].copy()
    aus = y[:int(a * SR)].copy()
    for t in (stille(u + d - a), z[int(u * SR):int(v * SR)].copy(), stille(b - v - d), y[int(b * SR):]):
        aus[-f:] = aus[-f:] * np.sqrt(1 - r) + t[:f] * np.sqrt(r)
        aus = np.r_[aus, t[f:]]
    n = len(aus) - len(y)                                 # Rundung und Blenden: höchstens wenige Millisekunden
    assert abs(n) < .03 * SR, n / SR
    W = [list(w) for w in W]
    for k, m in zip(i, j):
        W[k][2:] = [V[m][2] + d, V[m][3] + d]
    print(f"{zeile} aus „{name}“, {d:+.2f} s, Rest um {n / SR * 1000:+.0f} ms verschoben")
    return aus, W


def main():
    y, W = strecke("erzaehler")
    y, W = ersatz(y, W, "leiter", "l08", "Jetzt")                       # „knarrt“ klang in der ersten Aufnahme wie „knacht“
    z, V = strecke("fremder")
    z = z * pegel(y) / pegel(z) * float(os.environ.get("FREMD", "1.0"))
    e, _ = huelle(y)
    k = next(i for i, w in enumerate(W) if w[0] == "l15")
    c = leiseste(e, W[k - 1][3] - .02, W[k][2] + .01, False)            # in der Atempause nach „… an meinem Bett.“
    f = int(.020 * SR)
    r = np.linspace(0, 1, f)
    vorn, hinten = y[:int(c * SR)].copy(), y[int(c * SR):].copy()
    a1, e1 = V[0][2], V[-1][3]                                          # erster und letzter Laut des Fremden
    z = z[max(0, int((a1 - .10) * SR)):int((e1 + .22) * SR)].copy()
    a1 = min(a1, .10)
    dl = e1 - V[0][2]
    for q in (vorn, z):
        q[-f:] *= np.cos(r * np.pi / 2) ** 2
    for q in (z, hinten):
        q[:f] *= np.sin(r * np.pi / 2) ** 2
    t_f = W[k - 1][3] + VOR_FREMD                                       # hier setzt er ein
    t_h = t_f + dl + NACH_FREMD                                         # hier geht der Erzähler weiter
    out = np.zeros(int((t_h + (W[-1][3] - W[k][2]) + 3) * SR))
    for q, s in ((vorn, 0.), (z, t_f - a1), (hinten, t_h - (W[k][2] - c))):
        i = int(round(s * SR))
        out[i:i + len(q)] += q
    alle = [[i, w, u, v] for i, w, u, v in W[:k]] + [[i, w, u - V[0][2] + t_f, v - V[0][2] + t_f] for i, w, u, v in V] + [[i, w, u - W[k][2] + t_h, v - W[k][2] + t_h] for i, w, u, v in W[k:]]
    v0 = START - max(0., alle[0][2])
    zeilen = {}
    for i, w, u, v in alle:
        q = zeilen.setdefault(i, dict(start=round(u + v0, 3), ende=0, text=ST.SAY[i], wer="fremder" if i in ST.FREMD else "erzaehler", woerter=[]))
        q["woerter"].append([w, round(u + v0, 3), round(v + v0, 3)])
        q["ende"] = round(v + v0, 3)
    zeilen = {i: zeilen[i] for i in sorted(zeilen)}
    ende = max(q["ende"] for q in zeilen.values())
    dauer = np.ceil((ende + NACHLAUF) * 30) / 30
    n, i0 = int((dauer + .2) * SR), int(round(v0 * SR))
    s = np.r_[np.zeros(max(0, i0)), out[max(0, -i0):]]
    s = np.r_[s, np.zeros(max(0, n - len(s)))][:n]
    os.makedirs(os.path.join(HERE, "build"), exist_ok=True)
    sf.write(os.path.join(HERE, "build", "stimme.wav"), (s * .5 / np.abs(s).max()).astype(np.float32), SR, subtype="FLOAT")
    json.dump(dict(dauer=round(float(dauer), 3), zeilen=zeilen), open(os.path.join(HERE, "timeline.json"), "w"), ensure_ascii=False, indent=1)
    Z = list(zeilen.values())
    print(f"Dauer {dauer:.2f} s, {len(alle)} Wörter; Abstand zwischen den Zeilen {[round(q['start'] - p_['ende'], 2) for p_, q in zip(Z, Z[1:])]}")


if __name__ == "__main__":
    main()
