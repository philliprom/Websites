"""Einstellungen für DER FEUERALARM · Teil 5 (BEHALTEN).

Sets: geraete (Geräteraum der dunklen Turnhalle: bewegliche Matte, Notausgangstür), flur5 (Schulflur 2. Stock mit
Alarm-Blitzlicht, Treppenhaustür beweglich, Raum 204 näher an der Treppe), klasse5 (leeres Klassenzimmer 204: Tür,
Stuhl und Schlüssel unter dem Pult).
"""
import math

from mathutils import Vector

SHOTS = []


def shot(sid, set_, start):
    def deco(fn):
        SHOTS.append(dict(id=sid, set=set_, start=start, fn=fn))
        return fn
    return deco


def heading(frm, to):
    dx, dy = to[0] - frm[0], to[1] - frm[1]
    return math.degrees(math.atan2(dx, -dy))


# ============================================================ GERÄTERAUM (Catcher)
VERSTECK = Vector((19.45, 11.05, 0.45))            # hinter der schrägen Matte, am Rand (wie Ende Teil 4)
LINA_V = (19.6, 12.05, -1.02)                      # Lina liegt dahinter (nur der Kopf zu sehen)
LINA_V_KOPF = Vector((19.6, 12.05, 0.55))
BEN_V = (19.55, 12.75, -1.05)
BEN_V_KOPF = Vector((19.55, 12.75, 0.52))
PAPA_MATTE = (18.0, 11.15, 0)                       # steht direkt vor der Matte (Ende Teil 4)
PAPA_SUCHT = (16.4, 10.6, 0)                        # sucht beim Kasten (vom Versteck aus sichtbar)
PAPA_GREIFT = (18.0, 10.5, 0)                       # packt die Matte an der Kante
NOTTUER = Vector((19.1, 8.0, 1.15))
MATTE_UM = -58                                      # umgerissen, liegt schräg auf dem Kasten


def geraete(c, papa=PAPA_MATTE, papa_rot=None):
    g, b, l = c.a["Gestalt"], c.a["Ben"], c.a["Lina"]
    g.place(papa, papa_rot if papa_rot is not None else heading(papa, (VERSTECK.x, VERSTECK.y, 0)))
    g.brow(c.t0, "neutral", 0.01)
    b.place(BEN_V, heading(BEN_V, (VERSTECK.x, VERSTECK.y, 0)))
    b.look(c.t0, LINA_V_KOPF, 0.01)
    b.brow(c.t0, "schreck", 0.01)
    l.place(LINA_V, heading(LINA_V, (VERSTECK.x, VERSTECK.y, 0)))
    l.look(c.t0, "cam", 0.01)
    l.brow(c.t0, "sorge", 0.01)
    return g, b, l


@shot("01_catcher", "geraete", lambda c: 0.0)
def s01(c):
    g, b, l = geraete(c, papa_rot=heading(PAPA_MATTE, (17.6, 14.5, 0)))     # steht seitlich, sucht die Ecke ab
    g.look(c.t0, (16.6, 14.6, 1.0), 0.01)
    g.look(c.S("c02") - 0.1, (19.7, 12.3, 1.75), 0.6)                        # sein Blick streift die Matte – fast uns
    g.move(c.S("p01") - 0.35, c.S("p01") + 2.4, PAPA_SUCHT, walk=True, rot=heading(PAPA_MATTE, PAPA_SUCHT))
    g.look(c.S("p01") + 0.4, (15.0, 13.8, 1.0), 0.8)
    g.say(c.S("p01"), c.env("p01"))
    c.pov.at(c.t0, pos=VERSTECK, target=Vector((18.0, 11.2, 0.75)), dur=0.01, lens=22)          # seine Beine …
    c.pov.at(c.S("c01") + 0.4, target=Vector((18.0, 11.2, 1.35)), dur=1.2, lens=24)            # … langsam hoch
    c.pov.at(c.S("c02") - 0.2, target=Vector((18.0, 11.15, 1.78)), dur=0.7, lens=30)           # sein Gesicht
    c.pov.at(c.S("p01") + 0.2, target=Vector((PAPA_SUCHT[0], PAPA_SUCHT[1], 1.4)), dur=2.4, lens=24)
    c.pov.shake = 0.6


@shot("02_lina", "geraete", lambda c: c.S("l01") - 0.3)
def s02(c):
    g, b, l = geraete(c, papa=PAPA_SUCHT, papa_rot=heading(PAPA_SUCHT, (15.4, 8.6, 0)))
    g.look(c.t0, (15.4, 8.6, 0.8), 0.01)
    l.say(c.S("l01"), c.env("l01"))
    l.bend(c.S("l01"), (8, 0), 0.3)
    l.brow(c.E("l01"), "boese", 0.3)                    # „Nein.“ – sie wird wütend
    b.look(c.t0, LINA_V_KOPF, 0.01)
    b.brow(c.t0, "skeptisch", 0.01)
    c.pov.at(c.t0, pos=VERSTECK, target=LINA_V_KOPF + Vector((0, 0, -0.04)), dur=0.01, lens=26)
    c.pov.at(c.S("n01") + 0.05, target=LINA_V_KOPF + Vector((0, 0.05, -0.04)), dur=0.15)   # Kopfschütteln
    c.pov.at(c.S("n01") + 0.2, target=LINA_V_KOPF + Vector((0, -0.05, -0.04)), dur=0.15)
    c.pov.at(c.S("n01") + 0.35, target=LINA_V_KOPF + Vector((0, 0, -0.04)), dur=0.15)
    c.pov.shake = 0.4


@shot("03_vibriert", "geraete", lambda c: c.buzz(14) - 0.12)
def s03(c):
    g, b, l = geraete(c, papa=PAPA_SUCHT, papa_rot=heading(PAPA_SUCHT, (15.4, 8.6, 0)))
    tb = c.buzz(14)
    g.look(c.t0, (15.4, 8.6, 0.8), 0.01)
    g.look(tb + 0.15, (VERSTECK.x, VERSTECK.y, 0.6), 0.35)                 # hört das Brummen
    g.move(tb + 0.9, c.E("r14") - 0.15, PAPA_GREIFT, walk=True, rot=heading(PAPA_SUCHT, PAPA_GREIFT))
    l.look(c.t0, VERSTECK + Vector((0.1, 0.1, -0.3)), 0.2)                 # starrt aufs Handy
    l.brow(c.t0, "schreck", 0.2)
    b.look(c.t0, VERSTECK + Vector((0.1, 0.1, -0.3)), 0.2)
    c.pov.at(c.t0, pos=VERSTECK, target=VERSTECK + Vector((-0.25, -0.4, -0.38)), dur=0.01, lens=20)
    c.pov.at(c.S("r14") + 0.4, target=VERSTECK + Vector((-0.6, -0.35, -0.22)), dur=1.6, lens=20)
    c.pov.at(c.E("r14") - 0.25, target=Vector((PAPA_GREIFT[0], PAPA_GREIFT[1], 1.5)), dur=0.3, lens=22)
    c.pov.shake = 0.8
    c.phone("r14", raise_at=c.t0 + 0.02, lower_at=c.E("r14") - 0.2)


@shot("04_matte", "geraete", lambda c: c.S("p02") - 1.3)
def s04(c):
    g, b, l = geraete(c, papa=PAPA_GREIFT, papa_rot=heading(PAPA_GREIFT, (18.9, 11.6, 0)))
    tg = c.t0 + 0.15
    g.look(c.t0, (18.7, 11.5, 1.6), 0.01)
    g.arm(c.t0, "r", "greifen", 0.15)
    g.arm(c.t0, "l", "greifen", 0.2)
    c.dreh("matte_angel", 1, [(tg + 0.12, 24.0), (tg + 0.7, MATTE_UM)], ease="in")      # umgerissen
    g.arm(tg + 0.45, "r", "stehen", 0.35)
    g.arm(tg + 0.45, "l", "stehen", 0.35)
    g.look(tg + 0.75, "cam", 0.3)
    g.bend(tg + 0.75, (14, 0), 0.4)                                                  # beugt sich zu uns runter
    g.brow(tg + 0.75, "boese", 0.3)
    g.say(c.S("p02"), c.env("p02"))
    l.look(tg + 0.6, Vector((PAPA_GREIFT[0], PAPA_GREIFT[1], 1.85)), 0.2)
    l.brow(tg + 0.6, "schreck", 0.1)
    b.look(tg + 0.6, Vector((PAPA_GREIFT[0], PAPA_GREIFT[1], 1.85)), 0.2)
    c.pov.at(c.t0, pos=VERSTECK, target=Vector((18.6, 11.4, 1.0)), dur=0.01, lens=20)
    c.pov.at(tg + 0.3, target=Vector((PAPA_GREIFT[0], PAPA_GREIFT[1], 1.72)), dur=0.45, lens=22)
    c.pov.at(c.S("p02") - 0.1, pos=VERSTECK + Vector((0.12, 0.05, -0.05)), dur=0.5, lens=25)   # weicht zurück
    c.pov.shake = 1.2


@shot("05_flucht", "geraete", lambda c: c.S("b01") - 0.2)
def s05(c):
    g, b, l = geraete(c, papa=PAPA_GREIFT, papa_rot=heading(PAPA_GREIFT, (VERSTECK.x, VERSTECK.y, 0)))
    c.dreh("matte_angel", 1, [(c.t0, MATTE_UM)])
    eb = c.E("b01")
    g.look(c.t0, "cam", 0.01)
    g.brow(c.t0, "boese", 0.01)
    g.arm(eb - 0.2, "r", "greifen", 0.25)                       # greift nach uns – daneben
    g.move(eb + 0.1, eb + 1.0, (18.3, 10.1, 0), walk=True, rot=heading(PAPA_GREIFT, (19.0, 9.0, 0)))
    b.move(c.S("b01") - 0.15, c.S("b01") + 0.3, (19.55, 12.55, 0), walk=False)                 # springt auf
    b.look(c.t0, "cam", 0.15)
    b.say(c.S("b01"), c.env("b01"))
    b.look(eb, NOTTUER, 0.2)
    l.move(eb - 0.2, eb + 0.3, (19.6, 12.0, 0), walk=False)
    c.dreh("nottuer_angel", 2, [(eb + 0.75, 0.0), (eb + 1.0, -100.0)], ease="out")              # aufgestoßen
    c.pov.at(c.t0, pos=VERSTECK, target=BEN_V_KOPF + Vector((0, 0, 0.3)), dur=0.01, lens=20)
    c.pov.at(c.S("b01") - 0.1, target=Vector((19.55, 12.55, 1.5)), dur=0.35)                    # Ben springt hoch
    c.pov.at(eb - 0.15, pos=Vector((19.35, 10.4, 1.45)), target=NOTTUER, dur=0.45, lens=17)      # auf, zur Tür!
    c.pov.at(eb + 0.3, pos=Vector((19.15, 8.75, 1.5)), target=NOTTUER + Vector((0, -2.0, 0)), dur=0.55)
    c.pov.at(eb + 0.9, pos=Vector((19.1, 7.35, 1.5)), target=Vector((19.1, 5.0, 1.4)), dur=0.6)
    c.pov.run.append((eb - 0.1, eb + 1.6))
    c.pov.shake = 1.4


# ============================================================ SCHULFLUR (2. Stock, Alarm)
FLUR_Y0 = 36.6          # hier steht Noah, wenn er durch die Treppenhaustür ist
FLUR_V = 1.75           # Gehtempo im Flur (m/s): zügig
SANDER_F = (0.3, 9.6, 0)
SANDER_KOPF = Vector((0.3, 9.6, 1.68))
TUER_204 = Vector((1.55, 14.0, 1.2))


def flur_y(c, t):
    """Noahs y im Flur: läuft nach dem Reinkommen langsam Richtung −y, bleibt stehen, als Sander auftaucht."""
    t_w0 = c.shot_start("06_schule") + 1.0
    t_w1 = c.S("s01") - 1.1
    if t <= t_w0:
        return FLUR_Y0
    return FLUR_Y0 - FLUR_V * (min(t, t_w1) - t_w0)


def flur_basis(c, lina=True, sander=True):
    b, l, s = c.a["Ben"], c.a["Lina"], c.a["Sander"]
    y0, y1 = flur_y(c, c.t0), flur_y(c, c.t1)
    b.place((0.55, y0 - 1.0, 0), 0)                          # Ben geht rechts etwas vor uns
    if y1 < y0:
        b.move(c.t0, c.t1, (0.55, y1 - 1.0, 0), walk=True, rot=0)
    b.look(c.t0, "cam", 0.01)
    b.brow(c.t0, "schreck", 0.01)
    if lina:
        l.place((-0.95, y0 - 0.15, 0), 0)                    # Lina links neben uns
        if y1 < y0:
            l.move(c.t0, c.t1, (-0.95, y1 - 0.15, 0), walk=True, rot=0)
        l.look(c.t0, (-0.9, y0 - 6, 1.2), 0.01)
        l.brow(c.t0, "sorge", 0.01)
    if sander:
        s.place(SANDER_F, heading(SANDER_F, (-0.2, flur_y(c, c.t0), 0)))
        s.look(c.t0, "cam", 0.01)
        s.brow(c.t0, "neutral", 0.01)
        s.arm(c.t0, "beide", "verschraenkt", 0.01)
    return b, l, s


def flur_pov(c, t, dx=0.0, z=1.55):
    return Vector((-0.2 + dx, flur_y(c, t), z))


@shot("06_schule", "flur5", lambda c: c.E("b01") + 1.6)
def s06(c):
    b, l, s = c.a["Ben"], c.a["Lina"], c.a["Sander"]
    c.dreh("treppentuer_angel", 2, [(c.t0 + 0.08, 0.0), (c.t0 + 0.32, -95.0)], ease="out")   # Ben stößt sie auf
    b.place((0.15, 38.45, 0), 0)
    b.move(c.t0, c.t0 + 0.95, (0.5, 35.4, 0), walk=True, rot=0)
    b.move(c.t0 + 0.95, c.t0 + 1.25, (0.5, 35.4, 0), walk=False, rot=heading((0.5, 35.4), (-0.2, 36.6)))
    b.look(c.t0, (0.4, 30.0, 1.4), 0.01)
    b.look(c.S("b02") - 0.3, "cam", 0.25)
    b.brow(c.t0, "schreck", 0.01)
    b.say(c.S("b02"), c.env("b02"))
    b.look(c.E("b02") - 0.1, (0.3, 20.0, 1.3), 0.4)       # schaut den leeren Flur runter
    l.place((0.35, 39.25, 0), 0)                               # hinter uns im Treppenhaus
    l.move(c.t0 + 0.35, c.t0 + 1.6, (-0.95, FLUR_Y0 - 0.15, 0), walk=True, rot=0)
    s.place((0.0, -60.0, -20.0), 0)                          # noch nicht da
    c.pov.at(c.t0, pos=Vector((-0.1, 39.05, 1.5)), target=Vector((0.0, 30.0, 1.4)), dur=0.01, lens=17)
    c.pov.at(c.t0 + 0.25, pos=flur_pov(c, c.t0 + 1.0), target=Vector((0.1, 30.0, 1.4)), dur=0.75)
    c.pov.at(c.S("b02") - 0.3, target=Vector((0.5, 35.4, 1.55)), dur=0.3, lens=22)
    c.pov.at(c.E("b02") - 0.05, target=Vector((0.0, 20.0, 1.3)), dur=0.6, lens=18)
    c.pov.run.append((c.t0, c.t0 + 1.0))
    c.pov.shake = 1.1


@shot("07_regel15", "flur5", lambda c: c.buzz(15) - 0.1)
def s07(c):
    b, l, s = flur_basis(c, sander=False)
    s.place((0.0, -60.0, -20.0), 0)
    b.look(c.t0, (-0.15, flur_y(c, c.t0) - 0.3, 1.1), 0.2)    # schaut aufs Handy
    c.pov.linear = True
    c.pov.at(c.t0 - 0.01, pos=flur_pov(c, c.t0), target=flur_pov(c, c.t0) + Vector((0.1, -4.5, -0.75)), dur=0.01,
             lens=17)
    c.pov.at(c.t0, pos=flur_pov(c, c.t1), target=flur_pov(c, c.t1) + Vector((0.1, -4.5, -0.75)), dur=c.t1 - c.t0)
    c.pov.shake = 0.6
    c.phone("r15", raise_at=c.t0 + 0.02, lower_at=c.E("r15") - 0.1)


@shot("08_deshalb", "flur5", lambda c: c.S("b03") - 0.1)
def s08(c):
    b, l, s = flur_basis(c, sander=False)
    s.place((0.0, -60.0, -20.0), 0)
    y = flur_y(c, c.t0)
    b.look(c.t0, "cam", 0.15)
    b.brow(c.t0, "schreck", 0.01)
    b.say(c.S("b03"), c.env("b03"))
    b.look(c.E("b03") - 0.2, Vector((-0.95, y - 0.15, 1.55)), 0.3)         # … und schaut Lina an
    b.brow(c.E("b03") - 0.2, "boese", 0.3)
    l.look(c.E("b03") + 0.1, (-0.6, y - 3.0, 0.2), 0.5)                    # sie senkt den Blick
    c.pov.at(c.t0, pos=flur_pov(c, c.t0), target=Vector((0.55, y - 1.0, 1.5)), dur=0.01, lens=22)
    c.pov.at(c.t0, pos=flur_pov(c, c.t1), dur=c.t1 - c.t0)
    c.pov.at(c.t0 + 0.05, target=Vector((0.55, flur_y(c, c.t1) - 1.0, 1.5)), dur=c.t1 - c.t0 - 0.05)
    c.pov.at(c.E("b03") - 0.05, target=Vector((-0.95, flur_y(c, c.t1) - 0.15, 1.45)), dur=0.45, lens=22)
    c.pov.shake = 0.6


@shot("09_sander", "flur5", lambda c: c.S("s01") - 1.45)
def s09(c):
    b, l, s = flur_basis(c)
    y = flur_y(c, c.t1)
    b.look(c.t0 + 0.4, SANDER_KOPF, 0.3)
    l.look(c.t0 + 0.6, SANDER_KOPF, 0.4)
    l.brow(c.t0 + 0.6, "schreck", 0.2)
    s.say(c.S("s01"), c.env("s01"))
    c.pov.at(c.t0, pos=flur_pov(c, c.t0), target=Vector((-0.95, y - 0.15, 1.45)), dur=0.01, lens=22)
    c.pov.at(c.t0 + 0.05, pos=flur_pov(c, c.t1), dur=c.t1 - c.t0 - 0.05)
    c.pov.at(c.t0 + 0.35, target=Vector((0.0, y - 8.0, 1.4)), dur=0.4, lens=18)            # Absätze … nach vorn
    c.pov.at(c.t0 + 0.9, target=SANDER_KOPF + Vector((0, 0, -0.25)), dur=0.6, lens=80)    # da steht sie
    c.pov.shake = 0.8


@shot("10_lina", "flur5", lambda c: c.S("l02") - 0.3)
def s10(c):
    b, l, s = flur_basis(c)
    y = flur_y(c, c.t0)
    lk = Vector((-0.95, y - 0.15, 1.52))
    l.look(c.t0, "cam", 0.2)
    l.brow(c.t0, "sorge", 0.01)
    l.say(c.S("l02"), c.env("l02"))
    l.bend(c.E("l02") - 0.3, (12, 0), 0.4)
    b.look(c.t0, lk, 0.2)
    b.brow(c.t0, "skeptisch", 0.2)
    c.pov.at(c.t0, pos=flur_pov(c, c.t0), target=SANDER_KOPF, dur=0.01, lens=60)
    c.pov.at(c.t0 + 0.05, target=lk + Vector((0, 0, -0.05)), dur=0.35, lens=24)
    c.pov.shake = 0.6


@shot("11_aufgabe", "flur5", lambda c: c.S("s02") - 0.2)
def s11(c):
    b, l, s = flur_basis(c)
    y = flur_y(c, c.t0)
    s.look(c.t0, Vector((-0.95, y - 0.15, 1.5)), 0.2)
    s.brow(c.t0, "boese", 0.3)
    s.say(c.S("s02"), c.env("s02"))
    s.move(c.E("s02") - 0.4, c.t1 + 1.0, (0.3, 10.8, 0), walk=True, rot=heading(SANDER_F, (0.3, 20.0, 0)))
    l.look(c.t0, SANDER_KOPF, 0.2)
    l.brow(c.t0, "schreck", 0.2)
    b.look(c.t0, SANDER_KOPF, 0.2)
    c.pov.at(c.t0, pos=flur_pov(c, c.t0), target=Vector((-0.9, y - 0.15, 1.4)), dur=0.01, lens=24)
    c.pov.at(c.t0 + 0.05, target=SANDER_KOPF + Vector((0, 0, -0.3)), dur=0.45, lens=70)
    c.pov.shake = 0.7


@shot("12_regel16", "flur5", lambda c: c.buzz(16) - 0.1)
def s12(c):
    b, l, s = flur_basis(c)
    y = flur_y(c, c.t0)
    s.place((0.3, 10.8, 0), heading((0.3, 10.8), (-0.2, y)))
    s.move(c.t0, c.t1 + 0.5, (0.3, 12.0, 0), walk=True, rot=heading((0.3, 10.8), (-0.2, y)))
    s.look(c.t0, "cam", 0.01)
    b.look(c.t0, (-0.15, y - 0.3, 1.1), 0.2)
    c.pov.at(c.t0, pos=flur_pov(c, c.t0), target=Vector((0.15, y - 4.5, 0.75)), dur=0.01, lens=24)
    c.pov.shake = 0.7
    c.phone("r16", raise_at=c.t0 + 0.02, lower_at=c.E("r16") - 0.1)


@shot("13_rennen", "flur5", lambda c: c.S("b04") - 0.1)
def s13(c):
    b, l, s = flur_basis(c)
    y = flur_y(c, c.t0)
    t_run = c.E("b04") - 0.15
    s.place((0.3, 12.0, 0), heading((0.3, 12.0), (-0.2, y)))
    s.move(c.t0, c.t1 + 0.5, (0.35, 13.0, 0), walk=True, rot=heading((0.3, 12.0), (-0.2, y)))
    s.look(c.t0, "cam", 0.01)
    s.brow(c.t0, "boese", 0.01)
    b.look(c.t0, "cam", 0.1)
    b.say(c.S("b04"), c.env("b04"))
    b.move(t_run, t_run + 1.9, (0.95, 16.4, 0), walk=True, rot=heading((0.55, y - 1.0), (0.95, 16.4)))
    b.look(t_run, TUER_204, 0.2)
    l.look(c.t0, SANDER_KOPF, 0.01)
    c.pov.linear = True
    c.pov.at(c.t0, pos=flur_pov(c, c.t0), target=Vector((0.55, y - 1.0, 1.5)), dur=0.01, lens=22)
    c.pov.at(t_run - 0.05, target=TUER_204 + Vector((0, 0.6, 0.4)), dur=0.3, lens=17)
    c.pov.at(t_run + 0.15, pos=Vector((0.3, 15.0, 1.5)), target=TUER_204 + Vector((0.2, -0.3, 0.1)),
             dur=c.t1 - t_run - 0.15)
    c.pov.run.append((t_run, c.t1 + 0.3))
    c.pov.shake = 1.3


# ============================================================ RAUM 204 (leer)
TUER_IN = Vector((3.9, 4.55, 1.3))                  # Klassentür von innen
KLINKE = Vector((3.87, 4.15, 1.05))
KEIL_START = (2.88, 3.15, 0.0)
KEIL_ZIEL = (3.5, 4.12, 0.0)
NOAH_TUER = Vector((2.0, 5.3, 1.55))
PULT_HOCKE = Vector((-0.98, 5.42, 0.62))          # hinter dem Pult in der Hocke
SCHLUESSEL = Vector((-1.17, 4.88, 0.67))
LAUTSPRECHER = Vector((2.6, 5.86, 2.62))
BEN_K = (-0.25, 5.0, 0)
BEN_K_KOPF = Vector((-0.25, 5.0, 1.6))
FENSTER_T = Vector((3.94, 4.81, 1.58))
BEN_H = (-0.15, 4.5, 0)                            # Ben rechts vorn (beim Handy nicht im Bild)
BEN_H_KOPF = Vector((-0.15, 4.5, 1.6))            # Türfenster (von innen)
SANDER_T = (4.55, 4.81, 0)                         # draußen vor dem Türfenster


def klasse(c):
    b, s = c.a["Ben"], c.a["Sander"]
    b.place(BEN_K, heading(BEN_K, (PULT_HOCKE.x, PULT_HOCKE.y, 0)))
    b.look(c.t0, "cam", 0.01)
    b.brow(c.t0, "schreck", 0.01)
    s.place((5.6, 2.0, 0), 0)                       # draußen im Flur (nicht zu sehen)
    c.dreh("flurtuer_angel", 2, [(c.t0, 0.0)])
    c.schieb("stuhl_keil", [(c.t0, KEIL_ZIEL)])
    c.dreh("stuhl_keil", 2, [(c.t0, 90.0)])
    c.dreh("stuhl_keil", 0, [(c.t0, 12.0)])
    return b, s


@shot("14_stuhl", "klasse5", lambda c: c.S("b05") - 1.05)
def s14(c):
    b, s = c.a["Ben"], c.a["Sander"]
    s.place((5.6, 2.0, 0), 0)
    tz = c.t0 + 0.55                                 # Ben knallt die Tür zu
    c.dreh("flurtuer_angel", 2, [(tz - 0.25, -80.0), (tz, 0.0)], ease="in")
    b.place((4.6, 4.45, 0), heading((4.6, 4.45), (3.3, 5.1)))
    b.move(c.t0, tz - 0.3, (3.35, 5.15, 0), walk=True, rot=heading((4.6, 4.45), (3.3, 5.1)))
    b.move(tz - 0.3, tz, (3.4, 5.15, 0), walk=False, rot=heading((3.4, 5.15), (3.9, 4.6)))
    b.arm(tz - 0.35, "l", "greifen", 0.2)
    b.arm(tz + 0.1, "l", "stehen", 0.3)
    b.look(tz + 0.15, "cam", 0.2)
    b.say(c.S("b05"), c.env("b05"))
    tg = c.S("b05") + 0.35                           # zum Stuhl
    b.move(tg, tg + 0.7, (3.05, 3.6, 0), walk=True, rot=heading((3.4, 5.15), (2.88, 3.15)))
    b.look(tg, (2.88, 3.15, 0.5), 0.2)
    b.arm(tg + 0.6, "beide", "greifen", 0.25)
    tk = tg + 0.85                                   # Stuhl hoch, rüber, unter die Klinke
    b.move(tk, tk + 0.8, (3.05, 4.25, 0), walk=True, rot=heading((3.05, 3.6), (3.9, 4.15)))
    c.schieb("stuhl_keil", [(tk, KEIL_START), (tk + 0.8, KEIL_ZIEL)])
    c.dreh("stuhl_keil", 2, [(tk, 0.0), (tk + 0.8, 90.0)])
    c.dreh("stuhl_keil", 0, [(tk + 0.5, 0.0), (tk + 0.95, 12.0)])
    b.arm(tk + 1.0, "beide", "stehen", 0.3)
    b.look(tk + 1.0, KLINKE, 0.2)
    c.pov.at(c.t0, pos=NOAH_TUER + Vector((0.5, -0.3, 0)), target=TUER_IN, dur=0.01, lens=19)
    c.pov.at(c.t0 + 0.1, pos=NOAH_TUER, dur=0.4)
    c.pov.at(tz + 0.2, target=Vector((3.4, 5.15, 1.45)), dur=0.3)
    c.pov.at(tg, target=Vector((3.0, 3.6, 0.7)), dur=0.5, lens=20)
    c.pov.at(tk + 0.4, target=Vector((3.6, 4.2, 0.85)), dur=0.6)
    c.pov.shake = 1.0


@shot("15_pult", "klasse5", lambda c: c.S("n02") - 1.25)
def s15(c):
    b, s = klasse(c)
    b.place((2.6, 4.4, 0), heading((2.6, 4.4), (-1.0, 5.2)))
    b.move(c.t0 + 0.2, c.t1 + 0.6, BEN_K, walk=True, rot=heading((2.6, 4.4), BEN_K))
    b.look(c.t0, (-1.2, 4.9, 0.7), 0.2)
    c.pov.at(c.t0, pos=Vector((-0.55, 5.55, 1.5)), target=Vector((-1.2, 4.6, 0.95)), dur=0.01, lens=22)
    c.pov.at(c.t0 + 0.1, pos=PULT_HOCKE, target=SCHLUESSEL + Vector((0, 0, 0.0)), dur=0.8, lens=24)
    c.pov.at(c.S("n02") + 0.3, target=SCHLUESSEL + Vector((0.02, 0, -0.03)), dur=0.6, lens=34)   # ran an den Anhänger
    c.pov.shake = 0.6


@shot("16_pohls_raum", "klasse5", lambda c: c.S("b06") - 0.1)
def s16(c):
    b, s = klasse(c)
    b.look(c.t0, "cam", 0.1)
    b.say(c.S("b06"), c.env("b06"))
    c.pov.at(c.t0, pos=PULT_HOCKE, target=BEN_K_KOPF + Vector((0, 0, -0.1)), dur=0.01, lens=20)
    c.pov.at(c.E("b06") - 0.3, pos=PULT_HOCKE + Vector((0.08, 0.05, 0.85)), dur=0.6)          # steht auf
    c.pov.shake = 0.5


@shot("17_durchsage", "klasse5", lambda c: c.S("d01") - 1.25)
def s17(c):
    b, s = klasse(c)
    b.look(c.t0 + 0.4, LAUTSPRECHER, 0.3)                     # Gong
    b.brow(c.W("d01", 13), "schreck", 0.2)                    # „… deinen Vater gefunden.“
    b.look(c.W("d01", 13) + 0.2, "cam", 0.3)
    p = PULT_HOCKE + Vector((0.08, 0.05, 0.88))
    c.pov.at(c.t0, pos=p, target=BEN_K_KOPF, dur=0.01, lens=20)
    c.pov.at(c.t0 + 0.4, target=LAUTSPRECHER, dur=0.5, lens=22)
    c.pov.at(c.S("d01") + 1.0, target=LAUTSPRECHER + Vector((0, 0, -0.03)), dur=2.0, lens=48)
    c.pov.at(c.W("d01", 13) + 0.25, target=BEN_K_KOPF + Vector((0, 0, -0.08)), dur=0.4, lens=22)
    c.pov.shake = 0.4


def handy_blick(c):
    b, s = klasse(c)
    p = PULT_HOCKE + Vector((0.08, 0.05, 0.88))
    b.place(BEN_H, heading(BEN_H, (p.x, p.y)))
    b.look(c.t0, p + Vector((0.0, -0.35, -0.45)), 0.15)       # schaut mit aufs Handy
    c.pov.at(c.t0, pos=p, target=p + Vector((-0.05, -1.6, -1.05)), dur=0.01, lens=19)
    c.pov.shake = 0.35
    return b, s


@shot("18a_regel17", "klasse5", lambda c: c.buzz(17) - 0.1)
def s18a(c):
    handy_blick(c)
    c.phone("r17a", raise_at=c.t0 + 0.02)


@shot("18b_regel17", "klasse5", lambda c: c.buzz(17, zweite=True) + 0.02)
def s18b(c):
    handy_blick(c)
    c.phone("r17b")


@shot("19_zwei_leute", "klasse5", lambda c: c.S("b07") - 0.1)
def s19(c):
    b, s = klasse(c)
    p = PULT_HOCKE + Vector((0.08, 0.05, 0.88))
    b.place(BEN_H, heading(BEN_H, (p.x, p.y)))
    b.look(c.t0, "cam", 0.2)
    b.say(c.S("b07"), c.env("b07"))
    b.look(c.S("n03") + 0.2, p + Vector((0.0, -0.35, -0.45)), 0.3)
    c.pov.at(c.t0, pos=p, target=BEN_H_KOPF + Vector((0, 0, -0.08)), dur=0.01, lens=22)
    c.pov.at(c.S("n03") - 0.1, target=BEN_H_KOPF + Vector((0.15, 0.2, -0.3)), dur=0.5, lens=22)
    c.pov.shake = 0.4
    c.phone("r17b", raise_at=None, lower_at=c.S("n03") + 0.3, low=True)


@shot("20_tuer", "klasse5", lambda c: c.S("s03") - 1.3)
def s20(c):
    b, s = klasse(c)
    p = PULT_HOCKE + Vector((0.08, 0.05, 0.88))
    b.place(BEN_H, heading(BEN_H, (3.9, 4.6)))
    b.look(c.t0 + 0.1, TUER_IN, 0.2)
    b.brow(c.t0, "schreck", 0.01)
    c.wackel("flurtuer_angel", 2, c.t0 + 0.05, c.t0 + 0.9, 1.3, 9.0)          # jemand drückt die Klinke
    c.wackel("stuhl_keil", 0, c.t0 + 0.05, c.t0 + 0.9, 2.5, 9.0)
    s.place((4.55, 3.4, 0), heading((4.55, 3.4), (3.0, 4.81)))
    s.move(c.S("s03") - 0.55, c.S("s03") - 0.05, SANDER_T, walk=True, rot=heading(SANDER_T, (2.0, 4.81, 0)))
    s.look(c.S("s03") - 0.3, "cam", 0.2)
    s.brow(c.S("s03") - 0.3, "neutral", 0.01)
    s.say(c.S("s03"), c.env("s03"))
    s.bend(c.S("s03"), (6, 0), 0.5)
    c.pov.at(c.t0, pos=p, target=BEN_H_KOPF + Vector((0.1, 0.2, -0.3)), dur=0.01, lens=22)
    c.pov.at(c.t0 + 0.05, target=TUER_IN + Vector((0, 0, -0.1)), dur=0.3, lens=20)
    c.pov.at(c.S("s03") - 0.4, target=FENSTER_T, dur=1.2, lens=30)
    c.pov.at(c.E("s03"), target=FENSTER_T + Vector((0, 0, 0.02)), dur=1.6, lens=42)   # langsam ran an ihr Gesicht
    c.pov.shake = 0.5
