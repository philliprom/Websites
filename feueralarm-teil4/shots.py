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


# ============================================================ HINTER DER TURNHALLE (Teil 4)
GESTALT = (0.75, -1.55, 0)
PAPA_KOPF = Vector((0.75, -1.55, 1.9))
NOAH = Vector((-0.55, -3.75, 1.52))
BEN = (-1.5, -4.05, 0)
BEN_KOPF = Vector((-1.5, -4.05, 1.62))
PAPA_HANDY = Vector((0.92, -1.75, 1.0))
TOR = Vector((-8.5, -4.3, 1.0))
AUTO_START, AUTO_STOP = (-26.0, -4.3, 0), (-10.9, -4.3, 0)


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
    # Rücken zu uns (Ende Teil 3) … dreht sich ganz um: Papa
    g.place(GESTALT, heading(GESTALT, (0.2, 0.5, 0)))
    g.look(c.t0, (0.0, 0.5, 1.6), 0.01)
    g.move(0.35, 1.35, GESTALT, walk=False, rot=heading(GESTALT, (NOAH.x, NOAH.y, 0)))
    g.look(0.45, "cam", 0.8)
    g.brow(1.0, "sorge", 0.3)
    c.pov.at(c.t0, pos=Vector((-1.0, -4.7, 1.52)), target=PAPA_KOPF + Vector((0, 0, -0.3)), dur=0.01, lens=40)
    c.pov.at(c.t0 + 0.1, pos=NOAH, target=PAPA_KOPF + Vector((0, 0, -0.12)), dur=2.6, lens=52)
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
    ben.brow(c.t0, "schreck", 0.01)
    ben.bend(c.t0, (6, -16), 0.3)
    ben.say(c.S("b01"), c.env("b01"))
    ben.arm(c.S("b01") + 0.8, "r", "zeigen", 0.3)
    c.pov.at(c.t0, pos=NOAH, target=BEN_KOPF + Vector((0.08, 0.05, -0.05)), dur=0.01, lens=22)


@shot("04_hand", "turnhalle", lambda c: c.S("p02") - 0.2)
def s04(c):
    g, ben = basis(c)
    g.look(c.t0, "cam", 0.2)
    g.brow(c.t0, "sorge", 0.2)
    g.say(c.S("p02"), c.env("p02"))
    g.arm(c.S("p02") + 0.9, "r", "zeigen", 0.4)         # streckt die Hand aus: „Komm mit mir.“
    g.move(c.S("p02") + 0.8, c.t1 + 0.4, (0.35, -2.25, 0), walk=True, rot=heading(GESTALT, (NOAH.x, NOAH.y, 0)))
    ben.look(c.t0, PAPA_KOPF, 0.01)
    c.pov.at(c.t0, pos=NOAH, target=PAPA_KOPF + Vector((0, 0, -0.25)), dur=0.01, lens=36)
    c.pov.at(c.t0 + 0.2, target=PAPA_KOPF + Vector((-0.1, -0.3, -0.25)), dur=c.t1 - c.t0, lens=40)


@shot("05_regel9", "turnhalle", lambda c: c.S("r9") - 0.7)
def s05(c):
    g, ben = basis(c)
    g.place((0.35, -2.25, 0), heading((0.35, -2.25, 0), (NOAH.x, NOAH.y, 0)))
    g.arm(c.t0, "r", "schluessel", 0.01)                 # sein Handy liegt ruhig in der Hand
    g.look(c.t0, "cam", 0.01)
    c.phone_prop = "Gestalt"
    ben.look(c.t0, NOAH + Vector((0.1, 0.4, -0.6)), 0.3)
    hand = Vector((0.55, -2.45, 0.98))
    kopf = Vector((0.35, -2.25, 1.9))
    c.pov.at(c.t0, pos=NOAH, target=NOAH + Vector((0.05, 0.55, -0.95)), dur=0.01, lens=22)
    c.pov.at(c.E("r9") - 0.25, target=hand, dur=0.35, lens=34)          # … während Papas Handy unberührt ist
    c.pov.at(c.S("n03") + 0.3, target=kopf + Vector((0, 0, -0.1)), dur=0.5, lens=40)
    c.pov.shake = 0.8
    c.phone("r9", raise_at=c.t0, lower_at=c.E("r9") - 0.3)


@shot("06_auto", "turnhalle", lambda c: c.S("p03") - 1.6)
def s06(c):
    g, ben = basis(c)
    pg = (0.35, -2.25, 0)
    g.place(pg, heading(pg, (NOAH.x, NOAH.y, 0)))
    g.look(c.t0, TOR, 0.25)
    g.look(c.S("p03") - 0.2, "cam", 0.2)
    g.brow(c.t0, "schreck", 0.2)
    g.arm(c.S("p03"), "r", "zeigen", 0.25)
    g.say(c.S("p03"), c.env("p03"))
    ben.look(c.t0, TOR, 0.25)
    ben.look(c.S("b02") - 0.15, "cam", 0.2)
    ben.say(c.S("b02"), c.env("b02"))
    c.auto_bahn = (c.t0, c.t0 + 1.5, AUTO_START, AUTO_STOP)
    c.lichthupe = [(c.t0 + 0.1, 999.0)]                  # Scheinwerfer an
    kopf = Vector((pg[0], pg[1], 1.9))
    c.pov.at(c.t0, pos=NOAH, target=kopf + Vector((0, 0, -0.15)), dur=0.01, lens=34)
    c.pov.at(c.t0 + 0.2, target=TOR + Vector((-1.5, 0, 0.0)), dur=0.3, lens=24)       # Scheinwerfer!
    c.pov.at(c.S("p03") - 0.25, target=kopf + Vector((0, 0, -0.15)), dur=0.22, lens=32)
    c.pov.at(c.S("b02") - 0.15, target=BEN_KOPF + Vector((0.05, 0.0, -0.05)), dur=0.2, lens=22)
    c.pov.shake = 1.4
