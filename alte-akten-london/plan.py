"""Zeitplan aus timeline.json und karten.py: Karten mit absoluten Zeiten und Ereignisse für den Ton."""
import json
import math
import os

from karten import KARTEN
from story import LINES

HERE = os.path.dirname(os.path.abspath(__file__))
BPM = 158.0
SECHZEHNTEL = 60.0 / BPM / 4
SLAM = 0.12        # Flugzeit des Stempels bis zum Aufschlag
VORAUS = 0.06      # Schrift erscheint knapp vor dem Wort


def timeline():
    return json.load(open(os.path.join(HERE, "timeline.json")))


def wortzeit(tl, lid, k):
    z = tl["zeilen"][lid]
    if not k:
        return z["einsatz"]
    k = min(k, len(z["woerter"]) - 1)
    return z["woerter"][k][1]


def karten(tl=None):
    tl = tl or timeline()
    out = []
    for lid, _ in LINES:
        for spec in KARTEN[lid]:
            c = dict(spec, lid=lid)
            ab = spec.get("ab", 0)
            t0 = wortzeit(tl, lid, ab)
            if ab:
                t0 = math.floor((t0 - 0.04) / SECHZEHNTEL) * SECHZEHNTEL
            c["t0"] = t0
            out.append(c)
    out[0]["t0"] = 0.0
    for a, b in zip(out, out[1:]):
        a["t1"] = b["t0"]
    out[-1]["t1"] = tl["dauer"]
    for c in out:
        lid = c["lid"]

        def zeit(k, c=c, lid=lid):
            return max(c["t0"], wortzeit(tl, lid, k) - VORAUS)
        for key in ("gross", "klein", "mini", "ueber", "label"):
            if key in c:
                c[key + "_t"] = zeit(c[key][1])
        if "zahl" in c:
            c["zahl_t"] = c["t0"] if c.get("sofort") else zeit(c["zahl"]["wort"])
        if "balken" in c:
            c["balken_t"] = [zeit(w) for _, w in c["balken"]]
        if "ziel" in c:
            c["ziel_t"] = zeit(c["ziel"][3])
        if "kurve" in c:
            c["kurve_t"] = zeit(c["kurve"]["wort"])
        if "stempel" in c:
            c["stempel_t"] = max(c["t0"], wortzeit(tl, lid, c["stempel"][1]) - SLAM)
        if "icons" in c:
            c["icons_t"] = [zeit(i[1]) for i in c["icons"]]
        if "folgen" in c:
            c["folgen_t"] = zeit(c["folgen"])
    return out


def ereignisse(ks=None):
    """[(zeit, art, info)] für den Ton."""
    ks = ks or karten()
    ev = []
    for i, c in enumerate(ks):
        if i:
            ev.append((c["t0"], "schnitt", c["bild"]))
        if "stempel" in c:
            stil = c["stempel"][5] if len(c["stempel"]) > 5 else "voll"
            ev.append((c["stempel_t"] + SLAM, "titel" if stil == "rahmen" else "stempel", c["stempel"][0]))
        if "zahl" in c and c["zahl"]["dauer"] > 0:
            ev.append((c["zahl_t"], "zaehlen", c["zahl"]["dauer"]))
        for t in c.get("icons_t", []):
            ev.append((t, "icon", ""))
        for t in c.get("balken_t", []):
            ev.append((t, "balken", ""))
        if "ziel_t" in c:
            ev.append((c["ziel_t"], "ziel", ""))
        if "kurve_t" in c:
            ev.append((c["kurve_t"], "kurve", c["kurve"]["dauer"]))
        if "mini" in c:
            ev.append((c["mini_t"], "tippen", len(c["mini"][0])))
        if "folgen_t" in c:
            ev.append((c["folgen_t"], "folgen", ""))
    return sorted(ev)


if __name__ == "__main__":
    for c in karten():
        print(f'{c["lid"]} {c["t0"]:6.2f}-{c["t1"]:6.2f} {c["bild"]:9} {c.get("gross", ("",))[0]}')
    for e in ereignisse():
        print(e)
