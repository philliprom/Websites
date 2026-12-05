"""Bewegungsplan am Bahnübergang (Teil 2): Wolffs Auto, Laster, Transporter, Züge, Schranken, Lichter.
Alle Zeiten kommen aus der Zeitleiste (Ereignisse in timeline.py), alle Orte aus set_bahn.py.

Vision (Sekunde 0 bis Aufprall): Auto steht auf Gleis B unter der Nordschranke, fährt rückwärts in den Transporter,
Zug 1 kommt von links (bremst, ca. 16 m/s) und trifft die linke Seite.
Wirklichkeit: Anfahrt mit 13 m/s, Halt an der Haltlinie, Transporter hupt, Wolff rollt an, Handbremse, Schranken zu,
Zug 1 donnert auf Gleis B vorbei (31 m/s), Schranken bleiben unten, Zug 2 kommt von rechts auf Gleis A.
"""
import math

import set_bahn as BA

SX = BA.SPUR_X
AUTO_HALB = 2.28          # Mitte bis Stoßstange (hinten); vorn 2.32
VAN_VORN = 2.75           # Transporter: Mitte bis Front
V_FAHRT = 13.0            # Anfahrt (m/s)
T_BREMS = 4.0             # Bremsweg-Dauer vor dem Halt
V_ZUG_V = 16.0            # Vision: Zug bremst schon
V_ZUG1 = 31.0             # Wirklichkeit: Zug 1 ungebremst
V_ZUG2 = 24.0
ZUG2_ENDE = 17.0          # Zugspitze (x) von Zug 2, wenn die Endkarte kommt (Bild friert ein)
LASTER_STOP = BA.SCHRANKE_N - 0.2 + BA.LASTER_HECK      # Heck 0,2 m vor der Nordschranke: steht auf dem Übergang
LASTER_VOR = LASTER_STOP + 2.5                           # rückt nach dem Hupen etwas vor (Lücke lockt Wolff)


def smooth(a, b, x):
    if b <= a:
        return 1.0 if x >= b else 0.0
    u = min(1.0, max(0.0, (x - a) / (b - a)))
    return u * u * (3 - 2 * u)


def ease_in(a, b, x):
    u = min(1.0, max(0.0, (x - a) / max(b - a, 1e-6)))
    return u * u


class Plan:
    def __init__(self, T):
        self.T = T
        ev = T.ev
        self.e = {k: ev(k) for k in ("schranke_v", "rueck_v", "rumms_v", "aufprall_v", "schule", "sprung1", "kurve",
                                     "hupe", "anfahren", "blinken", "handbremse", "schranke_ab", "zug1", "tuer", "lauf",
                                     "unter", "stecken", "horn2", "endkarte")}
        e = self.e
        self.t_stop = T.S("w11") + 1.3                       # Auto steht hinter der Haltlinie
        self.t_go = e["sprung1"] - 2.0                       # Fahrt beginnt (vor der Zeitsprung-Karte)
        dist = V_FAHRT * (self.t_stop - self.t_go - T_BREMS) + V_FAHRT * T_BREMS / 2
        self.y_start = BA.WARTE_Y - dist

    # ------------------------------------------------------------------ Vision
    def auto_v(self, t):
        e = self.e
        zur = 0.55 * ease_in(e["rueck_v"], e["rumms_v"], t)
        if t > e["rumms_v"]:   # Rückprall nach dem Aufprall
            zur -= 0.06 * math.sin(math.pi * min(1.0, (t - e["rumms_v"]) / 0.35))
        return (SX, BA.VISION_Y - zur, 0.0)

    def nick_v(self, t):
        e = self.e
        if e["rumms_v"] <= t < e["rumms_v"] + 0.5:
            u = t - e["rumms_v"]
            return 2.2 * math.exp(-u / 0.12) * math.cos(2 * math.pi * 3.5 * u)
        return 0.0

    def transporter_v(self, t):
        e = self.e
        schub = 0.14 * (1 - (1 - min(1.0, max(0.0, (t - e["rumms_v"]) / 0.2))) ** 2) if t > e["rumms_v"] else 0.0
        vorn = BA.VISION_Y - AUTO_HALB - 0.55 - 0.08        # Front des Transporters: knapp hinter dem Auto
        return (SX, vorn - VAN_VORN - schub, 0.0)

    def zug1_v(self, t):
        """Zugspitze erreicht die linke Autoseite (x = SX - 0.95) genau beim Aufprall."""
        x = SX - 0.95 - V_ZUG_V * (self.e["aufprall_v"] - t)
        return (min(x, SX - 0.95), BA.GLEIS_B, 0.0)

    def schranke_n_r_v(self, t):
        """Nordschranke (rechte Spur) fällt in Sekunde 0 auf die Motorhaube und federt nach."""
        a = self.e["schranke_v"]
        if t < a:
            return 32.0 * (1 - ((t + 0.25) / (a + 0.25)) ** 2)
        u = t - a
        return 4.0 * math.exp(-u / 0.12) * abs(math.sin(2 * math.pi * 3.0 * u)) + 0.4

    # ------------------------------------------------------------------ Wirklichkeit
    def auto_y(self, t):
        e = self.e
        if t <= self.t_go:
            return self.y_start
        if t < self.t_stop - T_BREMS:
            return self.y_start + V_FAHRT * (t - self.t_go)
        if t < self.t_stop:
            r = self.t_stop - t
            return BA.WARTE_Y - 0.5 * V_FAHRT / T_BREMS * r * r
        if t < e["anfahren"]:
            return BA.WARTE_Y
        weg = BA.HALT_Y - 0.22 - BA.WARTE_Y
        if t < e["handbremse"]:
            return BA.WARTE_Y + weg * ease_in(e["anfahren"], e["handbremse"], t)
        return BA.HALT_Y - 0.22 + 0.22 * (1 - (1 - min(1.0, (t - e["handbremse"]) / 0.22)) ** 2)

    def auto_r(self, t):
        return (SX, self.auto_y(t), 0.0)

    def nick_r(self, t):
        e = self.e
        if self.t_stop - 0.6 <= t < self.t_stop + 0.5:          # sanftes Bremsen an der Haltlinie
            u = t - (self.t_stop - 0.6)
            return -0.9 * math.sin(math.pi * min(1.0, u / 1.1))
        if e["handbremse"] <= t < e["handbremse"] + 0.8:        # Handbremse: Auto nickt kräftig
            u = t - e["handbremse"]
            return -2.6 * math.exp(-u / 0.2) * math.cos(2 * math.pi * 2.2 * u)
        return 0.0

    def laster_r(self, t):
        """Fährt vor dem Auto her, steht dann mit dem Heck auf dem Übergang; rückt nach dem Hupen etwas vor; nach Zug 1
        fährt er langsam weiter."""
        e = self.e
        if t < self.t_stop - 1.0:
            y = self.auto_y(t + 1.0) - BA.WARTE_Y + LASTER_STOP
        elif t < e["hupe"] + 0.3:
            y = LASTER_STOP
        elif t < e["zug1"] + 3.2:
            y = LASTER_STOP + (LASTER_VOR - LASTER_STOP) * smooth(e["hupe"] + 0.3, e["hupe"] + 2.6, t)
        else:
            u = t - (e["zug1"] + 3.2)
            y = LASTER_VOR + 0.5 * 0.8 * u * u
        return (SX, y, 0.0)

    def transporter_r(self, t):
        """Folgt dem Auto mit 1 s Abstand, hält 1,4 m dahinter, rollt beim Anfahren nach."""
        y = self.auto_y(t - 0.9) - AUTO_HALB - 1.4 - VAN_VORN
        return (SX, y, 0.0)

    def zug1_r(self, t):
        return (V_ZUG1 * (t - self.e["zug1"]), BA.GLEIS_B, 0.0)

    def zug2_r(self, t):
        """Kommt von rechts (Front zeigt nach -x), friert bei der Endkarte ein."""
        tt = min(t, self.e["endkarte"])
        return (ZUG2_ENDE + V_ZUG2 * (self.e["endkarte"] - tt), BA.GLEIS_A, 0.0)

    def schranke_r(self, seite, t):
        """Winkel (Grad) eines Schrankenbaums; seite 's'/'n'. Rechts positiv = offen (links wird gespiegelt)."""
        a = self.e["schranke_ab"] + (0.0 if seite == "s" else 0.9)
        return BA.OFFEN * (1 - smooth(a, a + 2.6, t))

    def blink_r(self, t):
        return t >= self.e["blinken"]

    def lampen_r(self, t):
        return t >= self.e["schranke_ab"]


def welt_vision(c, P):
    """Alle bewegten Dinge der Vision in einer Einstellung."""
    c.auto_fn = P.auto_v
    c.auto_nick = P.nick_v
    c.loc_fn("transporter", P.transporter_v)
    c.loc_fn("zug1", P.zug1_v)
    c.rot_fn("schranke_n_r", 1, P.schranke_n_r_v)
    for nm in ("schranke_n_l", "schranke_s_r", "schranke_s_l"):
        c.rot_fn(nm, 1, lambda t: 0.0)
    c.loc_fn("laster", lambda t: (SX, BA.LASTER_Y, 0.0))
    c.blink = lambda t: True
    c.schranke_licht = lambda t: True
    c.flare = {"zug1": 1.0}
    c.uhr = "0821"


def welt_real(c, P, flare1=1.0, flare2=1.0):
    c.auto_fn = P.auto_r
    c.auto_nick = P.nick_r
    c.loc_fn("laster", P.laster_r)
    c.loc_fn("transporter", P.transporter_r)
    c.loc_fn("zug1", P.zug1_r)
    c.loc_fn("zug2", P.zug2_r)
    for seite in ("s", "n"):
        c.rot_fn(f"schranke_{seite}_r", 1, lambda t, s=seite: P.schranke_r(s, t))
        c.rot_fn(f"schranke_{seite}_l", 1, lambda t, s=seite: -P.schranke_r(s, t))
    c.blink = P.blink_r
    c.schranke_licht = P.lampen_r
    c.flare = {"zug1": flare1, "zug2": flare2}
