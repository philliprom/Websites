"""Einstellungen für DIE VORAHNUNG · Teil 2 (Sets „bahn“ und „schule“).

Vision (Sekunde 0): Wolffs Auto steht auf Gleis B, Schranke knallt auf die Motorhaube, Laster vorn, Transporter hinten,
Zug kommt von links. Finn sitzt hinten rechts (Lara hat sich vorn hingesetzt).
Wirklichkeit: vor der Schule (Ende Teil 1), Liste zeigen, Regel 4 und 5; Fahrt mit Verkehrsfunk; am Bahnübergang Regel 6
(Handbremse), Zug 1, Regel 7, Lara rennt aufs Gleis, Zug 2 von rechts, Regel 8.
Im Auto: Positionen relativ zum Auto (Front +Y), Figuren und Kamera fahren mit (c.mitfahrer, c.pov_im_auto)."""
import math

from mathutils import Vector

import fahrt as FA
import set_bahn as BA

SHOTS = []


def shot(sid, set_, start):
    def deco(fn):
        SHOTS.append(dict(id=sid, set=set_, start=start, fn=fn))
        return fn
    return deco


def heading(frm, to):
    dx, dy = to[0] - frm[0], to[1] - frm[1]
    return math.degrees(math.atan2(dx, -dy))


_PLAN = {}


def plan(c):
    if "p" not in _PLAN:
        _PLAN["p"] = FA.Plan(c)
    return _PLAN["p"]


V = Vector
WEG = (0.0, -80.0, -40.0)
# --- im Auto (relativ zum Auto)
SITZ = {"fahrer": (-0.40, 0.30, 0.02), "beifahrer": (0.40, 0.30, 0.02), "hl": (-0.42, -0.62, 0.0),
        "hr": (0.42, -0.62, 0.0)}
FINN_HINTEN = V((0.34, -0.48, 1.27))       # Vision: Finn hinten rechts
FINN_VORN = V((0.40, 0.24, 1.31))          # Wirklichkeit: Finn vorn rechts
VORAUS = V((0.0, 14.0, 1.15))
WOLFF_K = V((-0.40, 0.26, 1.33))           # Kopf Wolff (Fahrer)
LARA_V_K = V((0.40, 0.26, 1.23))           # Kopf Lara vorn (Vision)
EMIL_K = V((-0.42, -0.66, 1.21))           # Kopf Emil hinten links
LARA_H_K = V((0.42, -0.66, 1.21))          # Kopf Lara hinten rechts
LENKRAD = V((-0.40, 0.66, 1.0))
HANDBREMSE = V((0.0, 0.30, 0.74))
UHR = V((0.0, 0.74, 1.02))
# --- Schule (Weltkoordinaten, wie Teil 1)
AUSSEN = V((3.4, 1.2, 0.2 + 1.67))
E2, L2, W2 = (2.6, 3.4, 0.2), (4.35, 3.5, 0.2), (3.55, 4.7, 0.2)
AUTO_SCHULE = V((0.45, 15.0, 0.0))
# --- draußen am Übergang (Wirklichkeit)
FINN_DRAUSSEN = V((-1.9, -3.75, 1.62))       # links an der Schranke
EMIL_DRAUSSEN = (-0.65, -4.5, 0.0)          # rechts hinter Finn, vor dem Auto
LARA_GLEIS = (1.25, -0.52, -0.035)          # Schuh steckt in der Rille vor der Schiene


def kopf_steh(p, dz=0.0, h=1.6):
    return V((p[0], p[1], p[2] + h + dz))


# ------------------------------------------------------------------------------------------------ Bausteine
def im_auto(c, vision=False):
    """Wolff, Emil, Lara im Auto (Lara vorn in der Vision, sonst hinten rechts), fahren mit dem Auto mit."""
    w, e, l = c.a["Wolff_s"], c.a["Emil_s"], c.a["Lara_s"]
    w.place(SITZ["fahrer"], 180)
    e.place(SITZ["hl"], 180)
    l.place(SITZ["beifahrer"] if vision else SITZ["hr"], 180)
    for a in (w, e, l):
        a.look(c.t0, V((a.base_pos.x * 0.4, 12.0, 1.2)), 0.01)
    w.arm(c.t0, "beide", "tisch", 0.01)
    c.mitfahrer = ["Wolff_s", "Emil_s", "Lara_s"]
    c.glas_aus = True
    return w, e, l


def innen(c, pos, target, lens=20, dur=0.01):
    c.pov_im_auto = True
    c.pov.at(c.t0, pos=pos, target=target, dur=dur, lens=lens)
    c.pov.shake = 0.5


def handy_auto(c, n):
    """Finn (vorn rechts) liest die Regel; unter dem Handy die Mittelkonsole mit der Handbremse."""
    innen(c, FINN_VORN + V((-0.02, 0.0, -0.02)), FINN_VORN + V((-0.22, 0.5, -0.78)), lens=22)
    c.pov.at(c.t0 + 0.25, target=FINN_VORN + V((-0.2, 0.55, -0.72)), dur=1.5)
    c.phone(f"r{n}", raise_at=c.t0, lower_at=c.t1 - 0.25)


def handy_schule(c, n):
    p = AUSSEN
    c.pov.at(c.t0, pos=p + V((0, 0, -0.04)), target=p + V((0.0, 0.55, -0.95)), dur=0.01, lens=22)
    c.pov.at(c.t0 + 0.2, target=p + V((0.02, 0.6, -0.9)), dur=1.5)
    c.phone(f"r{n}", raise_at=c.t0, lower_at=c.t1 - 0.25)
    c.pov.shake = 0.6


def schule_leute(c, wolff=W2, emil=E2, lara=L2):
    e, l, w = c.a["Emil"], c.a["Lara"], c.a["Wolff"]
    e.place(emil, heading(emil, AUSSEN))
    l.place(lara, heading(lara, AUSSEN))
    w.place(wolff, heading(wolff, AUSSEN))
    for a in (e, l, w):
        a.look(c.t0, "cam", 0.01)
    c.uhr = "0806"
    return e, l, w


# ================================================================================================ VISION
@shot("00a_aussen", "bahn", lambda c: 0.0)
def s00a(c):
    """Haken: Auto auf den Gleisen, Schranke knallt auf die Haube, hinter dem Auto die Lichter des Zuges."""
    P = plan(c)
    FA.welt_vision(c, P)
    w, e, l = im_auto(c, vision=True)
    c.glas_aus = False
    w.brow(c.t0, "schreck", 0.01)
    l.look(c.t0, V((-8.0, 0.0, 1.3)), 0.01)
    e.look(c.t0, V((-8.0, -1.0, 1.3)), 0.01)
    w.say(c.S("v01"), c.env("v01"))
    c.pov.at(c.t0, pos=V((19.5, 4.0, 0.82)), target=V((-10.0, 4.5, 1.7)), dur=0.01, lens=36)
    c.pov.at(c.t0 + 0.05, pos=V((17.2, 4.0, 0.86)), dur=2.0)      # langsames Heranfahren
    c.pov.shake = 0.8
    c.pov.stoss(c.ev("schranke_v"), 0.012, 0.4)
    c.phone(None)


@shot("00b_hupe", "bahn", lambda c: 2.0)
def s00b(c):
    """Innen (Finn hinten rechts): Wolff hämmert auf die Hupe, vorn das Heck des Kieslasters, Schranke auf der Haube."""
    P = plan(c)
    FA.welt_vision(c, P)
    w, e, l = im_auto(c, vision=True)
    w.brow(c.t0, "schreck", 0.01)
    w.say(c.S("v01"), c.env("v01"))
    w.look(c.t0, V((-0.3, 8.0, 1.2)), 0.01)
    w.arm(c.t0, "l", "tisch", 0.01)
    w.arm(c.t0, "r", "greifen", 0.01)
    for k in range(5):   # Faust auf die Hupe
        w.arm(c.t0 + 0.05 + 0.38 * k, "r", "tisch", 0.12)
        w.arm(c.t0 + 0.24 + 0.38 * k, "r", "greifen", 0.12)
    l.look(c.t0, V((-6.0, 0.4, 1.3)), 0.01)
    l.brow(c.t0, "schreck", 0.01)
    e.bend(c.t0, (22.0, 8.0), 0.01)
    e.look(c.t0, WOLFF_K, 0.01)
    e.brow(c.t0, "schreck", 0.01)
    innen(c, V((0.14, -0.38, 1.30)), V((-0.24, 3.0, 1.0)), lens=19)       # zwischen den Vordersitzen durch
    c.pov.at(c.t0 + 0.9, target=V((-0.1, 3.2, 0.97)), dur=0.8, lens=21)
    c.pov.shake = 1.4
    c.phone(None)


@shot("00c_zurueck", "bahn", lambda c: c.S("v02") - 0.1)
def s00c(c):
    """Emil brüllt nach vorn: zurück! Wolff reißt den Rückwärtsgang rein – RUMMS in den Transporter."""
    P = plan(c)
    FA.welt_vision(c, P)
    w, e, l = im_auto(c, vision=True)
    e.bend(c.t0, (24.0, 10.0), 0.01)
    e.look(c.t0, WOLFF_K, 0.01)
    e.brow(c.t0, "schreck", 0.01)
    e.say(c.S("v02"), c.env("v02"))
    e.arm(c.t0 + 0.3, "r", "zeigen", 0.25)
    w.brow(c.t0, "schreck", 0.01)
    w.look(c.t0, V((0.4, -6.0, 1.4)), 0.4)          # Schulterblick nach hinten
    w.arm(c.E("v02") - 0.4, "r", "greifen", 0.2)    # Hand zum Schalthebel
    l.look(c.t0, V((-6.0, 0.4, 1.3)), 0.01)
    l.brow(c.t0, "schreck", 0.01)
    rumms = c.ev("rumms_v")
    innen(c, FINN_HINTEN, EMIL_K + V((0.18, 0.4, -0.02)), lens=20)
    c.pov.at(c.ev("rueck_v") - 0.1, target=V((0.0, -6.0, 1.05)), dur=0.35, lens=19)   # Blick nach hinten: Transporter
    c.pov.at(c.ev("rueck_v") - 0.1, pos=FINN_HINTEN + V((-0.12, 0.05, 0.0)), dur=0.3)
    c.pov.stoss(rumms, 0.05, 0.8)
    c.pov.shake = 1.3
    for a in (w, e, l):
        a.bend(rumms, (-14.0, 0.0), 0.06)            # Ruck nach hinten
        a.bend(rumms + 0.12, (8.0, 0.0), 0.3)
    c.wackel("blaues_auto_duftbaum", 0, rumms, rumms + 1.2, 25.0, 4.0)
    c.phone(None)


@shot("00d_zug", "bahn", lambda c: c.ev("rumms_v") + 0.2)
def s00d(c):
    """Lara schreit, Finn reißt den Kopf nach links: hinter Emil im Seitenfenster die Lichter des Zuges, riesig."""
    P = plan(c)
    FA.welt_vision(c, P)
    w, e, l = im_auto(c, vision=True)
    e.bend(c.t0, (42.0, 16.0), 0.01)                 # Emil lehnt nach vorn (Fenster frei)
    e.look(c.t0, V((-6.0, -0.6, 1.4)), 0.3)
    e.brow(c.t0, "schreck", 0.01)
    w.brow(c.t0, "schreck", 0.01)
    w.look(c.t0 + 0.4, V((-6.0, -0.4, 1.3)), 0.25)
    l.say(c.S("v03"), c.env("v03"))
    l.look(c.t0, V((-6.0, -0.4, 1.3)), 0.01)
    l.brow(c.t0, "schreck", 0.01)
    l.arm(c.S("v03") + 0.2, "l", "abwehr", 0.25)
    innen(c, FINN_HINTEN + V((-0.06, 0.04, 0.04)), V((-4.0, -1.35, 1.5)), lens=19)
    c.pov.at(c.t0 + 0.5, target=V((-4.0, -1.45, 1.6)), dur=1.2, lens=17)
    c.pov.shake = 1.6
    c.phone(None)


@shot("00e_zeitlupe", "bahn", lambda c: c.E("v03") - 0.25)
def s00e(c):
    """Zeitlupe außen: die Zugspitze füllt das Bild hinter dem Auto – weißer Blitz kurz vor dem Aufprall."""
    P = plan(c)
    FA.welt_vision(c, P)
    w, e, l = im_auto(c, vision=True)
    c.glas_aus = False
    for a in (w, e, l):
        a.look(c.t0, V((-6.0, 0.0, 1.3)), 0.01)
        a.brow(c.t0, "schreck", 0.01)
    a_, ziel = c.t0, c.ev("aufprall_v")
    tau_end = ziel - 0.05
    k = 0.42
    tau0 = tau_end - k * (ziel - a_)
    c.zeit = lambda t: tau0 + (t - a_) * k if t >= a_ else t
    c.pov.at(tau0 - 0.01, pos=V((12.5, 3.85, 0.75)), target=V((-6.0, 4.6, 2.1)), dur=0.01, lens=30)
    c.pov.at(tau0, pos=V((11.0, 3.85, 0.8)), dur=ziel - a_)
    c.pov.shake = 1.0
    c.phone(None)


# ================================================================================================ SCHULE
@shot("01_schule", "schule", lambda c: c.ev("schule"))
def s01(c):
    e, l, w = schule_leute(c, lara=(4.0, 2.75, 0.2))
    l.brow(c.t0, "sorge", 0.01)
    l.say(c.S("w00"), c.env("w00"))
    l.arm(c.S("w00") + 0.4, "r", "greifen", 0.35)
    l.move(c.S("w00") + 0.3, c.S("w00") + 0.9, (3.85, 2.45, 0.2), walk=True)
    e.brow(c.t0, "sorge", 0.01)
    w.brow(c.t0, "skeptisch", 0.01)
    c.pov.at(c.t0, pos=AUSSEN, target=kopf_steh(L2, -0.15), dur=0.01, lens=24)
    c.pov.at(c.t0 + 0.05, target=kopf_steh((3.9, 2.6, 0.2), -0.2), dur=1.0, lens=26)
    c.pov.stoss(c.t0, 0.02, 0.6)                    # Finn schreckt hoch
    c.pov.shake = 1.0
    c.phone(None)


@shot("02_liste", "schule", lambda c: c.E("w00") + 0.1)
def s02(c):
    """LISTE ZEIGEN: Finn hält allen das Handy hin."""
    e, l, w = schule_leute(c, lara=(3.85, 2.45, 0.2), emil=(2.85, 2.7, 0.2), wolff=(3.4, 4.1, 0.2))
    for a in (e, l, w):
        a.look(c.t0, V((3.4, 1.55, 1.45)), 0.01)     # alle schauen aufs Handy
    l.brow(c.t0, "sorge", 0.01)
    e.brow(c.t0, "sorge", 0.01)
    w.brow(c.t0, "skeptisch", 0.01)
    e.bend(c.t0 + 0.3, (14.0, 0.0), 0.5)
    l.bend(c.t0 + 0.3, (12.0, 0.0), 0.5)
    w.look(c.W("w01", 7), "cam", 0.3)
    w.brow(c.W("w01", 7), "boese", 0.3)
    c.pov.at(c.t0, pos=AUSSEN + V((0, 0.05, -0.02)), target=V((3.35, 4.0, 1.12)), dur=0.01, lens=22)
    c.pov.at(c.t0 + 0.3, target=V((3.35, 4.0, 1.18)), dur=2.5)
    c.phone("liste", raise_at=c.t0, lower_at=c.t1 - 0.25)
    c.pov.shake = 0.7


@shot("03_wolff", "schule", lambda c: c.S("w02") - 0.15)
def s03(c):
    e, l, w = schule_leute(c, lara=(3.85, 2.45, 0.2), emil=(2.85, 2.7, 0.2), wolff=(3.4, 4.1, 0.2))
    w.brow(c.t0, "boese", 0.01)
    w.say(c.S("w02"), c.env("w02"))
    w.arm(c.W("w02", 4), "r", "zeigen", 0.3)
    w.move(c.t0 + 0.2, c.t0 + 0.9, (3.38, 3.5, 0.2), walk=True)
    l.look(c.t0, kopf_steh((3.4, 4.1, 0.2)), 0.3)
    e.look(c.t0, kopf_steh((3.4, 4.1, 0.2)), 0.3)
    c.pov.at(c.t0, pos=AUSSEN, target=kopf_steh((3.4, 4.1, 0.2), 0.02, h=1.7), dur=0.01, lens=30)
    c.pov.at(c.t0 + 0.2, target=kopf_steh((3.38, 3.5, 0.2), 0.0, h=1.7), dur=0.8, lens=32)
    c.pov.shake = 0.8
    c.phone(None)


@shot("04_emil", "schule", lambda c: c.S("w03") - 0.15)
def s04(c):
    e, l, w = schule_leute(c, lara=(3.85, 2.45, 0.2), emil=(2.85, 2.7, 0.2), wolff=(3.38, 3.5, 0.2))
    w.brow(c.t0, "boese", 0.01)
    e.brow(c.t0, "boese", 0.01)
    e.look(c.t0, "cam", 0.01)
    e.say(c.S("w03"), c.env("w03"))
    e.arm(c.S("w03") + 0.3, "r", "abwehr", 0.3)
    e.arm(c.W("w03", 6), "r", "zeigen", 0.25)
    w.look(c.t0 + 0.2, kopf_steh((2.85, 2.7, 0.2)), 0.3)
    c.pov.at(c.t0, pos=AUSSEN, target=kopf_steh((2.85, 2.7, 0.2), -0.05), dur=0.01, lens=30)
    c.pov.shake = 0.7
    c.phone(None)


@shot("05_r4", "schule", lambda c: c.buzz(4) - 0.05)
def s05(c):
    schule_leute(c, lara=(3.85, 2.45, 0.2), emil=(2.85, 2.7, 0.2), wolff=(3.38, 3.5, 0.2))
    handy_schule(c, 4)


@shot("06_lara", "schule", lambda c: c.S("w04") - 0.15)
def s06(c):
    e, l, w = schule_leute(c, lara=(3.85, 2.45, 0.2), emil=(2.85, 2.7, 0.2), wolff=(3.38, 3.5, 0.2))
    l.brow(c.t0, "schreck", 0.01)
    l.say(c.S("w04"), c.env("w04"))
    l.arm(c.t0 + 0.2, "beide", "bauch", 0.4)
    w.look(c.t0 + 0.4, kopf_steh((3.85, 2.45, 0.2)), 0.3)
    w.brow(c.t0, "sorge", 0.3)
    c.pov.at(c.t0, pos=AUSSEN, target=kopf_steh((3.85, 2.45, 0.2), -0.08), dur=0.01, lens=30)
    c.pov.shake = 0.8
    c.phone(None)


@shot("07_wolff", "schule", lambda c: c.S("w05") - 0.15)
def s07(c):
    e, l, w = schule_leute(c, lara=(3.85, 2.45, 0.2), emil=(2.85, 2.7, 0.2), wolff=(3.38, 3.5, 0.2))
    w.brow(c.t0, "boese", 0.01)
    w.say(c.S("w05"), c.env("w05"))
    w.look(c.W("w05", 2) - 0.1, AUTO_SCHULE + V((0.4, 0, 1.2)), 0.35)
    w.arm(c.W("w05", 2), "r", "zeigen", 0.3)
    w.look(c.W("w05", 4), "cam", 0.3)
    w.arm(c.E("w05") - 0.3, "r", "stehen", 0.4)
    w.move(c.E("w05") - 0.2, c.E("w05") + 1.4, (2.6, 6.4, 0.2), walk=True, rot=heading((3.38, 3.5), (2.2, 10.0)))
    e.look(c.W("w05", 2), AUTO_SCHULE + V((0.4, 0, 1.2)), 0.4)
    l.look(c.W("w05", 2) + 0.1, AUTO_SCHULE + V((0.4, 0, 1.2)), 0.4)
    c.pov.at(c.t0, pos=AUSSEN, target=kopf_steh((3.38, 3.5, 0.2), -0.1, h=1.7), dur=0.01, lens=26)
    c.pov.at(c.W("w05", 2), target=V((2.2, 9.0, 1.3)), dur=0.7, lens=24)
    c.pov.at(c.W("w05", 4) + 0.1, target=kopf_steh((3.2, 3.9, 0.2), -0.1, h=1.7), dur=0.5)
    c.pov.shake = 0.8
    c.phone(None)


@shot("08_finn", "schule", lambda c: c.S("w06") - 0.12)
def s08(c):
    """Finn geht Wolff hinterher: Nein! Ich hab gesehen, wie Sie sterben!"""
    e, l, w = schule_leute(c, lara=(4.4, 2.85, 0.2), emil=(2.3, 3.05, 0.2), wolff=(2.75, 5.9, 0.2))
    w.place((2.75, 5.9, 0.2), heading((3.38, 3.5), (2.2, 10.0)))
    w.look(c.t0, None, 0.01)
    w.look(c.W("w06", 1), "cam", 0.3)
    w.move(c.W("w06", 1), c.W("w06", 1) + 0.5, (2.75, 5.9, 0.2), walk=False, rot=heading((2.75, 5.9), (3.4, 3.0)))
    w.brow(c.W("w06", 2), "skeptisch", 0.3)
    w.brow(c.E("w06"), "sorge", 0.4)
    c.pov.at(c.t0, pos=AUSSEN, target=kopf_steh((2.75, 5.9, 0.2), 0.0, h=1.7), dur=0.01, lens=26)
    c.pov.at(c.t0 + 0.05, pos=AUSSEN + V((-0.1, 1.5, 0.0)), dur=0.9)
    c.pov.run.append((c.t0, c.t0 + 0.95))
    c.pov.shake = 1.0
    c.phone(None)


@shot("09_r5", "schule", lambda c: c.buzz(5) - 0.05)
def s09(c):
    schule_leute(c, lara=(4.4, 2.85, 0.2), emil=(2.3, 3.05, 0.2), wolff=(2.75, 5.9, 0.2))
    handy_schule(c, 5)
    c.pov.at(c.t0, pos=AUSSEN + V((-0.1, 1.5, -0.04)), target=AUSSEN + V((-0.1, 2.1, -0.94)), dur=0.01, lens=22)
    c.pov.at(c.t0 + 0.2, target=AUSSEN + V((-0.08, 2.15, -0.9)), dur=1.5)


@shot("10_auto", "schule", lambda c: c.S("w07") - 0.2)
def s10(c):
    """Am Auto: Lara hat die Hand schon an der Beifahrertür."""
    FINN_AUTO = V((2.75, 12.2, 1.87))
    e, l, w = schule_leute(c, lara=(1.75, 15.55, 0.2), emil=(3.15, 14.2, 0.2), wolff=(-1.4, 13.2, 0.0))
    l.place((1.75, 15.55, 0.2), heading((1.75, 15.55), FINN_AUTO))
    l.brow(c.t0, "boese", 0.01)
    l.say(c.S("w07"), c.env("w07"))
    l.arm(c.t0, "l", "greifen", 0.01)
    l.look(c.t0, "cam", 0.01)
    e.place((3.15, 14.2, 0.2), heading((3.15, 14.2), (1.75, 15.55)))
    e.look(c.t0, kopf_steh((1.75, 15.55, 0.2)), 0.01)
    w.place((-1.4, 13.2, 0.0), heading((-1.4, 13.2), (-1.2, 15.6)))
    w.move(c.t0, c.t1, (-1.25, 15.0, 0.0), walk=True)
    w.look(c.t0, None, 0.01)
    c.pov.at(c.t0, pos=FINN_AUTO, target=kopf_steh((1.75, 15.55, 0.2), -0.05), dur=0.01, lens=26)
    c.pov.shake = 0.8
    c.uhr = "0806"
    c.phone(None)


@shot("11_bitte", "schule", lambda c: c.S("w08") - 0.1)
def s11(c):
    FINN_AUTO = V((2.75, 12.2, 1.87))
    e, l, w = schule_leute(c, lara=(1.75, 15.55, 0.2), emil=(3.15, 14.2, 0.2), wolff=(-1.25, 15.0, 0.0))
    l.place((1.75, 15.55, 0.2), heading((1.75, 15.55), FINN_AUTO))
    l.look(c.t0, "cam", 0.01)
    l.brow(c.t0, "sorge", 0.3)
    l.arm(c.t0, "l", "greifen", 0.01)
    l.arm(c.E("w08") - 0.2, "l", "stehen", 0.4)
    l.move(c.E("w08") - 0.1, c.E("w08") + 0.9, (1.8, 14.3, 0.2), walk=True)
    e.place((3.15, 14.2, 0.2), heading((3.15, 14.2), FINN_AUTO))
    e.look(c.t0, kopf_steh((1.75, 15.55, 0.2)), 0.01)
    w.place((-1.25, 15.0, 0.0), heading((-1.25, 15.0), FINN_AUTO))
    w.look(c.t0, "cam", 0.01)
    c.pov.at(c.t0, pos=FINN_AUTO, target=kopf_steh((1.75, 15.55, 0.2), -0.05), dur=0.01, lens=28)
    c.pov.shake = 0.7
    c.phone(None)


# ================================================================================================ FAHRT
@shot("12_radio", "bahn", lambda c: c.ev("sprung0") + 0.3)
def s12(c):
    """Im Auto, 08:18: Verkehrsfunk. Erst das Radio-Display, dann die Straße – weit vorn der Bahnübergang."""
    P = plan(c)
    FA.welt_real(c, P)
    w, e, l = im_auto(c)
    w.look(c.t0, VORAUS, 0.01)
    c.uhr = "0818"
    innen(c, FINN_VORN, UHR + V((0.0, 0.0, 0.05)), lens=26)
    c.pov.at(c.S("f01") + 2.2, target=VORAUS + V((0.4, 0, 0.0)), dur=1.2, lens=20)
    c.pov.shake = 0.6
    c.phone(None)


@shot("13_kreuzbach", "bahn", lambda c: c.S("w09") - 0.15)
def s13(c):
    P = plan(c)
    FA.welt_real(c, P)
    w, e, l = im_auto(c)
    c.uhr = "0818"
    innen(c, FINN_VORN, VORAUS + V((0.6, 0, 0.1)), lens=20)
    c.pov.at(c.S("w09") + 0.5, target=V((0.1, 40.0, 1.6)), dur=0.6, lens=34)   # Bahnübergang heranzoomen
    w.look(c.t0, VORAUS, 0.01)
    e.look(c.S("w09") + 0.3, V((0.0, 12.0, 1.3)), 0.4)
    c.pov.shake = 0.6
    c.phone(None)


@shot("14_wolff", "bahn", lambda c: c.S("w10") - 0.15)
def s14(c):
    P = plan(c)
    FA.welt_real(c, P)
    w, e, l = im_auto(c)
    c.uhr = "0818"
    w.brow(c.t0, "boese", 0.01)
    w.say(c.S("w10"), c.env("w10"))
    w.look(c.t0, "cam", 0.25)
    w.look(c.E("w10") - 0.3, V((2.6, 9.0, 1.2)), 0.4)
    innen(c, FINN_VORN + V((0.02, 0.08, 0.0)), WOLFF_K + V((0.0, 0.14, -0.06)), lens=24)
    c.pov.shake = 0.6
    c.phone(None)


@shot("15_laster", "bahn", lambda c: c.ev("kurve"))
def s15(c):
    """Vor dem Übergang: der gelbe Laster aus der Vision. Das Auto rollt aus und hält an der Haltlinie."""
    P = plan(c)
    FA.welt_real(c, P)
    w, e, l = im_auto(c)
    c.uhr = "0820"
    w.look(c.t0, VORAUS, 0.01)
    e.look(c.t0, V((0.0, 12.0, 1.3)), 0.01)
    l.look(c.t0, V((0.4, 12.0, 1.3)), 0.01)
    innen(c, FINN_VORN, VORAUS + V((0.3, 0, 0.15)), lens=20)
    c.pov.at(c.S("w11") + 0.3, target=V((0.0, 18.0, 1.55)), dur=0.6, lens=28)   # KIES HAAG
    c.pov.shake = 0.7
    c.phone(None)


@shot("16_r6", "bahn", lambda c: c.buzz(6) - 0.05)
def s16(c):
    P = plan(c)
    FA.welt_real(c, P)
    im_auto(c)
    c.uhr = "0820"
    handy_auto(c, 6)


@shot("17a_hupe", "bahn", lambda c: c.ev("hupe") - 0.12)
def s17a(c):
    """HUUUP: Finn dreht sich um – der Transporter klebt hinten dran."""
    P = plan(c)
    FA.welt_real(c, P)
    w, e, l = im_auto(c)
    c.uhr = "0820"
    e.look(c.t0 + 0.15, V((0.0, -8.0, 1.4)), 0.25)
    l.look(c.t0 + 0.2, V((0.0, -8.0, 1.4)), 0.25)
    w.look(c.t0 + 0.3, V((0.0, 0.66, 1.58)), 0.3)          # Blick in den Innenspiegel
    w.brow(c.t0 + 0.3, "boese", 0.3)
    innen(c, FINN_VORN, VORAUS, lens=20)
    c.pov.at(c.t0 + 0.12, pos=FINN_VORN + V((-0.2, -0.08, 0.02)), target=V((-0.05, -6.0, 1.25)), dur=0.35, lens=20)
    c.pov.stoss(c.ev("hupe"), 0.008, 0.3)
    c.pov.shake = 0.9
    c.phone(None)


@shot("17b_rueber", "bahn", lambda c: c.S("w12") + 0.25)
def s17b(c):
    """Wolff: Der drängelt! Ich fahr jetzt rüber! – das Auto rollt an, vorn fangen die Lichter an zu blinken."""
    P = plan(c)
    FA.welt_real(c, P)
    w, e, l = im_auto(c)
    c.uhr = "0820"
    w.brow(c.t0, "boese", 0.01)
    w.say(c.S("w12"), c.env("w12"))
    w.look(c.t0, V((0.0, 0.66, 1.58)), 0.01)
    w.look(c.W("w12", 3), VORAUS, 0.3)
    w.arm(c.t0 + 0.1, "r", "greifen", 0.3)
    w.arm(c.ev("anfahren"), "r", "tisch", 0.4)
    innen(c, FINN_VORN + V((0.02, -0.02, 0.0)), WOLFF_K + V((0.1, 0.1, -0.1)), lens=22)
    c.pov.at(c.ev("blinken") - 0.05, target=V((0.6, 12.0, 1.6)), dur=0.4, lens=22)   # rote Lichter vorn
    c.pov.shake = 0.8
    c.phone(None)


@shot("18_handbremse", "bahn", lambda c: c.S("w13") - 0.1)
def s18(c):
    """Nein! Die Schranke geht runter! – Finn reißt die Handbremse hoch, das Auto steht mit einem Ruck."""
    P = plan(c)
    FA.welt_real(c, P)
    w, e, l = im_auto(c)
    c.uhr = "0820"
    c.finnhand = True
    hb = c.ev("handbremse")
    c.dreh("blaues_auto_handbremse", 0, [(c.t0, -8.0), (hb - 0.06, -8.0), (hb + 0.1, -40.0)], ease="out")
    c.wackel("blaues_auto_duftbaum", 0, hb, hb + 1.6, 28.0, 2.2)
    w.brow(c.t0, "schreck", 0.2)
    for a in (w, e, l):
        a.bend(hb, (16.0, 0.0), 0.12)            # Ruck nach vorn
        a.bend(hb + 0.25, (0.0, 0.0), 0.45)
    w.look(hb + 0.2, "cam", 0.3)
    innen(c, V((0.32, 0.12, 1.3)), V((-0.08, 0.46, 0.8)), lens=20)       # Hand am Hebel, darüber Uhr und Frontscheibe
    c.pov.at(hb + 0.55, pos=FINN_VORN, target=V((0.2, 6.0, 1.15)), dur=0.45, lens=20)   # Blick nach vorn: Schranke
    c.pov.stoss(hb + 0.05, 0.035, 0.7)
    c.pov.shake = 1.2
    c.phone(None)


@shot("19a_parallel", "bahn", lambda c: c.E("w13") + 0.3)
def s19a(c):
    """Wie im Haken, nur diesmal steht das Auto hinter der Schranke: der Zug rast über die leere Stelle."""
    P = plan(c)
    FA.welt_real(c, P, flare1=1.0)
    w, e, l = im_auto(c)
    c.glas_aus = False
    c.pov.at(c.t0, pos=V((18.5, 1.0, 1.0)), target=V((0.0, -1.3, 1.15)), dur=0.01, lens=28)
    c.pov.at(c.t0 + 0.05, pos=V((17.6, 1.0, 1.02)), dur=1.4)
    c.pov.stoss(c.ev("zug1") + 18.0 / FA.V_ZUG1, 0.03, 0.9)          # Zug rauscht an der Kamera vorbei
    c.pov.shake = 1.0
    c.phone(None)


@shot("19b_vorbei", "bahn", lambda c: c.ev("zug1") + 1.15)
def s19b(c):
    """Innen: der Zug donnert vor der Haube vorbei, das Auto bebt; dann springt die Uhr auf 08:21."""
    P = plan(c)
    FA.welt_real(c, P)
    w, e, l = im_auto(c)
    c.uhr = "0820"
    c.uhr_wechsel = (c.ev("zug1") + 1.6, "0821")
    for a in (w, e, l):
        a.brow(c.t0, "schreck", 0.01)
        a.look(c.t0, V((0.0, 8.0, 1.6)), 0.01)
    innen(c, FINN_VORN, V((0.4, 8.0, 1.7)), lens=20)
    c.pov.at(c.ev("zug1") + 2.75, target=UHR + V((0.0, 0.0, 0.02)), dur=0.45, lens=26)
    c.pov.shake = 2.2
    c.phone(None)


@shot("20_recht", "bahn", lambda c: c.S("w14") - 0.15)
def s20(c):
    P = plan(c)
    FA.welt_real(c, P)
    w, e, l = im_auto(c)
    c.uhr = "0821"
    w.brow(c.t0, "sorge", 0.01)
    w.say(c.S("w14"), c.env("w14"))
    w.look(c.t0, V((2.2, 6.0, 1.4)), 0.01)
    w.look(c.t0 + 0.5, "cam", 0.6)
    w.arm(c.t0, "beide", "sitzen", 0.6)
    innen(c, FINN_VORN + V((0.02, 0.08, 0.0)), WOLFF_K + V((0.0, 0.14, -0.06)), lens=24)
    c.pov.shake = 0.5
    c.phone(None)


@shot("21_r7", "bahn", lambda c: c.buzz(7) - 0.05)
def s21(c):
    P = plan(c)
    FA.welt_real(c, P)
    im_auto(c)
    c.uhr = "0821"
    handy_auto(c, 7)


@shot("22_tuer", "bahn", lambda c: c.S("w15") - 0.15)
def s22(c):
    """Lara: Nein! Ich bleib nicht in diesem Auto! – sie stößt die Tür auf."""
    P = plan(c)
    FA.welt_real(c, P)
    w, e, l = im_auto(c)
    c.uhr = "0821"
    tuer = c.ev("tuer")
    c.dreh("blaues_auto_tuer_hr", 2, [(c.t0, 0.0), (tuer, 0.0), (tuer + 0.35, 70.0)], ease="out")
    l.brow(c.t0, "schreck", 0.01)
    l.say(c.S("w15"), c.env("w15"))
    l.look(c.t0, "cam", 0.01)
    l.look(tuer - 0.3, V((1.2, -0.6, 1.2)), 0.25)
    l.arm(tuer - 0.35, "r", "greifen", 0.25)
    l.bend(tuer + 0.1, (10.0, -25.0), 0.4)
    e.look(c.t0, LARA_H_K, 0.3)
    e.brow(c.t0, "schreck", 0.01)
    innen(c, FINN_VORN + V((-0.17, -0.06, 0.04)), LARA_H_K + V((0.0, 0.02, 0.0)), lens=20)
    c.pov.at(tuer - 0.25, target=V((0.8, -0.85, 1.05)), dur=0.45)             # Blick zur aufgehenden Tür
    c.pov.shake = 1.0
    c.phone(None)


def lara_weg(c, l):
    """Lara rennt von der offenen Hintertür nach vorn, duckt sich unter der Schranke durch, bleibt im Gleis hängen."""
    lauf, unter, steck = c.ev("lauf"), c.ev("unter"), c.ev("stecken")
    y_auto = BA.HALT_Y
    start = (BA.SPUR_X + 1.25, y_auto - 0.55, 0.0)
    l.place(start, 180)
    l.brow(c.t0, "schreck", 0.01)
    l.move(lauf, unter - 0.3, (3.05, -3.75, 0.0), walk=True, rot=180)
    l.move(unter - 0.3, unter + 0.15, (2.75, -3.0, -0.38), walk=False)      # duckt sich unter dem Baum durch
    l.bend(unter - 0.35, (72.0, 0.0), 0.25)
    l.bend(unter + 0.2, (8.0, 0.0), 0.3)
    l.move(unter + 0.15, unter + 0.45, (2.55, -2.5, 0.0), walk=True)
    l.move(unter + 0.45, steck - 0.05, LARA_GLEIS, walk=True, rot=150)
    l.look(steck, V((1.25, -0.9, 0.0)), 0.2)                                 # Blick auf den Fuß
    l.bend(steck + 0.1, (30.0, 10.0), 0.3)
    l.arm(steck + 0.15, "beide", "greifen", 0.3)
    l.idle = 2.0


@shot("23_lauf", "bahn", lambda c: c.E("w15") + 0.05)
def s23(c):
    """Lara rennt an der Haube vorbei zur Schranke, duckt sich durch, rennt aufs Gleis – und bleibt stecken."""
    P = plan(c)
    FA.welt_real(c, P)
    w, e, l = im_auto(c)
    c.uhr = "0821"
    c.dreh("blaues_auto_tuer_hr", 2, [(c.t0, 70.0)])
    l.place(WEG, 0)
    la = c.a["Lara"]
    lara_weg(c, la)
    e.bend(c.t0, (18.0, -20.0), 0.3)
    e.look(c.t0, V((1.5, 1.5, 1.2)), 0.3)
    e.say(c.S("w16"), c.env("w16"))
    e.brow(c.t0, "schreck", 0.01)
    w.look(c.t0 + 0.3, V((0.9, 4.0, 1.0)), 0.4)
    w.brow(c.t0, "schreck", 0.01)
    innen(c, FINN_VORN + V((0.03, 0.02, 0.0)), V((1.3, 1.6, 1.0)), lens=19)
    c.pov.at(c.t0 + 0.6, target=V((1.1, 3.1, 0.95)), dur=0.7)
    c.pov.at(c.ev("unter") - 0.3, target=V((0.6, 3.4, 0.9)), dur=0.6)
    c.pov.at(c.ev("stecken") - 0.6, target=V((-0.45, 5.15, 0.75)), dur=0.6, lens=30)
    c.pov.shake = 1.1
    c.phone(None)


def draussen(c, zerren_bis=None):
    """Finn steht draußen an der linken Schranke: von hier sind Lara im Gleis und das Gleis nach rechts (Zug 2) im selben
    Bild. Emil steht rechts hinter ihm vor dem Auto; Lara steckt im Gleis A fest."""
    P = plan(c)
    FA.welt_real(c, P)
    w, e, l = im_auto(c)
    c.uhr = "0821"
    c.dreh("blaues_auto_tuer_hr", 2, [(c.t0, 70.0)])
    l.place(WEG, 0)
    e.place(WEG, 0)
    la, em = c.a["Lara"], c.a["Emil"]
    la.place(LARA_GLEIS, 150)
    la.brow(c.t0, "schreck", 0.01)
    la.bend(c.t0, (28.0, 10.0), 0.01)
    la.arm(c.t0, "beide", "greifen", 0.01)
    la.idle = 2.0
    bis = c.t1 if zerren_bis is None else zerren_bis
    for k in range(int((bis - c.t0) / 0.7) + 1):       # zerrt am Fuß
        la.bend(c.t0 + 0.7 * k, (34.0, 14.0), 0.25)
        la.bend(c.t0 + 0.7 * k + 0.35, (22.0, 4.0), 0.25)
    la.look(c.t0, V((1.25, -0.9, 0.0)), 0.01)
    em.place(EMIL_DRAUSSEN, heading(EMIL_DRAUSSEN, LARA_GLEIS))
    em.brow(c.t0, "schreck", 0.01)
    em.look(c.t0, kopf_steh(LARA_GLEIS, h=1.45), 0.01)
    c.pov.shake = 1.0
    c.phone(None)
    return P, la, em


ZUG2_FERN = V((80.0, 0.0, 2.1))


@shot("24_draussen", "bahn", lambda c: c.E("w16") + 0.45)
def s24(c):
    """Warum geht die Schranke nicht hoch? – Lara im Gleis, gegenüber blinken die Lichter, dann näher (45 mm): sie zerrt
    an ihrem Fuß, der Schuh steckt fest."""
    P, la, em = draussen(c)
    c.pov.at(c.t0, pos=FINN_DRAUSSEN, target=V((1.25, -0.52, 0.95)), dur=0.01, lens=24)
    c.pov.at(c.S("w17") + 0.05, target=V((0.3, 7.9, 2.15)), dur=0.45, lens=22)       # Blinklichter gegenüber
    c.pov.at(c.E("w17") - 0.8, target=V((1.25, -0.52, 0.7)), dur=0.45, lens=45)      # zurück zu Lara: sie zerrt am Fuß
    la.look(c.E("w17") - 0.3, "cam", 0.4)


@shot("25_zug2", "bahn", lambda c: c.ev("horn2") - 0.1)
def s25(c):
    """Signalhorn von rechts: Finn dreht den Kopf zu Emil, der zeigt das Gleis hinunter – dort die Lichter von Zug 2."""
    P, la, em = draussen(c)
    em.say(c.S("w18"), c.env("w18"))
    # Emil dreht sich zum Gleis (Finn sieht ihn von links), zeigt mit dem linken Arm hinüber und schreit Finn an
    em.move(c.t0 + 0.1, c.t0 + 0.45, EMIL_DRAUSSEN, walk=False, rot=heading(EMIL_DRAUSSEN, (2.35, -0.5)))
    em.look(c.t0 + 0.1, ZUG2_FERN, 0.25)
    em.look(c.S("w18") - 0.1, "cam", 0.25)
    em.arm(c.t0 + 0.3, "l", "zeigen", 0.25)
    em.arm(c.t0 + 0.3, "r", "stehen", 0.25)
    la.look(c.t0 + 0.3, ZUG2_FERN, 0.3)
    c.pov.at(c.t0, pos=FINN_DRAUSSEN, target=V((1.25, -0.6, 0.6)), dur=0.01, lens=36)
    c.pov.at(c.t0 + 0.12, target=kopf_steh(EMIL_DRAUSSEN, -0.1), dur=0.35, lens=26)          # Kopf zu Emil
    c.pov.at(c.S("w18") + 0.75, target=V((40.0, 0.0, 1.9)), dur=0.45, lens=30)              # folgt seinem Arm
    c.pov.at(c.S("w18") + 1.4, target=ZUG2_FERN, dur=0.7, lens=50)                          # heranzoomen: die Lichter
    c.pov.shake = 1.2


@shot("26_r8", "bahn", lambda c: c.buzz(8) - 0.05)
def s26(c):
    P, la, em = draussen(c)
    em.place(EMIL_DRAUSSEN, heading(EMIL_DRAUSSEN, (2.35, -0.5)))
    em.look(c.t0, ZUG2_FERN, 0.01)
    em.arm(c.t0, "l", "zeigen", 0.01)
    la.look(c.t0 + 0.4, "cam", 0.3)
    c.pov.at(c.t0, pos=FINN_DRAUSSEN + V((0, 0, -0.04)), target=V((1.0, -0.6, 0.35)), dur=0.01, lens=22)
    c.pov.at(c.t0 + 0.2, target=V((1.0, -0.6, 0.4)), dur=1.5)
    c.phone("r8", raise_at=c.t0, lower_at=c.t1 - 0.25)


@shot("27_ende", "bahn", lambda c: c.S("w19") - 0.15)
def s27(c):
    """Finn! Mach was! Der Zug kommt! – Emil fleht, Finn schaut zurück zu Lara: links sie im Gleis, rechts kommt der Zug.
    Lara schaut Finn an, Endkarte: Bild friert ein."""
    endk = c.ev("endkarte")
    P, la, em = draussen(c, zerren_bis=endk - 1.6)
    c.zeit = lambda t: min(t, endk)
    em.place(EMIL_DRAUSSEN, heading(EMIL_DRAUSSEN, FINN_DRAUSSEN))
    em.say(c.S("w19"), c.env("w19"))
    em.look(c.t0, "cam", 0.01)
    em.arm(c.t0, "r", "zeigen", 0.01)
    em.arm(c.S("w19") + 0.4, "r", "hand_hoch", 0.3)
    la.look(c.t0, "cam", 0.01)
    la.look(c.E("w19") - 0.4, V((30.0, 0.0, 2.0)), 0.3)          # sie sieht den Zug
    la.arm(c.E("w19") - 0.2, "l", "abwehr", 0.3)
    la.move(endk - 1.4, endk - 0.85, LARA_GLEIS, walk=False, rot=268.0)   # dreht sich zu Finn um (Fuß steckt) …
    la.bend(endk - 1.3, (10.0, -6.0), 0.4)                         # … richtet sich auf …
    la.look(endk - 1.1, "cam", 0.35)                                # … und schaut Finn an
    c.pov.at(c.t0, pos=FINN_DRAUSSEN, target=kopf_steh(EMIL_DRAUSSEN, -0.12), dur=0.01, lens=24)
    c.pov.at(c.S("w19") + 1.0, target=V((7.8, 1.4, 1.2)), dur=0.7, lens=21)          # Lara links, Zug rechts
    c.pov.at(c.S("w19") + 1.8, target=V((7.8, 1.4, 1.25)), dur=2.2, lens=23)        # langsam enger
    c.pov.shake = 1.3
