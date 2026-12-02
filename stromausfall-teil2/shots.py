"""Einstellungen für DER STROMAUSFALL · Teil 2 (Set „nacht2“: Klasse bei Gewitter, Flurtür und Tür zum Nebenraum
beweglich). Fassung A/B (story.VARIANTE) haben eigene Einstellungen im Zweig, alles andere ist gemeinsam.
Leon (POV) steht. Mo/MoFake/Sophie stehen; „MoFake“ ist das Ding mit Mos Gesicht (weiße Augen)."""
import math

from mathutils import Vector

import set_klasse as K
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


AUGE_STEH = 1.67                                       # Augenhöhe der stehenden Jugendlichen (Test: build/augen.txt)
LEON = Vector((-2.16, 0.02, 1.56))                     # Leon steht an seinem Platz (Ende Teil 1)
LEON_TUER = Vector((2.6, 3.75, 1.56))                  # A: an der Klassentür
LEON_VORB = Vector((-2.4, 3.95, 1.56))                 # vor der Tür zum Nebenraum
TUER = Vector((3.95, 4.45, 1.2))
TUERFENSTER = Vector((3.94, 4.81, 1.58))
VORB = Vector((-3.0, 5.95, 1.2))                       # Tür zum Nebenraum (vordere Wand, links hinter dem Pult)
MO_FENSTER = (4.24, 5.03, 1.56 - AUGE_STEH)            # Gesicht mittig im Türfenster (vom Platz aus gesehen)
MO_FLUR = (4.75, 4.55, 0.0)
MO_REIN = (3.45, 4.35, 0.0)                            # A: „Mo“ steht nach dem Reinkommen hier
MO_DRIN = (-3.0, 6.7, 0.0)                             # echter Mo im dunklen Nebenraum
MO_RAUS = (-3.05, 5.45, 0.0)
SOPHIE_START = (-2.95, 1.05, 0.0)
SOPHIE_VORB = (-1.95, 5.2, 0.0)                         # rechts neben der Tür, hinter dem Pult (verdeckt die Tür nicht)
WEG = (0.0, -60.0, -20.0)


def kopf(p, dz=0.0):
    return Vector((p[0], p[1], p[2] + AUGE_STEH + dz))


def setup(c, sophie=SOPHIE_START, blick=None, tuer=0.0, vorb=0.0):
    m, f, s, k = c.a["Mo"], c.a["MoFake"], c.a["Sophie"], c.a["Kramer"]
    for a in (m, f, k):
        a.place(WEG, 0)
    s.place(sophie, heading(sophie, blick or LEON))
    s.look(c.t0, "cam", 0.01)
    s.brow(c.t0, "sorge", 0.01)
    c.dreh("flurtuer_angel", 2, [(c.t0, tuer)])
    c.dreh("vorbtuer_angel", 2, [(c.t0, vorb)])
    return m, f, s


def handy(c, zeile, pos, rueck=False):
    """Handy mit der Nachricht der Regel-Zeile (assets/handy_<zeile>.png). rueck: Blick nach hinten (zur Klasse)."""
    p, r = Vector(pos), (-1 if rueck else 1)
    c.pov.at(c.t0, pos=p + Vector((0, 0.02 * r, -0.04)), target=p + Vector((0.05, 0.55 * r, -0.95)), dur=0.01, lens=22)
    c.pov.at(c.t0 + 0.2, target=p + Vector((0.02, 0.6 * r, -0.9)), dur=1.5)
    c.phone(zeile, raise_at=c.t0, lower_at=c.t1 - 0.25)
    c.pov.shake = 0.6


# ---------------------------------------------------------------- Einstieg (Haken): zwei Mos
@shot("01_fenster", "nacht2", lambda c: 0.0)
def s01(c):
    m, f, s = setup(c)
    m.place(MO_FENSTER, -90)
    m.look(c.t0, "cam", 0.01)
    m.brow(c.t0, "schreck", 0.01)
    m.say(c.S("c01"), c.env("c01"))
    c.wackel("flurtuer_angel", 2, c.t0 + 0.02, c.E("c01") + 0.2, 1.0, 9.0)
    c.pov.at(c.t0, pos=LEON, target=TUERFENSTER + Vector((0, 0, -0.02)), dur=0.01, lens=120)
    c.pov.shake = 0.25
    c.phone(None)


@shot("02_vorbtuer", "nacht2", lambda c: c.S("c02") - 0.35)
def s02(c):
    setup(c)
    c.wackel("vorbtuer_angel", 2, c.t0 + 0.05, c.E("c02"), 0.5, 7.0)
    c.pov.at(c.t0, pos=LEON, target=VORB + Vector((0.15, 0, 0.35)), dur=0.01, lens=45)
    c.pov.at(c.t0 + 0.1, target=VORB + Vector((0.05, 0, 0.3)), dur=c.t1 - c.t0, lens=60)   # langsam ran
    c.pov.shake = 0.4
    c.phone(None)


@shot("03_sophie", "nacht2", lambda c: c.S("c03") - 0.25)
def s03(c):
    m, f, s = setup(c)
    s.brow(c.t0, "schreck", 0.01)
    s.say(c.S("c03"), c.env("c03"))
    c.pov.at(c.t0, pos=LEON, target=kopf(SOPHIE_START, -0.05), dur=0.01, lens=24)
    c.pov.shake = 0.5
    c.phone(None)


# ---------------------------------------------------------------- Zweig A: TÜR AUFMACHEN
if VARIANTE == "A":
    @shot("04_aufmachen", "nacht2", lambda c: c.S("xa1") - 0.2)
    def a04(c):
        m, f, s = setup(c)
        s.brow(c.t0, "schreck", 0.01)
        c.pov.at(c.t0, pos=LEON, target=kopf(SOPHIE_START, -0.05), dur=0.01, lens=24)
        c.pov.at(c.t0 + 0.3, target=TUER + Vector((0, 0, 0.2)), dur=0.7, lens=30)
        c.pov.shake = 0.5
        c.phone(None)

    @shot("05_tuer_auf", "nacht2", lambda c: c.E("xa1") + 0.25)
    def a05(c):
        m, f, s = setup(c)
        m.place(MO_FLUR, -90)
        m.look(c.t0, "cam", 0.01)
        m.brow(c.t0, "schreck", 0.01)
        c.dreh("flurtuer_angel", 2, [(c.t0 + 0.45, 0.0), (c.t0 + 1.25, -80.0)], ease="out")
        m.move(c.t0 + 0.95, c.t0 + 1.7, MO_REIN, walk=True, rot=heading(MO_REIN, LEON_TUER))
        m.say(c.S("xa2"), c.env("xa2"))
        c.pov.at(c.t0, pos=LEON_TUER, target=TUER + Vector((0, 0, 0.15)), dur=0.01, lens=22)
        c.pov.at(c.t0 + 1.0, target=kopf(MO_REIN, -0.05), dur=0.8, lens=24)
        c.pov.shake = 0.5
        c.phone(None)

    @shot("06_flur", "nacht2", lambda c: c.S("xa3") - 0.25)
    def a06(c):
        m, f, s = setup(c, tuer=-80.0)
        m.place(MO_REIN, heading(MO_REIN, LEON_TUER))
        m.look(c.t0, "cam", 0.01)
        m.brow(c.t0, "neutral", 0.01)
        c.pov.at(c.t0, pos=LEON_TUER, target=kopf(MO_REIN, -0.05), dur=0.01, lens=24)
        c.pov.at(c.t0 + 0.15, target=Vector((5.2, 4.6, 1.3)), dur=0.6, lens=28)     # leerer, dunkler Flur
        c.pov.shake = 0.5
        c.phone(None)

    @shot("07_regel6", "nacht2", lambda c: c.buzz(6) - 0.1)
    def a07(c):
        setup(c, tuer=-80.0)
        handy(c, "r6a", LEON_TUER)

    @shot("08_augen", "nacht2", lambda c: c.S("xa4") - 1.4)
    def a08(c):
        m, f, s = setup(c, tuer=-80.0)
        f.place(MO_REIN, heading(MO_REIN, LEON_TUER))
        f.look(c.t0, "cam", 0.01)
        f.brow(c.t0, "neutral", 0.01)
        f.say(c.S("xa4"), c.env("xa4"))
        c.pov.at(c.t0, pos=LEON_TUER, target=kopf(MO_REIN, -0.04), dur=0.01, lens=30)
        c.pov.at(c.t0 + 0.1, target=kopf(MO_REIN, -0.02), dur=c.t1 - c.t0, lens=48)   # ganz langsam ran
        c.pov.shake = 0.3
        c.phone(None)

# ---------------------------------------------------------------- Zweig B: ZU LASSEN
if VARIANTE == "B":
    @shot("04_nein", "nacht2", lambda c: c.S("xb1") - 0.2)
    def b04(c):
        m, f, s = setup(c)
        m.place(MO_FENSTER, -90)
        m.look(c.t0, "cam", 0.01)
        m.brow(c.t0, "schreck", 0.01)
        m.say(c.S("xb2"), c.env("xb2"))
        c.wackel("flurtuer_angel", 2, c.S("xb2") - 0.1, c.E("xb2") + 0.4, 1.2, 9.0)
        c.pov.at(c.t0, pos=LEON, target=kopf(SOPHIE_START, -0.05), dur=0.01, lens=24)
        c.pov.at(c.t0 + 0.3, target=TUERFENSTER + Vector((0, 0, -0.02)), dur=0.6, lens=120)
        c.pov.shake = 0.25
        c.phone(None)

    @shot("05_still", "nacht2", lambda c: c.E("xb2") + 0.45)
    def b05(c):
        m, f, s = setup(c)
        s.brow(c.t0, "schreck", 0.01)
        s.say(c.S("xb3"), c.env("xb3"))
        c.pov.at(c.t0, pos=LEON, target=TUERFENSTER + Vector((0, 0, -0.02)), dur=0.01, lens=120)   # Fenster leer
        c.pov.at(c.S("xb3") - 0.3, target=kopf(SOPHIE_START, -0.05), dur=0.45, lens=24)
        c.pov.shake = 0.3
        c.phone(None)

    @shot("06_regel6", "nacht2", lambda c: c.buzz(6) - 0.1)
    def b06(c):
        setup(c)
        handy(c, "r6b", LEON)

    @shot("07_augen", "nacht2", lambda c: c.S("xb4") - 1.0)
    def b07(c):
        m, f, s = setup(c)
        unten = (MO_FENSTER[0], MO_FENSTER[1], MO_FENSTER[2] - 0.6)
        f.place(unten, -90)
        f.move(c.t0 + 0.2, c.t0 + 1.0, MO_FENSTER, walk=False)          # taucht langsam im Fenster auf
        f.look(c.t0, "cam", 0.01)
        f.brow(c.t0, "neutral", 0.01)
        f.say(c.S("xb4"), c.env("xb4"))
        c.pov.at(c.t0, pos=LEON, target=TUERFENSTER + Vector((0, 0, -0.02)), dur=0.01, lens=120)
        c.pov.shake = 0.2
        c.phone(None)


# ---------------------------------------------------------------- gemeinsam: Nebenraum, Test, wer ist es?
@shot("09_klopfen", "nacht2", lambda c: c.S("g01") - 0.8)
def s09(c):
    m, f, s = setup(c, sophie=SOPHIE_VORB, blick=LEON_VORB)
    s.brow(c.t0, "schreck", 0.01)
    s.say(c.S("g01"), c.env("g01"))
    s.look(c.t0, VORB, 0.01)
    s.look(c.S("g01") + 0.4, "cam", 0.3)
    c.wackel("vorbtuer_angel", 2, c.t0 + 0.45, c.t1, 0.6, 7.0)
    c.pov.at(c.t0, pos=LEON_VORB, target=VORB + Vector((0.35, 0, 0.15)), dur=0.01, lens=24)
    c.pov.shake = 0.5
    c.phone(None)


@shot("10_drin", "nacht2", lambda c: c.S("g02") - 0.2)
def s10(c):
    m, f, s = setup(c, sophie=SOPHIE_VORB, blick=LEON_VORB)
    s.look(c.t0, VORB, 0.01)
    c.wackel("vorbtuer_angel", 2, c.t0, c.E("g02"), 0.3, 6.0)
    c.pov.at(c.t0, pos=LEON_VORB, target=VORB + Vector((0.1, 0, 0.2)), dur=0.01, lens=28)
    c.pov.at(c.t0 + 0.1, target=VORB + Vector((0.05, 0, 0.2)), dur=c.t1 - c.t0, lens=36)
    c.pov.shake = 0.4
    c.phone(None)


@shot("11_regel7", "nacht2", lambda c: c.buzz(7) - 0.1)
def s11(c):
    setup(c, sophie=SOPHIE_VORB, blick=LEON_VORB)
    handy(c, "r7", LEON_VORB, rueck=True)


@shot("12_frage", "nacht2", lambda c: c.S("g03") - 0.2)
def s12(c):
    m, f, s = setup(c, sophie=SOPHIE_VORB, blick=LEON_VORB)
    s.look(c.t0, "cam", 0.01)
    s.look(c.S("g03") + 0.5, VORB, 0.3)
    c.pov.at(c.t0, pos=LEON_VORB, target=VORB + Vector((0.3, 0, 0.2)), dur=0.01, lens=26)
    c.pov.shake = 0.4
    c.phone(None)


@shot("13_antwort", "nacht2", lambda c: c.S("g04") - 0.2)
def s13(c):
    m, f, s = setup(c, sophie=SOPHIE_VORB, blick=LEON_VORB)
    s.look(c.t0, VORB, 0.01)
    s.brow(c.S("g04") + 1.0, "skeptisch", 0.3)
    c.pov.at(c.t0, pos=LEON_VORB, target=VORB + Vector((0.05, 0, 0.25)), dur=0.01, lens=34)
    c.pov.shake = 0.35
    c.phone(None)


@shot("14_auf", "nacht2", lambda c: c.S("g05") - 0.2)
def s14(c):
    m, f, s = setup(c, sophie=SOPHIE_VORB, blick=LEON_VORB)
    s.look(c.t0, VORB, 0.01)
    m.place(MO_DRIN, heading(MO_DRIN, LEON_VORB))
    m.look(c.t0, "cam", 0.01)
    m.brow(c.t0, "schreck", 0.01)
    to = c.E("g05") + 0.1
    c.dreh("vorbtuer_angel", 2, [(to, 0.0), (to + 0.9, -95.0)], ease="out")
    m.move(to + 0.7, to + 1.5, MO_RAUS, walk=True, rot=heading(MO_RAUS, LEON_VORB))
    m.say(c.S("g06"), c.env("g06"))
    s.look(to + 0.8, kopf(MO_RAUS), 0.3)
    c.pov.at(c.t0, pos=LEON_VORB, target=VORB + Vector((0.1, 0, 0.2)), dur=0.01, lens=28)
    c.pov.at(to + 0.6, target=kopf(MO_RAUS, -0.05), dur=0.9, lens=28)
    c.pov.shake = 0.45
    c.phone(None)


@shot("15_wo", "nacht2", lambda c: c.S("g07") - 0.2)
def s15(c):
    m, f, s = setup(c, sophie=SOPHIE_VORB, blick=LEON_VORB, vorb=-95.0)
    m.place(MO_RAUS, heading(MO_RAUS, LEON_VORB))
    m.look(c.t0, SOPHIE_VORB[:2] + (AUGE_STEH,), 0.01)
    s.brow(c.t0, "schreck", 0.01)
    s.say(c.S("g07"), c.env("g07"))
    c.pov.at(c.t0, pos=LEON_VORB, target=kopf(SOPHIE_VORB, -0.05), dur=0.01, lens=30)
    c.pov.shake = 0.4
    c.phone(None)


@shot("16_regel8", "nacht2", lambda c: c.buzz(8) - 0.1)
def s16(c):
    setup(c, sophie=SOPHIE_VORB, blick=LEON_VORB, vorb=-95.0)
    handy(c, "r8", LEON_VORB, rueck=True)


@shot("17_mo_zeigt", "nacht2", lambda c: c.S("g08") - 0.3)
def s17(c):
    m, f, s = setup(c, sophie=SOPHIE_VORB, blick=LEON_VORB, vorb=-95.0)
    m.place(MO_RAUS, heading(MO_RAUS, LEON_VORB))
    m.look(c.t0, "cam", 0.01)
    m.brow(c.t0, "boese", 0.01)
    m.arm(c.S("g08") + 0.4, "r", "zeigen", 0.3)
    m.look(c.S("g08") + 0.4, kopf(SOPHIE_VORB), 0.3)
    m.say(c.S("g08"), c.env("g08"))
    c.pov.at(c.t0, pos=LEON_VORB, target=kopf(MO_RAUS, -0.05), dur=0.01, lens=30)
    c.pov.shake = 0.4
    c.phone(None)


@shot("18_sophie", "nacht2", lambda c: c.S("g09") - 0.2)
def s18(c):
    m, f, s = setup(c, sophie=SOPHIE_VORB, blick=LEON_VORB, vorb=-95.0)
    m.place(MO_RAUS, heading(MO_RAUS, LEON_VORB))
    s.brow(c.t0, "boese", 0.01)
    s.look(c.t0, kopf(MO_RAUS), 0.01)
    s.look(c.S("g09") + 0.8, "cam", 0.3)
    s.say(c.S("g09"), c.env("g09"))
    c.pov.at(c.t0, pos=LEON_VORB, target=kopf(SOPHIE_VORB, -0.05), dur=0.01, lens=30)
    c.pov.shake = 0.4
    c.phone(None)


@shot("19_ende", "nacht2", lambda c: c.S("g10") - 0.3)
def s19(c):
    m, f, s = setup(c, sophie=SOPHIE_VORB, blick=LEON_VORB, vorb=-95.0)
    m.place(MO_RAUS, heading(MO_RAUS, LEON_VORB))
    m.look(c.t0, "cam", 0.01)
    m.brow(c.t0, "neutral", 0.01)
    s.brow(c.t0, "sorge", 0.01)
    s.say(c.S("g10"), c.env("g10"))
    mitte = (kopf(MO_RAUS) + kopf(SOPHIE_VORB)) / 2
    c.pov.at(c.t0, pos=LEON_VORB, target=kopf(SOPHIE_VORB, -0.05), dur=0.01, lens=30)
    c.pov.at(c.E("g10") + 0.2, target=mitte + Vector((0.18, 0, -0.1)), dur=1.0, lens=17)   # beide sehen uns an
    c.pov.shake = 0.3
    c.phone(None)
