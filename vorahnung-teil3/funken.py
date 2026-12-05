"""Funken und Lichtbögen (Teil 3): Bremsfunken an den Rädern von Zug 2, Lichtbögen am Stromabnehmer und am Bruch,
Funkenregen beim Riss und beim Aufschlag, platzende Schrankenlampen.

Alle Funken eines Ablaufs werden vorab mit festen Zufallszahlen berechnet (gleiches Ergebnis in jeder Einstellung) und
auf einen Vorrat von POOL Objekten verteilt: Ein Platz wird frei, sobald sein Funke erlischt. Je Bild liefert
`bild(t)` für jeden belegten Platz Lage, Geschwindigkeit und Alter (0..1, für die Farbe: weiß -> gelb -> orange -> rot).

Lichtbögen sind Zickzack-Linien zwischen zwei Punkten, die jedes Bild neu springen; `boegen(t)` liefert die Punkte.
Rein numpy, ohne bpy.
"""
import math

import numpy as np

POOL = 300
FPS = 30
G = 9.81
HZ = 120                 # Rechentakt je Funke
TMAX = 1.3               # längste Lebensdauer (s)
BODEN_STRASSE = 4.7      # |x| < 4,7: Gleisplatten/Straße auf z = 0, sonst Schotter z = -0,2


class Funken:
    def __init__(self, seed=11):
        self.rng = np.random.default_rng(seed)
        self.spawn = []          # (t, p, v, life)
        self.dach = None         # fn(t) -> (x0, x1) Dachbereich des Zugs oder None
        self.bogen_liste = []    # (t0, t1, a_fn, b_fn, dicke)
        self.glanz_liste = []    # (t0, t1, p_fn, art, stärke, flackern)
        self._fertig = False

    # ---------------------------------------------------------------- Quellen
    def _richtung(self, n, richtung, auf, streu):
        d = self.rng.normal(0, 1, (n, 3))
        d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
        d *= streu
        if richtung is not None:
            d += np.asarray(richtung, float)
        d[:, 2] += auf
        return d / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-9)

    def stoss(self, t, p, n=30, v=6.0, auf=0.4, streu=1.0, life=(0.35, 1.0), richtung=None, basis=(0, 0, 0)):
        """Einmaliger Funkenregen bei t am Punkt p."""
        d = self._richtung(n, richtung, auf, streu)
        sp = v * (0.3 + 0.7 * self.rng.random(n))
        for k in range(n):
            self.spawn.append((t + 0.05 * self.rng.random(), np.asarray(p, float) + 0.03 * self.rng.normal(0, 1, 3),
                               d[k] * sp[k] + np.asarray(basis, float),
                               life[0] + (life[1] - life[0]) * self.rng.random()))

    def strom(self, t0, t1, p_fn, rate, v=4.0, auf=0.3, streu=1.0, life=(0.2, 0.5), richtung=None, basis_fn=None,
              rate_fn=None):
        """Laufende Quelle: p_fn(t) -> Punkt oder Liste von Punkten (einer wird zufällig gewählt);
        basis_fn(t) -> Grundgeschwindigkeit (z. B. Zug); rate_fn(t) -> Faktor 0..1 auf die Rate."""
        t = t0
        while True:
            t += self.rng.exponential(1.0 / rate)
            if t >= t1:
                break
            if rate_fn is not None and self.rng.random() > rate_fn(t):
                continue
            pts = p_fn(t)
            if pts is None or len(pts) == 0:
                continue
            pts = np.asarray(pts, float)
            p = pts[self.rng.integers(len(pts))] if pts.ndim == 2 else pts
            d = self._richtung(1, richtung, auf, streu)[0]
            vel = d * v * (0.35 + 0.65 * self.rng.random())
            if basis_fn is not None:
                vel = vel + np.asarray(basis_fn(t), float)
            self.spawn.append((t, p + 0.02 * self.rng.normal(0, 1, 3), vel,
                               life[0] + (life[1] - life[0]) * self.rng.random()))

    def bogen(self, t0, t1, a_fn, b_fn, dicke=0.025):
        """Lichtbogen zwischen a_fn(t) und b_fn(t) (Punkte), sichtbar t0..t1."""
        self.bogen_liste.append((t0, t1, a_fn, b_fn, dicke))

    def glanz(self, t0, t1, p_fn, art="bogen", staerke=1.0, flackern=0.6):
        self.glanz_liste.append((t0, t1, p_fn, art, staerke, flackern))

    # ---------------------------------------------------------------- Rechnen
    def rechnen(self):
        if self._fertig:
            return
        self._fertig = True
        self.spawn.sort(key=lambda s: s[0])
        n = len(self.spawn)
        steps = int(TMAX * HZ) + 1
        self.t0 = np.array([s[0] for s in self.spawn]) if n else np.zeros(0)
        self.life = np.array([min(TMAX, s[3]) for s in self.spawn]) if n else np.zeros(0)
        p = np.array([s[1] for s in self.spawn]).reshape(n, 3)
        v = np.array([s[2] for s in self.spawn]).reshape(n, 3)
        self.P = np.zeros((n, steps, 3), np.float32)
        self.V = np.zeros((n, steps, 3), np.float32)
        dt = 1.0 / HZ
        erster = np.full(n, -1)          # erster Bodenkontakt (Rechenschritt)
        for k in range(steps):
            self.P[:, k] = p
            self.V[:, k] = v
            v = v * math.exp(-1.6 * dt)
            v[:, 2] -= G * dt
            p = p + v * dt
            boden = np.where(np.abs(p[:, 0]) < BODEN_STRASSE, 0.004, -0.196)
            if self.dach is not None and n:
                tt = self.t0 + k * dt
                x0, x1 = self.dach(tt)
                auf = (p[:, 0] > x0) & (p[:, 0] < x1) & (np.abs(p[:, 1]) < 1.45) & (p[:, 2] > 3.6)
                boden = np.where(auf, 4.33, boden)
            unter = p[:, 2] < boden
            if unter.any():
                p[unter, 2] = boden[unter]
                v[unter, 2] *= -0.3
                v[unter, :2] *= 0.45
                neu = unter & (erster < 0)
                erster[neu] = k
        # Am Boden springen Funken noch kurz weiter und verlöschen dann (sonst liegen matte Stäbchen herum)
        hit = erster >= 0
        self.life[hit] = np.minimum(self.life[hit], erster[hit] / HZ + 0.14)
        # Plätze im Vorrat verteilen
        self.platz = np.full(n, -1)
        frei_ab = np.full(POOL, -1e9)
        for i in range(n):
            j = int(np.argmin(frei_ab))
            if frei_ab[j] <= self.t0[i]:
                self.platz[i] = j
                frei_ab[j] = self.t0[i] + self.life[i] + 1.0 / FPS
        self.belegt = sorted(set(int(j) for j in self.platz if j >= 0))

    def bild(self, t):
        """{platz: (lage, geschwindigkeit, alter 0..1)} aller Funken, die zur Zeit t leuchten."""
        self.rechnen()
        out = {}
        if not len(self.t0):
            return out
        a = np.searchsorted(self.t0, t - TMAX - 0.01)
        b = np.searchsorted(self.t0, t, side="right")
        for i in range(a, b):
            tau = t - self.t0[i]
            if tau < 0 or tau >= self.life[i] or self.platz[i] < 0:
                continue
            k = min(int(tau * HZ), self.P.shape[1] - 1)
            out[int(self.platz[i])] = (self.P[i, k], self.V[i, k], tau / self.life[i])
        return out

    def boegen(self, t, seg=9):
        """Liste von Punktreihen (seg+1, 3) aller Lichtbögen zur Zeit t (Zickzack springt jedes Bild)."""
        out = []
        f = int(round(t * FPS))
        for k, (t0, t1, a_fn, b_fn, dicke) in enumerate(self.bogen_liste):
            if not (t0 <= t < t1):
                continue
            rng = np.random.default_rng(1000 * k + f)
            if rng.random() < 0.25:                     # flackert: manche Bilder ohne Bogen
                continue
            a, b = np.asarray(a_fn(t), float), np.asarray(b_fn(t), float)
            d = b - a
            L = np.linalg.norm(d) + 1e-9
            q = np.cross(d / L, [0.0, 0.0, 1.0])
            if np.linalg.norm(q) < 1e-3:
                q = np.array([1.0, 0.0, 0.0])
            q /= np.linalg.norm(q)
            w = np.cross(d / L, q)
            u = np.linspace(0, 1, seg + 1)
            amp = 0.12 * L * np.sin(np.pi * u)
            off = rng.normal(0, 1, (seg + 1, 2)) * amp[:, None]
            pts = a + u[:, None] * d + off[:, :1] * q + off[:, 1:] * w
            out.append((pts, dicke))
        return out

    def leuchten(self, t):
        """[(punkt, art, stärke)] aller Lichtscheine zur Zeit t."""
        out = []
        f = int(round(t * FPS))
        for k, (t0, t1, p_fn, art, s, fl) in enumerate(self.glanz_liste):
            if not (t0 <= t < t1):
                continue
            r = np.random.default_rng(7919 * k + f).random()
            st = s * (1.0 - fl + fl * r)
            if st > 0.02:
                out.append((np.asarray(p_fn(t), float), art, st))
        return out


def farbe(alter):
    """Funkenfarbe (linear RGB) nach Alter 0..1: weiß -> gelb -> orange -> dunkelrot."""
    stufen = [(0.0, (1.0, 0.99, 0.92)), (0.3, (1.0, 0.9, 0.5)), (0.65, (1.0, 0.56, 0.14)), (1.0, (0.62, 0.16, 0.04))]
    for (a0, c0), (a1, c1) in zip(stufen, stufen[1:]):
        if alter <= a1:
            w = (alter - a0) / (a1 - a0)
            return tuple(x + (y - x) * w for x, y in zip(c0, c1))
    return stufen[-1][1]


if __name__ == "__main__":
    import time
    F = Funken()
    F.stoss(1.0, (0, -3.2, 1.0), n=60, v=7)
    F.strom(0.0, 3.0, lambda t: [(x, y, 0.02) for x in (-2, 2) for y in (-0.72, 0.72)], rate=200, v=5,
            richtung=(2, 0, 0.2), basis_fn=lambda t: (-10, 0, 0))
    F.bogen(0.5, 1.5, lambda t: (0, 0, 5.5), lambda t: (0, 0, 4.4))
    t0 = time.time()
    F.rechnen()
    print(len(F.spawn), "Funken,", len(F.belegt), "Plätze belegt,", f"{time.time() - t0:.2f} s")
    for t in (0.5, 1.02, 1.3, 2.5):
        b = F.bild(t)
        print(t, len(b), "leuchten; Bögen:", len(F.boegen(t)))
