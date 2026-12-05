"""Einstellungen für DIE VORAHNUNG · Teil 3 (Set „bahn“), beide Zweige (story.ZWEIG = A oder B).

Vision (Sekunde 0): Finn steht an der linken Südschranke. Emil hält sich mit beiden Händen am Schrankenbaum fest,
dahinter bremst Zug 2 mit Funken durch den Übergang, der Stromabnehmer reißt den Fahrdraht ab, das Ende peitscht auf
den Baum, Funken laufen zu Emils Händen – weiß.
Wirklichkeit: Lara steckt im Gleis, Zug 2 kommt (Notbremsung). A: Finn rennt zu ihr. B: Finn bleibt stehen, Emil rennt.
Der Fuß rutscht aus dem Schuh, beide werfen sich zurück, der Zug donnert vorbei. Regel 9. Danach alle auf der
Straßenseite: Der Draht hängt durch und knistert, Regel 10, Emil lehnt an der Schranke, der Draht reißt, Finn reißt
Emil zurück, Aufschlag auf Schranke und Motorhaube, Wolff will aussteigen, Regel 11, Finns Handy klingelt.
Personen in Weltkoordinaten; Wolff sitzt im stehenden Auto (Positionen relativ zum Auto, c.mitfahrer)."""
import math

from mathutils import Vector

import draht as DR
import fahrt as FA
import set_bahn as BA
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
WEG = (0.0, -80.0, -40.0)
SITZ_FAHRER = (-0.40, 0.30, 0.02)                 # relativ zum Auto (Front +Y)
# --- Ende Teil 2 (Wirklichkeit)
FINN_DRAUSSEN = V((-1.9, -3.75, 1.62))            # links an der Südschranke
EMIL_DRAUSSEN = (-0.65, -4.5, 0.0)
LARA_GLEIS = (1.25, -0.52, -0.035)                # Schuh steckt in der Rille vor der Schiene
SCHUH = (1.25, -0.58, -0.02)
# --- Straßenseite (Vision und Ende): Emil an der Schranke, Lara daneben
EMIL_SCHRANKE = (-2.8, -3.64, 0.0)                # Hände auf dem linken Südbaum (x ≈ −3,1 und −2,5)
FINN_SCHRANKE = V((-1.85, -4.5, 1.62))
LARA_STRASSE = (-0.7, -5.2, 0.0)
LARA_ROT = -40.0                                   # Lara im Gleis schaut zu Finn (Straßenseite), wie am Ende von Teil 2
FINN_BODEN = V((-0.45, -2.75, 0.42))               # A: Finn liegt nach dem Sprung auf dem Asphalt
LARA_BODEN = (0.45, -2.35)                         # Lara sitzt nach dem Sprung (wie in 05_lebe)
EMIL_BODEN = (-0.35, -2.5)                         # B: Emil sitzt nach dem Sprung
EMIL_FUSS = (1.75, -0.85, 0.0)                     # B: Emil kniet rechts neben Lara (beide von Finn aus sichtbar)
HAUBE = V((1.9, -3.95, 0.95))
WOLFF_KOPF = V((BA.SPUR_X - 0.40, BA.HALT_Y + 0.26, 1.33))
DRAHT_MITTE = V((-0.5, -0.1, 4.2))
ZUG_FERN = V((80.0, 0.0, 2.1))


def kopf_steh(p, dz=0.0, h=1.6):
    return V((p[0], p[1], p[2] + h + dz))


# ------------------------------------------------------------------------------------------------ Bausteine
def welt(c, vision=False):
    P = plan(c)
    FA.welt(c, P, vision)
    w = c.a["Wolff_s"]
    w.place(SITZ_FAHRER, 180)
    w.look(c.t0, V((-0.3, 8.0, 1.2)), 0.01)
    w.arm(c.t0, "beide", "tisch", 0.01)
    w.brow(c.t0, "schreck", 0.01)
    c.mitfahrer = ["Wolff_s"]
    c.glas_aus = False
    c.phone(None)
    c.pov.shake = 1.0
    return P, w


def emil_an_schranke(c, e, t=None, griff=True):
    """Emil steht vor dem linken Südbaum, beugt sich vor, beide Hände auf dem Baum."""
    t = c.t0 if t is None else t
    e.place(EMIL_SCHRANKE, 180)
    e.bend(t, (24.0, 0.0), 0.01)
    e.arm(t, "beide", "schranke" if griff else "stehen", 0.01)
    e.idle = 1.6


def lara_steckt(c, la, bis=None):
    """Lara steckt im Gleis A fest und zerrt an ihrem Fuß (wie am Ende von Teil 2)."""
    la.place(LARA_GLEIS, LARA_ROT)
    la.brow(c.t0, "schreck", 0.01)
    la.bend(c.t0, (28.0, 10.0), 0.01)
    la.arm(c.t0, "beide", "greifen", 0.01)
    la.look(c.t0, V((1.05, -0.8, 0.0)), 0.01)
    la.idle = 2.0
    bis = c.t1 if bis is None else bis
    for k in range(int((bis - c.t0) / 0.7) + 1):
        la.bend(c.t0 + 0.7 * k, (34.0, 14.0), 0.25)
        la.bend(c.t0 + 0.7 * k + 0.35, (22.0, 4.0), 0.25)


def auf_boden_sitzen(a, pos, rot, beine=12.0):
    """Sitzende Figur (…_s) auf dem Asphalt: Becken knapp über dem Boden, Beine fast gestreckt nach vorn."""
    z = 0.11 - a.becken_z0
    a.place((pos[0], pos[1], z), rot)

    def beine_strecken(self, t, k=beine):
        for s in ("l", "r"):
            self.o[f"knie_{s}"].rotation_euler = (math.radians(k), 0, 0)
    a.extra.append(beine_strecken)


REGEL_ID = {9: "a03" if ZWEIG == "A" else "b04", 10: "r10", 11: "r11"}   # Handy-Bild je Regel (phone.py)


def handy(c, n, pos, ziel, raise_at=None, lower_at=None):
    c.pov.at(c.t0, pos=pos + V((0, 0, -0.04)), target=ziel, dur=0.01, lens=22)
    c.pov.at(c.t0 + 0.2, target=ziel + V((0.0, 0.0, 0.05)), dur=1.5)
    c.phone(REGEL_ID[n], raise_at=c.t0 if raise_at is None else raise_at, lower_at=c.t1 - 0.25 if lower_at is None
            else lower_at)
    c.pov.shake = 0.7


# ================================================================================================ VISION
@shot("00a_zug", "bahn", lambda c: 0.0)
def s00a(c):
    """Sekunde 0: Emil hält sich an der Schranke fest, dahinter kreischt Zug 2 mit Funken vorbei, oben am Fahrdraht
    zuckt der Lichtbogen des Stromabnehmers. Lara schreit."""
    P, w = welt(c, vision=True)
    e, la = c.a["Emil"], c.a["LaraS"]
    emil_an_schranke(c, e)
    e.look(c.t0, V((6.0, 0.0, 5.0)), 0.01)                     # schaut hoch zum Draht
    e.brow(c.t0, "schreck", 0.01)
    la.place(LARA_STRASSE, heading(LARA_STRASSE, (2.0, 0.0)))
    la.brow(c.t0, "schreck", 0.01)
    la.look(c.t0, V((4.0, 0.0, 5.0)), 0.01)
    la.arm(c.t0, "r", "zeigen", 0.01)
    la.say(c.S("v01"), c.env("v01"))
    c.pov.at(c.t0, pos=V((-2.25, -6.3, 1.62)), target=V((0.2, -1.0, 1.7)), dur=0.01, lens=20)
    c.pov.at(c.t0 + 0.05, pos=V((-2.15, -5.9, 1.6)), dur=1.4)
    c.pov.at(c.t0 + 0.55, target=V((1.6, -0.6, 3.9)), dur=0.85, lens=21)      # hoch zum Stromabnehmer
    c.pov.shake = 1.5


@shot("00b_riss", "bahn", lambda c: c.ev("riss_v") - 0.03)
def s00b(c):
    """Der Draht reißt: Blitz über dem Übergang, das Ende peitscht herunter auf Emil zu (Untersicht)."""
    P, w = welt(c, vision=True)
    e, la = c.a["Emil"], c.a["LaraS"]
    emil_an_schranke(c, e)
    e.look(c.t0, V((0.8, -1.0, 5.0)), 0.01)
    e.look(c.t0 + 0.35, "cam", 0.2)
    e.brow(c.t0, "schreck", 0.01)
    e.say(c.S("v02"), c.env("v02"))
    la.place(WEG, 0)
    c.pov.at(c.t0, pos=V((-1.6, -4.7, 1.25)), target=V((1.0, -0.4, 5.3)), dur=0.01, lens=18)
    c.pov.at(c.t0 + 0.28, target=V((-0.4, -2.4, 2.4)), dur=0.4, lens=18)      # folgt dem fallenden Ende
    c.pov.stoss(c.ev("riss_v"), 0.03, 0.5)
    c.pov.shake = 1.8


def _land_v(c):
    return plan(c).draht_v().landung.get("l", c.ev("riss_v") + DR.VISION["fall_l"])


@shot("00c_baum", "bahn", lambda c: _land_v(c) - 0.06)
def s00c(c):
    """Das Ende schlägt auf das Ende des Baums, Funken laufen den Baum entlang zu Emils Händen. Emil schreit, Finn
    schreit – weiß, bevor die Funken ihn erreichen."""
    P, w = welt(c, vision=True)
    e, la = c.a["Emil"], c.a["LaraS"]
    emil_an_schranke(c, e)
    e.look(c.t0, "cam", 0.01)
    e.brow(c.t0, "schreck", 0.01)
    e.say(c.S("v02"), c.env("v02"))
    e.look(c.E("v02") - 0.1, V((-1.6, -3.2, 1.0)), 0.2)            # sieht die Funken kommen
    la.place(WEG, 0)
    pos = V((-1.55, -4.5, 1.5))
    c.pov.at(c.t0, pos=pos, target=V((-1.15, -3.2, 1.0)), dur=0.01, lens=26)             # Aufschlag am Baumende
    c.pov.at(c.t0 + 0.3, target=V((-2.75, -3.55, 1.38)), dur=0.25, lens=30)             # Emils Gesicht
    c.pov.at(c.E("v02") - 0.05, target=V((-2.0, -3.2, 1.0)), dur=0.35, lens=30)         # Funken laufen zu den Händen
    c.pov.at(c.E("v02") + 0.35, pos=pos + V((-0.2, 0.25, -0.1)), target=V((-2.35, -3.2, 1.02)), dur=c.t1 - c.E("v02"),
             lens=38)
    c.pov.stoss(c.t0 + 0.06, 0.03, 0.5)
    c.pov.shake = 1.7


# ================================================================================================ WIRKLICHKEIT
def anfang_real(c):
    P, w = welt(c)
    la = c.a["Lara"]
    return P, w, la


@shot("01_gleis", "bahn", lambda c: c.ev("start_r"))
def s01(c):
    """Lara steckt im Gleis, rechts die Lichter von Zug 2 (Bremsfunken, Horn). A: Finn ruft. B: Finn erstarrt."""
    P, w, la = anfang_real(c)
    lara_steckt(c, la)
    la.look(c.t0 + 0.3, "cam", 0.3)
    em = c.a["Emil"]
    em.place(EMIL_DRAUSSEN, heading(EMIL_DRAUSSEN, LARA_GLEIS))
    em.brow(c.t0, "schreck", 0.01)
    em.look(c.t0, kopf_steh(LARA_GLEIS, h=1.4), 0.01)
    c.pov.at(c.t0, pos=FINN_DRAUSSEN, target=V((5.4, -0.5, 1.3)), dur=0.01, lens=16)   # links Lara, rechts der Zug
    if ZWEIG == "A":
        c.pov.at(c.t0 + 0.55, target=V((1.25, -0.52, 0.8)), dur=0.45, lens=22)
    else:   # Finn steht wie festgefroren, flüstert, langsam näher an Lara
        c.pov.at(c.t0 + 0.4, target=V((1.25, -0.52, 0.75)), dur=c.t1 - c.t0 - 0.4, lens=34)
        c.pov.shake = 1.6
        la.look(c.S("b01") + 0.5, "cam", 0.3)


@shot("02a_lauf", "bahn", lambda c: c.ev("lauf") + 0.1, zweig="A")
def s02a(c):
    """A: Finn rennt los, duckt sich unter dem Baum durch, rennt zu Lara; rechts kommt der Zug."""
    P, w, la = anfang_real(c)
    lara_steckt(c, la)
    la.look(c.t0, "cam", 0.01)
    em = c.a["Emil"]
    em.place(EMIL_DRAUSSEN, heading(EMIL_DRAUSSEN, LARA_GLEIS))
    em.brow(c.t0, "schreck", 0.01)
    t0, t1 = c.t0, c.t1
    d = t1 - t0
    c.pov.linear = True
    c.pov.at(t0, pos=FINN_DRAUSSEN, target=V((1.25, -0.52, 0.7)), dur=0.01, lens=21)
    c.pov.at(t0, pos=V((-1.55, -3.3, 0.92)), dur=0.3 * d)                  # unter dem Baum durch
    c.pov.at(t0 + 0.3 * d, pos=V((-0.55, -2.35, 1.35)), dur=0.3 * d)
    c.pov.at(t0 + 0.6 * d, pos=V((0.45, -1.45, 1.35)), dur=0.4 * d)
    c.pov.at(t0 + 0.55 * d, target=V((6.0, -0.3, 1.4)), dur=0.25 * d, lens=19)   # Blick nach rechts: der Zug
    c.pov.at(t0 + 0.82 * d, target=V((1.2, -0.55, 0.2)), dur=0.18 * d, lens=21)
    c.pov.run = [(t0, t1)]
    c.pov.shake = 1.8


@shot("02a_emil", "bahn", lambda c: c.S("b02") - 0.08, zweig="B")
def s02a_b(c):
    """B: Emil rennt an Finn vorbei (Dann geh ich!), duckt sich unter dem Baum durch zu Lara."""
    P, w, la = anfang_real(c)
    lara_steckt(c, la)
    la.look(c.t0, V((-0.4, -2.5, 1.2)), 0.01)
    em = c.a["Emil"]
    t0 = c.t0
    em.place(EMIL_DRAUSSEN, heading(EMIL_DRAUSSEN, FINN_DRAUSSEN))
    em.brow(c.t0, "schreck", 0.01)
    em.look(t0, "cam", 0.01)
    em.say(c.S("b02"), c.env("b02"))
    los = c.E("b02") - 0.2
    em.move(los, los + 0.45, (-0.35, -3.55, 0.0), walk=True, rot=heading((-0.65, -4.5), (0.4, -1.5)))
    em.move(los + 0.45, los + 0.85, (-0.2, -3.0, -0.32), walk=False)       # duckt sich unter dem Baum durch
    em.bend(los + 0.4, (70.0, 0.0), 0.2)
    em.bend(los + 0.9, (10.0, 0.0), 0.25)
    em.move(los + 0.85, c.t1, EMIL_FUSS, walk=True)
    em.look(los + 0.3, kopf_steh(LARA_GLEIS, h=1.3), 0.25)
    c.pov.at(t0, pos=FINN_DRAUSSEN, target=kopf_steh(EMIL_DRAUSSEN, -0.15), dur=0.01, lens=22)
    c.pov.at(los, target=V((0.5, -1.8, 1.0)), dur=0.7, lens=22)
    c.pov.shake = 1.5


@shot("02b_fuss", "bahn", lambda c: c.S("w00") - 0.12)
def s02b(c):
    """Laras Fuß steckt in der Rille, sie zerrt; im Hintergrund rechts wird der Zug riesig."""
    P, w, la = anfang_real(c)
    lara_steckt(c, la)
    la.say(c.S("w00"), c.env("w00"))
    la.look(c.t0, "cam", 0.01)
    la.look(c.E("w00") + 0.1, V((1.25, -0.9, 0.0)), 0.25)
    em = c.a["Emil"]
    if ZWEIG == "A":
        em.place(EMIL_DRAUSSEN, heading(EMIL_DRAUSSEN, LARA_GLEIS))
        em.brow(c.t0, "schreck", 0.01)
        c.pov.at(c.t0, pos=V((0.62, -1.38, 1.05)), target=V((1.15, -0.65, 1.12)), dur=0.01, lens=20)   # ihr Gesicht
        c.pov.at(c.S("w00") + 0.85, target=V((1.25, -0.6, 0.15)), dur=0.35, lens=24)                  # der Fuß
        c.pov.at(c.E("w00") + 0.05, target=V((3.0, -0.4, 0.6)), dur=0.45, lens=22)    # Fuß und Zug im Bild
        c.pov.shake = 1.5
    else:
        em.place(EMIL_FUSS, heading(EMIL_FUSS, SCHUH))
        em.bend(c.t0, (42.0, 0.0), 0.01)
        em.arm(c.t0, "beide", "greifen", 0.01)
        em.brow(c.t0, "schreck", 0.01)
        em.look(c.t0, V((1.25, -0.6, 0.0)), 0.01)
        c.pov.at(c.t0, pos=FINN_DRAUSSEN, target=V((1.45, -0.7, 0.6)), dur=0.01, lens=36)
        c.pov.at(c.S("w00") + 0.6, target=V((2.4, -0.5, 0.8)), dur=0.6, lens=30)
        c.pov.shake = 1.4


@shot("02c_raus", "bahn", lambda c: c.S("a02" if ZWEIG == "A" else "b03") + 0.55)
def s02c(c):
    """Raus aus dem Schuh! Der Fuß rutscht heraus, beide werfen sich zurück, die Zugspitze ist schon da."""
    P, w, la = anfang_real(c)
    raus, sprung = c.ev("raus"), c.ev("sprung")
    lara_steckt(c, la, bis=raus)
    la.look(c.t0, "cam", 0.01)
    la.move(raus, sprung + 0.1, (1.05, -1.25, 0.0), walk=False, rot=-20)
    la.move(sprung + 0.1, sprung + 0.5, (LARA_BODEN[0], LARA_BODEN[1], -0.25), walk=False, rot=200)
    la.bend(raus, (18.0, 0.0), 0.2)
    la.bend(sprung + 0.15, (-25.0, 0.0), 0.3)
    la.arm(sprung, "beide", "rudern", 0.2)
    c.schieb("schuh_gleis", [(c.t0, WEG), (sprung + 0.14, WEG), (sprung + 0.15, SCHUH)])
    em = c.a["Emil"]
    if ZWEIG == "A":
        em.place(EMIL_DRAUSSEN, heading(EMIL_DRAUSSEN, LARA_GLEIS))
        em.brow(c.t0, "schreck", 0.01)
        em.arm(c.t0, "beide", "abwehr", 0.2)
        c.pov.at(c.t0, pos=V((0.55, -1.42, 1.15)), target=V((1.15, -0.65, 0.92)), dur=0.01, lens=20)
        c.pov.at(raus, target=V((4.5, -0.4, 1.4)), dur=0.3, lens=19)                  # der Zug
        c.pov.at(sprung, pos=FINN_BODEN, target=V((3.0, -0.6, 3.0)), dur=0.45, lens=18)   # zurückgeworfen
        c.pov.tilt(sprung, -14.0, 0.4)
        c.pov.stoss(sprung + 0.4, 0.05, 0.7)
        c.pov.shake = 2.0
    else:
        em.place(EMIL_FUSS, heading(EMIL_FUSS, SCHUH))
        em.bend(c.t0, (42.0, 0.0), 0.01)
        em.arm(c.t0, "beide", "greifen", 0.01)
        em.brow(c.t0, "schreck", 0.01)
        em.move(raus, sprung + 0.5, (EMIL_BODEN[0], EMIL_BODEN[1], -0.25), walk=False, rot=160)
        em.bend(sprung, (-20.0, 0.0), 0.3)
        em.arm(sprung, "beide", "rudern", 0.2)
        c.pov.at(c.t0, pos=FINN_DRAUSSEN, target=V((1.0, -0.8, 0.5)), dur=0.01, lens=30)
        c.pov.at(raus, target=V((2.5, -0.6, 1.2)), dur=0.4, lens=22)
        c.pov.stoss(sprung + 0.3, 0.03, 0.6)
        c.pov.shake = 1.8


@shot("03_vorbei", "bahn", lambda c: c.ev("sprung") + 0.6)
def s03(c):
    """Der Zug donnert vorbei, Funken spritzen von den Rädern. A: Finn liegt am Boden, Lara neben ihm. B: Finn sieht
    Emil und Lara direkt vor den Rädern liegen."""
    P, w = welt(c)
    la = c.a["Lara_s"]
    c.schieb("schuh_gleis", [(c.t0, SCHUH)])
    em = c.a["Emil"]
    auf_boden_sitzen(la, LARA_BODEN, 200.0)
    la.arm(c.t0, "beide", "abwehr", 0.01)
    la.brow(c.t0, "schreck", 0.01)
    la.look(c.t0, V((4.0, 0.0, 1.5)), 0.01)
    la.look(c.t0 + 0.5, V((-3.0, 0.0, 1.5)), 0.6)
    if ZWEIG == "A":
        em.place(EMIL_DRAUSSEN, heading(EMIL_DRAUSSEN, LARA_BODEN))
        em.brow(c.t0, "schreck", 0.01)
        em.arm(c.t0, "beide", "abwehr", 0.01)
        c.pov.at(c.t0, pos=FINN_BODEN, target=V((3.0, -0.6, 3.0)), dur=0.01, lens=18)
        c.pov.at(c.t0 + 0.3, target=V((-2.0, -0.8, 2.2)), dur=c.t1 - c.t0, lens=18)    # dem Zug nach
        c.pov.tilt(c.t0, -14.0, 0.01)
        c.pov.tilt(c.t0 + 0.4, -4.0, 1.0)
        c.pov.shake = 2.2
    else:
        em.place(WEG, 0)
        es = c.a["Emil_s"]
        auf_boden_sitzen(es, EMIL_BODEN, 160.0)
        es.arm(c.t0, "beide", "abwehr", 0.01)
        es.brow(c.t0, "schreck", 0.01)
        es.look(c.t0, V((3.0, 0.0, 1.5)), 0.01)
        c.pov.at(c.t0, pos=FINN_DRAUSSEN, target=V((0.5, -1.6, 0.6)), dur=0.01, lens=24)
        c.pov.at(c.t0 + 0.5, target=V((-1.5, -0.5, 1.6)), dur=c.t1 - c.t0 - 0.5, lens=22)
        c.pov.shake = 2.0


@shot("04_r9", "bahn", lambda c: c.buzz(9) - 0.05)
def s04(c):
    """Regel 9 auf dem Handy, im Hintergrund rollt der Zug vorbei; über dem Übergang zuckt der Lichtbogen."""
    P, w = welt(c)
    la = c.a["Lara_s"]
    c.schieb("schuh_gleis", [(c.t0, SCHUH)])
    em = c.a["Emil"]
    auf_boden_sitzen(la, LARA_BODEN, 200.0)
    la.arm(c.t0, "beide", "bauch", 0.01)
    la.brow(c.t0, "schreck", 0.01)
    la.look(c.t0, V((-4.0, 0.0, 1.5)), 0.01)
    if ZWEIG == "A":
        em.place(EMIL_DRAUSSEN, heading(EMIL_DRAUSSEN, LARA_BODEN))
        em.brow(c.t0, "schreck", 0.01)
        pos = FINN_BODEN + V((0.0, 0.0, 0.33))
        handy(c, 9, pos, pos + V((0.5, 0.9, 0.35)))          # Finn sitzt am Boden, Handy vor dem Zug
    else:
        em.place(WEG, 0)
        es = c.a["Emil_s"]
        auf_boden_sitzen(es, EMIL_BODEN, 160.0)
        es.arm(c.t0, "beide", "sitzen", 0.01)
        es.look(c.t0, V((-4.0, 0.0, 1.5)), 0.01)
        handy(c, 9, FINN_DRAUSSEN, FINN_DRAUSSEN + V((0.55, 0.62, -0.72)))


@shot("05_lebe", "bahn", lambda c: c.E("a03" if ZWEIG == "A" else "b04") + 0.25)
def s05(c):
    """Der Zug ist durch. Stille, nur das Knistern oben. Lara sitzt auf dem Asphalt, ohne Schuh: Ich lebe noch…
    Hinter ihr steckt der Schuh in der Rille."""
    P, w = welt(c)
    c.schieb("schuh_gleis", [(c.t0, SCHUH)])
    ls = c.a["Lara_s"]
    auf_boden_sitzen(ls, (0.45, -2.35), 200.0)
    ls.brow(c.t0, "sorge", 0.01)
    ls.look(c.t0, V((1.25, -0.6, 0.0)), 0.01)
    ls.look(c.S("w01") - 0.1, "cam", 0.3)
    ls.say(c.S("w01"), c.env("w01"))
    ls.arm(c.t0, "beide", "bauch", 0.01)
    em = c.a["Emil"]
    if ZWEIG == "A":
        em.place((-0.6, -3.65, 0.0), heading((-0.6, -3.65), (0.45, -2.35)))
        em.bend(c.t0, (22.0, 0.0), 0.01)
        em.arm(c.t0, "beide", "schranke", 0.01)
        em.look(c.t0, kopf_steh((0.45, -2.35, 0.0), h=0.7), 0.01)
        c.pov.at(c.t0, pos=V((-0.45, -2.75, 0.95)), target=V((0.6, -2.1, 0.55)), dur=0.01, lens=22)
        c.pov.at(c.S("w01") + 0.2, target=V((0.75, -1.7, 0.6)), dur=1.2, lens=24)
    else:
        es = c.a["Emil_s"]
        auf_boden_sitzen(es, (-0.35, -2.5), 160.0)
        es.look(c.t0, kopf_steh((0.45, -2.35, 0.0), h=0.7), 0.01)
        es.arm(c.t0, "beide", "sitzen", 0.01)
        em.place(WEG, 0)
        c.pov.at(c.t0, pos=FINN_DRAUSSEN, target=V((0.3, -2.3, 0.5)), dur=0.01, lens=26)
        c.pov.at(c.S("w01") + 0.2, target=V((0.6, -1.9, 0.5)), dur=1.2, lens=30)
    c.pov.shake = 0.9


def sued(c, griff=True):
    """Ende: alle wieder auf der Straßenseite. Emil lehnt am linken Südbaum, Lara (ohne Schuh) steht daneben."""
    P, w = welt(c)
    c.schieb("schuh_gleis", [(c.t0, SCHUH)])
    e, ls = c.a["Emil"], c.a["LaraS"]
    emil_an_schranke(c, e, griff=griff)
    e.look(c.t0, V((-2.8, 0.0, 0.8)), 0.01)
    e.brow(c.t0, "sorge", 0.01)
    ls.place(LARA_STRASSE, heading(LARA_STRASSE, (-1.6, -3.2)))
    ls.arm(c.t0, "beide", "verschraenkt", 0.01)
    ls.brow(c.t0, "sorge", 0.01)
    ls.look(c.t0, kopf_steh(EMIL_SCHRANKE, h=1.3), 0.01)
    ls.idle = 1.8
    return P, w, e, ls


@shot("06_draht", "bahn", lambda c: c.ev("schnitt"))
def s06(c):
    """Finn schaut hoch: Der Fahrdraht hängt durch, knistert, Funken tropfen. „Genau das hab ich gesehen!“"""
    P, w, e, ls = sued(c)
    c.pov.at(c.t0, pos=FINN_SCHRANKE, target=kopf_steh(EMIL_SCHRANKE, -0.3), dur=0.01, lens=22)
    c.pov.at(c.S("w02") - 0.2, target=V((-0.9, -0.8, 3.3)), dur=0.6, lens=18)    # hoch: Draht über Emils Schranke
    c.pov.at(c.S("w02") + 1.6, target=V((-0.6, -0.4, 3.6)), dur=1.0, lens=22)
    c.pov.shake = 1.1


@shot("07_r10", "bahn", lambda c: c.buzz(10) - 0.05)
def s07(c):
    P, w, e, ls = sued(c)
    handy(c, 10, FINN_SCHRANKE, FINN_SCHRANKE + V((-0.3, 0.75, -0.62)))


@shot("08_emil", "bahn", lambda c: c.S("w03") - 0.12)
def s08(c):
    """Emil! Lass die Schranke los! – Emil lehnt mit beiden Händen auf dem Baum, dreht den Kopf: Was ist los?"""
    P, w, e, ls = sued(c)
    e.look(c.E("w03") - 0.3, "cam", 0.25)
    e.brow(c.E("w03") - 0.3, "skeptisch", 0.2)
    e.say(c.S("w04"), c.env("w04"))
    ls.look(c.S("w03") + 0.2, "cam", 0.3)
    c.pov.at(c.t0, pos=FINN_SCHRANKE, target=V((-2.55, -3.2, 1.05)), dur=0.01, lens=26)
    c.pov.at(c.S("w03") + 0.5, target=V((-2.6, -3.35, 1.25)), dur=1.0, lens=30)
    c.pov.shake = 1.3


@shot("09_riss", "bahn", lambda c: c.ev("riss") - 0.04)
def s09(c):
    """Der Draht reißt: Finn reißt Emil an der Kapuze zurück, das Ende schlägt genau dort auf den Baum, wo eben noch
    Emils Hände lagen: Blitz, Funken, die Lampen platzen."""
    P, w, e, ls = sued(c)
    r = c.ev("riss")
    e.look(c.t0, "cam", 0.01)
    e.brow(c.t0, "schreck", 0.1)
    e.arm(r + 0.08, "beide", "rudern", 0.15)
    e.move(r + 0.08, r + 0.45, (-2.35, -4.25, 0.0), walk=False)
    e.bend(r + 0.08, (-22.0, 0.0), 0.2)
    e.look(r + 0.35, V((-2.8, -3.2, 1.0)), 0.2)
    ls.arm(r + 0.1, "beide", "abwehr", 0.2)
    ls.look(r + 0.05, V((-0.5, -0.5, 4.0)), 0.2)
    c.pov.at(c.t0, pos=FINN_SCHRANKE, target=V((-2.55, -3.3, 1.25)), dur=0.01, lens=26)
    c.pov.at(r + 0.1, pos=FINN_SCHRANKE + V((0.15, -0.35, -0.05)), target=V((-2.6, -3.2, 1.6)), dur=0.4, lens=22)
    c.pov.stoss(r, 0.035, 0.5)
    c.pov.stoss(r + DR.REAL["fall_l"], 0.05, 0.7)
    c.pov.shake = 1.8


@shot("10_knapp", "bahn", lambda c: c.S("w05") - 0.35)
def s10(c):
    """Emil sitzt auf dem Asphalt, starrt auf den Baum: Funken knistern am Draht. „Alter… das war knapp.“"""
    P, w, e, ls = sued(c)
    e.place(WEG, 0)
    es = c.a["Emil_s"]
    auf_boden_sitzen(es, (-2.35, -4.3), 180.0)
    es.arm(c.t0, "beide", "sitzen", 0.01)
    es.look(c.t0, V((-2.8, -3.2, 1.05)), 0.01)
    es.look(c.S("w05") + 0.5, "cam", 0.3)
    es.brow(c.t0, "schreck", 0.01)
    es.say(c.S("w05"), c.env("w05"))
    ls.arm(c.t0, "beide", "abwehr", 0.01)
    c.pov.at(c.t0, pos=FINN_SCHRANKE + V((0.15, -0.35, -0.05)), target=V((-2.6, -3.5, 0.75)), dur=0.01, lens=22)
    c.pov.at(c.S("w05") + 0.4, target=V((-2.45, -3.9, 0.55)), dur=0.8, lens=24)
    c.pov.shake = 1.2


@shot("11_wolff", "bahn", lambda c: c.S("w06") - 0.15)
def s11(c):
    """Wolff im Auto, der Draht liegt funkensprühend auf der Haube; er greift zum Türgriff: Kinder! Seid ihr verletzt?"""
    P, w, e, ls = sued(c, griff=False)
    c.aus_namen = ("blaues_auto_glanz_-1_0", "blaues_auto_glas_seite_-1_0")
    e.place(WEG, 0)
    es = c.a["Emil_s"]
    auf_boden_sitzen(es, (-2.35, -4.3), 180.0)
    es.arm(c.t0, "beide", "sitzen", 0.01)
    w.say(c.S("w06"), c.env("w06"))
    w.look(c.t0, "cam", 0.01)
    w.arm(c.S("w06") + 0.3, "l", "greifen", 0.3)
    w.bend(c.S("w06") + 0.3, (0.0, 18.0), 0.3)
    c.pov.at(c.t0, pos=V((-0.2, -4.6, 1.6)), target=WOLFF_KOPF + V((0.0, 0.3, -0.15)), dur=0.01, lens=24)
    c.pov.at(c.t0 + 0.6, target=WOLFF_KOPF + V((0.2, 0.55, -0.3)), dur=1.2, lens=22)
    c.pov.shake = 1.0


@shot("12_auto", "bahn", lambda c: c.S("w07") - 0.1)
def s12(c):
    """Bleiben Sie im Auto! – Wolff erstarrt, die Hand am Griff; auf der Haube knistert der Draht."""
    P, w, e, ls = sued(c, griff=False)
    c.aus_namen = ("blaues_auto_glanz_-1_0", "blaues_auto_glas_seite_-1_0")
    e.place(WEG, 0)
    es = c.a["Emil_s"]
    auf_boden_sitzen(es, (-2.35, -4.3), 180.0)
    es.arm(c.t0, "beide", "sitzen", 0.01)
    es.look(c.t0, WOLFF_KOPF, 0.01)
    w.look(c.t0, "cam", 0.01)
    w.arm(c.t0, "l", "greifen", 0.01)
    w.bend(c.t0, (0.0, 18.0), 0.01)
    w.arm(c.E("w07") - 0.4, "l", "tisch", 0.4)
    w.bend(c.E("w07") - 0.4, (0.0, 0.0), 0.4)
    c.pov.at(c.t0, pos=V((-0.35, -4.75, 1.6)), target=HAUBE + V((-0.3, -0.2, 0.0)), dur=0.01, lens=21)
    c.pov.at(c.S("w07") + 1.0, target=WOLFF_KOPF + V((0.3, 0.7, -0.35)), dur=0.7, lens=22)
    c.pov.shake = 1.3


@shot("13_r11", "bahn", lambda c: c.buzz(11) - 0.05)
def s13(c):
    P, w, e, ls = sued(c, griff=False)
    e.place(WEG, 0)
    es = c.a["Emil_s"]
    auf_boden_sitzen(es, (-2.35, -4.3), 180.0)
    handy(c, 11, FINN_SCHRANKE + V((0.15, -0.35, -0.05)), FINN_SCHRANKE + V((-0.15, 0.4, -0.75)))


@shot("14_anruf", "bahn", lambda c: c.ev("anruf") - 0.05)
def s14(c):
    """Das Handy klingelt: UNBEKANNTE NUMMER. Emil starrt aufs Display: Finn… die Nummer ruft dich an. Endkarte."""
    endk = c.ev("endkarte")
    c.zeit = lambda t: min(t, endk)
    P, w, e, ls = sued(c, griff=False)
    e.place(WEG, 0)
    es = c.a["Emil_s"]
    auf_boden_sitzen(es, (-2.35, -4.3), 180.0)
    es.look(c.t0, "cam", 0.01)
    es.brow(c.t0, "schreck", 0.01)
    es.say(c.S("w08"), c.env("w08"))
    pos = FINN_SCHRANKE + V((0.15, -0.35, -0.05))
    c.pov.at(c.t0, pos=pos + V((0, 0, -0.04)), target=pos + V((-0.15, 0.4, -0.75)), dur=0.01, lens=22)
    c.pov.at(c.S("w08") - 0.2, target=pos + V((-0.35, 0.45, -0.85)), dur=0.6, lens=21)   # Emil kommt mit ins Bild
    c.phone("anruf", raise_at=c.t0, lower_at=endk + 5.0)
    c.pov.shake = 0.9
