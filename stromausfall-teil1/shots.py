"""Einstellungen für DER STROMAUSFALL · Teil 1.

Set „nacht“: Klasse 8b bei Gewitter (Klassenzimmer aus dem Feueralarm, Tür beweglich, 20 Mitschüler, Plätze von Leon,
Mo, Sophie und Jonas frei). Dunkelheit, Handylicht und Blitze entstehen im Schnitt (assemble.py: Nacht-Look,
Taschenlampen-Kegel, Blitze, Schwarzblende). Jede Einstellung endet, wo die nächste beginnt.
"""
import math

from mathutils import Vector

import set_klasse as K

SHOTS = []


def shot(sid, set_, start):
    def deco(fn):
        SHOTS.append(dict(id=sid, set=set_, start=start, fn=fn))
        return fn
    return deco


def heading(frm, to):
    dx, dy = to[0] - frm[0], to[1] - frm[1]
    return math.degrees(math.atan2(dx, -dy))


LEON = Vector(K.NOAH_EYE)                              # Leon sitzt (POV)
MO_SITZ = (K.BEN[0], K.BEN[1], 0)
MO_KOPF = Vector((K.BEN[0], K.BEN[1], 1.31))
SOPHIE_SITZ = (K.LINA[0], K.LINA[1], 0)
SOPHIE_KOPF = Vector((K.LINA[0], K.LINA[1], 1.31))
JONAS_SITZ = (K.JONAS[0], K.JONAS[1], 0)
SCHATTEN_KOPF = Vector((K.JONAS[0], K.JONAS[1], 1.3))
TUER = Vector((3.95, 4.45, 1.2))
FENSTER = Vector((-4.0, 1.15, 1.7))
TUERFENSTER = Vector((3.94, 4.81, 1.58))
WEG = (0.0, -60.0, -20.0)                              # Figur nicht im Bild
STEH = Vector((0.06, 0.04, 0.32))                      # Leon steht auf: Sicht über die Köpfe der Mitschüler
# Hinter der Tür: vom stehenden Leon aus sieht man durchs Türfenster (y 4,67–4,95) in 0,3 m Tiefe etwa y 4,9–5,2.
# Unterhalb des Fensters verdeckt die Tür alles, deshalb dürfen die Figuren in der Höhe verschoben sein.
MO_DRAUSSEN = (4.24, 5.03, 0.25)                       # Mo (Sitz-Figur angehoben: Gesicht mittig im Fenster)
KRAMER_DRAUSSEN = (4.3, 5.05, -0.2)                    # Kramer direkt am Türfenster (abgesenkt: Gesicht im Fenster)
KRAMER_HINTEN = (4.85, 5.5, -0.06)                     # Kramer hinter Mo: Augen über Mos Kopf (Fenster oben)
MO_DRAUSSEN_TIEF = (4.24, 5.03, 0.10)                  # Mo tiefer im Fenster, damit Kramer darüber zu sehen ist


def klasse(c, mo=True, schatten=True, tuer=0.0):
    m, s, k, sch = c.a["Mo"], c.a["Sophie"], c.a["Kramer"], c.a["Schatten"]
    if mo:
        m.place(MO_SITZ, 180)
        m.look(c.t0, "cam", 0.01)
        m.brow(c.t0, "schreck", 0.01)
    else:
        m.place(WEG, 0)
    s.place(SOPHIE_SITZ, 180)
    s.look(c.t0, "cam", 0.01)
    s.bend(c.t0, (-4, -32), 0.01)                      # dreht sich zu uns um
    s.brow(c.t0, "sorge", 0.01)
    k.place(WEG, 0)
    if schatten:
        sch.place(JONAS_SITZ, 180)
        sch.look(c.t0, (JONAS_SITZ[0], JONAS_SITZ[1] + 0.4, 0.7), 0.01)   # starrt auf den Tisch: Augen unter der Kapuze
        sch.bend(c.t0, (28, 0), 0.01)                  # Kopf tief gesenkt
    else:
        sch.place(WEG, 0)
    c.dreh("flurtuer_angel", 2, [(c.t0, tuer)])
    return m, s, k, sch


def handy(c, n, low=False, steht=False):
    m = c.a["Mo"]
    p = LEON + (STEH if steht else Vector((0, 0, 0)))
    c.pov.at(c.t0, pos=p + Vector((0, 0.02, -0.04)), target=p + Vector((0.05, 0.55, -0.95)), dur=0.01, lens=22)
    c.pov.at(c.t0 + 0.2, target=p + Vector((0.02, 0.6, -0.9)), dur=1.5)
    c.phone(f"r{n}", raise_at=c.t0, lower_at=c.t1 - 0.25)
    c.pov.shake = 0.6
    if m.base_pos is not None and m.base_pos.z > -10:
        m.look(c.t0, LEON + Vector((0.0, 0.25, -0.45)), 0.3)
        m.bend(c.t0, (10, -22), 0.4)


# ---------------------------------------------------------------- Strom weg
@shot("01_blitz", "nacht", lambda c: 0.0)
def s01(c):
    m, s, k, sch = klasse(c)
    m.bend(c.t0, (6, -18), 0.01)
    m.say(c.S("a01"), c.env("a01"))
    m.look(c.E("a01") - 0.15, FENSTER, 0.3)                        # schaut zum Fenster (Gewitter)
    s.look(c.t0 + 0.4, FENSTER, 0.3)
    c.pov.at(c.t0, pos=LEON, target=MO_KOPF + Vector((0.12, 0.05, -0.08)), dur=0.01, lens=17)
    c.pov.shake = 0.9
    c.phone(None)


@shot("02_kramer", "nacht", lambda c: c.S("a03") - 0.3)
def s02(c):
    m, s, k, sch = klasse(c, tuer=-80.0)
    kp = (3.35, 4.45, 0)
    k.place(kp, heading(kp, LEON))
    k.look(c.t0, "cam", 0.01)
    k.arm(c.t0, "r", "liste", 0.01)                    # Taschenlampe in der Hand
    k.brow(c.t0, "boese", 0.01)
    k.say(c.S("a03"), c.env("a03"))
    te = c.E("a03") - 0.6                              # geht schon beim letzten Satz raus, Tür zu, Schlüssel dreht
    k.move(te, te + 0.9, (4.7, 4.5, 0), walk=True, rot=heading(kp, (4.7, 4.5)))
    c.dreh("flurtuer_angel", 2, [(te + 0.7, -80.0), (te + 1.1, 0.0)], ease="in")
    c.phone_prop = "Kramer"
    m.look(c.t0, TUER, 0.2)
    s.look(c.t0, TUER, 0.2)
    m.look(c.S("a04") - 0.1, "cam", 0.25)
    m.say(c.S("a04"), c.env("a04"))
    c.pov.at(c.t0, pos=LEON + STEH, target=Vector((3.35, 4.45, 1.62)), dur=0.01, lens=34)   # halb aufgesprungen
    c.pov.at(te + 0.3, target=TUER + Vector((0, 0, 0.1)), dur=0.6, lens=28)
    c.pov.at(c.S("a04") - 0.2, pos=LEON, target=MO_KOPF + Vector((0.12, 0.05, -0.08)), dur=0.35, lens=18)  # setzt sich
    c.pov.shake = 0.6
    c.phone(None)


@shot("03_regel1", "nacht", lambda c: c.buzz(1) - 0.1)
def s03(c):
    klasse(c)
    handy(c, 1)


@shot("04_wer", "nacht", lambda c: c.S("a05") - 0.2)
def s04(c):
    m, s, k, sch = klasse(c)
    m.bend(c.t0, (6, -20), 0.01)
    m.say(c.S("a05"), c.env("a05"))
    m.look(c.S("a06"), LEON + Vector((0, 0.25, -0.45)), 0.3)
    s.say(c.S("a07"), c.env("a07"))
    s.brow(c.S("a07"), "skeptisch", 0.2)
    c.pov.at(c.t0, pos=LEON, target=MO_KOPF + Vector((0.12, 0.05, -0.08)), dur=0.01, lens=18)
    c.pov.at(c.S("a07") - 0.2, target=SOPHIE_KOPF + Vector((0.18, 0, -0.06)), dur=0.35, lens=20)
    c.pov.shake = 0.5
    c.phone("r1", low=True)


@shot("05_zaehlen", "nacht", lambda c: c.S("a08") - 0.4)
def s05(c):
    m, s, k, sch = klasse(c)
    m.look(c.t0, (0.0, 2.0, 1.2), 0.4)
    m.say(c.S("a08"), c.env("a08"))
    m.say(c.S("a09"), c.env("a09"))
    m.look(c.S("a09") - 0.3, SCHATTEN_KOPF, 0.4)
    s.look(c.t0 + 0.5, (0.0, 0.0, 1.2), 0.4)
    s.look(c.S("a09") - 0.2, SCHATTEN_KOPF, 0.4)
    d = c.S("a09") - c.t0
    c.pov.linear = False
    c.pov.at(c.t0, pos=LEON, target=Vector((-1.0, 3.6, 1.15)), dur=0.01, lens=18)        # vorn links …
    c.pov.at(c.t0 + 0.2, target=Vector((1.8, 3.4, 1.15)), dur=d * 0.35, lens=18)          # … nach rechts …
    c.pov.at(c.t0 + 0.2 + d * 0.35, target=Vector((2.8, 0.0, 1.1)), dur=d * 0.3)           # … die Mitte …
    c.pov.at(c.t0 + 0.2 + d * 0.65, target=Vector((1.6, -1.8, 1.05)), dur=d * 0.3)         # … nach hinten
    c.pov.at(c.S("a09") - 0.05, target=SCHATTEN_KOPF + Vector((0, 0, -0.15)), dur=0.6, lens=26)
    c.pov.shake = 0.5
    c.phone(None)


@shot("06_schatten", "nacht", lambda c: c.S("a10") - 0.3)
def s06(c):
    m, s, k, sch = klasse(c)
    m.look(c.t0, SCHATTEN_KOPF, 0.01)
    s.look(c.t0, SCHATTEN_KOPF, 0.01)
    s.bend(c.t0, (-4, 30), 0.01)
    c.pov.at(c.t0, pos=LEON, target=SCHATTEN_KOPF + Vector((0, 0, -0.15)), dur=0.01, lens=30)
    c.pov.at(c.t0 + 0.1, target=SCHATTEN_KOPF + Vector((0, 0, -0.12)), dur=c.t1 - c.t0, lens=44)   # langsam ran
    c.pov.shake = 0.4
    c.phone(None)


@shot("07_regel2", "nacht", lambda c: c.buzz(2) - 0.1)
def s07(c):
    klasse(c)
    handy(c, 2)


@shot("08_mo", "nacht", lambda c: c.S("a13") - 0.2)
def s08(c):
    m, s, k, sch = klasse(c)
    m.say(c.S("a13"), c.env("a13"))
    m.look(c.S("a15") - 0.4, SCHATTEN_KOPF, 0.3)                    # dreht sich nach hinten
    m.bend(c.S("a15") - 0.4, (-4, 35), 0.4)
    m.arm(c.S("a15"), "r", "zeigen", 0.3)
    m.say(c.S("a15"), c.env("a15"))
    s.brow(c.S("a14"), "schreck", 0.2)
    c.pov.at(c.t0, pos=LEON, target=MO_KOPF + Vector((0.12, 0.05, -0.08)), dur=0.01, lens=18)
    c.pov.shake = 0.6
    c.phone(None)


@shot("09_kopf", "nacht", lambda c: c.E("a15") + 0.1)
def s09(c):
    m, s, k, sch = klasse(c)
    m.look(c.t0, SCHATTEN_KOPF, 0.01)
    m.bend(c.t0, (-4, 35), 0.01)
    sch.bend(c.t0 + 0.2, (-6, 0), 1.0)                              # hebt langsam den Kopf
    sch.look(c.t0 + 0.4, "cam", 0.9)
    c.pov.at(c.t0, pos=LEON, target=SCHATTEN_KOPF + Vector((0, 0, -0.1)), dur=0.01, lens=40)
    c.pov.at(c.t0 + 0.1, target=SCHATTEN_KOPF, dur=1.0, lens=52)
    c.pov.shake = 0.5
    c.phone(None)


@shot("10_weg", "nacht", lambda c: c.S("a16") - 0.45)
def s10(c):
    m, s, k, sch = klasse(c, mo=False, schatten=False)
    s.look(c.t0, MO_KOPF, 0.01)
    s.bend(c.t0, (-4, -40), 0.01)
    s.brow(c.t0, "schreck", 0.01)
    s.say(c.S("a16"), c.env("a16"))
    s.look(c.S("a17") + 0.6, SCHATTEN_KOPF, 0.3)
    c.pov.at(c.t0, pos=LEON, target=Vector((MO_SITZ[0], MO_SITZ[1] + 0.1, 0.8)), dur=0.01, lens=20)   # Mos Platz: leer
    c.pov.at(c.S("a17") + 0.7, target=SCHATTEN_KOPF + Vector((0, 0, -0.35)), dur=0.5, lens=24)       # hinten auch
    c.pov.shake = 0.9
    c.phone(None)


@shot("11_regel3", "nacht", lambda c: c.buzz(3) - 0.1)
def s11(c):
    klasse(c, mo=False, schatten=False)
    handy(c, 3)


@shot("12_zaehlen2", "nacht", lambda c: c.S("a18") - 0.3)
def s12(c):
    m, s, k, sch = klasse(c, mo=False, schatten=False)
    s.say(c.S("a18"), c.env("a18"))
    s.say(c.S("a19"), c.env("a19"))
    s.look(c.t0, (1.0, 1.0, 1.2), 0.3)
    s.look(c.S("a19") - 0.1, "cam", 0.3)
    d = c.S("a19") - c.t0
    c.pov.at(c.t0, pos=LEON, target=Vector((1.6, 3.4, 1.15)), dur=0.01, lens=18)
    c.pov.at(c.t0 + 0.1, target=Vector((2.6, -1.2, 1.1)), dur=d * 0.8)               # schneller Schwenk
    c.pov.at(c.S("a19") - 0.15, target=SOPHIE_KOPF + Vector((0.18, 0, -0.06)), dur=0.35, lens=20)
    c.pov.shake = 0.6
    c.phone(None)


@shot("13_noch_hier", "nacht", lambda c: c.S("a20") - 0.15)
def s13(c):
    m, s, k, sch = klasse(c, mo=False, schatten=False)
    s.look(c.t0, "cam", 0.01)
    c.pov.at(c.t0, pos=LEON, target=SOPHIE_KOPF + Vector((0.18, 0, -0.06)), dur=0.01, lens=20)
    c.pov.at(c.t0 + 0.2, target=Vector((1.2, 1.2, 1.15)), dur=c.t1 - c.t0 - 0.2, lens=20)   # Blick über die Mitschüler
    c.pov.shake = 0.5
    c.phone(None)


@shot("14_regel4", "nacht", lambda c: c.buzz(4) - 0.1)
def s14(c):
    klasse(c, mo=False, schatten=False)
    handy(c, 4)


@shot("15_sophie", "nacht", lambda c: c.S("a21") - 0.3)
def s15(c):
    m, s, k, sch = klasse(c, mo=False, schatten=False)
    s.look(c.t0, "cam", 0.01)
    s.bend(c.t0, (-8, -38), 0.01)
    s.brow(c.t0, "neutral", 0.01)
    s.say(c.S("a21"), c.env("a21"))
    c.pov.at(c.t0, pos=LEON, target=SOPHIE_KOPF + Vector((0.18, 0, -0.06)), dur=0.01, lens=26)
    c.pov.at(c.t0 + 0.2, target=SOPHIE_KOPF + Vector((0.16, 0, -0.04)), dur=c.t1 - c.t0, lens=34)   # ganz langsam ran
    c.pov.shake = 0.3
    c.phone(None)


@shot("16_klopfen", "nacht", lambda c: c.S("a22") - 0.8)
def s16(c):
    m, s, k, sch = klasse(c, mo=False, schatten=False)
    k.place(KRAMER_DRAUSSEN, -90)                                   # Kramer am Türfenster, Gesicht zu uns
    k.look(c.t0, "cam", 0.01)
    k.brow(c.t0, "boese", 0.01)
    k.say(c.S("a22"), c.env("a22"))
    s.look(c.t0 + 0.1, TUER, 0.25)
    s.bend(c.t0 + 0.1, (-4, 0), 0.3)
    c.wackel("flurtuer_angel", 2, c.t0 + 0.05, c.t0 + 0.7, 0.7, 9.0)
    c.pov.at(c.t0, pos=LEON, target=SOPHIE_KOPF + Vector((0.18, 0, -0.06)), dur=0.01, lens=24)
    c.pov.at(c.t0 + 0.1, pos=LEON + STEH, target=TUER + Vector((0, 0, 0.15)), dur=0.5, lens=30)   # Leon steht auf
    c.pov.at(c.S("a22") + 0.2, target=TUERFENSTER + Vector((0, 0, 0.04)), dur=1.3, lens=125)        # Zoom: Kramer
    c.pov.shake = 0.25
    c.phone(None)


@shot("17_mo_tuer", "nacht", lambda c: c.S("a24") - 0.3)
def s17(c):
    m, s, k, sch = klasse(c, mo=False, schatten=False)
    m.place(MO_DRAUSSEN, -90)                                       # Mos Gesicht im Türfenster
    m.look(c.t0, "cam", 0.01)
    m.brow(c.t0, "schreck", 0.01)
    m.say(c.S("a24"), c.env("a24"))
    s.look(c.t0, TUER, 0.01)
    s.bend(c.t0, (-4, 0), 0.01)
    s.look(c.S("a25"), "cam", 0.3)
    s.bend(c.S("a25"), (-4, -32), 0.3)
    s.say(c.S("a25"), c.env("a25"))
    c.wackel("flurtuer_angel", 2, c.S("a24") + 0.3, c.S("a24") + 1.4, 1.0, 9.0)
    c.pov.at(c.t0, pos=LEON + STEH, target=TUERFENSTER + Vector((0, 0, -0.02)), dur=0.01, lens=125)  # Mo im Fenster
    c.pov.at(c.S("a25") - 0.15, target=SOPHIE_KOPF + Vector((0.18, 0, -0.06)), dur=0.4, lens=22)
    c.pov.shake = 0.25
    c.phone(None)


@shot("18_regel5", "nacht", lambda c: c.buzz(5) - 0.1)
def s18(c):
    klasse(c, mo=False, schatten=False)
    handy(c, 5, steht=True)


@shot("19_ende", "nacht", lambda c: c.S("a26") - 0.3)
def s19(c):
    m, s, k, sch = klasse(c, mo=False, schatten=False)
    m.place(MO_DRAUSSEN_TIEF, -90)
    m.look(c.t0, "cam", 0.01)
    m.brow(c.t0, "schreck", 0.01)
    m.say(c.S("a26"), c.env("a26"))
    k.place(KRAMER_HINTEN, -90)                                     # „Er ist direkt hinter mir!“
    k.look(c.t0, "cam", 0.01)
    k.brow(c.t0, "neutral", 0.01)
    c.wackel("flurtuer_angel", 2, c.S("a26"), c.S("a26") + 1.2, 1.2, 10.0)       # rüttelt verzweifelt
    s.look(c.t0, TUER, 0.01)
    s.bend(c.t0, (-4, 0), 0.01)
    s.look(c.S("a27") - 0.2, "cam", 0.3)
    s.bend(c.S("a27") - 0.2, (-6, -36), 0.3)
    s.say(c.S("a27"), c.env("a27"))
    c.pov.at(c.t0, pos=LEON + STEH, target=TUERFENSTER + Vector((0, 0, 0.02)), dur=0.01, lens=110)   # Mo, Kramer dahinter
    c.pov.at(c.S("a27") - 0.3, target=SOPHIE_KOPF + Vector((0.18, 0, -0.05)), dur=0.45, lens=24)
    c.pov.shake = 0.25
    c.phone(None)
