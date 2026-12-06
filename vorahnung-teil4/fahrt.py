"""Bewegungsplan am Bahnübergang (Teil 4 · Finale): Fahrdraht, Bodenfunken, Lichter. Zug 2 steht hinter dem Übergang.
Alle Zeiten kommen aus der Zeitleiste (Ereignisse in timeline.py), alle Orte aus set_bahn.py und draht.py.

Ausgangslage (Ende von Teil 3): Der Draht ist gerissen; das linke Stück liegt auf dem linken Südbaum, das rechte auf
Wolffs Motorhaube, beide knistern.
Vision (Sekunde 0 bis weiß): Das rechte Ende rutscht über die Haube und fällt auf den Asphalt (`rutsch_v`): Blitz, Funken
kriechen in Fingern über die Straße. Finn rennt los, ein Finger überholt ihn, ein Bogen springt vom Boden hoch -> weiß.
Wirklichkeit: dasselbe Rutschen bei `rutsch`. Die Finger kriechen auf die drei zu; alle schieben sich mit kleinen
Schritten weg (`schritte`), die Finger bleiben zurück. Bei `strom_weg` erlischt alles: keine Funken, die Lichter am
Übergang gehen aus.
"""
import hashlib
import math
import os
import pickle

import numpy as np

import draht as DR
import funken as FU
import set_bahn as BA

HERE = os.path.dirname(os.path.abspath(__file__))
SX = BA.SPUR_X
AUTO_HALB = 2.28          # Mitte bis Stoßstange (hinten); vorn 2.32
VAN_VORN = 2.75           # Transporter: Mitte bis Front
ZUG2_HALT = 1.25 - 13.0 ** 2 / (2 * 1.3)     # Teil 3: Notbremsung von Laras Platz aus -> Front steht bei x ≈ −63,75
LAMPEN_SL = (-3.45, -2.15, -0.85)   # Lampen auf dem linken Südschrankenbaum (Welt-x), seit Teil 3 kaputt

# --- Orte (Weltkoordinaten, Füße auf dem Asphalt); shots.py benutzt dieselben
AUGE = 1.57
FINN_FUSS = (-1.7, -4.85)           # Finn am Ende von Teil 3
LARA_FUSS = (-0.55, -5.05)          # rechts vor Finn (Blick zum Auto)
EMIL_FUSS = (-0.7, -4.05)           # links vor Finn: Emil ist aufgestanden
# Wirklichkeit: kleine Schritte weg vom Draht (Füße zusammen), alle rückwärts, Blick zum Draht
FINN_ZIEL = (-2.85, -5.0)
LARA_ZIEL = (-1.3, -5.35)
EMIL_ZIEL = (-1.45, -4.0)
# Vision: Finn rennt nach Südwesten
LAUF_V = ((-1.7, -4.85), (-3.9, -10.2))

ZIEL_R = np.array(DR.REAL["ziel_r"], float)        # rechtes Ende auf der Haube
ZIEL_L = np.array(DR.REAL["ziel_l"], float)        # linkes Ende auf dem Baum
KANTE = (0.88, -4.15, DR.HAUBE["z"] + DR.R_DRAHT)  # linke Haubenkante
BODEN = np.array((0.5, -4.4, DR.R_DRAHT))          # hier liegt das Ende danach auf dem Asphalt
RUTSCH = dict(kante=KANTE, boden=tuple(BODEN), dauer=(0.45, 0.32), dehnung=0.2)

# Funkenfinger auf dem Asphalt: Richtung (Zielpunkt), Länge (m) Wirklichkeit / Vision, Zeitkonstante (s)
FINGER = [
    dict(ziel=FINN_FUSS, lang=1.3, lang_v=1.7, tau=1.3, seed=1),      # zwischen Emil und Lara auf Finn zu
    dict(ziel=LARA_FUSS, lang=0.75, lang_v=0.8, tau=1.0, seed=2),     # auf Lara zu
    dict(ziel=EMIL_FUSS, lang=0.8, lang_v=0.9, tau=1.4, seed=3),      # auf Emil zu
    dict(ziel=(0.25, -6.1), lang=1.0, lang_v=1.1, tau=1.2, seed=4),   # am Auto entlang nach hinten
    dict(ziel=(0.0, -3.3), lang=0.7, lang_v=0.8, tau=0.9, seed=5),    # nach vorn zur Schranke
]


def smooth(a, b, x):
    if b <= a:
        return 1.0 if x >= b else 0.0
    u = min(1.0, max(0.0, (x - a) / (b - a)))
    return u * u * (3 - 2 * u)


def lerp2(a, b, u):
    return (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)


def lauf_v(t, t0, t1):
    """Vision: Finns Füße beim Rennen (beschleunigt, dann gleichmäßig)."""
    d = max(t1 - t0, 1e-3)
    u = min(1.0, max(0.0, (t - t0) / d))
    s = 2.0 * u * u if u < 0.25 else 0.125 + (u - 0.25) * 0.875 / 0.75     # Anlauf, dann gleichmäßig
    return lerp2(LAUF_V[0], LAUF_V[1], s)


class Finger:
    """Ein Funkenfinger: zackiger Pfad vom Drahtende über den Asphalt; die Spitze kriecht ihn entlang."""

    def __init__(self, cfg, t_land, lang, tau, ende=None):
        rng = np.random.default_rng(cfg["seed"])
        z = np.array(cfg["ziel"], float)
        d = z - BODEN[:2]
        d /= np.linalg.norm(d)
        q = np.array([-d[1], d[0]])
        n = 24
        s = np.linspace(0.0, 1.0, n)
        quer = np.cumsum(rng.normal(0, 0.05, n)) * np.sin(np.pi * s * 0.9 + 0.1)
        self.pfad = np.array([BODEN[:2] + d * lang * si + q * qi for si, qi in zip(s, quer)])
        self.lang, self.tau, self.t_land, self.ende = lang, tau, t_land, ende
        self.rng = rng

    def anteil(self, t):
        if t < self.t_land:
            return 0.0
        u = 1.0 - math.exp(-(t - self.t_land) / self.tau)
        return min(1.0, u * (1.0 + 0.06 * math.sin(7.0 * t + self.lang * 5)))     # atmet ein wenig

    def _bei(self, a):
        k = a * (len(self.pfad) - 1)
        i = min(int(k), len(self.pfad) - 2)
        w = k - i
        p = self.pfad[i] * (1 - w) + self.pfad[i + 1] * w
        return np.array([p[0], p[1], 0.012])

    def spitze(self, t):
        return self._bei(max(0.02, self.anteil(t)))

    def punkte(self, t):
        a = self.anteil(t)
        if a <= 0.0:
            return None
        return [self._bei(a * k / 6) for k in range(1, 7)]

    def mitte(self, t):
        return self._bei(0.55 * max(0.05, self.anteil(t)))


class Plan:
    def __init__(self, T):
        self.T = T
        ev = T.ev
        self.e = {k: ev(k) for k in ("rutsch_v", "weiss_v", "anruf", "rutsch", "schritte", "strom_weg", "tippen",
                                     "senden", "zugestellt", "endkarte")}
        e = self.e
        # Vision: Finn rennt ab dem ersten „Lauf!“, der Bogen springt kurz vor weiß
        self.lauf_v0 = T.S("v02") + 0.75
        self.t_treffer_v = e["weiss_v"] - 0.3
        self._dv = self._dr = self._fv = self._fr = None

    # ------------------------------------------------------------------ Zug 2 steht
    def zug2(self, t):
        return (ZUG2_HALT, BA.GLEIS_A, 0.0)

    # ------------------------------------------------------------------ Draht
    def _draht(self, t_rutsch, t_end):
        quelle = open(os.path.join(HERE, "draht.py"), "rb").read()
        key = hashlib.sha1(quelle + repr((t_rutsch, t_end, RUTSCH)).encode()).hexdigest()[:12]
        pfad = os.path.join(HERE, "build", f"draht_{key}.pkl")
        if os.path.exists(pfad):
            with open(pfad, "rb") as fh:
                return pickle.load(fh)
        D = DR.Draht(DR.REAL, t_riss=-8.0, t_sack=-10.0, t_end=t_end, zug=None, auto=True,
                     rutsch=dict(RUTSCH, t=t_rutsch))
        os.makedirs(os.path.dirname(pfad), exist_ok=True)
        with open(pfad + ".tmp", "wb") as fh:
            pickle.dump(D, fh)
        os.replace(pfad + ".tmp", pfad)
        return D

    def draht_v(self):
        if self._dv is None:
            self._dv = self._draht(self.e["rutsch_v"], self.e["weiss_v"] + 0.6)
        return self._dv

    def draht_r(self):
        if self._dr is None:
            self._dr = self._draht(self.e["rutsch"], self.T_total() + 0.5)
        return self._dr

    def T_total(self):
        return getattr(self.T, "total", None) or self.e["endkarte"] + 4.5

    def land_v(self):
        return self.draht_v().landung.get("r2", self.e["rutsch_v"] + sum(RUTSCH["dauer"]))

    def land_r(self):
        return self.draht_r().landung.get("r2", self.e["rutsch"] + sum(RUTSCH["dauer"]))

    # ------------------------------------------------------------------ Funken und Lichtbögen
    def _liegend(self, F, t0, t1, rate_l=22, rate_r=18):
        """Ausgangslage: beide Enden knistern (links auf dem Baum, rechts auf der Haube bis zum Rutschen)."""
        F.strom(t0, t1, lambda t: ZIEL_L, rate=rate_l, v=3.0, auf=0.9, life=(0.2, 0.6))
        F.glanz(t0, t1, lambda t: ZIEL_L, "funke", 0.7, 0.8)
        rng = np.random.default_rng(5)
        t = t0 + 0.2
        while t < t1:
            F.bogen(t, t + 0.08, lambda tt: ZIEL_L + np.array([0.0, 0.0, 0.18]), lambda tt: ZIEL_L, dicke=0.015)
            t += 0.4 + 1.2 * rng.random()

    def _rutschen(self, F, D, t_r, t_land, t_aus, staerke=1.0, t_haube=None):
        """Rutschen über die Haube (Funkenspur), Aufschlag auf dem Asphalt, danach knistert das Ende am Boden.
        Ab t_haube knistert das Ende auf der Haube (Funken, bläulicher Schein, kleine Überschläge)."""
        tip = lambda t: D.punkte(t)[1][0]                         # noqa: E731
        th0 = t_r - 1.5 if t_haube is None else t_haube
        F.strom(th0, t_r, lambda t: ZIEL_R, rate=18, v=3.0, auf=0.9, life=(0.2, 0.6))
        F.glanz(th0, t_r, lambda t: ZIEL_R, "funke", 0.7, 0.8)
        F.glanz(th0, t_r, lambda t: ZIEL_R + np.array([0.0, 0.0, 0.05]), "bogen", 0.5 * staerke, 0.9)
        rng = np.random.default_rng(3)
        t = th0 + 0.1
        while t < t_r - 0.1:
            F.bogen(t, t + 0.07, lambda tt: ZIEL_R + np.array([0.0, 0.0, 0.14]), lambda tt: ZIEL_R, dicke=0.012)
            t += 0.45 + 1.2 * rng.random()
        F.strom(t_r, t_land, tip, rate=260, v=3.2, auf=0.5, life=(0.2, 0.55), richtung=(0.6, 0.3, 0.0))
        F.glanz(t_r, t_land, tip, "bogen", 1.0, 0.6)
        F.bogen(t_r + 0.1, t_r + 0.3, lambda t: tip(t) + np.array([0.0, 0.0, 0.25]), tip, dicke=0.02)
        F.stoss(t_land, BODEN, n=int(110 * staerke), v=8.5, auf=0.55, life=(0.4, 1.1))
        F.glanz(t_land - 0.01, t_land + 0.22, lambda t: BODEN + np.array([0, 0, 0.3]), "blitz", 1.7 * staerke, 0.3)
        F.bogen(t_land - 0.02, t_land + 0.12, lambda t: BODEN + np.array([0.0, 0.0, 0.9]), lambda t: BODEN,
                dicke=0.05)
        F.strom(t_land, t_aus, lambda t: BODEN, rate=45, v=3.5, auf=1.0, life=(0.2, 0.6))
        F.glanz(t_land + 0.2, t_aus, lambda t: BODEN, "funke", 0.9, 0.8)

    def _finger(self, F, fingers, t_aus, rate=70, arcs=True, seed=11):
        rng = np.random.default_rng(seed)
        for fi in fingers:
            F.strom(fi.t_land, t_aus, fi.punkte, rate=rate, v=1.6, auf=1.1, life=(0.1, 0.3), streu=0.6)
            F.strom(fi.t_land, t_aus, fi.spitze, rate=rate * 0.6, v=2.4, auf=1.0, life=(0.15, 0.4))
            F.glanz(fi.t_land + 0.05, t_aus, fi.spitze, "bogen", 0.75, 0.75)
            if not arcs:
                continue
            t = fi.t_land + 0.1 + 0.3 * rng.random()
            while t < t_aus - 0.05:
                F.bogen(t, min(t + 0.1, t_aus), fi.mitte, fi.spitze, dicke=0.014)
                t += 0.35 + 0.7 * rng.random()

    def funken_v(self):
        if self._fv is not None:
            return self._fv
        e = self.e
        F = FU.Funken(seed=31)
        D = self.draht_v()
        land = self.land_v()
        aus = e["weiss_v"] + 0.15
        self._liegend(F, -0.5, aus)
        self._rutschen(F, D, e["rutsch_v"], land, aus, 1.1, t_haube=-0.5)
        # die Finger wachsen schneller als in Wirklichkeit; der erste jagt Finn
        self.finger_v = [Finger(c, land, c["lang_v"], c["tau"] * 0.6) for c in FINGER[1:]]
        self._finger(F, self.finger_v, aus, rate=80)
        jaeger = self.jaeger_v
        F.strom(land, aus, jaeger, rate=260, v=2.2, auf=1.0, life=(0.12, 0.35), streu=0.7)
        F.glanz(land + 0.05, aus, jaeger, "bogen", 1.1, 0.6)
        rng = np.random.default_rng(9)
        t = land + 0.15
        while t < aus:
            F.bogen(t, t + 0.09, lambda tt: self._jaeger_hinter(tt), jaeger, dicke=0.018)
            t += 0.22 + 0.25 * rng.random()
        # Bogen springt vom Boden hoch zu Finn -> weiß
        th = self.t_treffer_v
        F.bogen(th, aus, jaeger, self.vor_finn_v, dicke=0.045)
        F.bogen(th + 0.06, aus, jaeger, lambda t: self.vor_finn_v(t) + np.array([0.15, 0.0, 0.1]), dicke=0.03)
        F.glanz(th - 0.02, aus, self.vor_finn_v, "blitz", 2.2, 0.25)
        F.stoss(th, jaeger(th), n=60, v=6.0, auf=1.2, life=(0.3, 0.8))
        F.rechnen()
        self._fv = F
        return F

    # Vision: der Jäger-Finger läuft vom Drahtende auf Finns Füße zu und überholt ihn kurz vor dem Treffer
    def finn_v(self, t):
        x, y = lauf_v(t, self.lauf_v0, self.e["weiss_v"] + 0.2)
        return np.array([x, y, 0.0])

    def jaeger_v(self, t):
        land, th = self.land_v(), self.t_treffer_v
        if t < land:
            return BODEN.copy()
        f0 = np.array([FINN_FUSS[0], FINN_FUSS[1], 0.0])
        richtung = (f0 - BODEN) / np.linalg.norm(f0 - BODEN)
        bis_lauf = BODEN + richtung * 1.2 * (1 - math.exp(-(t - land) / 0.5))      # kriecht auf Finn zu
        if t <= self.lauf_v0:
            p = bis_lauf
        else:
            start = BODEN + richtung * 1.2 * (1 - math.exp(-(self.lauf_v0 - land) / 0.5))
            ziel = self.finn_v(th) + self._laufrichtung() * 0.75                      # vor Finns Füßen
            u = smooth(self.lauf_v0, th, t) ** 2.0
            p = start + (ziel - start) * u
            p = p + self._quer(t) * 0.12 * math.sin(math.pi * u)
            if t > th:
                p = ziel
        return np.array([p[0], p[1], 0.012])

    def _jaeger_hinter(self, t):
        return self.jaeger_v(max(self.land_v(), t - 0.18))

    def _laufrichtung(self):
        a, b = np.array(LAUF_V[0] + (0.0,)), np.array(LAUF_V[1] + (0.0,))
        return (b - a) / np.linalg.norm(b - a)

    def _quer(self, t):
        d = self._laufrichtung()
        return np.array([-d[1], d[0], 0.0]) * math.sin(9.0 * t)

    def vor_finn_v(self, t):
        """Ziel des hochspringenden Bogens: knapp vor und unter Finns Augen."""
        p = self.finn_v(t) + self._laufrichtung() * 0.45
        return np.array([p[0], p[1], AUGE - 0.55])

    def funken_r(self):
        if self._fr is not None:
            return self._fr
        e = self.e
        F = FU.Funken(seed=47)
        D = self.draht_r()
        land = self.land_r()
        aus = e["strom_weg"]
        self._liegend(F, max(0.0, e["weiss_v"] - 0.2), aus)
        self._rutschen(F, D, e["rutsch"], land, aus, t_haube=max(0.0, e["weiss_v"] - 0.2))
        self.finger_r = [Finger(c, land, c["lang"], c["tau"]) for c in FINGER]
        self._finger(F, self.finger_r, aus, rate=60)
        # Strom weg: ein letztes Aufzucken an beiden Enden, dann nichts mehr
        F.stoss(aus - 0.02, BODEN, n=24, v=4.0, auf=1.0, life=(0.3, 0.7))
        F.glanz(aus - 0.05, aus + 0.06, lambda t: BODEN + np.array([0, 0, 0.2]), "blitz", 1.0, 0.3)
        F.stoss(aus - 0.02, ZIEL_L, n=12, v=3.0, auf=1.0, life=(0.3, 0.6))
        F.rechnen()
        self._fr = F
        return F

    # ------------------------------------------------------------------ Ereignisse für den Ton
    def ton_ereignisse(self):
        """[(zeit, art, stärke)] für sound.py."""
        e = self.e
        out = [(e["rutsch_v"], "rutsch", 1.0), (self.land_v(), "aufschlag", 1.0), (self.t_treffer_v, "bogen", 1.2),
               (e["rutsch"], "rutsch", 1.0), (self.land_r(), "aufschlag", 1.0), (e["strom_weg"], "strom_weg", 1.0)]
        return sorted(out)

    def knister_bereiche(self):
        """[(t0, t1, stärke)]: Dauerknistern (Enden am Boden, Finger)."""
        e = self.e
        return [(0.0, self.land_v(), 0.35), (self.land_v(), e["weiss_v"], 1.0),
                (e["weiss_v"], self.land_r(), 0.35), (self.land_r(), e["strom_weg"], 0.85)]

    # ------------------------------------------------------------------ Lichter
    def licht_r(self, t):
        """Blinklichter und Schrankenlampen: an, bis der Strom weg ist (Wirklichkeit)."""
        return t < self.e["strom_weg"]


def welt(c, P, vision):
    """Alle bewegten Dinge einer Einstellung (Vision oder Wirklichkeit): Zug 2 steht, Schranken unten, Lichter,
    Auto steht, Transporter dahinter, Draht und Funken (effekte.py)."""
    import effekte as EF
    c.auto_fn = lambda t: (SX, BA.HALT_Y, 0.0)
    c.auto_nick = None
    c.loc_fn("zug2", P.zug2)
    c.loc_fn("zug1", lambda t: (-900.0, BA.GLEIS_B, 0.0))
    c.loc_fn("laster", lambda t: (SX, 400.0, 0.0))
    y_van = BA.HALT_Y - AUTO_HALB - 1.4 - VAN_VORN
    c.loc_fn("transporter", lambda t: (SX, y_van, 0.0))
    for nm in ("schranke_s_r", "schranke_n_r", "schranke_s_l", "schranke_n_l"):
        c.rot_fn(nm, 1, lambda t: 0.0)
    an = (lambda t: True) if vision else P.licht_r
    c.blink = an
    c.schranke_licht = an
    c.mat_fn["SchrankeLicht_sl"] = lambda t: EF.LAMPE_KAPUTT
    c.flare = {"zug2": 0.0}
    c.uhr = "0822"
    EF.einrichten(c, P.draht_v() if vision else P.draht_r(), P.funken_v() if vision else P.funken_r())
