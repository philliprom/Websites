"""Einstellungen für DER FEUERALARM · Teil 4 (MIT BEN).

Sets: keller (Rückblick, Pohl ruft), hof (Hinterhof, blaues Auto, Fahrer, Sander an der Tür),
auto (Rückbank, Fahrt durch die Stadt bis zur roten Ampel). Im Auto sind alle Positionen relativ zum Auto
(c.im_auto: Kamera und Figuren fahren mit).
"""
import math

from mathutils import Vector

import set_hof as H

SHOTS = []


def shot(sid, set_, start):
    def deco(fn):
        SHOTS.append(dict(id=sid, set=set_, start=start, fn=fn))
        return fn
    return deco


def heading(frm, to):
    d = Vector(to) - Vector(frm)
    return math.degrees(math.atan2(d.x, -d.y))


# ============================================================ HINTER DER TURNHALLE (Catcher)
GESTALT = (0.75, -1.55, 0)
PAPA_KOPF = Vector((0.75, -1.55, 1.9))
NOAH = Vector((-0.55, -3.75, 1.52))
BEN = (-1.5, -4.05, 0)
BEN_KOPF = Vector((-1.5, -4.05, 1.62))
TOR = Vector((-8.5, -4.3, 1.0))
AUTO_START, AUTO_STOP = (-26.0, -4.3, 0), (-10.9, -4.3, 0)
TUER_AUSSEN = Vector((0.0, -0.2, 1.3))


def basis(c):
    g, ben = c.a["Gestalt"], c.a["Ben"]
    g.place(GESTALT, heading(GESTALT, (NOAH.x, NOAH.y, 0)))
    g.look(c.t0, "cam", 0.01)
    g.brow(c.t0, "sorge", 0.01)
    ben.place(BEN, heading(BEN, GESTALT))
    ben.look(c.t0, PAPA_KOPF, 0.01)
    ben.brow(c.t0, "schreck", 0.01)
    c.auto_bahn = (-2.0, -1.0, (-80.0, -80.0, 0), (-80.0, -80.0, 0))   # Auto noch nicht da
    return g, ben


@shot("01_catcher", "turnhalle", lambda c: 0.0)
def s01(c):
    g, ben = basis(c)
    g.place(GESTALT, heading(GESTALT, (0.2, 0.5, 0)))   # Rücken zu uns (Ende Teil 3) … dreht sich bei „Aber er steht …“ um
    g.look(c.t0, (0.0, 0.5, 1.6), 0.01)
    t_dreh = c.S("c02") - 0.35
    g.move(t_dreh, t_dreh + 1.0, GESTALT, walk=False, rot=heading(GESTALT, (NOAH.x, NOAH.y, 0)))
    g.look(t_dreh + 0.1, "cam", 0.8)
    c.pov.at(c.t0, pos=Vector((-1.0, -4.7, 1.52)), target=PAPA_KOPF + Vector((0, 0, -0.3)), dur=0.01, lens=40)
    c.pov.at(c.t0 + 0.1, pos=NOAH, target=PAPA_KOPF + Vector((0, 0, -0.12)), dur=c.t1 - c.t0 - 0.1, lens=52)
    c.pov.shake = 0.9


@shot("02_allein", "turnhalle", lambda c: c.S("p01") - 0.3)
def s02(c):
    g, ben = basis(c)
    g.look(c.t0, BEN_KOPF, 0.3)                 # sieht Ben – und wird kalt
    g.brow(c.t0, "boese", 0.3)
    g.say(c.S("p01"), c.env("p01"))
    g.look(c.E("p01") - 0.5, "cam", 0.3)
    c.pov.at(c.t0, pos=NOAH, target=PAPA_KOPF + Vector((0, 0, -0.1)), dur=0.01, lens=48)
    c.pov.at(c.t0 + 0.2, target=PAPA_KOPF + Vector((0, 0, -0.06)), dur=c.t1 - c.t0, lens=58)
    c.pov.shake = 0.7


@shot("03_ben", "turnhalle", lambda c: c.S("b01") - 0.15)
def s03(c):
    g, ben = basis(c)
    g.look(c.t0, BEN_KOPF, 0.01)
    ben.place(BEN, heading(BEN, (NOAH.x, NOAH.y, 0)) + 20)
    ben.look(c.t0, "cam", 0.2)
    ben.bend(c.t0, (6, -16), 0.3)
    ben.say(c.S("b01"), c.env("b01"))
    c.pov.at(c.t0, pos=NOAH, target=BEN_KOPF + Vector((0.08, 0.05, -0.05)), dur=0.01, lens=22)


@shot("04_rein", "turnhalle", lambda c: c.S("p02") - 1.4)
def s04(c):
    g, ben = basis(c)
    c.auto_bahn = (c.t0, c.t0 + 1.5, AUTO_START, AUTO_STOP)
    c.lichthupe = [(c.t0 + 0.1, 999.0)]                  # Scheinwerfer
    g.look(c.t0, TOR, 0.25)
    g.look(c.S("p02") - 0.2, "cam", 0.2)
    g.brow(c.t0, "schreck", 0.2)
    g.say(c.S("p02"), c.env("p02"))
    g.arm(c.S("p02") + 0.6, "r", "zeigen", 0.25)        # zeigt auf die offene Tür
    ben.look(c.t0, TOR, 0.25)
    ben.move(c.S("p02") + 0.9, c.t1 + 0.5, (0.0, -0.3, 0), walk=True, rot=heading(BEN, (0.0, 0.0, 0)))
    c.pov.linear = True
    c.pov.at(c.t0, pos=NOAH, target=PAPA_KOPF + Vector((0, 0, -0.15)), dur=0.01, lens=34)
    c.pov.at(c.t0 + 0.2, target=TOR + Vector((-1.5, 0, 0.0)), dur=0.3, lens=24)       # Scheinwerfer!
    c.pov.at(c.S("p02") - 0.25, target=PAPA_KOPF + Vector((0, 0, -0.15)), dur=0.22, lens=32)
    c.pov.at(c.E("p02") - 0.2, pos=NOAH, target=TUER_AUSSEN, dur=0.25, lens=22)
    c.pov.at(c.E("p02") + 0.05, pos=Vector((-0.05, -0.9, 1.45)), dur=c.t1 - c.E("p02") - 0.05)
    c.pov.run.append((c.E("p02"), c.t1))
    c.pov.shake = 1.4


# ============================================================ IN DER DUNKLEN TURNHALLE
TUER_INNEN = Vector((0.0, 0.75, 1.2))
PAPA_TUER = (0.45, 1.7, 0)
NOAH_H = Vector((-1.6, 4.4, 1.52))
BEN_H = (-2.55, 4.85, 0)
BEN_H_KOPF = Vector((-2.55, 4.85, 1.62))
PAPA_NAH = (-1.0, 3.25, 0)                         # Papa kommt auf Noah zu
PAPA_NAH_KOPF = Vector((-1.0, 3.25, 1.9))
GR_OEFFNUNG = Vector((14.3, 11.5, 1.2))
VERSTECK = Vector((19.45, 11.05, 0.45))            # hinter der schrägen Weichbodenmatte, am Rand
LINA_V = (19.6, 12.05, -1.02)                      # Lina liegt schon dahinter (nur der Kopf zu sehen)
LINA_V_KOPF = Vector((19.6, 12.05, 0.55))
BEN_V = (19.55, 12.75, -1.05)
BEN_V_KOPF = Vector((19.55, 12.75, 0.52))
PAPA_GR = (16.9, 11.2, 0)                          # falscher Papa im Geräteraum


def halle(c, papa=PAPA_NAH, ben=BEN_H):
    g, b, l = c.a["Gestalt"], c.a["Ben"], c.a["Lina"]
    g.place(papa, heading(papa, (NOAH_H.x, NOAH_H.y, 0)))
    g.look(c.t0, "cam", 0.01)
    g.brow(c.t0, "neutral", 0.01)
    b.place(ben, heading(ben, papa))
    b.look(c.t0, PAPA_NAH_KOPF, 0.01)
    b.brow(c.t0, "schreck", 0.01)
    l.place(LINA_V, heading(LINA_V, (VERSTECK.x, VERSTECK.y, 0)))
    l.look(c.t0, "cam", 0.01)
    return g, b, l


@shot("05_drinnen", "halle", lambda c: c.S("p03") - 1.5)
def s05(c):
    g, b, l = halle(c, papa=PAPA_TUER)
    g.place(PAPA_TUER, heading(PAPA_TUER, (0.45, 0.6, 0)))   # drückt die Tür zu …
    g.arm(c.t0, "beide", "greifen", 0.2)
    g.look(c.t0, TUER_INNEN, 0.01)
    g.move(c.S("p03") - 0.3, c.S("p03") + 0.4, PAPA_TUER, walk=False, rot=heading(PAPA_TUER, (NOAH_H.x, NOAH_H.y, 0)))
    g.arm(c.S("p03") - 0.3, "beide", "stehen", 0.4)
    g.look(c.S("p03") - 0.2, "cam", 0.4)
    g.say(c.S("p03"), c.env("p03"))
    b.place((-0.8, 2.6, 0), heading((-0.8, 2.6, 0), BEN_H))
    b.move(c.t0, c.t0 + 1.0, BEN_H, walk=True, rot=heading((-0.8, 2.6, 0), BEN_H))
    b.look(c.t0 + 1.0, (PAPA_TUER[0], PAPA_TUER[1], 1.8), 0.3)
    c.pov.linear = True
    c.pov.at(c.t0, pos=Vector((-0.1, 1.6, 1.5)), target=TUER_INNEN + Vector((0.3, 0, 0)), dur=0.01, lens=20)
    c.pov.at(c.t0 + 0.25, pos=NOAH_H, target=Vector((PAPA_TUER[0], PAPA_TUER[1], 1.6)), dur=0.8, lens=24)
    c.pov.at(c.S("p03"), target=Vector((PAPA_TUER[0], PAPA_TUER[1], 1.8)), dur=1.0, lens=30)
    c.pov.shake = 1.0


@shot("06_regel9", "halle", lambda c: c.S("r9") - 0.7)
def s06(c):
    g, b, l = halle(c, papa=PAPA_TUER)
    g.look(c.t0, TUER_INNEN, 0.3)                        # Papa lauscht an der Tür
    b.look(c.t0, NOAH_H + Vector((0.1, 0.35, -0.55)), 0.3)
    b.look(c.S("b02") - 0.2, "cam", 0.25)
    b.bend(c.S("b02") - 0.2, (12, -20), 0.3)
    b.say(c.S("b02"), c.env("b02"))
    b.look(c.S("b03") - 0.1, NOAH_H + Vector((0.1, 0.35, -0.55)), 0.2)
    b.look(c.S("b03") + 0.7, "cam", 0.2)
    b.brow(c.S("b03"), "boese", 0.2)
    b.say(c.S("b03"), c.env("b03"))
    c.pov.at(c.t0, pos=NOAH_H, target=NOAH_H + Vector((0.05, 0.55, -0.95)), dur=0.01, lens=22)
    c.pov.at(c.S("b02") - 0.25, target=BEN_H_KOPF + Vector((0.05, 0, -0.05)), dur=0.3, lens=22)
    c.pov.shake = 0.7
    c.phone("r9", raise_at=c.t0, lower_at=c.S("b02") - 0.3)


@shot("07_handy", "halle", lambda c: c.S("p04") - 0.25)
def s07(c):
    g, b, l = halle(c, papa=PAPA_TUER)
    g.place(PAPA_TUER, heading(PAPA_TUER, (NOAH_H.x, NOAH_H.y, 0)))
    g.move(c.t0, c.t0 + 1.6, PAPA_NAH, walk=True, rot=heading(PAPA_TUER, (NOAH_H.x, NOAH_H.y, 0)))
    g.look(c.t0, "cam", 0.3)
    g.say(c.S("p04"), c.env("p04"))
    g.arm(c.S("p04") + 1.2, "r", "zeigen", 0.35)         # Hand aus: „Gib mir dein Handy.“
    g.brow(c.S("p04") + 1.0, "skeptisch", 0.3)
    b.look(c.t0, (PAPA_NAH[0], PAPA_NAH[1], 1.8), 0.3)
    c.pov.at(c.t0, pos=NOAH_H, target=Vector((PAPA_TUER[0], PAPA_TUER[1], 1.75)), dur=0.01, lens=28)
    c.pov.at(c.t0 + 0.2, pos=NOAH_H + Vector((-0.15, 0.25, 0)), target=PAPA_NAH_KOPF + Vector((0, 0, -0.2)),
             dur=1.6, lens=32)
    c.pov.shake = 0.8


@shot("08_regel10", "halle", lambda c: c.S("r10") - 0.7)
def s08(c):
    g, b, l = halle(c)
    g.arm(c.t0, "r", "zeigen", 0.01)
    g.look(c.t0, "cam", 0.01)
    b.look(c.t0, NOAH_H + Vector((0.1, 0.35, -0.55)), 0.3)
    cam = NOAH_H + Vector((-0.15, 0.25, 0))
    c.pov.at(c.t0, pos=cam, target=cam + Vector((0.05, 0.55, -0.95)), dur=0.01, lens=22)
    c.pov.shake = 0.7
    c.phone("r10", raise_at=c.t0, lower_at=c.t1 - 0.2)


@shot("09_hund", "halle", lambda c: c.S("n04") - 0.2)
def s09(c):
    g, b, l = halle(c)
    g.arm(c.t0, "r", "zeigen", 0.01)
    g.arm(c.t0 + 0.2, "r", "stehen", 0.5)
    g.look(c.t0, "cam", 0.01)
    g.brow(c.S("p05"), "neutral", 0.3)
    g.say(c.S("p05"), c.env("p05"))
    b.look(c.t0, PAPA_NAH_KOPF, 0.01)
    cam = NOAH_H + Vector((-0.15, 0.25, 0))
    c.pov.at(c.t0, pos=cam, target=PAPA_NAH_KOPF + Vector((0, 0, -0.12)), dur=0.01, lens=42)
    c.pov.at(c.t0 + 0.2, target=PAPA_NAH_KOPF + Vector((0, 0, -0.08)), dur=c.t1 - c.t0, lens=52)
    c.pov.shake = 0.6


@shot("10_regel11", "halle", lambda c: c.S("r11") - 0.7)
def s10(c):
    g, b, l = halle(c)
    g.look(c.t0, "cam", 0.01)
    cam = NOAH_H + Vector((-0.15, 0.25, 0))
    c.pov.at(c.t0, pos=cam, target=cam + Vector((0.05, 0.55, -0.95)), dur=0.01, lens=22)
    c.pov.shake = 0.9
    c.phone("r11", raise_at=c.t0, lower_at=c.t1 - 0.15)


@shot("11_schade", "halle", lambda c: c.S("p06") - 0.3)
def s11(c):
    g, b, l = halle(c)
    g.look(c.t0, "cam", 0.01)
    g.brow(c.t0, "boese", 0.3)
    g.say(c.S("p06"), c.env("p06"))
    g.move(c.E("p06") - 0.2, c.t1 + 0.6, (-1.3, 3.75, 0), walk=True, rot=heading(PAPA_NAH, (NOAH_H.x, NOAH_H.y, 0)))
    g.arm(c.E("p06") - 0.1, "r", "greifen", 0.25)
    b.look(c.S("b05") - 0.1, "cam", 0.2)
    b.say(c.S("b05"), c.env("b05"))
    b.move(c.S("b05") + 0.2, c.t1 + 1.0, (2.5, 6.5, 0), walk=True, rot=heading(BEN_H, (14, 11.5, 0)))
    cam = NOAH_H + Vector((-0.15, 0.25, 0))
    c.pov.at(c.t0, pos=cam, target=PAPA_NAH_KOPF + Vector((0, 0, -0.06)), dur=0.01, lens=55)
    c.pov.at(c.S("b05") - 0.15, target=BEN_H_KOPF + Vector((0.4, 0.5, 0)), dur=0.2, lens=20)
    c.pov.shake = 1.2


@shot("12_flucht", "halle", lambda c: c.E("b05") + 0.2)
def s12(c):
    g, b, l = halle(c)
    p0 = NOAH_H + Vector((-0.15, 0.25, 0))
    g.place((-1.3, 3.75, 0), heading((-1.3, 3.75, 0), (14, 11.5, 0)))
    g.move(c.t0 + 0.4, c.t1 + 1.5, (8.5, 9.0, 0), walk=True, rot=heading((-1.3, 3.75, 0), (14, 11.5, 0)))
    g.look(c.t0, "cam", 0.2)
    g.brow(c.t0, "boese", 0.01)
    b.place((2.5, 6.5, 0), heading((2.5, 6.5, 0), (14, 11.5, 0)))
    b.move(c.t0, c.t1, (14.4, 11.6, 0), walk=True, rot=heading((2.5, 6.5, 0), (14, 11.5, 0)))
    c.pov.linear = True
    c.pov.at(c.t0, pos=p0, target=Vector((6.0, 8.0, 1.4)), dur=0.01, lens=18)
    c.pov.at(c.t0 + 0.05, pos=Vector((11.6, 10.5, 1.5)), dur=c.t1 - c.t0 - 0.05)
    c.pov.at(c.S("s01") + 0.4, target=Vector((-13.0, 8.0, 5.0)), dur=0.3, lens=22)      # Lautsprecher, Blick zurück
    c.pov.at(c.S("s01") + 1.6, target=Vector((14.0, 11.5, 1.2)), dur=0.3, lens=18)
    c.pov.run.append((c.t0, c.t1))
    c.pov.shake = 1.5


@shot("13_regel12", "halle", lambda c: c.S("r12") - 0.6)
def s13(c):
    g, b, l = halle(c)
    g.place((8.5, 9.0, 0), heading((8.5, 9.0, 0), (14, 11.5, 0)))
    g.move(c.t0, c.t1 + 2.0, (12.4, 10.8, 0), walk=True, rot=heading((8.5, 9.0, 0), (14, 11.5, 0)))
    b.place((14.4, 11.6, 0), heading((14.4, 11.6, 0), (19, 12, 0)))
    b.move(c.t0 + 0.6, c.t1, (18.5, 12.6, 0), walk=True, rot=heading((14.4, 11.6, 0), (19, 12.6, 0)))
    cam = Vector((11.6, 10.5, 1.5))
    c.pov.at(c.t0, pos=cam, target=cam + Vector((0.3, -0.45, -0.95)), dur=0.01, lens=22)
    c.pov.at(c.E("r12") - 0.1, pos=Vector((15.6, 11.0, 1.2)), target=Vector((19.3, 12.3, 0.7)), dur=c.t1 - c.E("r12") + 0.1,
             lens=20)
    c.pov.shake = 1.2
    c.phone("r12", raise_at=c.t0, lower_at=c.E("r12") - 0.15)


@shot("14_versteck", "halle", lambda c: c.S("p07") - 1.4)
def s14(c):
    g, b, l = halle(c, papa=(13.0, 11.0, 0), ben=BEN_V)
    g.place((13.0, 11.0, 0), heading((13.0, 11.0, 0), PAPA_GR))
    g.move(c.t0 + 0.3, c.S("p07") + 0.3, PAPA_GR, walk=True, rot=heading((13.0, 11.0, 0), PAPA_GR))
    g.look(c.t0, (19.0, 12.0, 1.0), 0.3)
    g.look(c.S("p07") + 0.4, (17.0, 14.5, 1.0), 0.8)          # sucht den Raum ab
    g.brow(c.t0, "neutral", 0.01)
    g.say(c.S("p07"), c.env("p07"))
    b.place(BEN_V, heading(BEN_V, (VERSTECK.x, VERSTECK.y, 0)))
    b.look(c.t0, GR_OEFFNUNG, 0.01)
    c.pov.at(c.t0, pos=VERSTECK + Vector((-0.3, 0, 0.35)), target=GR_OEFFNUNG + Vector((0, 0, -0.3)), dur=0.01, lens=20)
    c.pov.at(c.t0 + 0.3, pos=VERSTECK, target=Vector((PAPA_GR[0], PAPA_GR[1], 0.9)), dur=0.6, lens=24)
    c.pov.shake = 0.5


@shot("15_lina", "halle", lambda c: c.S("l01") - 0.25)
def s15(c):
    g, b, l = halle(c, papa=PAPA_GR, ben=BEN_V)
    g.place(PAPA_GR, heading(PAPA_GR, (17.0, 14.5, 0)))
    g.look(c.t0, (17.0, 14.5, 1.0), 0.01)
    l.look(c.t0, "cam", 0.01)
    l.brow(c.t0, "sorge", 0.01)
    l.say(c.S("l01"), c.env("l01"))
    l.say(c.S("l02"), c.env("l02"))
    b.place(BEN_V, heading(BEN_V, (VERSTECK.x, VERSTECK.y, 0)))
    b.look(c.t0, LINA_V_KOPF, 0.01)
    b.brow(c.t0, "schreck", 0.01)
    b.say(c.S("b06"), c.env("b06"))
    c.pov.at(c.t0, pos=VERSTECK, target=LINA_V_KOPF + Vector((0, 0, -0.03)), dur=0.01, lens=24)
    c.pov.at(c.S("b06") - 0.1, target=BEN_V_KOPF, dur=0.25, lens=24)
    c.pov.at(c.S("l02") - 0.15, target=LINA_V_KOPF + Vector((0, 0, -0.03)), dur=0.25, lens=26)
    c.pov.shake = 0.4


@shot("16_regel13", "halle", lambda c: c.S("r13") - 0.7)
def s16(c):
    g, b, l = halle(c, papa=PAPA_GR, ben=BEN_V)
    g.place(PAPA_GR, heading(PAPA_GR, (VERSTECK.x, VERSTECK.y, 0)))
    g.move(c.E("r13") + 0.1, c.t1 + 1.0, (18.0, 11.15, 0), walk=True, rot=heading(PAPA_GR, (VERSTECK.x, VERSTECK.y, 0)))
    g.look(c.t0, (VERSTECK.x, VERSTECK.y, 0.6), 0.5)
    l.look(c.t0, VERSTECK + Vector((0.1, 0.1, -0.3)), 0.3)          # schaut aufs Handy
    l.look(c.E("r13") + 0.1, "cam", 0.2)
    l.brow(c.t0, "sorge", 0.01)
    b.place(BEN_V, heading(BEN_V, (VERSTECK.x, VERSTECK.y, 0)))
    b.look(c.t0, LINA_V_KOPF, 0.01)
    c.pov.at(c.t0, pos=VERSTECK, target=VERSTECK + Vector((-0.2, -0.45, -0.4)), dur=0.01, lens=20)
    c.pov.at(c.E("r13") - 0.05, target=LINA_V_KOPF + Vector((0, 0, -0.03)), dur=0.25, lens=26)
    c.pov.at(c.E("r13") + 0.6, target=Vector((17.6, 11.15, 0.5)), dur=0.3, lens=24)      # seine Füße direkt vor der Matte
    c.pov.shake = 0.5
    c.phone("r13", raise_at=c.t0, lower_at=c.E("r13") - 0.05)
