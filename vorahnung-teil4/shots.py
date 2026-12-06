"""Einstellungen für DIE VORAHNUNG · Teil 4 · FINALE (Set „bahn“), beide Zweige (story.ZWEIG = A oder B).

Vision (Sekunde 0): Der Draht liegt knisternd auf Wolffs Motorhaube und rutscht auf uns zu (Emil schreit), schlägt auf
den Asphalt, Funken kriechen in Fingern über die Straße. Lara: „Finn! Lauf! Lauf!“ Finn rennt, ein Finger überholt ihn,
ein Bogen springt hoch – weiß.
Wirklichkeit: Das Handy klingelt (UNBEKANNTE NUMMER). A: Finn nimmt ab, am Telefon ist seine eigene Stimme (Regel 12).
B: Finn drückt weg, Regel 12 kommt trotzdem. Dann rutscht der Draht wirklich, Lara schreit wie in der Vision, Finn:
„Keiner rennt! Kleine Schritte!“ Alle schieben sich mit kleinen Schritten weg, der Strom ist weg (Wolff). Regel 13
kommt von Finns eigener Nummer, er tippt Regel 1 und schickt sie ab: zugestellt um 07:42. ENDE.

Personen in Weltkoordinaten (Orte aus fahrt.py): Emil links, Lara rechts vor Finn, dazwischen sieht man das Auto.
Wolff sitzt im stehenden Auto (Position relativ zum Auto, c.mitfahrer)."""
import math

from mathutils import Vector

import fahrt as FA
import set_bahn as BA  # noqa: F401  (render_shot.py liest SH.BA)
from story import ZWEIG

SHOTS = []


def shot(sid, set_, start, zweig=None):
    def deco(fn):
        if zweig is None or zweig == ZWEIG:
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
SITZ_FAHRER = (-0.40, 0.30, 0.02)                 # relativ zum Auto (Front +Y)
SCHUH = (1.25, -0.58, -0.02)                      # Laras Schuh steckt seit Teil 3 in der Rille
EMIL_SITZ = (-2.35, -4.3)                         # Ende von Teil 3: Emil sitzt auf dem Asphalt
WOLFF_KOPF = V((FA.SX - 0.40, FA.BA.HALT_Y + 0.26, 1.33))
HAUBE = V(tuple(FA.ZIEL_R))
BODEN = V(tuple(FA.BODEN))
KANTE = V(FA.KANTE)


def auge(p, dz=0.0):
    return V((p[0], p[1], FA.AUGE + dz))


def kopf(p, h=1.55):
    return V((p[0], p[1], h))


FINN = auge(FA.FINN_FUSS)
FINN_Z = auge(FA.FINN_ZIEL)


# ------------------------------------------------------------------------------------------------ Bausteine
def welt(c, vision=False):
    P = plan(c)
    FA.welt(c, P, vision)
    c.schieb("schuh_gleis", [(c.t0, SCHUH)])
    w = c.a["Wolff_s"]
    w.place(SITZ_FAHRER, 180)
    w.look(c.t0, V((0.6, -4.3, 0.6)), 0.01)        # starrt auf den Draht vor der Haube
    w.arm(c.t0, "beide", "tisch", 0.01)
    w.brow(c.t0, "schreck", 0.01)
    c.mitfahrer = ["Wolff_s"]
    c.glas_aus = False
    c.phone(None)
    c.pov.shake = 1.0
    return P, w


def emil_steht(c, pos=FA.EMIL_FUSS, ziel=None):
    e = c.a["Emil"]
    e.place((pos[0], pos[1], 0.0), heading(pos, ziel if ziel is not None else (HAUBE.x, HAUBE.y)))
    e.brow(c.t0, "schreck", 0.01)
    e.idle = 1.6
    return e


def lara_steht(c, pos=FA.LARA_FUSS, ziel=None):
    la = c.a["LaraS"]                    # ohne linken Schuh (steckt im Gleis)
    la.place((pos[0], pos[1], 0.0), heading(pos, ziel if ziel is not None else (HAUBE.x, HAUBE.y)))
    la.brow(c.t0, "schreck", 0.01)
    la.arm(c.t0, "beide", "bauch", 0.01)
    la.idle = 1.8
    return la


def emil_sitzt(c):
    """Ende von Teil 3: Emil sitzt auf dem Asphalt und schaut zu Finn hoch."""
    es = c.a["Emil_s"]
    z = 0.11 - es.becken_z0
    es.place((EMIL_SITZ[0], EMIL_SITZ[1], z), 180.0)

    def beine_strecken(self, t):
        for s in ("l", "r"):
            self.o[f"knie_{s}"].rotation_euler = (math.radians(12.0), 0, 0)
    es.extra.append(beine_strecken)
    es.arm(c.t0, "beide", "sitzen", 0.01)
    es.brow(c.t0, "schreck", 0.01)
    es.look(c.t0, "cam", 0.01)
    return es


def handy_nah(c, zustand, pos, ziel, raise_at=None, lower_at=None, lens=22, nah=None):
    """Ich-Kamera schaut aufs Handy; zustand: Name oder [(ab_zeit, name), …] (Display wechselt).
    nah = (ab_zeit, hoch, näher): Finn holt das Handy heran (Kamerakoordinaten, Meter)."""
    c.pov.at(c.t0, pos=pos + V((0, 0, -0.04)), target=ziel, dur=0.01, lens=lens)
    c.pov.at(c.t0 + 0.2, target=ziel + V((0.0, 0.0, 0.05)), dur=1.5)
    c.phone(zustand, raise_at=c.t0 - 1.0 if raise_at is None else raise_at, lower_at=lower_at, nah=nah)
    c.pov.shake = 0.7


def blick_haube(c, t0, t_rutsch, pos=None):
    """Blick auf die Haube; folgt dem rutschenden Ende bis auf den Asphalt (Vision und Wirklichkeit gleich)."""
    pos = FINN if pos is None else pos
    c.pov.at(t0, pos=pos, target=HAUBE + V((-0.35, -0.1, 0.05)), dur=0.01, lens=20)
    c.pov.at(t_rutsch + 0.05, target=KANTE + V((-0.2, 0.0, -0.1)), dur=0.45, lens=20)
    c.pov.at(t_rutsch + 0.5, target=BODEN + V((-0.35, -0.1, 0.25)), dur=0.3, lens=19)


def aufschlag(c, P, t_land, vision):
    """Nach dem Aufschlag: Blick auf den Asphalt, die Finger kriechen zwischen Emil und Lara auf uns zu."""
    c.pov.at(c.t0, pos=FINN, target=BODEN + V((-0.35, -0.1, 0.25)), dur=0.01, lens=18)
    c.pov.at(t_land + 0.25, target=V((-0.3, -4.55, 0.15)), dur=0.9, lens=18)
    c.pov.stoss(t_land, 0.05, 0.7)


# ================================================================================================ VISION
@shot("00a_haube", "bahn", lambda c: 0.0)
def s00a(c):
    """Sekunde 0: Der Draht knistert auf der Haube; Emil (links) zeigt hin und schreit, das Ende rutscht auf uns zu."""
    P, w = welt(c, vision=True)
    e, la = emil_steht(c), lara_steht(c)
    e.arm(c.S("v01") - 0.1, "r", "zeigen", 0.15)
    e.say(c.S("v01"), c.env("v01"))
    e.look(c.t0, HAUBE, 0.01)
    la.look(c.t0, HAUBE, 0.01)
    la.arm(c.ev("rutsch_v") + 0.2, "beide", "abwehr", 0.2)
    blick_haube(c, c.t0, c.ev("rutsch_v"))
    c.pov.shake = 1.2


@shot("00b_boden", "bahn", lambda c: plan(c).land_v() - 0.05)
def s00b(c):
    """Aufschlag auf dem Asphalt: Blitz, Funkenfinger kriechen zwischen Emil und Lara auf Finn zu.
    Lara dreht sich um: „Finn! Lauf! Lauf!“"""
    P, w = welt(c, vision=True)
    e, la = emil_steht(c), lara_steht(c)
    land = P.land_v()
    e.arm(c.t0, "r", "zeigen", 0.01)
    e.arm(land + 0.1, "beide", "abwehr", 0.15)
    e.look(c.t0, BODEN, 0.01)
    e.move(land + 0.05, land + 0.4, (FA.EMIL_FUSS[0] - 0.25, FA.EMIL_FUSS[1] + 0.05, 0.0), walk=False)
    la.arm(land + 0.05, "beide", "abwehr", 0.15)
    la.look(c.t0, BODEN, 0.01)
    la.move(land + 0.05, land + 0.4, (FA.LARA_FUSS[0] - 0.2, FA.LARA_FUSS[1] - 0.05, 0.0), walk=False)
    la.move(c.S("v02") - 0.3, c.S("v02") + 0.15, (FA.LARA_FUSS[0] - 0.2, FA.LARA_FUSS[1] - 0.05, 0.0), walk=False,
            rot=heading(FA.LARA_FUSS, FA.FINN_FUSS))
    la.look(c.S("v02") - 0.25, "cam", 0.2)
    la.say(c.S("v02"), c.env("v02"))
    la.arm(c.S("v02"), "r", "zeigen", 0.2)
    aufschlag(c, P, land, True)
    c.pov.at(c.S("v02") - 0.2, target=kopf(FA.LARA_FUSS, 1.25), dur=0.3, lens=20)
    c.pov.shake = 1.6


@shot("00c_lauf", "bahn", lambda c: plan(c).lauf_v0 - 0.05)
def s00c(c):
    """Finn rennt. Ein Funkenfinger überholt ihn auf dem Asphalt, ein Bogen springt hoch – weiß."""
    P, w = welt(c, vision=True)
    e, la = emil_steht(c), lara_steht(c, ziel=FA.FINN_FUSS)
    la.look(c.t0, "cam", 0.01)
    la.arm(c.t0, "r", "zeigen", 0.01)
    la.say(c.S("v02"), c.env("v02"))
    e.look(c.t0, "cam", 0.01)
    e.arm(c.t0, "beide", "abwehr", 0.01)
    d = P._laufrichtung()
    th = P.t_treffer_v
    c.pov.linear = True
    t = c.t0
    while t < c.t1 + 0.1:
        f = P.finn_v(t)
        p = V((f[0], f[1], FA.AUGE))
        u = FA.smooth(th - 0.45, th - 0.1, t)
        vorn = p + V((d[0] * 3.0, d[1] * 3.0, -1.35))
        jaeger = P.jaeger_v(min(t, th))
        unten = V((float(jaeger[0]), float(jaeger[1]), 0.25))
        c.pov.at(t, pos=p, target=vorn.lerp(unten, u), dur=0.1, lens=18)
        t += 0.1
    c.pov.run = [(c.t0, th + 0.05)]
    c.pov.stoss(th, 0.05, 0.4)
    c.pov.shake = 1.9


# ================================================================================================ WIRKLICHKEIT
def anfang(c):
    """Ende von Teil 3: Finn hält das klingelnde Handy, Emil sitzt, Lara steht rechts."""
    P, w = welt(c)
    es = emil_sitzt(c)
    la = lara_steht(c, ziel=FA.FINN_FUSS)
    la.look(c.t0, FINN + V((0.0, 0.25, -0.5)), 0.01)        # schaut aufs Handy
    return P, w, es, la


HANDY_ZIEL = FINN + V((-0.35, 0.45, -0.85))                 # wie das letzte Bild von Teil 3: Handy, links Emil


@shot("01_anruf", "bahn", lambda c: c.ev("weiss_v"))
def s01(c):
    """Das Handy klingelt: UNBEKANNTE NUMMER. A: Finn nimmt ab (Lautsprecher). B: Finn drückt weg."""
    P, w, es, la = anfang(c)
    if ZWEIG == "A":
        folge = [(-1e9, "anruf"), (c.ev("ran"), "gespraech")]
        es.look(c.S("a02") + 0.2, FINN + V((0.0, 0.3, -0.55)), 0.3)      # hört die Stimme aus dem Handy
    else:
        folge = [(-1e9, "anruf"), (c.ev("weg"), "verpasst")]
        es.look(c.ev("weg") + 0.1, FINN + V((0.0, 0.3, -0.55)), 0.3)
    handy_nah(c, folge, FINN, HANDY_ZIEL, lens=21)


# ---------------------------------------------------------------- A: rangehen
@shot("02a_draht", "bahn", lambda c: c.S("a02") + 0.3, zweig="A")
def s02a(c):
    """„Hör zu, Finn. Gleich rutscht der Draht runter.“ – Finn schaut hoch: Der Draht knistert auf der Haube."""
    P, w, es, la = anfang(c)
    la.look(c.t0, HAUBE, 0.3)
    w.look(c.t0 + 0.6, "cam", 0.4)
    c.pov.at(c.t0, pos=FINN, target=BODEN + V((-0.5, -0.1, 0.05)), dur=0.01, lens=22)    # vom Handy hoch …
    c.pov.at(c.t0 + 0.05, target=HAUBE + V((-0.3, -0.1, 0.1)), dur=0.55, lens=22)        # … auf die Haube
    c.pov.at(c.t0 + 1.2, target=HAUBE + V((-0.15, -0.05, 0.05)), dur=1.6, lens=27)
    c.pov.shake = 1.1


@shot("03a_r12", "bahn", lambda c: c.S("a03") - 0.1, zweig="A")
def s03a(c):
    """Regel 12 aus dem Lautsprecher – Finns eigene Stimme. Danach bricht das Gespräch ab."""
    P, w, es, la = anfang(c)
    handy_nah(c, [(-1e9, "gespraech"), (c.ev("aufgelegt"), "beendet")], FINN, HANDY_ZIEL + V((0.05, 0.0, 0.0)),
              lens=21)


@shot("04a_wer", "bahn", lambda c: c.ev("aufgelegt") - 0.1, zweig="A")
def s04a(c):
    """Lara: „Wer war das?“"""
    P, w, es, la = anfang(c)
    la.look(c.t0, FINN + V((0.0, 0.25, -0.5)), 0.01)
    la.look(c.S("a04") - 0.1, "cam", 0.25)
    la.say(c.S("a04"), c.env("a04"))
    la.brow(c.t0, "sorge", 0.01)
    c.pov.at(c.t0, pos=FINN, target=kopf(FA.LARA_FUSS, 1.32), dur=0.01, lens=30)
    c.pov.at(c.t0 + 0.5, target=kopf(FA.LARA_FUSS, 1.38), dur=1.2, lens=33)
    c.pov.shake = 1.0


@shot("05a_stimme", "bahn", lambda c: c.S("a05") - 0.1, zweig="A")
def s05a(c):
    """Finn: „Das… war meine Stimme.“ – Emil ist aufgestanden, starrt ihn an und dreht sich dann zum Auto."""
    P, w = welt(c)
    e = emil_steht(c, ziel=FA.FINN_FUSS)
    la = lara_steht(c, ziel=FA.FINN_FUSS)
    e.look(c.t0, "cam", 0.01)
    e.brow(c.t0, "schreck", 0.01)
    e.look(c.S("c01") - 0.75, HAUBE, 0.2)
    la.look(c.t0, "cam", 0.01)
    c.pov.at(c.t0, pos=FINN, target=kopf(FA.EMIL_FUSS, 1.45), dur=0.01, lens=28)
    c.pov.at(c.t0 + 0.6, target=kopf(FA.EMIL_FUSS, 1.5), dur=1.0, lens=31)
    c.pov.shake = 1.0


# ---------------------------------------------------------------- B: wegdrücken
@shot("03b_r12", "bahn", lambda c: c.buzz(12) - 0.05, zweig="B")
def s03b(c):
    """Regel 12 kommt trotzdem: „Wegdrücken bringt nichts.“"""
    P, w, es, la = anfang(c)
    handy_nah(c, [(-1e9, "verpasst"), (c.buzz(12) + 0.05, "b02")], FINN, HANDY_ZIEL, lens=21)


@shot("03c_draht", "bahn", lambda c: c.S("b02") + 2.3, zweig="B")
def s03c(c):
    """Während Finn weiterliest, schaut er hoch: der Draht auf der Haube, Wolff starrt zurück."""
    P, w, es, la = anfang(c)
    la.look(c.t0, HAUBE, 0.3)
    w.look(c.t0 + 0.8, "cam", 0.4)
    c.pov.at(c.t0, pos=FINN, target=HAUBE + V((-0.3, -0.1, 0.1)), dur=0.01, lens=22)
    c.pov.at(c.t0 + 0.4, target=HAUBE + V((-0.15, -0.05, 0.05)), dur=2.0, lens=27)
    c.pov.shake = 1.1


@shot("04b_wer", "bahn", lambda c: c.E("b02") + 0.25, zweig="B")
def s04b(c):
    """Emil ist aufgestanden: „Wer schreibt dir das?“"""
    P, w = welt(c)
    e = emil_steht(c, ziel=FA.FINN_FUSS)
    la = lara_steht(c, ziel=FA.FINN_FUSS)
    e.look(c.t0, "cam", 0.01)
    e.say(c.S("b03"), c.env("b03"))
    la.look(c.t0, "cam", 0.01)
    c.pov.at(c.t0, pos=FINN, target=kopf(FA.EMIL_FUSS, 1.45), dur=0.01, lens=28)
    c.pov.at(c.t0 + 0.4, target=kopf(FA.EMIL_FUSS, 1.5), dur=1.0, lens=31)
    c.pov.shake = 1.0


@shot("05b_weiss", "bahn", lambda c: c.S("b04") - 0.1, zweig="B")
def s05b(c):
    """Finn: „Ich weiß es nicht…“ – Lara schaut ihn an, dann zum Auto."""
    P, w = welt(c)
    e = emil_steht(c, ziel=FA.FINN_FUSS)
    la = lara_steht(c, ziel=FA.FINN_FUSS)
    e.look(c.t0, "cam", 0.01)
    e.look(c.S("c01") - 0.75, HAUBE, 0.2)
    la.look(c.t0, "cam", 0.01)
    la.brow(c.t0, "sorge", 0.01)
    la.look(c.E("b04") + 0.2, HAUBE, 0.3)
    c.pov.at(c.t0, pos=FINN, target=kopf(FA.LARA_FUSS, 1.32), dur=0.01, lens=30)
    c.pov.at(c.t0 + 0.5, target=kopf(FA.LARA_FUSS, 1.36), dur=1.0, lens=33)
    c.pov.shake = 1.0


# ================================================================================================ GEMEINSAM
def gemeinsam(c):
    P, w = welt(c)
    return P, w, emil_steht(c), lara_steht(c)


@shot("06_rutsch", "bahn", lambda c: c.S("c01") - 0.6)
def s06(c):
    """Genau wie in der Vision: Der Draht rutscht über die Haube, Emil zeigt hin und schreit."""
    P, w, e, la = gemeinsam(c)
    e.look(c.t0, HAUBE, 0.01)
    e.arm(c.S("c01") - 0.1, "r", "zeigen", 0.15)
    e.say(c.S("c01"), c.env("c01"))
    la.look(c.t0, HAUBE, 0.01)
    la.arm(c.ev("rutsch") + 0.2, "beide", "abwehr", 0.2)
    w.arm(c.ev("rutsch") + 0.2, "beide", "abwehr", 0.2)
    blick_haube(c, c.t0, c.ev("rutsch"))
    c.pov.shake = 1.2


@shot("07_funken", "bahn", lambda c: plan(c).land_r() - 0.05)
def s07(c):
    """Aufschlag, Funken kriechen über die Straße. Lara dreht sich um: „Finn! Lauf! Lauf!“ – wie in der Vision."""
    P, w, e, la = gemeinsam(c)
    land = P.land_r()
    e.arm(c.t0, "r", "zeigen", 0.01)
    e.arm(land + 0.1, "beide", "abwehr", 0.15)
    e.look(c.t0, BODEN, 0.01)
    la.arm(land + 0.05, "beide", "abwehr", 0.15)
    la.look(c.t0, BODEN, 0.01)
    la.move(c.S("c02") - 0.3, c.S("c02") + 0.15, (FA.LARA_FUSS[0], FA.LARA_FUSS[1], 0.0), walk=False,
            rot=heading(FA.LARA_FUSS, FA.FINN_FUSS))
    la.look(c.S("c02") - 0.25, "cam", 0.2)
    la.say(c.S("c02"), c.env("c02"))
    la.arm(c.S("c02"), "r", "zeigen", 0.2)
    la.bend(c.E("c02") - 0.5, (18.0, 0.0), 0.3)                 # will losrennen
    aufschlag(c, P, land, False)
    c.pov.at(c.S("c02") - 0.2, target=kopf(FA.LARA_FUSS, 1.2), dur=0.3, lens=20)
    c.pov.shake = 1.5


@shot("08_keiner", "bahn", lambda c: c.S("c03") - 0.1)
def s08(c):
    """„Nein! Keiner rennt! Kleine Schritte!“ – Lara erstarrt mitten in der Bewegung, die Funken vor ihren Füßen."""
    P, w, e, la = gemeinsam(c)
    la.place((FA.LARA_FUSS[0], FA.LARA_FUSS[1], 0.0), heading(FA.LARA_FUSS, FA.FINN_FUSS))
    la.bend(c.t0, (18.0, 0.0), 0.01)
    la.arm(c.t0, "r", "zeigen", 0.01)
    la.look(c.t0, "cam", 0.01)
    la.bend(c.t0 + 0.35, (0.0, 0.0), 0.3)
    la.arm(c.t0 + 0.35, "beide", "abwehr", 0.3)
    la.look(c.E("c03") - 0.5, V((0.0, -4.7, 0.0)), 0.3)          # schaut auf die Funken vor sich
    e.look(c.t0, "cam", 0.01)
    e.arm(c.t0, "beide", "abwehr", 0.01)
    c.pov.at(c.t0, pos=FINN, target=V((-0.6, -4.95, 1.12)), dur=0.01, lens=20)          # Laras Gesicht …
    c.pov.at(c.t0 + 0.4, target=V((-0.5, -4.85, 1.05)), dur=1.4, lens=20)              # … und die Funken davor
    c.pov.shake = 1.5


@shot("09_schritte", "bahn", lambda c: c.ev("schritte") + 0.1)
def s09(c):
    """„Füße zusammen… kleine Schritte…“ – Emil und Lara drehen dem Draht den Rücken zu und schieben sich mit kleinen
    Schritten auf Finn zu, der selbst rückwärts trippelt; hinter ihnen kriechen die Funkenfinger. Dann ist der Strom
    weg: Funken und Lichter erlöschen."""
    P, w = welt(c)
    e = emil_steht(c, ziel=FA.EMIL_ZIEL)          # Rücken zum Draht, Gesicht zu Finn
    la = lara_steht(c, ziel=FA.LARA_ZIEL)
    t0, t1 = c.ev("schritte"), c.ev("strom_weg") - 0.4
    for a, ziel in ((e, FA.EMIL_ZIEL), (la, FA.LARA_ZIEL)):
        a.takt, a.schritt = 2.6, 0.3
        a.arm(c.t0, "beide", "abwehr", 0.01)
        a.move(t0, t1, (ziel[0], ziel[1], 0.0), walk=True)
        a.bend(c.t0, (14.0, 0.0), 0.01)
    e.look(c.t0, V((FA.EMIL_ZIEL[0] - 0.3, FA.EMIL_ZIEL[1], 0.0)), 0.01)     # Emil schaut auf seine Füße
    la.look(c.t0, "cam", 0.01)                                                # Lara hört auf Finn
    for a in (e, la):
        a.bend(c.ev("strom_weg") + 0.1, (0.0, 0.0), 0.4)
    e.look(c.ev("strom_weg") + 0.15, HAUBE, 0.35)
    la.look(c.ev("strom_weg") + 0.25, BODEN, 0.35)
    mitte0 = V(((FA.EMIL_FUSS[0] + FA.LARA_FUSS[0]) / 2, (FA.EMIL_FUSS[1] + FA.LARA_FUSS[1]) / 2, 0.55))
    mitte1 = V(((FA.EMIL_ZIEL[0] + FA.LARA_ZIEL[0]) / 2, (FA.EMIL_ZIEL[1] + FA.LARA_ZIEL[1]) / 2, 0.55))
    c.pov.linear = False
    ta = c.t0 + 0.02                              # erst nach dem Startbild (sonst setzt es Finn zurück)
    c.pov.at(c.t0, pos=FINN, target=mitte0, dur=0.01, lens=15)          # weit: beide ganz im Bild
    c.pov.at(ta, pos=FINN_Z, target=mitte1, dur=t1 - ta, lens=15)
    c.pov.at(c.ev("strom_weg") + 0.05, target=mitte1 + V((0.6, 0.0, 0.1)), dur=0.6)   # Blick zurück zum Draht
    c.pov.trippeln = [(t0, t1)]
    c.pov.shake = 1.0


@shot("10_strom", "bahn", lambda c: c.ev("strom_weg") + 0.45)
def s10(c):
    """Wolff im Auto, erleichtert: „Der Strom ist weg! Es ist vorbei!“ Der Draht liegt dunkel auf dem Asphalt."""
    P, w = welt(c)
    e = emil_steht(c, pos=FA.EMIL_ZIEL)
    la = lara_steht(c, pos=FA.LARA_ZIEL)
    e.look(c.t0, WOLFF_KOPF, 0.01)
    la.look(c.t0, WOLFF_KOPF, 0.01)
    c.aus_namen = ("blaues_auto_glanz_-1_0", "blaues_auto_glas_seite_-1_0")
    w.look(c.t0, "cam", 0.01)
    w.brow(c.t0, "sorge", 0.01)
    w.say(c.S("c05"), c.env("c05"))
    w.bend(c.S("c05") + 0.3, (-8.0, 0.0), 0.5)                   # lehnt sich erleichtert zurück
    c.pov.at(c.t0, pos=FINN_Z + V((0.0, 0.25, 0.0)), target=WOLFF_KOPF + V((0.0, 0.0, -0.1)), dur=0.01,
             lens=48)                                       # einen Schritt zur Seite: Lara verdeckt Wolff nicht
    c.pov.at(c.t0 + 0.6, target=WOLFF_KOPF + V((0.0, 0.05, -0.05)), dur=1.5, lens=54)
    c.pov.shake = 0.9


@shot("11_r13", "bahn", lambda c: c.buzz(13) - 0.05)
def s11(c):
    """Regel 13 – Absender: FINN (ICH)."""
    P, w = welt(c)
    emil_steht(c, pos=FA.EMIL_ZIEL, ziel=FA.FINN_ZIEL)
    lara_steht(c, pos=FA.LARA_ZIEL, ziel=FA.FINN_ZIEL)
    handy_nah(c, f"r13_{ZWEIG.lower()}", FINN_Z, FINN_Z + V((0.55, 0.15, -0.8)), raise_at=c.t0,
              nah=(c.buzz(13) + 0.45, 0.03, 0.07))           # Finn holt das Handy heran: Absender FINN (ICH)


LARA_NAH = (-2.05, -5.5)                                       # Lara kommt zu Finn und schaut aufs Handy


@shot("12_nummer", "bahn", lambda c: c.E("r13") + 0.25)
def s12(c):
    """Lara schaut aufs Display, dann Finn an: „Finn… das ist deine Nummer.“"""
    P, w = welt(c)
    emil_steht(c, pos=FA.EMIL_ZIEL, ziel=FA.FINN_ZIEL)
    la = lara_steht(c, pos=LARA_NAH, ziel=FA.FINN_ZIEL)
    la.look(c.t0, FINN_Z + V((0.15, 0.1, -0.55)), 0.01)
    la.look(c.S("c06") + 0.6, "cam", 0.3)
    la.brow(c.t0, "sorge", 0.01)
    la.say(c.S("c06"), c.env("c06"))
    c.pov.at(c.t0, pos=FINN_Z, target=kopf(LARA_NAH, 1.43), dur=0.01, lens=27)     # Augen im oberen Drittel,
    c.pov.at(c.t0 + 0.6, target=kopf(LARA_NAH, 1.47), dur=1.6, lens=30)            # unter der TikTok-Leiste
    c.pov.shake = 0.9


@shot("13_ich", "bahn", lambda c: c.S("c07") - 0.15)
def s13(c):
    """Finn: „Ich war das. Die ganze Zeit.“ – Emil starrt ihn an."""
    P, w = welt(c)
    e = emil_steht(c, pos=FA.EMIL_ZIEL, ziel=FA.FINN_ZIEL)
    la = lara_steht(c, pos=LARA_NAH, ziel=FA.FINN_ZIEL)
    e.look(c.t0, "cam", 0.01)
    e.brow(c.t0, "schreck", 0.01)
    la.look(c.t0, "cam", 0.01)
    c.pov.at(c.t0, pos=FINN_Z, target=kopf(FA.EMIL_ZIEL, 1.42), dur=0.01, lens=28)
    c.pov.at(c.t0 + 0.4, target=kopf(FA.EMIL_ZIEL, 1.48), dur=1.6, lens=33)
    c.pov.shake = 0.9


@shot("14_r1", "bahn", lambda c: c.ev("tippen") - 0.1)
def s14(c):
    """Finn tippt Regel 1 an sich selbst und schickt sie ab: zugestellt um 07:42. Standbild bis zur Endkarte."""
    endk = c.ev("endkarte")
    c.zeit = lambda t: min(t, endk)
    P, w = welt(c)
    emil_steht(c, pos=FA.EMIL_ZIEL, ziel=FA.FINN_ZIEL)
    lara_steht(c, pos=LARA_NAH, ziel=FA.FINN_ZIEL)
    tp = c.ev("tippen")
    folge = [(-1e9, "r1_a"), (tp + 1.3, "r1_b"), (tp + 2.6, "r1_c"), (c.ev("senden"), "r1_gesendet"),
             (c.ev("zugestellt"), "r1_zugestellt")]
    handy_nah(c, folge, FINN_Z, FINN_Z + V((0.55, 0.15, -0.8)), raise_at=c.t0,
              nah=(c.ev("zugestellt") - 0.3, 0.05, 0.11))    # „Zugestellt 07:42“: Finn holt das Handy ganz nah
