"""Einstellungen für DER FEUERALARM · Teil 6 – FINALE.

Sets: klasse6 (Raum 204 wie Ende Teil 5, Tür hinter dem Pult beweglich), keller6 (Pohls Werkstatt K3 mit beweglicher
Tür, Kellerflur davor, Kellerfenster). Der Abstimmungs-Block (VARIANTE A/B) hat eigene Einstellungen, alles danach ist
in beiden Fassungen identisch (gleiche Zeiten, siehe timeline.py).
"""
import math

from mathutils import Vector

from story import VARIANTE

SHOTS = []


def shot(sid, set_, start):
    def deco(fn):
        SHOTS.append(dict(id=sid, set=set_, start=start, fn=fn))
        return fn
    return deco


def heading(frm, to):
    dx, dy = to[0] - frm[0], to[1] - frm[1]
    return math.degrees(math.atan2(dx, -dy))


# ============================================================ RAUM 204 (Ende Teil 5)
P = Vector((-0.9, 5.47, 1.5))                       # Noah steht hinter dem Pult
BEN_H = (-0.15, 4.5, 0)
BEN_H_KOPF = Vector((-0.15, 4.5, 1.6))
FENSTER_T = Vector((3.94, 4.81, 1.58))              # Türfenster der Klassentür
SANDER_T = (4.55, 4.81, 0)                           # draußen vor dem Türfenster
TUER_IN = Vector((3.9, 4.55, 1.3))
KEIL_ZIEL = (3.5, 4.12, 0.0)
VORB_IN = Vector((-3.0, 5.95, 1.2))                 # Tür hinter dem Pult
DOORWAY = Vector((-2.95, 5.8, 1.5))


def klasse(c, tuer=0.0, stuhl=True):
    b, s = c.a["Ben"], c.a["Sander"]
    b.place(BEN_H, heading(BEN_H, (P.x, P.y)))
    b.look(c.t0, "cam", 0.01)
    b.brow(c.t0, "schreck", 0.01)
    s.place(SANDER_T, heading(SANDER_T, (2.0, 4.81, 0)))
    s.look(c.t0, "cam", 0.01)
    s.brow(c.t0, "neutral", 0.01)
    c.dreh("flurtuer_angel", 2, [(c.t0, tuer)])
    if stuhl:
        c.schieb("stuhl_keil", [(c.t0, KEIL_ZIEL)])
        c.dreh("stuhl_keil", 2, [(c.t0, 90.0)])
        c.dreh("stuhl_keil", 0, [(c.t0, 12.0)])
    return b, s


@shot("01_catcher", "klasse6", lambda c: 0.0)
def s01(c):
    b, s = klasse(c)
    s.say(c.S("s01"), c.env("s01"))
    s.bend(c.S("s01"), (6, 0), 0.5)
    c.wackel("flurtuer_angel", 2, c.E("s01") - 0.2, c.E("s01") + 0.3, 0.9, 10.0)     # „Eins.“ – ein Ruck an der Tür
    c.pov.at(c.t0, pos=P, target=FENSTER_T + Vector((0, 0, -0.04)), dur=0.01, lens=38)
    c.pov.at(c.t0 + 0.1, target=FENSTER_T, dur=c.S("s01") - 0.1, lens=46)              # langsam ran an ihr Gesicht
    c.pov.shake = 0.6


def handy_blick(c, state, raise_at=None):
    b, s = klasse(c)
    b.look(c.t0, P + Vector((0.0, -0.35, -0.45)), 0.15)
    c.pov.at(c.t0, pos=P, target=P + Vector((-0.05, -1.6, -1.05)), dur=0.01, lens=19)
    c.pov.shake = 0.4
    c.phone(state, raise_at=raise_at, lower_at=c.t1 - 0.3)
    return b, s


if VARIANTE == "A":   # ZU POHL
    @shot("02a_zu_pohl", "klasse6", lambda c: c.S("x1a") - 0.25)
    def s02a(c):
        b, s = klasse(c)
        b.brow(c.t0, "sorge", 0.01)
        b.say(c.S("x2a"), c.env("x2a"))
        b.look(c.S("x2a") + 0.6, TUER_IN, 0.3)                    # zeigt mit dem Blick zur Tür
        b.look(c.E("x2a") - 0.2, "cam", 0.3)
        c.pov.at(c.t0, pos=P, target=FENSTER_T, dur=0.01, lens=40)
        c.pov.at(c.t0 + 0.05, target=BEN_H_KOPF + Vector((0, 0, -0.08)), dur=0.35, lens=22)
        c.pov.shake = 0.5

    @shot("03a_regel18", "klasse6", lambda c: c.buzz(18) - 0.1)
    def s03a(c):
        handy_blick(c, "r18a", raise_at=c.t0 + 0.02)

    @shot("04a_los", "klasse6", lambda c: c.S("x4a") - 0.15)
    def s04a(c):
        b, s = klasse(c)
        b.say(c.S("x4a"), c.env("x4a"))
        b.look(c.S("x4a") + 0.3, VORB_IN, 0.25)
        b.move(c.E("x4a") - 0.2, c.t1 + 1.2, (-2.4, 5.25, 0), walk=True, rot=heading(BEN_H, (-2.4, 5.25)))
        c.pov.at(c.t0, pos=P, target=BEN_H_KOPF + Vector((0, 0, -0.08)), dur=0.01, lens=22)
        c.pov.at(c.E("x4a") - 0.3, target=VORB_IN, dur=0.45, lens=20)
        c.pov.shake = 0.6
else:                 # NICHT ZU POHL: die „Papa“-Nachricht entlarvt sich
    @shot("02b_papa", "klasse6", lambda c: c.S("x1b") - 0.25)
    def s02b(c):
        b, s = klasse(c)
        b.brow(c.t0, "skeptisch", 0.3)
        c.pov.at(c.t0, pos=P, target=FENSTER_T, dur=0.01, lens=40)
        c.pov.at(c.t0 + 0.05, target=BEN_H_KOPF + Vector((0, 0, -0.08)), dur=0.35, lens=22)
        c.pov.shake = 0.5

    @shot("03b_regel18", "klasse6", lambda c: c.buzz(18) - 0.1)
    def s03b(c):
        handy_blick(c, "r18b", raise_at=c.t0 + 0.02)

    @shot("04b_falle", "klasse6", lambda c: c.S("x3b") - 0.15)
    def s04b(c):
        b, s = klasse(c)
        b.brow(c.t0, "schreck", 0.01)
        b.say(c.S("x3b"), c.env("x3b"))
        b.look(c.S("x3b") + 0.5, TUER_IN, 0.4)                    # „Da steht SIE!“ – er schaut zur Tür, wir nicht
        b.look(c.E("x3b") - 0.4, "cam", 0.4)
        b.brow(c.S("x4b"), "sorge", 0.4)
        b.look(c.S("x4b") + 1.4, VORB_IN, 0.5)                     # „Hinter dem Pult!“
        b.move(c.S("x4b") + 1.8, c.t1 + 0.4, (-2.55, 5.4, 0), walk=True, rot=heading(BEN_H, (-2.55, 5.4)))
        c.pov.at(c.t0, pos=P, target=BEN_H_KOPF + Vector((0, 0, -0.1)), dur=0.01, lens=22)
        c.pov.at(c.S("x4b") + 1.9, target=Vector((-1.6, 5.1, 1.35)), dur=c.t1 - c.S("x4b") - 1.9, lens=21)   # ruhig mitschwenken
        c.pov.shake = 0.35


@shot("05_zwei", "klasse6", lambda c: c.S("s02") - 1.1)
def s05(c):
    b, s = klasse(c)
    b.place((-2.55, 5.4, 0), heading((-2.55, 5.4), (-3.0, 6.2)))
    b.arm(c.t0 + 0.15, "r", "greifen", 0.4)                         # drückt die Klinke ganz langsam runter
    c.dreh("vorbtuer_angel", 2, [(c.t0 + 0.5, 0.0), (c.t0 + 1.7, -95.0)], ease="inout")
    b.arm(c.t0 + 1.6, "r", "stehen", 0.4)
    b.look(c.t0 + 0.2, VORB_IN + Vector((0, 0.6, 0)), 0.3)
    b.look(c.t0 + 1.4, "cam", 0.4)                                  # holt uns mit dem Blick nach
    b.move(c.t0 + 1.9, c.t0 + 2.6, (-3.0, 6.45, 0), walk=True, rot=heading((-2.55, 5.4), (-3.0, 6.45)))
    b.move(c.t0 + 2.6, c.t0 + 3.4, (-2.3, 7.5, 0), walk=True, rot=heading((-3.0, 6.45), (-2.3, 7.5)))
    b.move(c.t0 + 3.4, c.t1, (-2.3, 7.5, 0), walk=False, rot=heading((-2.3, 7.5), (-3.0, 6.2)))
    b.look(c.t0 + 3.3, "cam", 0.3)
    s.say(c.S("s02"), c.env("s02"))
    c.pov.at(c.t0, pos=P, target=Vector((-1.6, 5.1, 1.35)), dur=0.01, lens=21)
    c.pov.at(c.t0 + 0.05, pos=Vector((-2.0, 5.45, 1.5)), target=VORB_IN + Vector((0, 0.3, 0.05)), dur=2.2, lens=21)
    c.pov.at(c.t0 + 2.6, pos=Vector((-2.8, 5.85, 1.5)), target=VORB_IN + Vector((0.4, 1.6, 0.05)), dur=0.8)   # erst, wenn Ben drin ist
    c.pov.at(c.t0 + 3.3, pos=Vector((-3.0, 6.15, 1.5)), target=Vector((-2.35, 7.5, 1.4)), dur=c.t1 - c.t0 - 3.3)
    c.pov.shake = 0.3


@shot("06_drei", "klasse6", lambda c: c.S("s03") - 0.3)
def s06(c):
    b, s = klasse(c)
    s.place((5.6, 2.0, 0), 0)                                       # nur zu hören
    b.place((-2.3, 7.5, 0), heading((-2.3, 7.5), (-3.0, 6.2)))
    b.move(c.t0 + 0.1, c.t0 + 0.8, (-3.0, 6.35, 0), walk=True, rot=heading((-2.3, 7.5), (-3.0, 5.0)))
    b.arm(c.t0 + 0.7, "r", "greifen", 0.3)
    tz = c.t0 + 0.9                                                 # Ben zieht die Tür leise zu
    c.dreh("vorbtuer_angel", 2, [(c.t0, -95.0), (tz, -95.0), (tz + 1.1, -2.0)], ease="inout")
    b.arm(tz + 1.2, "r", "stehen", 0.4)
    tk = c.E("s03") - 0.05                                          # draußen fliegt die Klassentür auf
    c.wackel("vorbtuer_angel", 2, max(tk, tz + 1.15), max(tk, tz + 1.15) + 0.5, 0.6, 12.0)
    b.move(tk + 0.15, tk + 0.6, (-3.0, 6.35, 0), walk=False, rot=heading((-3.0, 6.35), (-3.6, 7.55)))   # dreht sich um
    b.look(tk + 0.2, "cam", 0.25)
    b.brow(tk + 0.1, "schreck", 0.1)
    b.look(tk + 1.1, Vector((-3.8, 8.1, 0.6)), 0.4)                 # weiter, nach hinten, die Treppe runter
    c.pov.at(c.t0, pos=Vector((-3.65, 7.55, 1.5)), target=VORB_IN + Vector((0.15, 0, 0.1)), dur=0.01, lens=22)
    c.pov.at(tk + 0.2, target=Vector((-3.0, 6.35, 1.5)), dur=0.5, lens=24)
    c.pov.at(tk + 1.2, target=Vector((-3.9, 8.1, 1.0)), dur=0.7, lens=21)
    c.pov.shake = 0.3


# ============================================================ KELLER K3
KEY = Vector((-2.25, -1.08, 0.95))                 # Schlüssel mit gelbem Anhänger im Schloss
POV_FLUR = Vector((-2.45, -2.5, 1.45))
POHL_TUER = (-2.55, -0.05, 0)
POHL_DRIN = (-2.85, 0.35, 0)
POV_DRIN = Vector((-2.15, 0.95, 1.5))
BEN_DRIN = (-1.45, 0.75, 0)
PAPA_HINTEN = (0.9, 5.3, 0)
PAPA_KOPF = Vector((0.9, 5.3, 1.88))
PAPA_NAH = (-0.35, 3.45, 0)
PAPA_NAH_KOPF = Vector((-0.35, 3.45, 1.86))
POV_NAH = Vector((-1.05, 2.45, 1.5))
BEN_NAH = (-2.05, 2.95, 0)
BEN_NAH_KOPF = Vector((-2.05, 2.95, 1.6))
LINA_FLUR = (-2.55, -2.2, 0)
LINA_TUER = (-2.55, -0.85, 0)
FENSTER_K = Vector((3.15, 4.0, 2.2))


def keller(c, papa=PAPA_NAH, papa_rot=None, ben=BEN_NAH, pohl=POHL_DRIN, tuer=0.0):
    b, po, pa, li = c.a["Ben"], c.a["Pohl"], c.a["PapaEcht"], c.a["Lina"]
    pa.place(papa, papa_rot if papa_rot is not None else heading(papa, (POV_NAH.x, POV_NAH.y)))
    pa.look(c.t0, "cam", 0.01)
    pa.brow(c.t0, "sorge", 0.01)
    b.place(ben, heading(ben, (papa[0], papa[1])))
    b.look(c.t0, Vector((papa[0], papa[1], 1.85)), 0.01)
    b.brow(c.t0, "schreck", 0.01)
    po.place(pohl, heading(pohl, (POV_NAH.x, POV_NAH.y)))
    po.look(c.t0, "cam", 0.01)
    po.brow(c.t0, "sorge", 0.01)
    li.place((-2.55, -60.0, -20.0), 0)
    c.dreh("ktuer_angel", 2, [(c.t0, tuer)])
    return b, po, pa, li


@shot("07_schluessel", "keller6", lambda c: c.S("p01") - 2.2)
def s07(c):
    b, po, pa, li = keller(c, papa=PAPA_HINTEN, papa_rot=heading(PAPA_HINTEN, (0.9, 7.0)), pohl=POHL_TUER)
    b.place((-1.9, -3.0, 0), heading((-1.9, -3.0), (-2.4, -1.0)))
    po.place(POHL_TUER, heading(POHL_TUER, (POV_FLUR.x, POV_FLUR.y)))
    po.brow(c.t0, "schreck", 0.01)
    to = c.t0 + 0.9
    c.dreh("ktuer_angel", 2, [(to, 0.0), (to + 0.6, 78.0)], ease="out")
    po.say(c.S("p01"), c.env("p01"))
    po.brow(c.S("p01"), "sorge", 0.3)
    po.arm(c.S("p01") + 0.8, "r", "zeigen", 0.3)                    # „rein!“
    c.pov.at(c.t0, pos=POV_FLUR + Vector((0.1, 0.5, -0.1)), target=KEY, dur=0.01, lens=34)
    c.pov.at(to + 0.3, pos=POV_FLUR, target=Vector((-2.55, -0.05, 1.62)), dur=0.6, lens=24)
    c.pov.at(c.E("p01") - 0.2, pos=POV_FLUR + Vector((0.2, 1.6, 0)), target=Vector((-1.5, 3.0, 1.4)), dur=0.6, lens=20)
    c.pov.shake = 0.8


@shot("08_wer", "keller6", lambda c: c.S("b02") - 1.1)
def s08(c):
    b, po, pa, li = keller(c, papa=PAPA_HINTEN, papa_rot=heading(PAPA_HINTEN, (0.9, 7.0)), ben=BEN_DRIN, tuer=78.0)
    c.dreh("ktuer_angel", 2, [(c.t0 + 0.15, 78.0), (c.t0 + 0.6, 0.0)], ease="in")         # Pohl schließt ab
    po.place((-2.6, 0.2, 0), heading((-2.6, 0.2), (-2.6, -1.0)))
    po.move(c.t0 + 0.7, c.t0 + 1.4, POHL_DRIN, walk=True, rot=heading(POHL_DRIN, (PAPA_HINTEN[0], PAPA_HINTEN[1])))
    b.look(c.t0, PAPA_KOPF, 0.2)
    b.say(c.S("b02"), c.env("b02"))
    b.look(c.S("b02") + 0.3, "cam", 0.3)
    b.look(c.E("b02"), PAPA_KOPF, 0.3)
    c.pov.at(c.t0, pos=POV_DRIN, target=PAPA_KOPF + Vector((0, 0, -0.35)), dur=0.01, lens=24)
    c.pov.at(c.t0 + 0.3, target=PAPA_KOPF + Vector((0, 0, -0.25)), dur=c.t1 - c.t0 - 0.3, lens=42)
    c.pov.shake = 0.6


@shot("09_hallo", "keller6", lambda c: c.S("v01") - 0.35)
def s09(c):
    b, po, pa, li = keller(c, papa=PAPA_HINTEN, papa_rot=heading(PAPA_HINTEN, (0.9, 7.0)), ben=BEN_DRIN)
    pa.move(c.t0 + 0.05, c.t0 + 0.9, PAPA_HINTEN, walk=False, rot=heading(PAPA_HINTEN, (POV_DRIN.x, POV_DRIN.y)))
    pa.look(c.t0 + 0.3, "cam", 0.4)
    pa.say(c.S("v01"), c.env("v01"))
    b.say(c.S("b03"), c.env("b03"))
    b.look(c.S("b03") - 0.1, "cam", 0.2)
    b.arm(c.S("b03"), "l", "abwehr", 0.3)
    c.pov.at(c.t0, pos=POV_DRIN, target=PAPA_KOPF + Vector((0, 0, -0.2)), dur=0.01, lens=32)
    c.pov.at(c.t0 + 0.4, target=PAPA_KOPF + Vector((0, 0, -0.08)), dur=0.8, lens=40)
    c.pov.at(c.S("b03") - 0.15, target=Vector((BEN_DRIN[0], BEN_DRIN[1], 1.55)), dur=0.25, lens=22)
    c.pov.at(c.E("b03") + 0.05, target=PAPA_KOPF + Vector((0, 0, -0.1)), dur=0.3, lens=34)
    c.pov.shake = 0.7


@shot("10_hund", "keller6", lambda c: c.S("n03") - 0.25)
def s10(c):
    b, po, pa, li = keller(c, papa=PAPA_HINTEN, ben=BEN_DRIN)
    pa.place(PAPA_HINTEN, heading(PAPA_HINTEN, (POV_DRIN.x, POV_DRIN.y)))
    pa.brow(c.t0, "neutral", 0.01)
    pa.say(c.S("v02"), c.env("v02"))
    pa.brow(c.S("v02") + 0.5, "sorge", 0.4)
    pa.move(c.S("v02") + 0.6, c.E("v02") + 0.4, PAPA_NAH, walk=True, rot=heading(PAPA_HINTEN, (POV_NAH.x, POV_NAH.y)))
    b.look(c.t0, PAPA_KOPF, 0.2)
    c.pov.at(c.t0, pos=POV_DRIN, target=PAPA_KOPF + Vector((0, 0, -0.1)), dur=0.01, lens=32)
    c.pov.at(c.t0 + 0.1, pos=POV_NAH, target=PAPA_KOPF + Vector((0, 0, -0.08)), dur=1.6, lens=30)
    c.pov.at(c.S("v02") + 0.8, target=PAPA_NAH_KOPF + Vector((0, 0, -0.08)), dur=c.E("v02") - c.S("v02") - 0.4, lens=26)
    c.pov.shake = 0.5


@shot("11_papa", "keller6", lambda c: c.S("n04") - 0.3)
def s11(c):
    b, po, pa, li = keller(c, ben=BEN_NAH)
    pa.look(c.t0, "cam", 0.01)
    pa.arm(c.S("n04") + 0.6, "beide", "greifen", 0.5)              # nimmt ihn in den Arm
    pa.bend(c.S("n04") + 0.6, (10, 0), 0.6)
    pa.say(c.S("v03"), c.env("v03"))
    b.look(c.t0, PAPA_NAH_KOPF, 0.2)
    b.brow(c.t0, "sorge", 0.3)
    nah = Vector((-0.78, 2.83, 1.42))
    c.pov.at(c.t0, pos=POV_NAH, target=PAPA_NAH_KOPF + Vector((0, 0, -0.08)), dur=0.01, lens=26)
    c.pov.at(c.S("n04") + 0.5, pos=nah, target=PAPA_NAH_KOPF + Vector((0.05, 0, -0.12)), dur=0.9, lens=22)
    c.pov.tilt(c.S("n04") + 0.6, -6, 0.8)
    c.pov.tilt(c.E("v03") - 0.5, 0, 0.6)
    c.pov.at(c.E("v03") - 0.4, pos=POV_NAH, target=PAPA_NAH_KOPF + Vector((0, 0, -0.08)), dur=0.6, lens=26)
    c.pov.shake = 0.4


@shot("12_regeln", "keller6", lambda c: c.S("b04") - 0.25)
def s12(c):
    b, po, pa, li = keller(c, ben=BEN_NAH)
    b.look(c.t0, "cam", 0.2)
    b.brow(c.t0, "skeptisch", 0.2)
    b.say(c.S("b04"), c.env("b04"))
    b.look(c.E("b04"), PAPA_NAH_KOPF, 0.3)
    pa.look(c.S("b04"), BEN_NAH_KOPF, 0.3)
    pa.say(c.S("v04"), c.env("v04"))
    pa.brow(c.S("v04"), "neutral", 0.3)
    pa.look(c.S("v04") + 1.2, "cam", 0.3)
    c.pov.at(c.t0, pos=POV_NAH, target=BEN_NAH_KOPF + Vector((0, 0, -0.08)), dur=0.01, lens=24)
    c.pov.at(c.E("b04") - 0.1, target=PAPA_NAH_KOPF + Vector((0, 0, -0.08)), dur=0.35, lens=26)
    c.pov.shake = 0.4


@shot("13_gesagt", "keller6", lambda c: c.S("b05") - 0.2)
def s13(c):
    b, po, pa, li = keller(c, ben=BEN_NAH)
    b.look(c.t0, "cam", 0.15)
    b.brow(c.t0, "neutral", 0.2)
    b.arm(c.S("b05") + 0.1, "r", "hand_hoch", 0.3)               # „Ich hab's dir doch gesagt!“
    b.arm(c.E("b05") + 0.2, "r", "stehen", 0.4)
    b.say(c.S("b05"), c.env("b05"))
    b.look(c.S("p02"), Vector((POHL_DRIN[0], POHL_DRIN[1], 1.7)), 0.3)
    po.say(c.S("p02"), c.env("p02"))
    po.look(c.S("p02"), "cam", 0.2)
    c.pov.at(c.t0, pos=POV_NAH, target=BEN_NAH_KOPF + Vector((0, 0, -0.08)), dur=0.01, lens=24)
    c.pov.at(c.S("p02") - 0.2, target=Vector((POHL_DRIN[0], POHL_DRIN[1], 1.6)), dur=0.4, lens=26)
    c.pov.shake = 0.4


@shot("14_klinke", "keller6", lambda c: c.S("s04") - 1.3)
def s14(c):
    b, po, pa, li = keller(c, ben=BEN_NAH)
    c.wackel("ktuer_angel", 2, c.t0 + 0.1, c.t0 + 1.0, 1.4, 9.0)
    for a in (b, po, pa):
        a.look(c.t0 + 0.15, Vector((-2.6, -1.0, 1.2)), 0.25)
    b.brow(c.t0 + 0.15, "schreck", 0.1)
    pa.brow(c.t0 + 0.15, "boese", 0.2)
    po.move(c.t0 + 0.4, c.t0 + 1.2, (-2.55, -0.45, 0), walk=True, rot=heading(POHL_DRIN, (-2.55, -2.0)))
    po.arm(c.t0 + 1.0, "beide", "abwehr", 0.3)                    # stellt sich vor die Tür
    c.pov.at(c.t0, pos=POV_NAH, target=Vector((-2.6, -0.9, 1.2)), dur=0.01, lens=22)
    c.pov.at(c.S("s04") + 0.3, target=Vector((-2.6, -0.9, 1.3)), dur=c.E("s04") - c.S("s04"), lens=28)
    c.pov.shake = 0.7


@shot("15_nein", "keller6", lambda c: c.S("n05") - 0.45)
def s15(c):
    b, po, pa, li = keller(c, ben=BEN_NAH, pohl=(-2.55, -0.45, 0))
    po.place((-2.55, -0.45, 0), heading((-2.55, -0.45), (-2.55, -2.0)))
    po.arm(c.t0, "beide", "abwehr", 0.01)
    for a in (b, pa):
        a.look(c.t0, Vector((-2.6, -1.0, 1.2)), 0.01)
    pa.look(c.E("n05") - 0.4, "cam", 0.3)                           # Papa schaut stolz zu Noah
    pa.brow(c.E("n05") - 0.4, "neutral", 0.3)
    c.pov.at(c.t0, pos=POV_NAH, target=Vector((-2.6, -0.9, 0.9)), dur=0.01, lens=20)
    c.pov.shake = 0.5
    c.phone("beweis", raise_at=c.t0 + 0.02, lower_at=c.t1 - 0.2)


@shot("16_sirene", "keller6", lambda c: c.S("l01") - 1.6)
def s16(c):
    b, po, pa, li = keller(c, ben=BEN_NAH, pohl=(-2.55, -0.45, 0))
    po.place((-2.55, -0.45, 0), heading((-2.55, -0.45), (-2.55, -2.0)))
    for a in (b, po, pa):
        a.look(c.t0 + 0.3, FENSTER_K, 0.3)                          # Sirenen – alle schauen zum Kellerfenster
    b.brow(c.t0 + 0.3, "schreck", 0.2)
    for a in (b, po, pa):
        a.look(c.S("s05"), Vector((-2.6, -1.0, 1.3)), 0.3)
    c.pov.at(c.t0, pos=POV_NAH, target=Vector((-2.6, -0.9, 1.2)), dur=0.01, lens=22)
    c.pov.at(c.t0 + 0.4, target=FENSTER_K, dur=0.6, lens=24)
    c.pov.at(c.S("s05") - 0.2, target=Vector((-2.6, -0.9, 1.3)), dur=0.4, lens=26)
    c.pov.shake = 0.5


@shot("17_lina", "keller6", lambda c: c.S("l02") - 1.9)
def s17(c):
    b, po, pa, li = keller(c, ben=BEN_NAH, pohl=(-2.55, -0.45, 0))
    po.place((-2.55, -0.45, 0), heading((-2.55, -0.45), (-2.55, -2.0)))
    to = c.t0 + 0.6
    po.move(to - 0.4, to + 0.7, (-3.0, 0.55, 0), walk=True, rot=heading((-2.55, -0.45), (-2.55, -1.5)))
    c.dreh("ktuer_angel", 2, [(to, 0.0), (to + 0.5, 78.0)], ease="out")
    li.place(LINA_FLUR, heading(LINA_FLUR, (POV_NAH.x, POV_NAH.y)))
    li.move(to + 0.2, to + 1.0, LINA_TUER, walk=True, rot=heading(LINA_FLUR, (POV_NAH.x, POV_NAH.y)))
    li.look(to + 0.3, "cam", 0.3)
    li.brow(to, "sorge", 0.01)
    li.say(c.S("l02"), c.env("l02"))
    li.brow(c.E("l02") + 0.3, "neutral", 0.3)
    li.look(c.S("b06"), BEN_NAH_KOPF, 0.3)
    b.look(to + 0.3, Vector((LINA_TUER[0], LINA_TUER[1], 1.55)), 0.3)
    b.brow(to + 0.3, "neutral", 0.3)
    b.say(c.S("b06"), c.env("b06"))
    pa.look(to + 0.3, Vector((LINA_TUER[0], LINA_TUER[1], 1.55)), 0.3)
    c.pov.at(c.t0, pos=POV_NAH, target=Vector((-2.6, -0.9, 1.3)), dur=0.01, lens=24)
    c.pov.at(to + 0.6, target=Vector((LINA_TUER[0], LINA_TUER[1], 1.45)), dur=0.5, lens=26)
    c.pov.at(c.S("b06") - 0.2, target=BEN_NAH_KOPF + Vector((0, 0, -0.08)), dur=0.35, lens=24)
    c.pov.shake = 0.5


@shot("18_letzte", "keller6", lambda c: c.buzz(19) - 0.1)
def s18(c):
    b, po, pa, li = keller(c, ben=BEN_NAH, pohl=(-3.0, 0.55, 0), tuer=78.0)
    li.place(LINA_TUER, heading(LINA_TUER, (POV_NAH.x, POV_NAH.y)))
    li.look(c.t0, "cam", 0.01)
    pa.arm(c.t0, "r", "liste", 0.01)                              # Papa hält sein Handy (noch weggedreht)
    c.phone_prop = "PapaEcht"
    c.pov.at(c.t0, pos=POV_NAH, target=POV_NAH + Vector((-0.75, 1.2, -1.05)), dur=0.01, lens=19)
    c.pov.shake = 0.35
    c.phone("r19", raise_at=c.t0 + 0.02, lower_at=c.t1 - 0.05)


@shot("19_ende", "keller6", lambda c: c.E("r19") - 0.15)
def s19(c):
    b, po, pa, li = keller(c, ben=BEN_NAH, pohl=(-3.0, 0.55, 0), tuer=78.0)
    li.place(LINA_TUER, heading(LINA_TUER, (POV_NAH.x, POV_NAH.y)))
    li.look(c.t0, "cam", 0.01)
    b.look(c.t0, PAPA_NAH_KOPF, 0.01)
    b.brow(c.t0, "neutral", 0.01)
    pa.arm(c.t0, "r", "liste", 0.01)
    pa.arm(c.t0 + 0.9, "r", "stehen", 0.5)                          # steckt das Handy weg …
    pa.look(c.t0, "cam", 0.01)
    pa.brow(c.t0, "neutral", 0.01)
    c.phone_prop = "PapaEcht"
    c.pov.at(c.t0, pos=POV_NAH, target=POV_NAH + Vector((-0.75, 1.2, -0.9)), dur=0.01, lens=20)
    c.pov.at(c.t0 + 0.25, target=PAPA_NAH_KOPF + Vector((0, 0, -0.3)), dur=0.7, lens=24)
    c.pov.at(c.t0 + 1.2, target=PAPA_NAH_KOPF + Vector((0, 0, -0.08)), dur=2.5, lens=30)
    c.pov.shake = 0.3
