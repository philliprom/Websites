"""Geräusche „Aus Versehen eine Bank überfallen“: Alarm, Zähneklappern, Umfallen, Sack, Martinshorn. Nur, was man sieht."""
from klang import *                                         # noqa: F401,F403

_norm = norm


def norm(x, db, leiser=3.0):
    """Alles etwas leiser als üblich: hier fallen viele Dinge um."""
    return _norm(x, db - leiser)


RAUM = {"bankfrau": ("zimmer", 0.06, -17.0)}


def alarmglocke(a, b, db=-31):
    k = 0
    while a + 0.16 * k < b - 0.08:
        put(fx, norm(ding(2350, 0.16), db), a + 0.16 * k, 1.0, -0.3)
        k += 1


def dazu():
    t0, t1 = (lambda i: SH[i]["t0"]), (lambda i: SH[i]["t1"])
    alarmglocke(0.0, 0.62, -27)                                                     # kurz, damit die Stimme frei bleibt
    put(fx, norm(rascheln(t1("01a_high"), 24), -29), 0.0, 1.0, 0.1)                 # Scheine
    a, b = t0("02b_minus"), t1("02b_minus")                                        # Zähneklappern
    k = 0
    while a + 0.075 * k < b - 0.05:
        put(fx, norm(klick(), -25 - 2.0 * (k % 2)), a + 0.075 * k, 1.0, 0.0)
        k += 1
    zu = W("p02", 12) + 0.05
    put(fx, norm(rascheln(0.25, 50), -24), zu + 0.02, 1.0, 0.0)                     # Mütze drüber
    put(fx, norm(stempel(), -22), zu + 0.24, 1.0, 0.0)
    t = W("p03", 7) - 0.10
    for k, d in enumerate((0.00, 0.16, 0.30, 0.42, 0.56, 0.70)):                    # plumps, plumps, plumps …
        put(fx, norm(plumps(0.34), (-15, -16, -17, -18, -19, -20)[k]), t + d + 0.27, 1.0, (0.3, -0.3, 0.5, -0.5, 0.1, -0.2)[k])
    put(fx, norm(plumps(0.30), -19), W("p04", 5) + 0.16, 1.0, 0.0)                  # du auch
    a = W("b01", 3)
    put(fx, norm(rascheln(0.22, 60), -24), a - 0.04, 1.0, 0.1)                      # Sack rutscht über die Theke
    put(fx, norm(ding(1760, 0.5), -23), W("p05", 1) + 0.02, 1.0, 0.1)
    put(fx, norm(plumps(0.45), -14), W("p05", 4) + 0.06, 1.0, 0.0)                  # der Sack gewinnt
    put(fx, norm(hall(sirene(1.25, 0.60), "draussen", 0.2), -29), t0("07a_draussen") + 0.05, 1.0, 0.3)
    put(fx, norm(hall(sirene(max(0.9, D - W("p06", 7)), 0.60), "draussen", 0.2), -27), W("p06", 7) - 0.05, 1.0, 0.0)
    raumluft(-47)
