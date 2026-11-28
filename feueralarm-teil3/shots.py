"""Einstellungen für DER FEUERALARM · Teil 3 (FENSTER).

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


# ============================================================ IM AUTO (steht an der Ampel)
CAM = Vector(H.NOAH_AUGE)
CAM_MITTE = Vector((0.1, -0.48, 1.16))
FAHRER = (H.FAHRER_SITZ[0], H.FAHRER_SITZ[1], H.SITZ_Z["Fahrer"])
BEN = (H.BEN_SITZ[0], H.BEN_SITZ[1], H.SITZ_Z["Ben"])
FAHRER_KOPF = Vector((H.FAHRER_SITZ[0], H.FAHRER_SITZ[1] - 0.03, 1.44))
BEN_KOPF = Vector((H.BEN_SITZ[0], H.BEN_SITZ[1], 1.32))
STRASSE = (H.FAHRER_SITZ[0], 14.0, 1.35)
FENSTER_HR = Vector((0.83, -0.57, 1.3))
AMPEL_REL = Vector((4.4 - H.SPUR_X, H.AMPEL_Y - 0.36 - H.STOP_Y, 3.6))


@shot("01_gruen", "auto", lambda c: 0.0)
def s01(c):
    c.glas_aus = True
    c.im_auto = True
    c.auto_steht = True
    c.fenster = (-2.0, -1.0)                       # Scheibe ist unten (Ende Teil 2)
    t_gruen = c.W("r7", 3) - 0.05                  # bei „grün“ springt die Ampel um
    c.ampel = [(0.0, "rotgelb"), (t_gruen, "gruen")]
    f, ben = c.a["Fahrer"], c.a["Ben"]
    f.place(FAHRER, 180)
    f.arm(c.t0, "beide", "tisch", 0.01)
    f.look(c.t0, "cam", 0.01)
    f.bend(c.t0, (0, -32), 0.01)
    f.brow(c.t0, "boese", 0.01)
    f.look(t_gruen - 0.1, STRASSE, 0.3)            # Grün: er schaut nach vorn und gibt Gas …
    f.bend(t_gruen - 0.1, (0, 0), 0.3)
    ben.place(BEN, 180)
    ben.look(c.t0, AMPEL_REL, 0.01)
    ben.brow(c.t0, "schreck", 0.01)
    ben.look(c.S("t01") - 0.2, "cam", 0.2)
    ben.bend(c.S("t01") - 0.2, (8, -22), 0.25)
    ben.say(c.S("t01"), c.env("t01"))
    ben.arm(c.S("t01") + 0.3, "r", "zeigen", 0.3)
    # Kamera: Ampel (rot-gelb → grün) → Ben → durchs offene Fenster nach draußen
    c.pov.at(c.t0, pos=CAM_MITTE, target=AMPEL_REL + Vector((0, 0, -0.25)), dur=0.01, lens=40)
    c.pov.at(c.S("t01") - 0.25, pos=CAM, target=BEN_KOPF + Vector((0.2, 0.15, -0.1)), dur=0.25, lens=18)
    t_sprung = c.E("t01") - 0.25
    c.pov.at(t_sprung, target=FENSTER_HR + Vector((0.6, 0.0, -0.15)), dur=0.25, lens=18)
    c.pov.at(t_sprung + 0.2, pos=FENSTER_HR + Vector((0.25, 0.0, -0.05)), dur=0.35)
    c.pov.at(t_sprung + 0.55, pos=FENSTER_HR + Vector((1.2, 0.05, -0.55)), target=Vector((2.6, -0.4, -0.2)),
             dur=0.3)
    c.pov.tilt(c.t0, 0, 0.01)
    c.pov.tilt(t_sprung + 0.3, 25, 0.4)
    c.pov.shake = 1.4


# ============================================================ DRAUSSEN AN DER AMPEL
SY = H.STOP_Y
AUTO_X = H.SPUR_X
LANDUNG = Vector((AUTO_X + 2.2, SY - 0.4, 0.55))
GEH_X = 6.0                                        # Gehweg rechts
CONTAINER = [(6.35, H.AMPEL_Y + dy) for dy in (5.6, 7.2, 8.8)]
VERSTECK = Vector((7.35, H.AMPEL_Y + 6.45, 0.78))  # hinter den Containern, geduckt
LUECKE = Vector((5.2, H.AMPEL_Y + 6.4, 0.9))       # Blick durch die Lücke zwischen zwei Containern
BEN_VERSTECK = (7.6, H.AMPEL_Y + 7.65, -0.62)      # Ben geduckt hinter Container 2/3 (Beine im Boden)
BEN_KOPF_VERSTECK = Vector((7.6, H.AMPEL_Y + 7.6, 1.05))


def strasse_basis(c):
    c.fenster = (-2.0, -1.0)
    c.ampel = [(0.0, "gruen")]
    return c.a["Fahrer"], c.a["Ben"]


@shot("02_landung", "strasse", lambda c: c.E("t01") + 0.35)
def s02(c):
    f, ben = strasse_basis(c)
    # Fahrer auf der anderen Seite des Autos: Kopf über dem Dach, dann ums Auto herum
    f0 = (AUTO_X - 1.05, SY + 1.95, 0)
    f.place(f0, heading(f0, (AUTO_X + 3.0, SY - 0.5, 0)))
    f.look(c.t0, "cam", 0.01)
    f.brow(c.t0, "boese", 0.01)
    f.arm(c.S("t02") - 0.1, "r", "zeigen", 0.25)
    f.say(c.S("t02"), c.env("t02"))
    um = (AUTO_X - 0.4, SY + 2.9, 0)
    f.move(c.E("t02") - 0.1, c.t1 + 0.4, um, walk=True, rot=heading(f0, um))
    # Ben klettert hinterher und rennt los
    b0 = (AUTO_X + 1.15, SY - 0.75, 0)
    b1 = (GEH_X - 0.4, SY + 1.5, 0)
    ben.place(b0, heading(b0, b1))
    ben.look(c.t0, "cam", 0.2)
    ben.brow(c.t0, "schreck", 0.01)
    ben.move(c.S("t02") + 0.2, c.t1 + 0.6, b1, walk=True, rot=heading(b0, b1))
    c.pov.linear = True
    c.pov.at(c.t0, pos=LANDUNG, target=Vector((AUTO_X - 0.6, SY + 1.4, 1.5)), dur=0.01, lens=18)
    c.pov.at(c.t0 + 0.35, pos=LANDUNG + Vector((0.3, 0.2, 1.0)), target=Vector((AUTO_X - 1.05, SY + 1.95, 1.75)),
             dur=0.45, lens=22)
    c.pov.tilt(c.t0, 18, 0.01)
    c.pov.tilt(c.t0 + 0.2, 0, 0.4)
    c.pov.shake = 1.5


@shot("03_rennen", "strasse", lambda c: c.S("t03") - 0.25)
def s03(c):
    f, ben = strasse_basis(c)
    p0 = Vector((GEH_X - 0.6, SY + 0.3, 1.55))
    p1 = Vector((GEH_X - 0.2, H.AMPEL_Y + 2.5, 1.55))
    ben.place((GEH_X - 0.3, SY + 2.2, 0), 0)       # dreht sich zu Noah um, dann rennt er los
    b_ziel = (GEH_X + 0.1, H.AMPEL_Y + 4.6, 0)
    ben.move(c.t0, c.t1 + 0.3, b_ziel, walk=True, rot=heading((GEH_X, SY, 0), b_ziel))
    ben.look(c.t0, "cam", 0.3)
    ben.say(c.S("t03"), c.env("t03"))
    ben.arm(c.S("t03") + 0.2, "r", "zeigen", 0.3)
    # Fahrer rennt hinterher (beim Blick zurück zu sehen)
    fa = (AUTO_X + 1.6, SY - 0.6, 0)                # hinter Noah
    f.place(fa, 0)
    f.move(c.t0, c.t1 + 0.5, (GEH_X - 0.5, H.AMPEL_Y - 4.0, 0), walk=True, rot=0)
    f.look(c.t0, "cam", 0.2)
    f.brow(c.t0, "boese", 0.01)
    c.pov.linear = True
    c.pov.at(c.t0, pos=p0, target=Vector((GEH_X, H.AMPEL_Y + 6.0, 1.3)), dur=0.01, lens=18)
    c.pov.at(c.t0 + 0.05, pos=p1, dur=c.t1 - c.t0)
    c.pov.at(c.S("t04") - 0.2, target=Vector((4.5, SY + 3.6, 1.75)), dur=0.25, lens=24)   # Blick zurück
    c.pov.at(c.E("t04") - 0.1, target=Vector((GEH_X + 0.3, H.AMPEL_Y + 6.0, 1.0)), dur=0.25, lens=18)
    c.pov.run.append((c.t0, c.t1 + 0.2))
    c.pov.shake = 1.5


@shot("04_runter", "strasse", lambda c: c.S("t05") - 0.15)
def s04(c):
    f, ben = strasse_basis(c)
    ben.place((GEH_X + 0.2, H.AMPEL_Y + 4.5, 0), 0)
    ben.look(c.t0, "cam", 0.01)
    ben.brow(c.t0, "schreck", 0.01)
    ben.say(c.S("t05"), c.env("t05"))
    ben.arm(c.S("t05"), "r", "zeigen", 0.25)
    stand = (BEN_VERSTECK[0], BEN_VERSTECK[1], 0.0)
    ben.move(c.S("t05") + 0.5, c.t1 - 0.45, stand, walk=True, rot=heading((GEH_X, H.AMPEL_Y + 4.5, 0), stand))
    ben.move(c.t1 - 0.45, c.t1 - 0.15, BEN_VERSTECK, walk=False)          # duckt sich hinter den Container
    f.place((GEH_X - 0.6, H.AMPEL_Y - 6.0, 0), 0)
    c.pov.linear = True
    c.pov.at(c.t0, pos=Vector((GEH_X - 0.1, H.AMPEL_Y + 2.7, 1.55)), target=Vector((GEH_X + 0.2, H.AMPEL_Y + 4.5, 1.55)),
             dur=0.01, lens=18)
    t_los = c.S("t05") + 0.55
    c.pov.at(t_los, pos=Vector((7.45, H.AMPEL_Y + 4.55, 1.25)), target=Vector((7.4, H.AMPEL_Y + 7.0, 0.9)),
             dur=(c.t1 - t_los) * 0.55)
    c.pov.at(t_los + (c.t1 - t_los) * 0.55, pos=VERSTECK, target=LUECKE, dur=(c.t1 - t_los) * 0.45, lens=22)
    c.pov.run.append((t_los, c.t1))
    c.pov.shake = 1.4


@shot("05_vorbei", "strasse", lambda c: c.S("t06") - 1.4)
def s05(c):
    f, ben = strasse_basis(c)
    ben.place(BEN_VERSTECK, heading(BEN_VERSTECK, LUECKE))  # geduckt neben Noah
    ben.look(c.t0, LUECKE, 0.01)
    ben.brow(c.t0, "schreck", 0.01)
    # Fahrer rennt heran, bleibt vor der Lücke stehen, telefoniert, geht zurück
    fa, fb = (GEH_X - 0.9, H.AMPEL_Y - 3.0, 0), (GEH_X - 1.0, H.AMPEL_Y + 6.1, 0)
    f.place(fa, 0)
    f.move(c.t0, c.t0 + 1.15, fb, walk=True, rot=0)
    f.move(c.t0 + 1.15, c.t0 + 1.5, fb, walk=False, rot=-60)
    f.look(c.t0, (GEH_X - 1.0, H.AMPEL_Y + 14, 1.6), 0.3)
    f.look(c.t0 + 1.2, (8.5, H.AMPEL_Y + 7.5, 1.4), 0.5)      # schaut sich um … in Richtung Container
    f.look(c.S("t06"), (GEH_X - 3.0, H.AMPEL_Y + 9, 1.6), 0.6)
    f.arm(c.t0 + 1.25, "r", "telefon", 0.4)
    f.say(c.S("t06"), c.env("t06"))
    f.brow(c.S("t06"), "boese", 0.3)
    f.move(c.E("t06") + 0.4, c.t1 + 1.0, (GEH_X - 1.2, H.AMPEL_Y - 3.0, 0), walk=True, rot=180)
    c.phone_prop = "Fahrer"
    c.pov.at(c.t0, pos=VERSTECK, target=LUECKE, dur=0.01, lens=22)
    c.pov.at(c.t0 + 1.1, target=LUECKE + Vector((-0.3, -0.1, 0.5)), dur=0.6, lens=26)
    c.pov.shake = 0.9


@shot("06_woher", "strasse", lambda c: c.S("t07") - 0.15)
def s06(c):
    f, ben = strasse_basis(c)
    ben.place(BEN_VERSTECK, heading(BEN_VERSTECK, VERSTECK))
    ben.look(c.t0, "cam", 0.2)
    ben.brow(c.t0, "sorge", 0.2)
    ben.say(c.S("t07"), c.env("t07"))
    f.place((GEH_X - 1.2, H.AMPEL_Y - 3.0, 0), 180)
    kopf = BEN_KOPF_VERSTECK
    c.pov.at(c.t0, pos=VERSTECK, target=kopf + Vector((0.0, 0.0, -0.05)), dur=0.01, lens=18)


@shot("07_regel8", "strasse", lambda c: c.S("r8") - 0.7)
def s07(c):
    f, ben = strasse_basis(c)
    ben.place(BEN_VERSTECK, heading(BEN_VERSTECK, VERSTECK))
    kopf = BEN_KOPF_VERSTECK
    ben.look(c.t0, VERSTECK + Vector((0.0, 0.3, -0.45)), 0.3)
    ben.look(c.S("t08") - 0.2, "cam", 0.25)
    ben.brow(c.S("t08") - 0.2, "skeptisch", 0.3)
    ben.say(c.S("t08"), c.env("t08"))
    f.place((0, -60, -30), 0)
    handy_blick = VERSTECK + Vector((-0.6, 0.05, -0.95))    # nach unten, Containerwand als Hintergrund
    c.pov.at(c.t0, pos=VERSTECK, target=handy_blick, dur=0.01, lens=22)
    c.pov.at(c.S("t08") - 0.25, target=kopf, dur=0.3, lens=18)
    c.pov.at(c.S("t09") + 0.2, target=handy_blick, dur=0.3, lens=22)   # Handy schnell weg
    c.pov.shake = 0.7
    c.phone("r8", raise_at=c.t0, lower_at=c.S("t09") + 0.3)


# ============================================================ HINTER DER TURNHALLE
GESTALT = (0.75, -1.55, 0)


@shot("08_turnhalle", "turnhalle", lambda c: c.S("t10") - 1.4)
def s08(c):
    g, ben = c.a["Gestalt"], c.a["Ben"]
    g.place(GESTALT, heading(GESTALT, (0.2, 0.5, 0)))          # Rücken zu uns, schaut zur Tür
    g.look(c.t0, (0.0, 0.5, 1.6), 0.01)
    b0 = (-4.6, -9.2, 0)
    ben.place(b0, heading(b0, GESTALT))
    ben.move(c.t0, c.S("t10") - 0.2, (-3.9, -7.9, 0), walk=True, rot=heading(b0, GESTALT))
    ben.look(c.t0, (GESTALT[0], GESTALT[1], 1.6), 0.3)
    ben.look(c.S("t10") - 0.1, "cam", 0.25)
    ben.brow(c.t0, "schreck", 0.2)
    ben.say(c.S("t10"), c.env("t10"))
    c.pov.linear = True
    c.pov.at(c.t0, pos=Vector((-5.6, -11.5, 1.5)), target=Vector((0.5, -1.0, 1.4)), dur=0.01, lens=24)
    c.pov.at(c.t0 + 0.05, pos=Vector((-4.6, -9.6, 1.5)), dur=c.S("t10") - c.t0 - 0.3)
    c.pov.at(c.S("t10") - 0.2, target=Vector((-3.9, -7.85, 1.55)), dur=0.25, lens=19)
    c.pov.run.append((c.t0, c.S("t10") - 0.3))
    c.pov.shake = 1.0


@shot("09_papa", "turnhalle", lambda c: c.S("t11") - 0.4)
def s09(c):
    g, ben = c.a["Gestalt"], c.a["Ben"]
    g.place(GESTALT, heading(GESTALT, (0.2, 0.5, 0)))
    g.look(c.t0, (0.0, 0.5, 1.6), 0.01)
    g.look(c.E("t11") + 0.3, (-2.6, -0.5, 1.75), 1.5)         # dreht langsam den Kopf … (nur halb)
    g.bend(c.E("t11") + 0.5, (0, 10), 1.3)
    ben.place((-3.9, -7.9, 0), heading((-3.9, -7.9, 0), GESTALT))
    ben.look(c.t0, (GESTALT[0], GESTALT[1], 1.7), 0.01)
    kopf = Vector((GESTALT[0], GESTALT[1], 1.95))
    c.pov.at(c.t0, pos=Vector((-4.5, -9.4, 1.5)), target=kopf + Vector((0, 0, -0.35)), dur=0.01, lens=34)
    c.pov.at(c.t0 + 0.1, pos=Vector((-2.4, -6.0, 1.5)), target=kopf + Vector((0, 0, -0.2)), dur=c.t1 - c.t0, lens=50)
    c.pov.shake = 0.8
