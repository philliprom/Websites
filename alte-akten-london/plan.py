"""Zeitplan aus timeline.json und karten.py: Karten mit absoluten Zeiten, Einstellungen (Schnitte im Takt),
Kick-Zeiten für das Pumpen im Bild, Beat-Aussetzer und Ereignisse für den Ton."""
import bisect
import json
import math
import os
import zlib

from karten import KARTEN
from story import LINES

HERE = os.path.dirname(os.path.abspath(__file__))
BPM = 158.0
BEAT = 60.0 / BPM
TAKT = 4 * BEAT
SECHZEHNTEL = 60.0 / BPM / 4
SLAM = 0.12        # Flugzeit des Stempels bis zum Aufschlag
VORAUS = 0.06      # Schrift erscheint knapp vor dem Wort

# Schnitte innerhalb einer Karte: immer auf einem Schlag, eine Einstellung dauert mindestens SCHNITT_MIN
# (bei 158 BPM also drei Schläge = 1,14 s; die Referenz schneidet etwa alle 1,3 s).
SCHNITT_MIN = 1.0
SCHNITT_ERST = 0.95     # erste Einstellung einer Karte mindestens so lang
SCHNITT_REST = 0.55     # letzte Einstellung mindestens so lang
OHNE_SCHNITT = ("titel", "ende", "kurve")

# Nah-Ausschnitte je Bild: (Bild oder None = Bild der Karte, fx, fy, Zoom); fx/fy als Anteil der Breite/Höhe
NAH = {
    "nebel": [(None, .22, .42, 1.9), (None, .78, .37, 1.9), (None, .50, .45, 1.35)],
    "skyline": [(None, .61, .60, 1.7), (None, .72, .33, 1.6), (None, .66, .50, 1.3)],   # Turm nicht hinter Schrift
    "skyline_dicht": [(None, .27, .48, 1.7), (None, .61, .58, 1.7), (None, .45, .70, 1.5)],
    "schornsteine": [(None, .19, .50, 1.9), (None, .49, .50, 1.9), (None, .78, .42, 1.8)],
    "kraftwerk": [(None, .44, .22, 1.8), (None, .66, .22, 1.8), (None, .50, .52, 1.5)],
    "deckel": [("deckel_nah", .30, .34, 1.7), ("deckel_nah", .78, .62, 1.8), ("deckel_nah", .50, .55, 1.4)],
    "deckel_nah": [(None, .30, .34, 1.7), (None, .78, .62, 1.8), (None, .50, .55, 1.4)],
    "strasse": [(None, .50, .43, 1.9), (None, .18, .40, 1.7), (None, .82, .36, 1.7)],
    "polizei": [(None, .40, .50, 1.9), (None, .50, .42, 1.7)],
    "zimmer": [(None, .72, .45, 1.6), (None, .25, .55, 1.8), (None, .47, .35, 1.7)],
    "theater": [(None, .55, .55, 2.0), (None, .40, .40, 1.5), (None, .70, .45, 1.6)],
    "menge": [(None, .20, .60, 1.9), (None, .50, .62, 2.0), (None, .82, .60, 1.9)],
    "klar": [(None, .72, .30, 1.8), (None, .27, .45, 1.7), (None, .64, .62, 1.8)],
    "raster": [(None, .40, .40, 1.4), (None, .60, .60, 1.4)],
    "bericht": [(None, .36, .20, 1.9), (None, .72, .62, 2.1), (None, .45, .48, 1.6)],
    "labor": [(None, .20, .55, 1.9), (None, .62, .52, 1.8), (None, .40, .60, 1.7)],
    "tropfen": [(None, .30, .60, 1.8), (None, .78, .30, 1.8), (None, .55, .50, 1.5)],
    "parlament": [(None, .15, .28, 1.8), (None, .50, .55, 1.6), (None, .82, .36, 1.8)],
}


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
        c["einstellungen"] = einstellungen(c)
    return out


def einstellungen(c):
    """Einstellungen der Karte: [dict(t, t_ende, art, bild, von=(z, fx, fy), nach=(z, fx, fy))].
    art "orig": die Kamerafahrt der Karte (kb) über die ganze Karte; "nah": Ausschnitt aus NAH mit eigener Fahrt."""
    t0, t1 = c["t0"], c["t1"]
    orig = [dict(t=t0, t_ende=t1, art="orig")]
    if c.get("layout") in OHNE_SCHNITT or c.get("schnitte") is False:
        return orig
    liste = c.get("schnitte") or NAH.get(c["bild"], [])
    if not liste:
        return orig
    gesperrt = []
    if "stempel_t" in c:                       # nicht schneiden, während der Stempel aufschlägt und wackelt
        gesperrt.append((c["stempel_t"] - 0.05, c["stempel_t"] + SLAM + 0.35))
    schlaege = [k * BEAT for k in range(int(t0 / BEAT) + 1, int(t1 / BEAT) + 1)]
    if c.get("ziel_fest"):
        # Fadenkreuz sitzt auf einem Bilddetail: erst nah, dann vor dem Einrasten zurück zur Originalfahrt
        ok = [g for g in schlaege if g >= t0 + 0.8 and g <= c["ziel_t"] - 0.12 and g <= t1 - SCHNITT_REST]
        if not ok:
            return orig
        g = ok[-1]
        return [dict(t=t0, t_ende=g, art="nah", **_fahrt(liste[0], 0)), dict(t=g, t_ende=t1, art="orig")]
    schnitte, letzt = [], t0
    for g in schlaege:
        if g - t0 < SCHNITT_ERST or t1 - g < SCHNITT_REST or g - letzt < SCHNITT_MIN:
            continue
        if any(a <= g <= b for a, b in gesperrt):
            continue
        schnitte.append(g)
        letzt = g
    if not schnitte:
        return orig
    # gleiche Bilder in anderen Karten: andere Ausschnitte; eigene Liste der Karte: Reihenfolge wie angegeben
    versatz = 0 if c.get("schnitte") else zlib.crc32(c["lid"].encode()) % len(liste)
    out = [dict(t=t0, t_ende=schnitte[0], art="orig")]
    for k, g in enumerate(schnitte):
        ende = schnitte[k + 1] if k + 1 < len(schnitte) else t1
        out.append(dict(t=g, t_ende=ende, art="nah", **_fahrt(liste[(versatz + k) % len(liste)], k)))
    return out


def _fahrt(ziel, k):
    """Eigene Fahrt einer Nah-Einstellung: abwechselnd heranfahren und seitlich gleiten."""
    bild, fx, fy, z = ziel
    if k % 2 == 0:
        return dict(bild=bild, von=(z, fx, fy), nach=(z * 1.08, fx, fy))
    d = 0.035 if k % 4 == 1 else -0.035
    return dict(bild=bild, von=(z * 1.04, fx - d, fy), nach=(z * 1.04, fx + d, fy))


def einstellung(c, t):
    es = c["einstellungen"]
    return es[max(0, bisect.bisect_right([e["t"] for e in es], t + 1e-6) - 1)]


def aussetzer(tl, ks):
    """Beat-Aussetzer [(a, b)] (ohne Trommeln), Zeit des Titelstempels und der „rund 12.000“."""
    titel = next(c for c in ks if c.get("layout") == "titel")
    t_titel = titel["stempel_t"] + SLAM
    zwoelf = next(c for c in ks if c["lid"] == "l22")
    t_zwoelf = zwoelf["zahl_t"]
    sperren = [(tl["zeilen"]["l04"]["einsatz"] - SECHZEHNTEL, t_titel),
               (tl["zeilen"]["l20"]["einsatz"] - SECHZEHNTEL, tl["zeilen"]["l21"]["einsatz"] - SECHZEHNTEL),
               (t_zwoelf - BEAT, t_zwoelf)]
    sperren = [(a, math.ceil(b / SECHZEHNTEL - 1e-6) * SECHZEHNTEL) for a, b in sperren]
    return sperren, t_titel, t_zwoelf


def kicks(tl=None, ks=None):
    """[(Zeit, Stärke)] aller Kicks wie in beat.py (Stärke 1 auf der Eins des Takts, sonst 0,5)."""
    tl = tl or timeline()
    ks = ks or karten(tl)
    sperren, _, _ = aussetzer(tl, ks)
    dauer = tl["dauer"]
    out = []
    for b in range(int(math.ceil(dauer / TAKT)) + 1):
        for v in range(4):
            t = b * TAKT + v * BEAT
            if t > dauer or any(a <= t < e for a, e in sperren):
                continue
            out.append((t, 1.0 if v == 0 else 0.5))
            if b % 8 == 7 and v == 3:
                out.append((t + 2 * SECHZEHNTEL, 0.5))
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
    n = 0
    for c in karten():
        es = c["einstellungen"]
        n += len(es)
        print(f'{c["lid"]} {c["t0"]:6.2f}-{c["t1"]:6.2f} {c["bild"]:13} {len(es)} Einst. '
              + " ".join(f'{e["t"]:.2f}{"" if e["art"] == "orig" else "n"}' for e in es))
    print("Einstellungen:", n)
