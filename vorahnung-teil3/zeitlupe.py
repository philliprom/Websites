"""Zeitlupe im Haken (Rückmeldung: „nochmal so einen Catcher“, „die ersten Sekunden zählen“).
Ausgabezeit t (Video) -> Animationszeit: Schrammen in Echtzeit, ab 0,30 s weich auf 0,4-fach (Durchbruch durchs Geländer,
Kippen über die Kante), ab 1,55 s weich auf 1,4-fach (Sturz). Länge des Hakens bleibt 2,64 s, der Rest des Videos ändert
sich nicht. Benutzt von render_shot.py (Bildzeit), shots.py und sound.py (Geräusche an den Ausgabezeiten)."""
KNOTEN = [(0.0, 1.0), (0.30, 1.0), (0.42, 0.4), (1.55, 0.4), (1.75, 1.4)]   # (Ausgabezeit, Tempo), dazwischen linear


def anim(t):
    """Animationszeit zur Ausgabezeit t (Integral des stückweise linearen Tempos, exakt)."""
    if t <= 0:
        return t
    s, ta, va = 0.0, KNOTEN[0][0], KNOTEN[0][1]
    for tb, vb in KNOTEN[1:]:
        if t <= tb:
            vt = va + (vb - va) * (t - ta) / (tb - ta)
            return s + (va + vt) / 2 * (t - ta)
        s += (va + vb) / 2 * (tb - ta)
        ta, va = tb, vb
    return s + va * (t - ta)


def ausgabe(tau):
    """Ausgabezeit, zu der die Animation bei tau ist (Umkehrung von anim)."""
    a, b = 0.0, 20.0
    for _ in range(60):
        m = (a + b) / 2
        a, b = (m, b) if anim(m) < tau else (a, m)
    return (a + b) / 2


if __name__ == "__main__":
    print({t: round(anim(t), 3) for t in (0.3, 0.42, 1.0, 1.55, 1.75, 2.64)}, round(ausgabe(0.45), 3), round(ausgabe(0.9), 3))
