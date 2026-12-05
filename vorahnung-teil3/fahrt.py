"""Bewegungsplan am Bahnübergang (Teil 3): Zug 2, Fahrdraht, Funken, Lichtbögen, Lampen. Schranken bleiben unten.
Alle Zeiten kommen aus der Zeitleiste (Ereignisse in timeline.py), alle Orte aus set_bahn.py und draht.py.

Vision (Sekunde 0 bis weiß): Zug 2 bremst mit Funken durch den Übergang; der Stromabnehmer (hinterer Wagen) reißt bei
x = +1,2 den Fahrdraht ab: Blitz, das linke Stück peitscht auf das Ende des linken Südschrankenbaums, Funken laufen den
Baum entlang zu Emils Händen -> weiß.
Wirklichkeit: Zug 2 kommt mit Notbremsung (ca. 20 m/s); nach der Rettung ist die Zugspitze an Laras Platz vorbei
(13 m/s), Lichtbögen am Stromabnehmer über dem Übergang, der Zug steht 10 s später hinter dem Übergang. Danach sackt der
Draht durch und knistert, reißt, schlägt auf den Schrankenbaum (Emils Hände) und auf Wolffs Motorhaube.
"""
import math

import numpy as np

import draht as DR
import funken as FU
import set_bahn as BA

SX = BA.SPUR_X
AUTO_HALB = 2.28          # Mitte bis Stoßstange (hinten); vorn 2.32
VAN_VORN = 2.75           # Transporter: Mitte bis Front
SA_X = BA.ZUG2_SA         # Stromabnehmer (lokal, Front bei 0, Wagen nach −x)
ZUG_L = BA.ZUG2_LAENGE
LARA_X = 1.25             # Laras Platz im Gleis (Schuh in der Rille)
V_VORBEI, A_BREMS = 13.0, 1.3       # Wirklichkeit: an Laras Platz 13 m/s, Notbremsung 1,3 m/s²
V_RISS_V, A_BREMS_V = 10.0, 2.0     # Vision: beim Riss 10 m/s
RAD_X = None              # lokale x der Räder (aus set_bahn)
BOOM_HAND = (-3.1, -2.5)            # Vision: Emils Hände auf dem linken Baum (x: links, rechts)
LAMPEN_SL = (-3.45, -2.15, -0.85)   # Lampen auf dem linken Südschrankenbaum (Welt-x)


def smooth(a, b, x):
    if b <= a:
        return 1.0 if x >= b else 0.0
    u = min(1.0, max(0.0, (x - a) / (b - a)))
    return u * u * (3 - 2 * u)


class Plan:
    def __init__(self, T):
        self.T = T
        ev = T.ev
        self.e = {k: ev(k) for k in ("riss_v", "weiss_v", "start_r", "lauf", "raus", "sprung", "vorbei", "halt",
                                     "sack", "schnitt", "riss", "anruf", "endkarte")}
        self._dv = self._dr = self._fv = self._fr = None

    # ------------------------------------------------------------------ Zug 2 (Front nach −x)
    def zug2_front_v(self, t):
        s = min(t - self.e["riss_v"], V_RISS_V / A_BREMS_V)
        return 1.2 + SA_X - V_RISS_V * s + 0.5 * A_BREMS_V * s * s

    def zug2_front_r(self, t):
        s = min(t - self.e["vorbei"], V_VORBEI / A_BREMS)
        return LARA_X - V_VORBEI * s + 0.5 * A_BREMS * s * s

    def zug2_v(self, t):
        return (self.zug2_front_v(t), BA.GLEIS_A, 0.0)

    def zug2_r(self, t):
        return (self.zug2_front_r(t), BA.GLEIS_A, 0.0)

    def zug_geschw(self, front, t):
        return (front(t + 0.01) - front(t - 0.01)) / 0.02

    def sa_x(self, front, t):
        """Welt-x des Stromabnehmers (Zug fährt mit der Front nach −x: lokal −x = Welt +x)."""
        return front(t) - SA_X

    # ------------------------------------------------------------------ Draht
    def draht_v(self):
        if self._dv is None:
            e = self.e
            self._dv = DR.Draht(DR.VISION, t_riss=e["riss_v"], zug=self.zug2_front_v, auto=True,
                                t_start=e["riss_v"] - 0.3, t_end=e["weiss_v"] + 0.5)
        return self._dv

    def knister_zeiten(self):
        e = self.e
        rng = np.random.default_rng(23)
        t, out = e["sack"] + 0.6, []
        while t < e["riss"] - 0.25:
            out.append(round(t, 3))
            t += 0.35 + 0.8 * rng.random()
        return out

    def draht_r(self):
        if self._dr is None:
            e = self.e
            self._dr = DR.Draht(DR.REAL, t_riss=e["riss"], t_sack=e["sack"], knister=self.knister_zeiten(),
                                zug=self.zug2_front_r, auto=True, t_end=e["endkarte"] + 0.5)
        return self._dr

    # ------------------------------------------------------------------ Funken und Lichtbögen
    def _raeder(self, front, t, nah=(-30.0, 30.0)):
        """Welt-Punkte der Rad-Schiene-Kontakte von Zug 2 im Bereich nah (x)."""
        xf = front(t)
        pts = [(xf - lx, sy * BA.SPUR, 0.03) for lx in BA.ZUG2_RAEDER for sy in (-1, 1)]
        return [p for p in pts if nah[0] < p[0] < nah[1]]

    def _bremsfunken(self, F, front, t0, t1, rate=650.0):
        def basis(t):
            return (0.55 * self.zug_geschw(front, t), 0.0, 0.0)
        F.strom(t0, t1, lambda t: self._raeder(front, t, nah=(-16.0, 16.0)), rate=rate, v=8.0, auf=0.55, streu=0.8,
                richtung=(1.4, 0.0, 0.0), life=(0.2, 0.55), basis_fn=basis)
        F.dach = lambda tt: (front(tt), front(tt) + ZUG_L) if np.ndim(tt) == 0 else \
            (np.vectorize(front)(tt), np.vectorize(front)(tt) + ZUG_L)

    def funken_v(self):
        if self._fv is not None:
            return self._fv
        e = self.e
        F = FU.Funken(seed=31)
        D = self.draht_v()
        front = self.zug2_front_v
        self._bremsfunken(F, front, -0.5, e["weiss_v"] + 0.2)
        # Stromabnehmer am Draht: Lichtbögen und Funkenregen bis zum Riss
        sa = lambda t: (self.sa_x(front, t), 0.0, 5.46)               # noqa: E731
        sa_draht = lambda t: (self.sa_x(front, t) + 0.15, 0.0, 5.52)  # noqa: E731
        F.strom(-0.2, e["riss_v"], lambda t: sa(t), rate=70, v=3.5, auf=-0.2, life=(0.4, 0.9),
                basis_fn=lambda t: (0.4 * self.zug_geschw(front, t), 0, 0))
        for k in range(4):
            a = 0.05 + k * (e["riss_v"] - 0.05) / 4
            F.bogen(a, a + 0.22, lambda t: (sa(t)[0] - 0.1, 0.0, 5.05), sa_draht, dicke=0.03)
        F.glanz(-0.2, e["riss_v"], sa, "bogen", 0.8, 0.9)
        # Riss: Blitz und Funkenregen
        p_riss = (1.2, 0.0, 5.5)
        F.stoss(e["riss_v"], p_riss, n=70, v=8.0, auf=0.2, life=(0.5, 1.1))
        F.glanz(e["riss_v"] - 0.01, e["riss_v"] + 0.18, lambda t: p_riss, "blitz", 1.6, 0.3)
        F.bogen(e["riss_v"] - 0.03, e["riss_v"] + 0.12, lambda t: (1.0, 0.0, 5.0), lambda t: p_riss, dicke=0.05)
        # die fallende Spitze zieht Funken
        tip_l = lambda t: D.punkte(t)[0][-1]                          # noqa: E731
        land = D.landung.get("l", e["riss_v"] + DR.VISION["fall_l"])
        F.strom(e["riss_v"], land, tip_l, rate=90, v=2.0, life=(0.3, 0.7))
        F.glanz(e["riss_v"], land, tip_l, "funke", 0.9, 0.5)
        # Aufschlag am Ende des Baums, Funken laufen zu Emils Händen
        ziel = np.array(DR.VISION["ziel_l"])
        F.stoss(land, ziel, n=80, v=7.5, auf=0.6, life=(0.4, 1.0))
        F.glanz(land - 0.01, land + 0.15, lambda t: ziel, "blitz", 1.3, 0.3)

        def lauf(t):
            u = smooth(land + 0.1, e["weiss_v"], t)
            return np.array([ziel[0] + (BOOM_HAND[1] - ziel[0]) * u, BA.SCHRANKE_S, DR.BAUM_OBEN])
        F.strom(land, e["weiss_v"] + 0.1, lauf, rate=220, v=4.0, auf=0.9, life=(0.25, 0.6))
        F.glanz(land, e["weiss_v"] + 0.1, lauf, "bogen", 1.0, 0.7)
        F.bogen(land, e["weiss_v"] + 0.1, lambda t: ziel, lauf, dicke=0.02)
        for lx in LAMPEN_SL:              # Lampen platzen, wenn die Funken vorbeilaufen
            if lx > ziel[0] or lx < BOOM_HAND[1]:
                continue
            u = (lx - ziel[0]) / (BOOM_HAND[1] - ziel[0])
            tl = land + 0.1 + (e["weiss_v"] - land - 0.1) * (0.5 - 0.5 * math.cos(math.pi * min(1, u)))
            p = (lx, BA.SCHRANKE_S, 1.08)
            F.stoss(tl, p, n=16, v=4.0, auf=0.8, life=(0.3, 0.7))
            F.glanz(tl, tl + 0.12, lambda t, p=p: p, "lampe", 1.4, 0.2)
        # rechtes Stück auf dem rechten Baum
        land_r = D.landung.get("r", e["riss_v"] + DR.VISION["fall_r"])
        zr = np.array(DR.VISION["ziel_r"])
        F.stoss(land_r, zr, n=40, v=6.0, auf=0.6, life=(0.3, 0.9))
        F.strom(land_r, e["weiss_v"] + 0.1, lambda t: zr, rate=40, v=3.0, auf=0.8, life=(0.2, 0.5))
        F.glanz(land_r, e["weiss_v"] + 0.1, lambda t: zr, "funke", 0.9, 0.6)
        F.rechnen()
        self._fv = F
        return F

    def funken_r(self):
        if self._fr is not None:
            return self._fr
        e = self.e
        F = FU.Funken(seed=47)
        D = self.draht_r()
        front = self.zug2_front_r
        self._bremsfunken(F, front, e["start_r"], e["halt"] - 0.4, rate=520.0)
        # Lichtbögen am Stromabnehmer, während er unter dem Übergang durchfährt (beschädigt den Draht)
        sa = lambda t: (self.sa_x(front, t), 0.0, 5.46)               # noqa: E731
        t_sa = [self._zeit_bei(front, x) for x in (7.0, -7.0)]
        a, b = min(t_sa), max(t_sa)
        F.strom(a, b, sa, rate=110, v=3.5, auf=-0.2, life=(0.4, 1.0))
        F.glanz(a, b, sa, "bogen", 1.0, 0.9)
        for k in range(6):
            tk = a + (b - a) * (k + 0.5) / 6
            F.bogen(tk, tk + 0.2, lambda t: (sa(t)[0], 0.0, 4.95), lambda t: (sa(t)[0] + 0.25, 0.0, 5.52), dicke=0.035)
        tm = self._zeit_bei(front, -0.5)
        F.glanz(tm - 0.02, tm + 0.15, lambda t: (-0.5, 0.0, 5.5), "blitz", 1.3, 0.3)
        F.stoss(tm, (-0.5, 0.0, 5.5), n=50, v=6.0, auf=0.0, life=(0.5, 1.1))
        self.t_schaden = tm
        # Knistern am Bruch (gleiche Zeiten wie die Stöße im Draht)
        bruch = lambda t: D.bruch(t)                                  # noqa: E731
        for tk in self.knister_zeiten():
            F.stoss(tk, bruch(tk), n=18, v=3.5, auf=-0.4, life=(0.4, 0.9))
            F.bogen(tk, tk + 0.14, lambda t: bruch(t) + np.array([0.0, 0.0, 0.4]), bruch, dicke=0.03)
            F.glanz(tk, tk + 0.16, bruch, "bogen", 1.1, 0.4)
        F.strom(e["sack"] + 0.4, e["riss"], bruch, rate=14, v=1.5, auf=-0.5, life=(0.6, 1.2))
        F.glanz(e["sack"] + 0.4, e["riss"], bruch, "funke", 0.45, 0.8)              # Glutpunkt am Bruch
        # Riss
        p_riss = D.riss_pos if D.riss_pos is not None else np.array([-0.53, 0.0, 4.1])
        F.stoss(e["riss"], p_riss, n=70, v=8.0, auf=0.1, life=(0.5, 1.1))
        F.glanz(e["riss"] - 0.01, e["riss"] + 0.2, lambda t: p_riss, "blitz", 1.6, 0.3)
        F.bogen(e["riss"] - 0.02, e["riss"] + 0.1, lambda t: p_riss + np.array([0.3, 0.0, 0.0]),
                lambda t: p_riss - np.array([0.3, 0.0, 0.0]), dicke=0.05)
        tip_l = lambda t: D.punkte(t)[0][-1]                          # noqa: E731
        tip_r = lambda t: D.punkte(t)[1][0]                           # noqa: E731
        land_l = D.landung.get("l", e["riss"] + DR.REAL["fall_l"])
        land_r = D.landung.get("r", e["riss"] + DR.REAL["fall_r"])
        F.strom(e["riss"], land_l, tip_l, rate=80, v=2.0, life=(0.3, 0.7))
        F.strom(e["riss"], land_r, tip_r, rate=80, v=2.0, life=(0.3, 0.7))
        # Aufschlag links auf dem Schrankenbaum (wo Emils Hände lagen), Lampen platzen
        zl, zr = np.array(DR.REAL["ziel_l"]), np.array(DR.REAL["ziel_r"])
        F.stoss(land_l, zl, n=90, v=8.0, auf=0.6, life=(0.4, 1.1))
        F.glanz(land_l - 0.01, land_l + 0.2, lambda t: zl, "blitz", 1.5, 0.3)
        self.lampen_aus = land_l + 0.12
        for k, lx in enumerate(LAMPEN_SL):
            tl = land_l + 0.04 + 0.07 * abs(lx - zl[0])
            p = (lx, BA.SCHRANKE_S, 1.08)
            F.stoss(tl, p, n=14, v=4.0, auf=0.8, life=(0.3, 0.7))
            F.glanz(tl, tl + 0.12, lambda t, p=p: p, "lampe", 1.5, 0.2)
        F.strom(land_l, e["endkarte"] + 0.3, lambda t: zl, rate=22, v=3.0, auf=0.9, life=(0.2, 0.6))
        F.glanz(land_l + 0.2, e["endkarte"] + 0.3, lambda t: zl, "funke", 0.7, 0.8)
        rng = np.random.default_rng(5)
        t = land_l + 0.3
        while t < e["endkarte"]:
            F.bogen(t, t + 0.08, lambda tt: zl + np.array([0.0, 0.0, 0.18]), lambda tt: zl, dicke=0.015)
            t += 0.4 + 1.2 * rng.random()
        # rechts auf der Motorhaube
        F.stoss(land_r, zr, n=70, v=7.0, auf=0.6, life=(0.4, 1.0))
        F.glanz(land_r - 0.01, land_r + 0.18, lambda t: zr, "blitz", 1.4, 0.3)
        F.strom(land_r, e["endkarte"] + 0.3, lambda t: zr, rate=18, v=3.0, auf=0.9, life=(0.2, 0.6))
        F.glanz(land_r + 0.2, e["endkarte"] + 0.3, lambda t: zr, "funke", 0.7, 0.8)
        t = land_r + 0.5
        while t < e["endkarte"]:
            F.bogen(t, t + 0.08, lambda tt: zr + np.array([0.0, 0.0, 0.15]), lambda tt: zr, dicke=0.015)
            t += 0.5 + 1.4 * rng.random()
        F.rechnen()
        self._fr = F
        return F

    def _zeit_bei(self, front, x_sa):
        """Zeit, zu der der Stromabnehmer bei Welt-x x_sa ist (Wirklichkeit)."""
        lo, hi = self.e["vorbei"], self.e["halt"]
        for _ in range(50):
            m = 0.5 * (lo + hi)
            if self.sa_x(front, m) > x_sa:
                lo = m
            else:
                hi = m
        return 0.5 * (lo + hi)

    # ------------------------------------------------------------------ Ereignisse für den Ton
    def ton_ereignisse(self):
        """[(zeit, art, stärke)] für sound.py."""
        out = []
        e = self.e
        Dv, Dr = self.draht_v(), self.draht_r()
        self.funken_v()
        self.funken_r()
        out.append((e["riss_v"], "riss", 1.0))
        out.append((Dv.landung.get("l", e["riss_v"] + 0.72), "aufschlag", 1.0))
        out.append((Dv.landung.get("r", e["riss_v"] + 0.8), "aufschlag", 0.6))
        out.append((self.t_schaden, "bogen", 1.0))
        for tk in self.knister_zeiten():
            out.append((tk, "knister", 0.7))
        out.append((e["riss"], "riss", 1.0))
        out.append((Dr.landung.get("l", e["riss"] + 0.78), "aufschlag", 1.0))
        out.append((Dr.landung.get("r", e["riss"] + 0.9), "aufschlag", 0.85))
        out.append((self.lampen_aus, "lampen", 0.8))
        return sorted(out)

    # ------------------------------------------------------------------ Lampen
    def lampen_sl_v(self, t):
        """Lampen des linken Südbaums in der Vision: an, bis die Funken sie erreichen."""
        return t < self.e["weiss_v"] - 0.3

    def lampen_sl_r(self, t):
        return t < getattr(self, "lampen_aus", 1e9)


def welt(c, P, vision):
    """Alle bewegten Dinge einer Einstellung (Vision oder Wirklichkeit): Zug 2, Schranken unten, Lichter, Auto steht,
    Transporter dahinter, Draht und Funken (effekte.py)."""
    import effekte as EF
    c.auto_fn = lambda t: (SX, BA.HALT_Y, 0.0)
    c.auto_nick = None
    c.loc_fn("zug2", P.zug2_v if vision else P.zug2_r)
    c.loc_fn("zug1", lambda t: (-900.0, BA.GLEIS_B, 0.0))
    c.loc_fn("laster", lambda t: (SX, 400.0, 0.0))
    y_van = BA.HALT_Y - AUTO_HALB - 1.4 - VAN_VORN
    c.loc_fn("transporter", lambda t: (SX, y_van, 0.0))
    for nm in ("schranke_s_r", "schranke_n_r"):
        c.rot_fn(nm, 1, lambda t: 0.0)
    for nm in ("schranke_s_l", "schranke_n_l"):
        c.rot_fn(nm, 1, lambda t: 0.0)
    c.blink = lambda t: True
    c.schranke_licht = lambda t: True
    sl = P.lampen_sl_v if vision else P.lampen_sl_r
    if not vision:
        P.funken_r()               # setzt P.lampen_aus
    c.mat_fn["SchrankeLicht_sl"] = lambda t: EF.BLINK_AN if sl(t) else EF.LAMPE_KAPUTT
    c.flare = {"zug2": 0.0 if vision else (lambda t: 1.0 if t < P.e["vorbei"] + 0.3 else 0.0)}
    c.uhr = "0822"
    EF.einrichten(c, P.draht_v() if vision else P.draht_r(), P.funken_v() if vision else P.funken_r())
