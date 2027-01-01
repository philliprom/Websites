"""Geräusche „Familie aus den Flammen gerettet“: nur was man sieht (Schnee, Schnarchen, Knistern, Scheibe, Wasser, Klick)."""
from klang import *                                         # noqa: F401,F403

RAUM = {"papa": ("draussen", 0.05, -17.0)}


def rutschen(dur):
    """Ein Sessel rutscht über Parkett oder Schnee."""
    m = int(dur * SR)
    k = np.arange(m) / SR
    y = bp(rs.randn(m), 200, 1500) * (0.6 + 0.4 * np.abs(np.sin(2 * np.pi * 4.3 * k)))
    f = int(0.06 * SR)
    y[:f] *= np.linspace(0, 1, f)
    y[-f:] *= np.linspace(1, 0, f)
    return y


def dazu():
    t0, t1 = (lambda i: SH[i]["t0"]), (lambda i: SH[i]["t1"])
    put(fx, norm(wusch(0.30), -24), 0.02, 1.0, 0.0)                       # Sessel schießt durch die Tür
    put(fx, norm(rutschen(1.5), -27), 0.15, 1.0, 0.0)
    put(fx, norm(plumps(), -18), t0("01b_oma") + 0.42, 1.0, 0.3)          # Oma landet im Schneehaufen
    a, b = t0("02b_brennt"), t1("02c_papa")                               # Kaminvideo und Schnarchen
    put(fx, norm(knistern(b - a), -23), a, 1.0, 0.0)
    put(fx, norm(hall(schnarch(0.60, 0.50), "zimmer", 0.08), -24), t0("02c_papa") + 0.10, 1.0, 0.1)
    a, b = t0("03a_sessel"), t1("03a_sessel")
    put(fx, norm(rutschen(b - a), -25), a, 1.0, 0.0)
    put(fx, norm(wusch(0.32), -23), t0("03b_oma"), 1.0, -0.1)
    put(fx, norm(wusch(0.32), -24), t0("03c_dackel"), 1.0, 0.1)
    put(fx, norm(knirsch(0.3), -24), t0("03c_dackel") + 0.15, 1.0, 0.1)
    put(fx, norm(schnarch(0.55, 0.45), -25), t0("03d_schnee") + 0.15, 1.0, 0.0)
    a, b = t0("04a_feuerwehr"), t1("04a_feuerwehr")
    put(fx, norm(hall(sirene(b - a), "draussen", 0.25), -28), a, 1.0, 0.4)
    put(fx, norm(hall(klirr(0.8), "zimmer", 0.10), -15), t0("04b_fenster") + 0.01, 1.0, 0.1)
    a, b = W("p04", 10), t1("04d_schlaeuche")
    put(fx, norm(strahl(b - a + 0.05), -23), a - 0.02, 1.0, 0.0)
    a, b = t0("05a_wasser"), t1("05a_wasser")                             # unter Wasser
    put(fx, norm(platsch(0.5), -22), a - 0.02, 1.0, -0.2)
    put(fx, norm(blubber(b - a), -25), a, 1.0, 0.0)
    a, b = t0("05b_feuer"), t1("05b_feuer")
    put(fx, norm(strahl(b - a), -28), a, 1.0, 0.0)
    a, b = t0("05c_gucken"), t1("05c_gucken")
    put(fx, norm(knistern(b - a, 18), -23), a, 1.0, 0.0)
    for j in range(5):
        put(fx, norm(tropfen(), -24 + rs.uniform(-2, 1)), a + 0.12 + 0.28 * j, 1.0, 0.25 if j % 2 else -0.25)
    put(fx, norm(platsch(0.45), -21), W("p06", 4) - 0.25, 1.0, 0.0)       # Fernbedienung aus dem Wasser
    a = t0("06b_aus")
    put(fx, norm(knistern(W("p06", 10) - a, 18), -24), a, 1.0, 0.0)
    put(fx, norm(klick(), -15), W("p06", 10), 1.0, 0.0)
    put(fx, norm(bild_aus(), -23), W("p06", 10) + 0.04, 1.0, 0.0)
    put(fx, norm(plumps(0.35), -22), S("v01") + 0.40, 1.0, 0.1)           # die Schneehaube rutscht
    raumluft(-47)
