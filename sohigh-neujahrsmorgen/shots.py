"""Einstellungen für SO HIGH · „Neujahrsmorgen“ (schnelle Schnitte, etwa ein Bild je Satzteil).

Geschichte siehe story.py. Bildidee: Solange DU glaubst, die Welt sei untergegangen, liegt alles im orangen Endzeit-Qualm
(QUALM). Beim Müllmann („heute ist Neujahr“) klart der Himmel im Bild auf (KLAR): dieselbe Straße, nur eben Neujahr.
Beim letzten Refrain zieht der Qualm wieder zu, damit das Ende in den Anfang läuft.
- Erstes Bild = stärkstes Bild: du mit Nudelsieb als Helm und Bettdecke als Umhang, rote Augen, orange Straße, hinter
  dir hängt groß „FROHES NEUES JAHR“ (der Zuschauer weiß Bescheid, du nicht).
- Der Dackel ist an der Laterne angebunden, in der Tür dahinter steht seine Oma: Den Diebstahl sieht man, du nicht.
- Zombies = übernächtigte Nachbarn: Bademantel, Partyhut, Lockenwickler, Schlafmaske.
Maße: Straße entlang X, Fahrbahn z = RZ, Augen 0,12 m vor der Wurzel. rot 0 = Blick −Y, 90 = +X, 180 = +Y, −90 = −X.
"""
import json
import math
import os
import random

import numpy as np
from mathutils import Vector

import anim as AN
import set_neujahr as N
import set_zimmer as Z

SHOTS = []
V = Vector
RZ = N.RZ
HERE = os.path.dirname(os.path.abspath(__file__))
_TL = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
SPRECHER = {"oma": ("Oma",), "nachbar": ("Nachbar1",), "muellmann": ("Muellmann",), "mama": ("Mama",),
            "chor": ("Nachbar1", "Nachbar2", "Nachbar3", "Nachbar4", "Nachbar5")}
# Qualm: (Farbe, Beginn in m, Weglänge in m, Höchstwert)
ORANGE = "#d9a468"
QUALM = (ORANGE, 4.0, 13.0, 0.97)
DICHT = (ORANGE, 2.0, 3.6, 0.985)
KLAR = ("#cfe2f1", 9.0, 42.0, 0.96)


def lippen(c):
    """Wer im Bild spricht, bewegt die Lippen (Lautstärke-Hüllkurve seiner Zeile)."""
    for l in _TL["lines"]:
        if l["who"] not in SPRECHER or l["start"] >= c.t1 + 0.1 or l["start"] + l["dur"] <= c.t0 - 0.1:
            continue
        for nm in SPRECHER[l["who"]]:
            if nm in c.a and c.a[nm].base_pos is not None:
                c.a[nm].say(c.S(l["id"]), c.env(l["id"]))


def shot(sid, set_, start, **kw):
    def deco(fn):
        def mit_lippen(c):
            if set_ == "neujahr" and not getattr(c, "dunst", None):
                c.dunst = QUALM
            fn(c)
            lippen(c)
        SHOTS.append(dict(id=sid, set=set_, start=start, fn=mit_lippen, **kw))
        return fn
    return deco


def heading(frm, to):
    dx, dy = to[0] - frm[0], to[1] - frm[1]
    return math.degrees(math.atan2(dx, -dy))


def vorn(rot):
    r = math.radians(rot)
    return V((math.sin(r), -math.cos(r), 0.0))


KZ = {"Gamer": 1.67, "Gamer_s": 1.31, "Oma": 1.60, "Muellmann": 1.77, "Nachbar1": 1.77, "Nachbar2": 1.66, "Nachbar3": 1.77,
      "Nachbar4": 1.66, "Nachbar5": 1.66, "Mama": 1.66}


def boden(y):
    return RZ if -9.7 < y < -2.7 else 0.0


def kopf(nm, pos, rot=None, z=0.0):
    """Augenmitte; mit rot 0,12 m nach vorn (Augen liegen vor der Wurzel)."""
    p = V((pos[0], pos[1], KZ[nm] + z + (boden(pos[1]) if nm not in ("Gamer_s", "Mama") else 0.0)))
    if rot is not None:
        p = p + vorn(rot) * 0.12
    return p


def figur(c, nm, pos, rot, look="cam", mund=None, augen=None, braue=None, arm=None, z=None, bend=None, schwank=None):
    f = c.a[nm]
    f.place((pos[0], pos[1], boden(pos[1]) if z is None else z), rot)
    f.look(c.t0, look, 0.01)
    if mund:
        f.mund(c.t0, mund, 0.01)
    if augen:
        f.eyes(c.t0, augen, 0.01)
    if braue:
        f.brow(c.t0, braue, 0.01)
    if bend:
        f.bend(c.t0, bend, 0.01)
    if schwank is not None:
        f.schwank = schwank
    if arm:
        arme(c, f, arm)
    return f


def arme(c, f, arm):
    if isinstance(arm, str):
        f.arm(c.t0, "beide", arm, 0.01)
    else:
        f.arm(c.t0, "l", arm[0], 0.01)
        f.arm(c.t0, "r", arm[1], 0.01)


def held(c, pos, rot, wind=16, amp=8, freq=0.9, arm="schlurfen", **kw):
    """DU: Nudelsieb auf dem Kopf (Haarstacheln weg), Bettdecke weht als Umhang."""
    g = figur(c, "Gamer", pos, rot, arm=arm, **kw)
    c.skal("Gamer_stacheln", [(c.t0, 0.0)])
    c.dreh("Gamer_umhang", 0, [(c.t0, wind)])
    c.wackel("Gamer_umhang", 0, c.t0 - 3, c.t1 + 3, amp, freq)
    c.wackel("Gamer_umhang", 1, c.t0 - 3.4, c.t1 + 3.2, amp * 0.6, freq * 0.7)
    if g.schwank == 0.0:
        g.schwank = 2.2
    return g


def zombie(c, nm, pos, rot, arm="zombie", v=0.0, gang=0.62, phase=0.0, **kw):
    """Nachbar schlurft mit ausgestreckten Armen (v in m/s in Blickrichtung)."""
    kw.setdefault("look", "cam")
    f = figur(c, nm, pos, rot, arm=arm, **kw)
    f.schwank = 7.0
    f.idle = 1.6
    f.mouth_closed = 0.42
    f.bend(c.t0, (6, 0, 5 * math.sin(phase * 2.1 + 0.6)), 0.01)
    rockschritt(f)
    if v:
        lauf(c, f, v, gang)
    return f


def rockschritt(f, k=0.42):
    """Kleine Schritte: im langen Bademantel stechen sonst die Knie durch den Stoff."""
    def fn(a, t):
        for s in ("l", "r"):
            a.o[f"huefte_{s}"].rotation_euler[0] *= k
            a.o[f"knie_{s}"].rotation_euler[0] *= k * 0.6
    f.extra.append(fn)


def lauf(c, f, v, gang=1.0, vorlauf=0.0):
    """Gleichmäßig in Blickrichtung laufen (v m/s ab Bildbeginn)."""
    f.gang = gang
    f.move(c.t0 - 2.0, c.t1 + 2.0, f.base_pos, walk=True)
    r, t0 = vorn(f.base_rot), c.t0 - vorlauf
    f.follow = lambda t: r * (v * (t - t0))
    return f.follow


def fahrt(c, r, v):
    """Kamera fährt gleichmäßig mit: Richtung r (Grad), v m/s."""
    d, t0 = vorn(r), c.t0
    c.pov.follow = lambda t: d * (v * (t - t0))


def rauch(c, k, pos, s0, s1, weg=(0.25, 0.0, 0.5), t0=None, t1=None):
    t0, t1 = c.t0 if t0 is None else t0, c.t1 if t1 is None else t1
    p = V(pos)
    c.schieb(f"rauch_{k}", [(t0, tuple(p)), (t1, tuple(p + V(weg) * (t1 - t0)))], "linear")
    c.skal(f"rauch_{k}", [(t0, s0), (t1, s1)], "linear")
    c.dreh(f"rauch_{k}", 2, [(t0, 47 * k), (t1, 47 * k + 22 * (t1 - t0))], "linear")


def rauchsaeule(c, k0, x, y, z=0.2, n=3, s=0.5, wind=(0.35, 0.0)):
    """Rauch steigt aus einer abgebrannten Batterie: n Ballen versetzt übereinander."""
    for j in range(n):
        rauch(c, k0 + j, (x + wind[0] * 0.5 * j, y + wind[1] * 0.5 * j, z + 0.55 * j * (0.7 + 0.3 * j)), s * (0.45 + 0.4 * j),
              s * (0.7 + 0.45 * j), (wind[0], wind[1], 0.55))


def wirbel(c, mitte, gr, weg, n=10, seed=1, s=1.0):
    """Böllerpapier wirbelt durchs Bild."""
    rnd = random.Random(seed)
    dt = c.t1 - c.t0
    for k in range(n):
        p = V(mitte) + V([rnd.uniform(-g, g) for g in gr])
        q = p + V(weg) * (rnd.uniform(0.7, 1.3) * dt) + V((0, 0, rnd.uniform(-0.2, 0.2) * dt))
        c.schieb(f"flug_{k}", [(c.t0, tuple(p)), (c.t1, tuple(q))], "linear")
        for ax in (0, 1):
            a = rnd.uniform(0, 360)
            c.dreh(f"flug_{k}", ax, [(c.t0, a), (c.t1, a + rnd.uniform(250, 620) * dt)], "linear")
        c.skal(f"flug_{k}", [(c.t0, s)])


def tuer(c, k, t, dur=0.28, grad=-102):
    c.dreh(f"tuer_g{k}", 2, [(t, 0.0), (t + dur, grad)], "out")


def leine(c, a, b):
    """Leine von a nach b (Einheitszylinder entlang +X)."""
    a, b = V(a), V(b)
    d = b - a
    c.schieb("leine", [(c.t0, tuple(a))])
    c.skal("leine", [(c.t0, (d.length, 1.0, 1.0))])
    c.dreh("leine", 2, [(c.t0, math.degrees(math.atan2(d.y, d.x)))])
    c.dreh("leine", 1, [(c.t0, -math.degrees(math.atan2(d.z, math.hypot(d.x, d.y))))])


def halsband(pos, rot, z):
    r = math.radians(rot)
    return V((pos[0] + 0.265 * math.sin(r), pos[1] - 0.265 * math.cos(r), z + 0.25))


def dackel_arm(c, z=0.12, rot=64, wedeln=16, y=-0.255, x=-0.06, kopf=0, rest=0.5):
    """Dackel quer vor dem Bauch getragen: Kopf links von dir, abgerissene Leine baumelt am Halsband."""
    c.halte("Gamer", "torso", "dackel", loc=(x, y, z), rot=(0, 0, rot))
    if kopf:                     # Kopf zur Kamera (0 = geradeaus)
        c.dreh("dackel_kopf", 2, [(c.t0, kopf)])
    c.halte("Gamer", "obj:dackel", "objekt", name="leinenrest", loc=(0.0, -0.27, 0.2), rot=(0, 0, 0))
    c.skal("leinenrest", [(c.t0, rest)])            # kurz halten: soll am Halsband baumeln, nicht vor den Beinen
    c.wackel("leinenrest", 0, c.t0 - 2, c.t1 + 2, 22, 1.6)
    c.wackel("dackel_schwanz", 2, c.t0 - 2, c.t1 + 2, wedeln, 5.0)


def dackel_boden(c, pos, rot, wedeln=26, freq=6.5):
    c.schieb("dackel", [(c.t0, (pos[0], pos[1], boden(pos[1])))])
    c.dreh("dackel", 2, [(c.t0, rot)])
    c.wackel("dackel_schwanz", 2, c.t0 - 2, c.t1 + 2, wedeln, freq)


def gaehnen(c, f, t, dauer=1.0):
    """Riesiges Gähnen: Kopf in den Nacken, Augen zu, Mund ganz auf."""
    f.mund(t, "schock", 0.22)
    f.eyes(t, "zu", 0.2)
    f.brow(t, "schreck", 0.2)
    f.bend(t, (-9, 0), 0.35)
    n = int(dauer * AN.FPS) + 2
    u = np.linspace(0, 1, n)
    f.say(t, 1.35 * np.sin(np.pi * u) ** 0.7)


def refrain_schlag(c, g, t_h):
    g.eyes(t_h - 0.05, "riesig", 0.08)
    c.pov.stoss(t_h, 0.012, 0.5)


def knien(f, tief=0.40):
    """Auf die Knie: Unterschenkel nach hinten geklappt, Becken entsprechend tiefer."""
    def fn(a, t):
        for s in ("l", "r"):
            a.o[f"huefte_{s}"].rotation_euler = (0, 0, 0)
            a.o[f"knie_{s}"].rotation_euler = (math.radians(92), 0, 0)
        a.o["root"].location.z -= tief
    f.extra.append(fn)


# ================================================================ Refrain und Tag 32
G0 = (1.0, -6.2)
FERN, NAH = ((-0.62, -6.46, 1.50), (1.0, -6.2, 1.36)), ((0.10, -6.33, 1.50), (1.0, -6.2, 1.41))


def _qualmstrasse(c, wachsen=False):
    rauchsaeule(c, 0, 3.3, -4.3, 0.2, 4, 0.8)
    rauchsaeule(c, 4, 5.9, -7.3, 0.2, 4, 0.9)
    rauchsaeule(c, 8, 11.6, -4.4, 0.2, 4, 1.1)
    if wachsen:                 # Schluss: der Qualm quillt wieder hoch (Übergang in den Anfang)
        for i, e in enumerate(c.props):
            if e[0] == "skal" and e[1].startswith("rauch_"):
                k = int(e[1].split("_")[1])
                (ta, sa), (tb, sb) = e[3][0], e[3][-1]
                t = c.t0 + 0.1 + 0.05 * (k % 4)
                c.props[i] = ("skal", e[1], None, [(ta, 0.0), (t, 0.0), (t + 0.7, sa + (sb - sa) * 0.5), (tb, sb)], "inout")
    wirbel(c, (2.7, -6.2, 1.7), (0.9, 1.5, 1.2), (-0.35, 0.25, -0.12), seed=3)


@shot("01a_high", "neujahr", lambda T: 0.0, fx=["refrain"], hq=True)
def s01a(c):
    g = held(c, G0, -90, wind=30, amp=12)
    refrain_schlag(c, g, c.W("p01", 4))
    c.pov.at(c.t0, *FERN, 0.01, lens=30)
    c.pov.at(c.W("p01", 3) - 0.05, *NAH, 0.42)
    _qualmstrasse(c)


@shot("01b_tag32", "neujahr", lambda T: T.W("p01", 5) - 0.04, hq=True)
def s01b(c):
    g = held(c, G0, -90, augen="riesig")
    g.blink_off = True
    t = c.W("p01", 6)
    g.zwinker += [(t + 0.1, t + 0.32, 0), (t + 0.42, t + 0.62, 0), (c.W("p01", 8), c.W("p01", 8) + 0.3, 1)]
    g.eyes(c.W("p01", 8), "leer", 0.3)
    c.pov.at(c.t0, (0.28, -6.26, 1.55), (1.0, -6.2, 1.455), 0.01, lens=32)
    c.pov.at(c.t0, (0.37, -6.20, 1.56), (1.0, -6.2, 1.455), c.t1 - c.t0)
    c.pov.tilt(c.t0, 4, 0.01)
    c.pov.tilt(c.t0, -5, c.t1 - c.t0)
    _qualmstrasse(c)


@shot("01c_untergang", "neujahr", lambda T: T.W("p01", 9) - 0.04)
def s01c(c):
    held(c, G0, -90, look=(-20, -6.2, 1.2), wind=34, amp=14)
    c.pov.at(c.t0, (3.1, -5.75, 1.55), (-6, -6.4, 1.45), 0.01, lens=25)
    c.pov.at(c.t0, (5.0, -5.2, 3.7), (-5, -6.5, 0.4), c.t1 - c.t0 + 0.4)
    rauchsaeule(c, 0, -2.6, -7.0, 0.2, 4, 0.9)
    rauchsaeule(c, 4, -6.5, -4.0, 0.2, 4, 1.1)
    rauchsaeule(c, 8, -11.0, -7.6, 0.2, 5, 1.7)
    c.schieb("kraehe", [(c.t0, (-2.35, -6.9, 0.19)), (c.t0 + 0.5, (-2.35, -6.9, 0.19)), (c.t1, (-5.6, -7.8, 4.2))], "in")
    c.dreh("kraehe", 2, [(c.t0, 60), (c.t0 + 0.5, -80)])
    for s, w in (("l", 1), ("r", -1)):
        c.skal(f"kraehe_fluegel_{s}", [(c.t0 + 0.42, (0.12, 1, 1)), (c.t0 + 0.52, (1, 1, 1))])
        c.wackel(f"kraehe_fluegel_{s}", 1, c.t0 + 0.45, c.t1 + 1.2, 48 * w, 6.0)


# ================================================================ Rückblick: Mitternacht
def _feuer(c, k, t, y, z, s, x=-9.0):
    """Eine Feuerwerksblume: platzt auf, sinkt, verlischt."""
    c.schieb(f"feuer_{k}", [(t, (x, y, z)), (t + 1.1, (x, y, z - 0.35))], "in")
    c.skal(f"feuer_{k}", [(t, 0.0), (t + 0.22, s), (t + 0.75, s * 1.12), (t + 1.05, 0.0)], "out")
    c.dreh(f"feuer_{k}", 0, [(t, 0), (t + 1.1, 14)], "linear")


@shot("02a_countdown", "mitternacht", lambda T: T.S("p02") - 0.03, fx=["mitternacht"])
def s02a(c):
    g = figur(c, "Gamer_s", Z.SITZ, 180, look=(-1.4, 1.35, 1.4), augen="leer", z=0.0)
    g.eyes(c.W("p02", 4), "riesig", 0.1)
    g.brow(c.t0, "schreck", 0.1)
    g.arm(c.t0, "beide", "tisch", 0.01)
    c.pov.at(c.t0, (-1.35, 1.52, 1.42), (0.0, 1.02, 1.16), 0.01, lens=30)
    c.pov.at(c.t0, (-0.95, 1.38, 1.38), (0.0, 1.03, 1.17), c.t1 - c.t0)


@shot("02b_himmel", "mitternacht", lambda T: T.W("p02", 6) - 0.04, fx=["feuerschein"])
def s02b(c):
    c.schieb_rel("rollladen", [(c.t0, (0, 0, Z.ROLL_AUF))])
    g = figur(c, "Gamer", (-1.42, 0.02), -90, look=(-9, 0.6, 3.0), z=0.0, arm="stehen")
    g.arm(c.t0 + 0.05, "l", "augen_schutz", 0.25)
    c.pov.at(c.t0, (-0.22, 0.42, 1.45), (-2.1, 0.52, 1.66), 0.01, lens=28)
    c.pov.at(c.t0, (-0.62, 0.50, 1.50), (-2.1, 0.55, 1.74), c.t1 - c.t0)
    for k, (dt, y, z, s) in enumerate(((-0.1, 1.1, 2.9, 1.25), (0.12, -0.5, 3.5, 1.0), (0.34, 2.2, 3.7, 1.3), (0.55, 0.5, 2.3, 0.9),
                                       (0.75, 1.5, 4.2, 1.5), (0.95, -0.7, 2.6, 1.1))):
        _feuer(c, k, c.t0 + dt, y, z, s)


@shot("02c_gebrannt", "mitternacht", lambda T: T.W("p02", 9) - 0.02, fx=["feuerschein"])
def s02c(c):
    c.schieb_rel("rollladen", [(c.t0, (0, 0, Z.ROLL_AUF))])
    g = figur(c, "Gamer", (-1.72, 0.45), -90, look=(-9, 0.45, 3.2), z=0.0, augen="riesig", braue="schreck", mund="schock",
              arm="headset")
    g.blink_off = True
    c.pov.at(c.t0, (-2.95, 0.30, 1.50), (-1.75, 0.45, 1.60), 0.01, lens=30)
    c.pov.at(c.t0, (-2.70, 0.36, 1.53), (-1.75, 0.45, 1.61), c.t1 - c.t0)
    c.pov.stoss(c.t0 + 0.05, 0.02, 0.5)


# ================================================================ Kein Mensch mehr da
@shot("03a_leer", "neujahr", lambda T: T.S("p03") - 0.03)
def s03a(c):
    g = held(c, (4.2, -6.2), -90, look=(-10, -6.2, 1.2), wind=26, augen="leer")
    f = lauf(c, g, 0.9, 0.75)
    c.pov.follow = f
    c.pov.at(c.t0, (1.55, -6.75, 0.55), (4.2, -6.1, 1.05), 0.01, lens=26)
    c.pov.at(c.t0, (1.75, -6.55, 0.65), (4.2, -6.1, 1.1), c.t1 - c.t0)
    g.look(c.t0 + 0.4, (1.0, -12.0, 2.0), 0.35)
    g.look(c.t0 + 1.0, (1.0, 0.0, 2.0), 0.35)
    rauchsaeule(c, 0, 5.9, -7.3, 0.2, 4, 0.9)
    rauchsaeule(c, 4, 11.6, -4.4, 0.2, 4, 1.2)
    wirbel(c, (2.6, -6.2, 0.7), (1.1, 1.2, 0.6), (0.6, 0.3, 0.05), seed=5)


@shot("03b_qualm", "neujahr", lambda T: T.W("p03", 6) - 0.04)
def s03b(c):
    held(c, (3.62, -3.45), heading((3.62, -3.45), (4.0, -5.6)), look=(3.4, -4.3, 0.9), bend=(12, 0), augen="schmal", braue="skeptisch")
    c.pov.at(c.t0, (4.05, -5.75, 0.42), (3.32, -4.1, 0.78), 0.01, lens=27)
    c.pov.at(c.t0, (3.95, -5.55, 0.46), (3.32, -4.1, 0.86), c.t1 - c.t0)
    for j in range(6):
        rauch(c, j, (3.3 - 0.10 * j, -4.3 + 0.05 * (j % 2), 0.24 + 0.26 * j), 0.16 + 0.09 * j, 0.24 + 0.12 * j, (-0.20, -0.05, 0.55))


@shot("03c_fetzen", "neujahr", lambda T: T.W("p03", 8) - 0.04)
def s03c(c):
    g = held(c, (1.5, -5.3), -90, look=(0.6, -5.3, 0.0), wind=20, augen="wach")
    f = lauf(c, g, 0.9, 0.8)
    c.pov.follow = f
    c.pov.at(c.t0, (-0.35, -5.65, 2.55), (1.15, -5.25, 0.25), 0.01, lens=26)
    c.pov.at(c.t0, (-0.15, -5.10, 2.25), (1.15, -5.30, 0.30), c.t1 - c.t0)
    wirbel(c, (0.9, -5.3, 0.15), (0.7, 0.6, 0.2), (-0.5, 0.1, 0.4), seed=8, s=1.2)


@shot("03d_wem", "neujahr", lambda T: T.W("p03", 12) - 0.04, hq=True)
def s03d(c):
    g = held(c, G0, -90, look=(0.45, -6.2, 1.42), augen="riesig", braue="sorge", arm=("schlurfen", "zeigzettel"))
    g.blink_off = True
    g.look(c.W("p03", 16) - 0.05, "cam", 0.18)
    c.halte("Gamer", "r", "zettel", tex="knallerfetzen.png", groesse=(0.26, 0.179),
            welt=dict(vorn="kamera", griff=(0.0, 0.0, -0.09), oben=(0, 0.12, 1)))
    c.pov.at(c.t0, (-0.46, -6.36, 1.50), (1.0, -6.02, 1.38), 0.01, lens=30)
    c.pov.at(c.t0, (-0.34, -6.34, 1.51), (1.0, -6.02, 1.40), c.t1 - c.t0)
    _qualmstrasse(c)


# ================================================================ Der Kiosk: Guten Rutsch
@shot("04a_kiosk", "neujahr", lambda T: T.S("p04") - 0.03)
def s04a(c):
    held(c, (7.75, -2.1), 180, look=(6.4, 0.0, 1.9), wind=24)
    c.pov.at(c.t0, (6.9, -7.4, 1.35), (7.05, 0.0, 1.85), 0.01, lens=25)
    c.pov.at(c.t0, (6.8, -6.0, 1.45), (7.0, 0.0, 1.8), c.t1 - c.t0)
    rauchsaeule(c, 0, 5.9, -7.0, 0.1, 3, 0.7)
    rauch(c, 5, (9.6, -1.6, 0.4), 0.8, 1.0, (-0.3, 0, 0.15))
    wirbel(c, (7.0, -4.0, 0.9), (1.6, 1.0, 0.8), (-0.8, 0.2, 0.05), seed=11)


@shot("04b_rutsch", "neujahr", lambda T: T.W("p04", 5) - 0.05, hq=True)
def s04b(c):
    px, py, pz = N.PLAKAT
    c.pov.at(c.t0, (px + 0.30, -2.65, 1.50), (px, py, pz), 0.01, lens=30)
    c.pov.at(c.t0, (px + 0.10, -2.30, 1.58), (px + 0.07, py, pz + 0.00), 0.45)
    c.pov.stoss(c.W("p04", 6), 0.014, 0.5)
    c.pov.tilt(c.t0, 3, 0.01)
    c.pov.tilt(c.t0, -2, c.t1 - c.t0)


@shot("04c_gully", "neujahr", lambda T: T.W("p04", 8) - 0.04)
def s04c(c):
    gx, gy = N.GULLY
    g = held(c, (gx, gy + 0.62), 0, z=0.0, bend=(62, 0), look=(gx - 0.25, gy, -1.4), augen="auf", arm="stehen")
    g.look(c.t0 + 0.35, (gx + 0.35, gy, -1.4), 0.25)
    g.look(c.W("p04", 12) - 0.05, "cam", 0.2)
    g.eyes(c.W("p04", 12) - 0.05, "riesig", 0.1)
    c.pov.at(c.t0, (gx, gy - 0.10, -1.32), (gx, gy + 0.05, 1.0), 0.01, lens=36)
    c.pov.at(c.t0, (gx, gy - 0.08, -1.18), (gx, gy + 0.05, 1.0), c.t1 - c.t0)
    for k, (dx, dy, t) in enumerate(((-0.12, 0.05, 0.1), (0.17, -0.1, 0.45), (0.05, 0.16, 0.8))):
        c.schieb(f"flug_{k}", [(c.t0 + t, (gx + dx, gy + dy, 0.0)), (c.t0 + t + 1.1, (gx + dx * 1.6, gy - 0.05, -1.25))], "in")
        c.dreh(f"flug_{k}", 0, [(c.t0, 0), (c.t1, 500)], "linear")
        c.dreh(f"flug_{k}", 1, [(c.t0, 0), (c.t1, 380 + 90 * k)], "linear")


# ================================================================ Der letzte Mensch der Welt
BOX = (5.9, -7.3)
BOX_Z = RZ + 0.285


@shot("05a_letzter", "neujahr", lambda T: T.S("p05") - 0.03)
def s05a(c):
    cam = (4.35, -8.95, 0.02)
    g = held(c, BOX, heading(BOX, cam) + 24, z=BOX_Z, wind=52, amp=14, freq=1.3, arm="posen", look=(2.0, -12.0, 3.4), augen="wach")
    c.dreh("Gamer_umhang", 1, [(c.t0, 34)])
    c.pov.at(c.t0, cam, (5.95, -7.2, 1.30), 0.01, lens=24)
    c.pov.at(c.t0, (4.55, -8.70, 0.05), (5.95, -7.2, 1.42), c.t1 - c.t0)
    for j in range(5):
        rauch(c, j, (6.6 + 0.5 * j, -6.4 + 0.3 * j, 0.1 + 0.25 * j), 0.8 + 0.2 * j, 1.1 + 0.25 * j, (0.4, 0.1, 0.3))
    wirbel(c, (5.4, -8.0, 1.0), (1.0, 0.8, 0.9), (1.2, 0.3, 0.3), seed=14)


@shot("05b_dose", "neujahr", lambda T: T.W("p05", 7) - 0.04, hq=True)
def s05b(c):
    g = held(c, G0, -90, look=(0.42, -6.42, 1.52), augen="hundeblick", braue="sorge", arm=("stehen", "hochhalten"))
    c.halte("Gamer", "r", "dose", welt=dict(vorn="kamera", griff=(0.0, 0.035, 0.0), oben=(0, 0, 1)))
    c.pov.at(c.t0, (-0.18, -6.30, 1.46), (1.0, -6.17, 1.45), 0.01, lens=30)
    c.pov.at(c.t0, (0.05, -6.30, 1.47), (1.0, -6.17, 1.47), c.t1 - c.t0)
    _qualmstrasse(c)


@shot("05c_high", "neujahr", lambda T: T.W("p05", 11) - 0.05, fx=["refrain"], hq=True)
def s05c(c):
    g = held(c, G0, -90, wind=30, amp=12, arm=("stehen", "dose"), augen="halb")
    c.halte("Gamer", "r", "dose")
    refrain_schlag(c, g, c.W("p05", 15))
    c.pov.at(c.t0, (-0.06, -5.62, 1.34), (1.0, -6.18, 1.43), 0.01, lens=30)
    c.pov.at(c.W("p05", 14) - 0.05, (0.28, -5.82, 1.48), (1.0, -6.18, 1.455), 0.32)
    c.pov.tilt(c.t0, -4, 0.01)
    c.pov.tilt(c.W("p05", 14) - 0.05, 5, 0.32)
    _qualmstrasse(c)


# ================================================================ Der Dackel (und seine Oma in der Tür)
OT = N.TUER_G[N.OMA_TUER]


def _omatuer(c, offen=True):
    if offen:
        c.dreh(f"tuer_g{N.OMA_TUER}", 2, [(c.t0, -102)])


@shot("06a_da", "neujahr", lambda T: T.S("p06") - 0.03)
def s06a(c):
    g = held(c, (3.2, -5.6), 0, look=(2.6, -9.4, 0.6), augen="riesig", braue="schreck", mund="schock", arm=("stehen", "zeigen"), wind=26)
    c.pov.at(c.t0, (4.75, -6.75, 1.30), (3.15, -5.95, 1.36), 0.01, lens=28)      # von der Seite: Er zeigt quer durchs Bild
    c.pov.at(c.t0, (4.50, -6.65, 1.34), (3.15, -5.95, 1.38), 0.35)
    c.pov.stoss(c.t0, 0.018, 0.4)


@shot("06b_dackel", "neujahr", lambda T: T.W("p06", 1) - 0.03)
def s06b(c):
    rot = 158
    dackel_boden(c, (2.45, -9.25), rot)
    leine(c, halsband((2.45, -9.25), rot, RZ), (3.2, -9.95, 0.62))
    c.wackel("dackel_kopf", 1, c.t0 - 0.5, c.t1 + 0.5, 12, 1.1)
    c.dreh("dackel_kopf", 0, [(c.t0, 4), (c.W("p06", 3), 14), (c.W("p06", 4), -14)])
    _omatuer(c)
    o = figur(c, "Oma", (OT[0] + 0.05, -12.0), 40, look=(2.5, -9.2, 0.2), arm=("winken", "stehen"))
    c.halte("Oma", "r", "handtasche")
    o.bend(c.t0, (4, 0), 0.01)
    c.wackel("Oma_ellbogen_l", 1, c.t0, c.t1, 14, 2.4)
    c.pov.at(c.t0, (3.3, -7.0, 0.75), (2.2, -9.9, -0.05), 0.01, lens=24)      # Dackel über den Untertiteln, Oma darüber in der Tür
    c.pov.at(c.W("p06", 3) - 0.05, (2.95, -8.2, 0.36), (2.35, -9.6, -0.20), 0.25)


@shot("06c_mit", "neujahr", lambda T: T.W("p06", 5) - 0.04)
def s06c(c):
    g = held(c, (4.6, -8.7), 78, look="cam", augen="wach", mund="grinsen", arm="tragen", wind=24)
    f = lauf(c, g, 1.35, 1.1)
    c.pov.follow = f
    dackel_arm(c)
    leine(c, (3.2, -9.92, 0.6), (3.12, -9.55, -0.08))
    _omatuer(c)
    o = figur(c, "Oma", (1.7, -11.0), 80, look=(4.6, -8.7, 1.4), arm=("stehen", "hand_hoch"), braue="boese", mund="schock")
    c.halte("Oma", "r", "handtasche")
    c.wackel("Oma_schulter_r", 0, c.t0 - 0.5, c.t1 + 0.5, 16, 2.6)
    c.pov.at(c.t0, (6.9, -8.35, 1.05), (4.3, -9.15, 1.18), 0.01, lens=28)
    c.pov.at(c.t0, (6.6, -8.45, 1.12), (4.3, -9.1, 1.22), c.t1 - c.t0)


@shot("06d_zivilisation", "neujahr", lambda T: T.W("p06", 9) - 0.04)
def s06d(c):
    cam = (4.45, -8.95, -0.02)
    g = held(c, BOX, heading(BOX, cam) + 10, z=BOX_Z, wind=44, amp=14, freq=1.3, arm="simba", look=(4.6, -9.4, 3.6), augen="wach", mund="grinsen")
    c.halte("Gamer", "torso", "dackel", loc=(0.02, -0.30, 0.74), rot=(0, 0, 82))
    c.halte("Gamer", "obj:dackel", "objekt", name="leinenrest", loc=(0.0, -0.27, 0.2))
    c.wackel("dackel_schwanz", 2, c.t0 - 2, c.t1 + 2, 26, 6.0)
    c.dreh("dackel_kopf", 2, [(c.t0, 0), (c.t0 + 0.5, -62)])
    c.pov.at(c.t0, cam, (5.92, -7.25, 1.55), 0.01, lens=23)
    c.pov.at(c.t0, (4.30, -9.15, 0.02), (5.92, -7.25, 1.68), c.t1 - c.t0)
    for j in range(5):
        rauch(c, j, (6.8 + 0.5 * j, -6.2 + 0.3 * j, 0.1 + 0.2 * j), 0.8 + 0.2 * j, 1.1 + 0.25 * j, (0.4, 0.1, 0.3))
    wirbel(c, (5.4, -8.0, 1.2), (1.0, 0.8, 1.0), (0.9, 0.3, -0.3), seed=17)


# ================================================================ Etwas bewegt sich im Qualm
D0 = (6.0, -6.2)          # hier stehst du, Blick −X


@shot("07a_qualm", "neujahr", lambda T: T.S("p07") - 0.03)
def s07a(c):
    c.dunst = (ORANGE, 1.9, 3.0, 0.985)
    held(c, D0, -90, look=(0, -6.6, 1.4), wind=14, arm="tragen")
    dackel_arm(c, wedeln=0, rot=236, x=0.02, kopf=28)       # hier andersherum: der Kopf schaut an dir vorbei in den Qualm
    zombie(c, "Nachbar1", (1.9, -6.15), 90, arm="schlurfen", v=0.8, gang=0.6, look=None)
    zombie(c, "Nachbar3", (-0.6, -8.0), 88, arm="schlurfen", v=0.9, gang=0.55, look=None, phase=1.3)
    c.pov.at(c.t0, (7.25, -5.62, 1.72), (2.4, -6.7, 1.28), 0.01, lens=27)
    c.pov.at(c.t0, (7.05, -5.62, 1.72), (2.4, -6.7, 1.3), c.t1 - c.t0)
    for j in range(6):
        rauch(c, j, (1.2 - 0.7 * j, -8.6 + 0.8 * (j % 4), 0.0 + 0.2 * (j % 3)), 0.8 + 0.12 * j, 1.0 + 0.12 * j, (0.3, 0.25, 0.10))


@shot("07b_blass", "neujahr", lambda T: T.W("p07", 6) - 0.04, hq=True)
def s07b(c):
    c.dunst = (ORANGE, 0.55, 0.75, 0.985)
    f = zombie(c, "Nachbar1", (2.0, -6.5), 90, arm="schlurfen", v=0.75, gang=0.6)
    c.pov.at(c.t0, (3.70, -6.62, 1.58), (2.2, -6.5, 1.52), 0.01, lens=30)


@shot("07c_bademantel", "neujahr", lambda T: T.W("p07", 9) - 0.04)
def s07c(c):
    c.dunst = (ORANGE, 2.2, 3.4, 0.985)
    zombie(c, "Nachbar1", (2.0, -6.5), 90, arm="schlurfen", v=0.35, gang=0.5, look=None)
    c.pov.at(c.t0, (3.75, -6.9, 0.18), (2.2, -6.5, 0.02), 0.01, lens=28)
    c.pov.at(c.t0 + 0.1, (3.85, -6.9, 0.75), (2.2, -6.5, 1.05), c.t1 - c.t0)
    for j in range(3):
        rauch(c, j, (1.2, -7.4 + 0.9 * j, 0.1), 0.9, 1.1, (0.2, 0.0, 0.1))


@shot("07d_arme", "neujahr", lambda T: T.W("p07", 12) - 0.04)
def s07d(c):
    c.dunst = (ORANGE, 2.4, 3.6, 0.985)
    f = zombie(c, "Nachbar1", (2.0, -6.5), 90, arm="schlurfen", v=0.45, gang=0.55, augen="halb")
    f.arm(c.W("p07", 14) - 0.08, "beide", "zombie", 0.42)
    zombie(c, "Nachbar3", (-0.5, -7.6), 90, v=0.4, phase=1.0)
    zombie(c, "Nachbar2", (-0.9, -5.3), 90, v=0.4, phase=2.0)
    c.pov.at(c.t0, (4.75, -6.75, 1.20), (2.3, -6.5, 1.16), 0.01, lens=28)
    c.pov.at(c.t0, (4.65, -6.70, 1.25), (2.3, -6.5, 1.2), c.t1 - c.t0)
    c.pov.stoss(c.W("p07", 14), 0.012, 0.5)
    for j in range(4):
        rauch(c, j, (0.6 - 0.5 * j, -7.8 + 0.9 * j, 0.2), 1.0, 1.2, (0.25, 0.0, 0.12))


@shot("08a_neues", "neujahr", lambda T: T.S("n01") - 0.05, hq=True)
def s08a(c):
    c.dunst = (ORANGE, 1.6, 2.8, 0.985)
    f = zombie(c, "Nachbar1", (3.0, -6.5), 90, arm="schlurfen", v=0.3, gang=0.5)      # Arme hängen: Gesicht und Hütchen tragen die Nahaufnahme
    f.bend(c.t0, (9, 0, 5), 0.5)
    f.eyes(c.S("n01") + 0.6, "zu", 0.4)
    c.pov.at(c.t0, (4.62, -6.66, 1.40), (3.1, -6.52, 1.64), 0.01, lens=28)
    c.pov.at(c.t0, (4.62, -6.64, 1.44), (3.3, -6.52, 1.66), c.t1 - c.t0)


# ================================================================ Zombies. Fucking Zombies.
@shot("09a_zombies", "neujahr", lambda T: T.S("p08") - 0.05, hq=True)
def s09a(c):
    g = held(c, D0, -90, look="cam", augen="riesig", braue="schreck", mund="schock", wind=16, arm="tragen")
    g.blink_off = True
    dackel_arm(c, z=0.18, wedeln=0, x=-0.15, kopf=-54)
    c.pov.at(c.t0, (4.50, -6.36, 1.30), (6.0, -6.24, 1.36), 0.01, lens=28)
    c.pov.at(c.t0, (4.68, -6.34, 1.32), (6.0, -6.24, 1.38), 0.3)
    c.pov.stoss(c.S("p08"), 0.02, 0.5)


@shot("09b_dackelblick", "neujahr", lambda T: T.W("p08", 1) - 0.04, hq=True)
def s09b(c):
    held(c, D0, -90, look="cam", augen="riesig", mund="schock", arm="tragen")
    dackel_arm(c, z=0.18, wedeln=0, x=-0.15, kopf=-60)
    c.pov.at(c.t0, (4.72, -6.40, 1.17), (5.62, -6.32, 1.25), 0.01, lens=32)
    c.pov.at(c.t0, (4.88, -6.38, 1.18), (5.62, -6.32, 1.26), 0.25)
    c.pov.stoss(c.W("p08", 2), 0.012, 0.4)


# ================================================================ Du rennst
@shot("10a_rennst", "neujahr", lambda T: T.S("p09") - 0.05)
def s10a(c):
    g = held(c, (3.5, -6.2), 90, look="cam", augen="riesig", braue="schreck", mund="schock", wind=62, amp=14, freq=3.0, arm="tragen")
    f = lauf(c, g, 5.0, 1.9)
    c.pov.follow = f
    dackel_arm(c, wedeln=0)
    c.wackel("dackel_kopf", 0, c.t0 - 1, c.t1 + 1, 16, 3.6)
    zombie(c, "Nachbar1", (0.6, -7.1), 88, v=2.6, gang=1.2)
    zombie(c, "Nachbar3", (0.2, -5.2), 92, v=2.7, gang=1.2, phase=1.0)
    zombie(c, "Nachbar4", (-1.4, -6.4), 90, v=2.7, gang=1.2, phase=2.0)
    c.pov.at(c.t0, (5.75, -6.75, 0.95), (3.4, -6.15, 1.12), 0.01, lens=25)
    c.pov.shake = 4.0
    wirbel(c, (2.4, -6.2, 0.9), (1.4, 1.5, 0.8), (2.6, 0.2, 0.3), seed=21)


@shot("10b_tueren", "neujahr", lambda T: T.W("p09", 2) - 0.04)
def s10b(c):
    """Zack, zack: zwei Haustüren hintereinander, in jeder steht schon einer (die dritte ist 10c)."""
    m = (c.t0 + c.t1) / 2
    for t, k, nm, dx in ((c.t0, 2, "Nachbar2", 0.55), (m, 4, "Nachbar5", -0.55)):
        x, y = N.TUER_G[k]
        tuer(c, k, t + 0.02, 0.13)
        z = figur(c, nm, (x, y - 0.75), 180, look="cam", arm="zombie", z=0.0)
        z.schwank, z.gang = 7.0, 0.8
        rockschritt(z)
        z.move(t - 0.05, t + 0.75, (x, y + 0.75, 0.0), walk=True)
        c.pov.at(t, (x + dx, y + 3.3, 1.30), (x + 0.03, y, 1.12), 0.001, lens=27)
        c.pov.at(t + 0.005, (x + dx * 0.6, y + 3.65, 1.34), (x, y, 1.14), m - c.t0)
        c.pov.stoss(t + 0.06, 0.016, 0.3)


@shot("10c_einer", "neujahr", lambda T: T.W("p09", 5) - 0.04)
def s10c(c):
    x, y = N.TUER_G[3]
    tuer(c, 3, c.t0 + 0.04, 0.2)
    z = figur(c, "Nachbar3", (x, y - 0.8), 180, look="cam", arm="zombie", z=0.0)
    z.schwank, z.gang = 7.0, 0.7
    rockschritt(z)
    z.move(c.t0 + 0.12, c.t0 + 1.5, (x, y + 0.9, 0.0), walk=True)
    z2 = figur(c, "Nachbar2", (x + 0.1, y - 1.7), 180, look="cam", arm="zombie", z=0.0)
    z2.move(c.t0 + 0.3, c.t0 + 1.9, (x + 0.35, y + 0.1, 0.0), walk=True)
    z2.gang = 0.7
    c.pov.at(c.t0, (x + 0.55, y + 3.5, 1.30), (x, y, 1.18), 0.01, lens=27)
    c.pov.at(c.t0, (x + 0.35, y + 3.9, 1.35), (x, y, 1.2), c.t1 - c.t0)
    c.pov.stoss(c.t0 + 0.1, 0.014, 0.4)


@shot("11a_horde", "neujahr", lambda T: T.S("n02") - 0.05)
def s11a(c):
    c.dunst = (ORANGE, 2.8, 4.6, 0.985)
    if os.environ.get("TITEL"):          # nur für das Titelbild: enger gestellt, Kamera nah dran, bis zur Hüfte
        c.dunst = (ORANGE, 2.0, 3.6, 0.985)
        for j, (nm, x, y) in enumerate((("Nachbar1", 4.57, -6.35), ("Nachbar2", 3.95, -6.97), ("Nachbar3", 3.89, -5.73), ("Nachbar4", 2.92, -6.72),
                                        ("Nachbar5", 2.72, -5.92))):
            zombie(c, nm, (x, y), 90, arm="zombie" if j else "zombie_eng", phase=j * 0.8)
        c.pov.at(c.t0, (6.42, -6.36, 1.25), (4.87, -6.35, 1.784), 0.01, lens=26)
        return
    for j, (nm, x, y) in enumerate((("Nachbar1", 4.0, -6.35), ("Nachbar2", 3.45, -7.35), ("Nachbar3", 3.2, -5.35), ("Nachbar4", 2.1, -6.85),
                                    ("Nachbar5", 1.8, -5.8))):
        zombie(c, nm, (x, y), 90, v=0.8, gang=0.65, phase=j * 0.8)
    c.pov.at(c.t0, (6.55, -6.5, 0.72), (3.4, -6.35, 1.30), 0.01, lens=25)
    c.pov.at(c.t0, (7.45, -6.5, 0.80), (4.2, -6.35, 1.60), c.t1 - c.t0)      # Kamera weicht zurück: Gesichter bleiben unter den Blasen
    for j in range(5):
        rauch(c, j, (1.2 - 0.5 * j, -8.0 + 0.9 * j, 0.2), 1.1, 1.35, (0.3, 0.0, 0.15))


# ================================================================ Einer kriegt dich
H0 = (10.0, -6.2)


@shot("12a_kriegt", "neujahr", lambda T: T.S("p10") - 0.05, hq=True)
def s12a(c):
    g = held(c, H0, 90, look="cam", augen="wach", mund="schock", wind=10, arm="tragen")
    dackel_arm(c, wedeln=0, x=-0.14, kopf=-30)
    z = zombie(c, "Nachbar3", (8.9, -6.70), 90, look=(10.05, -6.35, 1.5), mund="schock")
    z.move(c.t0 - 0.05, c.t0 + 0.3, (9.60, -6.56, RZ), walk=False)
    z.arm(c.t0 + 0.12, "beide", "umarmen", 0.2)
    g.eyes(c.W("p10", 1), "riesig", 0.06)
    g.brow(c.W("p10", 1), "schreck", 0.06)
    c.pov.at(c.t0, (11.5, -6.5, 1.40), (9.95, -6.2, 1.40), 0.01, lens=28)
    c.pov.at(c.t0 + 0.1, (11.3, -6.45, 1.42), (9.95, -6.2, 1.43), 0.3)
    c.pov.stoss(c.W("p10", 1), 0.03, 0.6)


def _paar(c, dx=0.52, **kw):
    """Du (Blick −X) und der alte Nachbar (Blick +X) voreinander; der Dackel wedelt daneben."""
    g = held(c, H0, -90, wind=8, amp=4, **kw)
    z = figur(c, "Nachbar3", (H0[0] - dx, H0[1]), 90, look=(H0[0], H0[1], 1.5))
    dackel_boden(c, (H0[0] - 0.75, H0[1] + 0.75), 60)
    return g, z


@shot("12b_beisst", "neujahr", lambda T: T.W("p10", 3) - 0.04, hq=True)
def s12b(c):
    g, z = _paar(c, 0.60, augen="riesig", mund="schock", arm="abwehr", look=(9.4, -6.2, 1.62))
    z.arm(c.t0, "beide", "tippen", 0.01)
    z.mund(c.t0, "schock", 0.01)
    z.bend(c.t0, (0, 0), 0.01)
    z.bend(c.t0 + 0.02, (24, 0, 6), c.t1 - c.t0)
    z.eyes(c.t0, "zu", 0.01)
    g.bend(c.t0, (-10, 0), 0.3)
    c.pov.at(c.t0, (9.76, -8.05, 1.56), (9.80, -6.2, 1.38), 0.01, lens=30)
    c.pov.at(c.t0, (9.86, -7.78, 1.58), (9.90, -6.2, 1.38), c.t1 - c.t0)


@shot("12c_drueckt", "neujahr", lambda T: T.W("p10", 6) - 0.04, hq=True)
def s12c(c):
    g, z = _paar(c, 0.42, augen="riesig", arm="steif", look="cam")
    z.arm(c.t0, "beide", "umarmen", 0.01)
    z.look(c.t0, (10.2, -8.2, 1.55), 0.01)
    z.mund(c.t0, "grinsen", 0.01)
    z.bend(c.t0, (6, 0, 0), 0.01)
    t = c.W("p10", 7)
    for f, w in ((g, (3, 0, -7)), (z, (10, 0, 7))):       # drückt und schunkelt
        f.bend(t, w, 0.14)
        f.bend(t + 0.3, (w[0], 0, -w[2]), 0.35)
    g.eyes(t, "auf", 0.08)
    c.pov.stoss(t, 0.014, 0.5)
    c.pov.at(c.t0, (9.52, -8.15, 1.30), (9.80, -6.2, 1.27), 0.01, lens=29)
    c.pov.at(c.t0, (9.56, -7.85, 1.32), (9.80, -6.2, 1.31), c.t1 - c.t0)


@shot("12d_gaehnt", "neujahr", lambda T: T.W("p10", 9) - 0.04, hq=True)
def s12d(c):
    """Er gähnt dir mitten ins Gesicht, der Gähnhauch kommt auf dich zu."""
    z = zombie(c, "Nachbar3", (8.9, -6.70), 90, arm="stehen", look="cam")
    gaehnen(c, z, c.W("p10", 10) - 0.05, 1.35)
    z.arm(c.W("p10", 10), "beide", "jubel", 0.5)         # streckt sich dabei
    c.pov.at(c.t0, (10.55, -6.62, 1.62), (8.9, -6.70, 1.42), 0.01, lens=30)
    c.pov.at(c.t0, (10.30, -6.63, 1.62), (8.9, -6.70, 1.45), c.t1 - c.t0)
    t = c.W("p10", 11) - 0.05
    for j in range(3):
        rauch(c, j, (9.24, -6.66 + 0.07 * (j - 1), 1.46), 0.015, 0.05 + 0.012 * j, (0.30, 0.34 * (j - 1) + 0.05, 0.02 + 0.10 * (j % 2)), t0=t + 0.12 * j)


# ================================================================ So überträgt sich das also
@shot("13a_auch", "neujahr", lambda T: T.S("p11") - 0.05, hq=True)
def s13a(c):
    g = held(c, H0, -90, wind=14, augen="halb", arm="schlurfen")
    gaehnen(c, g, c.W("p11", 1) - 0.12, 1.25)
    c.pov.at(c.t0, (8.86, -6.32, 1.46), (10.0, -6.2, 1.47), 0.01, lens=30)
    c.pov.at(c.t0, (9.06, -6.30, 1.47), (10.0, -6.2, 1.49), c.t1 - c.t0)


@shot("13b_scheisse", "neujahr", lambda T: T.W("p11", 4) - 0.04, fx=["punch"], hq=True)
def s13b(c):
    g = held(c, H0, -90, wind=14, augen="riesig", braue="schreck", arm="headset")
    g.blink_off = True
    c.pov.at(c.t0, (9.12, -6.28, 1.50), (10.0, -6.2, 1.45), 0.01, lens=30)
    c.pov.at(c.t0, (9.28, -6.27, 1.52), (10.0, -6.2, 1.455), 0.14)


@shot("13c_reihe", "neujahr", lambda T: T.W("p11", 5) - 0.04)
def s13c(c):
    for j, nm in enumerate(("Nachbar2", "Nachbar1", "Nachbar4")):
        f = figur(c, nm, (7.7 + 0.16 * abs(j - 1), -7.15 + 0.78 * j), -90, arm="stehen", augen="halb")
        gaehnen(c, f, c.t0 + 0.08 + 0.36 * j, 1.05)
    dackel_boden(c, (6.75, -6.05), -60)
    c.dreh("dackel_kopf", 0, [(c.t0 + 0.9, 0), (c.t0 + 1.2, -34)])
    c.pov.at(c.t0, (5.05, -6.95, 1.15), (7.7, -6.75, 1.14), 0.01, lens=26)
    c.pov.at(c.t0, (5.05, -6.05, 1.15), (7.7, -6.05, 1.14), c.t1 - c.t0)


# ================================================================ Mama
VS = (12.78, -0.34)


@shot("14a_versteck", "neujahr", lambda T: T.S("p12") - 0.05)
def s14a(c):
    g = held(c, VS, 0, z=-0.42, look=(10.0, -4.0, 1.2), augen="auf", braue="schreck", arm=("stehen", "telefon"), wind=4, amp=2)
    c.halte("Gamer", "r", "handy", rot=(0, 0, 90))
    g.look(c.t0 + 0.5, (16.0, -4.0, 1.2), 0.25)
    g.look(c.W("p12", 2), "cam", 0.2)
    c.halte("Gamer", "torso", "dackel", loc=(0.36, 0.02, 0.44), rot=(0, 0, 0))
    c.wackel("dackel_kopf", 2, c.t0 - 0.3, c.t1 + 0.3, 24, 1.2)
    c.pov.at(c.t0, (12.98, -2.62, 1.22), (12.97, -0.5, 1.16), 0.01, lens=28)
    c.pov.at(c.t0, (12.98, -2.28, 1.24), (12.97, -0.5, 1.18), c.t1 - c.t0)


@shot("14b_anruf", "neujahr", lambda T: T.W("p12", 4) - 0.04, hq=True)
def s14b(c):
    """Dein Blick aufs Handy: „Mama“ ruft es, hinter dem Handy schlurfen sie schon."""
    g = held(c, (13.0, -4.0), 0, look=(13.0, -6.0, 1.45), arm=("stehen", "handy_vor"), wind=10)
    c.skal("Gamer_kopf", [(c.t0 - 1, 0.001), (c.t1 + 1, 0.001)], "linear")       # du bist die Kamera
    c.skal("Gamer_hals", [(c.t0 - 1, 0.001), (c.t1 + 1, 0.001)], "linear")
    c.halte("Gamer", "r", "handy", bild="handy_mama_ruft.png", name="anruf",
            welt=dict(vorn="kamera", oben=(0, 0, 1), griff=(0.0, 0.004, -0.05)))
    zombie(c, "Nachbar5", (10.95, -8.6), 200, v=0.6, gang=0.7, look=None)
    zombie(c, "Nachbar1", (13.10, -7.7), 172, v=0.7, gang=0.7, look=None)
    c.pov.at(c.t0, (13.00, -3.96, 1.56), (12.87, -4.62, 1.43), 0.01, lens=28)
    c.pov.at(c.t0, (12.98, -4.02, 1.55), (12.86, -4.62, 1.44), c.t1 - c.t0)
    c.pov.shake = 2.2


@shot("15a_mama", "mama", lambda T: T.S("m01") - 0.10, fx=["anruf"], hq=True)
def s15a(c):
    f = figur(c, "Mama", (0.0, 0.0), 0, z=0.0, mund="grinsen", arm=("stehen", "hinhalten"))
    f.arm(c.t0, "l", "queen", 0.01)
    c.wackel("Mama_ellbogen_l", 1, c.t0 - 0.5, c.t1 + 0.5, 20, 2.6)
    f.bend(c.t0, (5, 0, 4), 0.01)
    f.bend(c.t0 + 0.4, (8, 0, -4), 0.7)
    c.pov.at(c.t0, (0.10, -1.20, 1.50), (0.02, 0, 1.52), 0.01, lens=26)
    c.pov.at(c.t0, (0.02, -1.02, 1.56), (0.02, 0, 1.55), c.t1 - c.t0)
    c.pov.shake = 3.0


@shot("16a_ohnein", "neujahr", lambda T: T.S("p13") - 0.05, hq=True)
def s16a(c):
    g = held(c, (13.0, -4.0), 0, look=(13.0, -4.6, 1.3), augen="riesig", braue="sorge", mund="schock", arm=("headset", "handy_schauen"), wind=12)
    c.halte("Gamer", "r", "handy", bild="handy_mama_ruft.png", welt=dict(vorn=(0.0, 1.0, 0.35), oben=(0, -0.35, 1), griff=(0.0, 0.004, -0.05)))
    g.blink_off = True
    g.look(c.W("p13", 2) - 0.05, "cam", 0.15)
    g.mund(c.W("p13", 2), "normal", 0.1)
    c.pov.at(c.t0, (12.86, -5.35, 1.40), (13.0, -4.0, 1.38), 0.01, lens=30)
    c.pov.at(c.W("p13", 2) - 0.08, (12.90, -5.02, 1.46), (13.0, -4.0, 1.40), 0.25)


# ================================================================ Die Schlimmste: eine Oma
@shot("17a_hinter", "neujahr", lambda T: T.S("p14") - 0.05, hq=True)
def s17a(c):
    c.dunst = (ORANGE, 2.0, 6.5, 0.97)
    g = held(c, (13.6, -6.2), 90, look="cam", augen="auf", braue="sorge", wind=16, arm="tragen")
    dackel_arm(c, wedeln=0)
    g.look(c.W("p14", 3) - 0.05, (14.4, -9.4, 1.5), 0.25)
    g.eyes(c.W("p14", 4), "riesig", 0.1)
    o = figur(c, "Oma", (6.4, -6.95), 90, look="cam", arm="rennen", braue="boese")
    lauf(c, o, 1.7, 1.3)
    c.halte("Oma", "r", "handtasche", welt=dict(oben=(0.25, 0, 1), vorn="kamera"))
    c.pov.at(c.t0, (14.95, -6.42, 1.36), (13.5, -6.32, 1.38), 0.01, lens=28)
    c.pov.at(c.t0, (14.85, -6.36, 1.38), (13.5, -6.36, 1.38), c.t1 - c.t0)
    for j in range(4):
        rauch(c, j, (5.0 - 0.6 * j, -8.4 + 1.2 * j, 0.2), 1.1, 1.4, (0.3, 0.1, 0.15))


@shot("17b_oma", "neujahr", lambda T: T.W("p14", 6) - 0.04)
def s17b(c):
    c.dunst = (ORANGE, 3.2, 5.0, 0.985)
    o = figur(c, "Oma", (6.0, -6.2), 90, look="cam", arm=("posen", "stehen"), braue="boese", augen="schmal")
    c.halte("Oma", "r", "handtasche", s=1.1)
    c.wackel("Oma_schulter_r", 0, c.t0 - 0.6, c.t1 + 0.6, 26, 1.3)
    c.pov.at(c.t0, (8.55, -6.55, 0.15), (6.0, -6.2, 0.98), 0.01, lens=26)
    c.pov.at(c.t0, (8.20, -6.50, 0.20), (6.0, -6.2, 1.02), c.t1 - c.t0)
    c.pov.stoss(c.W("p14", 7), 0.016, 0.5)
    for j in range(5):
        rauch(c, j, (4.4 - 0.4 * j, -8.0 + 0.95 * j, 0.2), 1.1, 1.35, (0.5, 0.1, 0.1))
    wirbel(c, (7.0, -6.6, 0.35), (0.9, 0.9, 0.3), (0.2, 1.6, 0.1), seed=25)


@shot("17c_schlurft", "neujahr", lambda T: T.W("p14", 8) - 0.04)
def s17c(c):
    o = figur(c, "Oma", (6.0, -6.2), 90, look="cam", arm=("stehen", "stehen"), braue="boese", augen="schmal", bend=(10, 0))
    c.halte("Oma", "r", "handtasche", s=1.1)

    def scharren(a, t):          # rechter Fuß scharrt wie beim Stier
        w = math.sin(2 * math.pi * 2.6 * (t - c.t0))
        a.o["huefte_r"].rotation_euler = (math.radians(14 + 16 * w), 0, 0)
        a.o["knie_r"].rotation_euler = (math.radians(26 + 12 * w), 0, 0)
    o.extra.append(scharren)
    c.pov.at(c.t0, (7.50, -6.78, 0.05), (6.0, -6.18, 0.02), 0.01, lens=50)
    c.pov.at(c.t0, (7.38, -6.74, 0.06), (6.0, -6.18, 0.04), c.t1 - c.t0)
    wirbel(c, (5.8, -6.1, 0.05), (0.25, 0.2, 0.08), (-1.4, 0.3, 0.7), seed=27, s=1.1)


@shot("17d_sprintet", "neujahr", lambda T: T.W("p14", 11) - 0.04)
def s17d(c):
    c.dunst = (ORANGE, 3.0, 8.0, 0.97)
    o = figur(c, "Oma", (6.0, -6.2), 90, look="cam", arm="rennen", braue="boese", augen="wach", mund="schock", bend=(16, 0))
    lauf(c, o, 7.0, 2.3)
    c.halte("Oma", "r", "handtasche", s=1.1, welt=dict(oben=(0.35, 0, 1), vorn="kamera"))
    fahrt(c, 90, 5.2)
    zombie(c, "Nachbar2", (8.6, -7.5), 60, arm="rudern", look=(8.4, -6.2, 1.4))
    zombie(c, "Nachbar4", (9.4, -4.9), 130, arm="rudern", look=(9.0, -6.2, 1.4), phase=1.0)
    c.pov.at(c.t0, (9.2, -6.5, 0.80), (6.0, -6.15, 1.08), 0.01, lens=26)
    c.pov.shake = 5.0
    wirbel(c, (6.6, -6.2, 0.5), (1.4, 1.2, 0.4), (4.4, 0.2, 0.4), seed=29)


# ================================================================ Sackgasse, Müllmann
MP = (20.75, 5.45)
D1 = (21.0, 2.2)


def fegt(c, m, takt=0.95):
    """Müllmann fegt: Oberkörper pendelt, der Besen geht mit."""
    m.arm(c.t0, "r", "fegen_o", 0.01)
    m.arm(c.t0, "l", "fegen_u", 0.01)
    t, k = c.t0 - 0.3, 0
    while t < c.t1 + 0.6:
        m.bend(t, (15, 17 if k % 2 else -13), takt * 0.5)
        t += takt * 0.5
        k += 1
    c.halte("Muellmann", "r", "besen", welt=dict(oben=(0.10, 0.42, 1.0), vorn=(0, -1, 0), griff=(0, 0, 0.18), t=c.t0 + 0.05))


@shot("18a_sackgasse", "neujahr", lambda T: T.S("p15") - 0.05)
def s18a(c):
    c.dunst = (ORANGE, 5.0, 11.0, 0.93)
    g = held(c, (20.42, -1.7), 180, look=(21.6, 9, 2.4), wind=48, amp=10, arm="tragen")
    g.move(c.t0 - 0.15, c.t0 + 0.45, (20.42, 0.9, 0.0), walk=True)
    g.gang = 1.9
    g.bend(c.t0 + 0.2, (-12, 0), 0.2)
    dackel_arm(c, wedeln=0)
    m = figur(c, "Muellmann", MP, 0, look=(20.8, 4.4, 0.2), z=0.0)
    fegt(c, m)
    c.pov.at(c.t0, (21.15, -3.3, 1.75), (20.95, 6.0, 1.75), 0.01, lens=26)
    c.pov.at(c.t0, (21.10, -1.9, 1.80), (21.05, 6.0, 1.85), c.t1 - c.t0)
    c.pov.stoss(c.t0 + 0.4, 0.02, 0.4)


@shot("18b_fegt", "neujahr", lambda T: T.W("p15", 1) - 0.04)
def s18b(c):
    c.dunst = (ORANGE, 5.0, 14.0, 0.85)
    m = figur(c, "Muellmann", MP, 0, look=(20.9, 4.3, 0.1), z=0.0, augen="wach")
    fegt(c, m)
    m.look(c.W("p15", 7), "cam", 0.25)
    c.pov.at(c.t0, (21.45, 2.35, 1.25), (20.95, 5.3, 1.18), 0.01, lens=29)
    c.pov.at(c.t0, (21.10, 2.60, 1.35), (20.90, 5.3, 1.28), c.t1 - c.t0)
    wirbel(c, (20.8, 4.4, 0.3), (0.5, 0.3, 0.2), (0.3, -0.1, 0.25), seed=31, n=7)


@shot("19a_junge", "neujahr", lambda T: T.S("u01") - 0.05, hq=True)
def s19a(c):
    c.dunst = (ORANGE, 5.0, 14.0, 0.85)
    m = figur(c, "Muellmann", MP, 0, look="cam", z=0.0, augen="wach", braue="skeptisch", arm=("fegen_u", "fegen_o"))
    c.halte("Muellmann", "r", "besen", welt=dict(oben=(0.06, 0.10, 1.0), vorn=(0, -1, 0), griff=(0, 0, 0.30)))
    m.bend(c.t0, (3, 0, 5), 0.01)
    c.pov.at(c.t0, (20.95, 4.02, 1.62), (20.75, 5.4, 1.60), 0.01, lens=30)
    c.pov.at(c.t0, (20.92, 4.14, 1.64), (20.75, 5.4, 1.63), c.t1 - c.t0)


@shot("19b_klar", "neujahr", lambda T: T.W("u01", 1) - 0.05, fx=["klar"])
def s19b(c):
    c.dunst = QUALM
    t = c.t0 + 0.10
    c.dunst_verlauf = [(c.t0, QUALM), (t, QUALM), (t + 0.55, KLAR), (c.t1 + 1, KLAR)]
    a = figur(c, "Nachbar1", (6.6, -6.75), 40, look=(7.3, -6.5, 1.6), mund="grinsen", arm="umarmen")
    b = figur(c, "Nachbar2", (7.05, -7.15), 220, look="cam", mund="grinsen", arm="umarmen")
    d = figur(c, "Nachbar3", (5.7, -4.9), -80, look="cam", mund="grinsen", arm=("stehen", "winken"))
    c.wackel("Nachbar3_ellbogen_r", 1, c.t0 - 0.5, c.t1 + 0.5, 22, 2.6)
    e = figur(c, "Nachbar4", (8.6, -5.6), -90, look="cam", mund="grinsen", arm="jubel")
    c.wackel("Nachbar4_torso", 1, c.t0 - 0.5, c.t1 + 0.5, 9, 2.2)
    f = figur(c, "Nachbar5", (8.4, -8.3), -95, look="cam", mund="grinsen", arm=("winken", "stehen"))
    c.wackel("Nachbar5_ellbogen_l", 1, c.t0 - 0.5, c.t1 + 0.5, 22, 2.3)
    c.pov.at(c.t0, (2.2, -6.3, 1.45), (8.6, -6.35, 2.35), 0.01, lens=25)
    c.pov.at(c.t0, (2.9, -6.3, 1.55), (8.6, -6.35, 2.5), c.t1 - c.t0)
    wirbel(c, (4.6, -6.3, 2.2), (1.2, 1.4, 1.0), (0.1, 0.2, -0.7), seed=33)


@shot("19c_ihrhund", "neujahr", lambda T: T.W("u01", 4) - 0.05, hq=True)
def s19c(c):
    c.dunst = KLAR
    g = held(c, D1, 180, look="cam", augen="wach", wind=6, amp=3, arm="tragen", z=0.0)
    dackel_arm(c, z=0.18, wedeln=22, x=-0.16)
    t = c.W("u01", 7)
    g.look(t - 0.1, (20.75, 2.9, 1.0), 0.3)
    g.eyes(t + 0.25, "riesig", 0.1)
    c.dreh("dackel_kopf", 2, [(c.t0, -52), (t - 0.1, -52), (t + 0.25, -20)])
    c.dreh("dackel_kopf", 0, [(t - 0.1, 0), (t + 0.25, -24)])
    o = figur(c, "Oma", (21.75, -0.3), 180, look="cam", arm=("posen", "stehen"), braue="boese", augen="schmal", z=0.0)
    c.halte("Oma", "r", "handtasche", s=1.1)
    c.pov.at(c.t0, (21.05, 4.05, 1.44), (21.02, 2.1, 1.38), 0.01, lens=27)
    c.pov.at(c.t0, (21.02, 3.80, 1.42), (21.02, 2.1, 1.36), c.t1 - c.t0)


@shot("20a_hundedieb", "neujahr", lambda T: T.S("o01") - 0.05, fx=["bamm"], hq=True)
def s20a(c):
    c.dunst = KLAR
    o = figur(c, "Oma", (20.95, 0.55), 180, look="cam", arm=("posen", "stehen"), braue="boese", augen="wach", z=0.0)
    t = c.WE("o01", 3) - 0.02                # Schlag am Satzende
    o.arm(c.t0 + 0.10, "r", "ausholen", 0.4)
    o.arm(t, "r", "hauen", 0.16)
    o.move(t - 0.12, t + 0.18, (20.95, 0.85, 0.0), walk=False)
    o.bend(t, (16, 12), 0.16)
    c.halte("Oma", "r", "handtasche", s=1.15, name="omatasche")
    c.skal("omatasche", [(t + 0.05, 1.0), (t + 0.06, 0.0)], "linear")
    c.halte("Oma", "welt", "handtasche", s=1.15, name="flugtasche", loc=(0, -70, -30))
    c.schieb("flugtasche", [(t + 0.05, (20.60, 1.05, 2.20)), (t + 0.19, (20.98, 1.70, 1.86))], "in")      # kurz vor der Kamera halten
    c.skal("flugtasche", [(t + 0.04, 0.0), (t + 0.05, 1.0)], "linear")
    c.dreh("flugtasche", 2, [(t, 180)])
    c.dreh("flugtasche", 0, [(t + 0.05, 34), (t + 0.19, -12)])
    c.pov.at(c.t0, (21.05, 2.12, 1.50), (20.92, 0.55, 1.46), 0.01, lens=26)
    c.pov.at(c.t0, (21.02, 2.00, 1.52), (20.92, 0.55, 1.50), t - c.t0)
    c.pov.at(t + 0.20, (21.02, 2.40, 0.55), (20.95, 1.2, 5.0), 0.34)      # Sterne, Himmel, rücklings in den Haufen
    c.pov.stoss(t + 0.19, 0.06, 0.5)


# ================================================================ Neujahr also
@shot("21a_haufen", "neujahr", lambda T: T.S("p16") - 0.05, fx=["sterne"], hq=True)
def s21a(c):
    c.dunst = KLAR
    g = held(c, (20.72, 2.95), 0, z=0.26, look=None, augen="halb", arm="steif", wind=0, amp=0)
    g.kipp(c.t0, (-84, 0), 0.01)
    g.schwank = 0.0
    c.dreh("Gamer_muetze", 1, [(c.t0, 16)])
    m = figur(c, "Muellmann", (21.75, 5.35), -40, look=(20.9, 4.4, 0.3), z=0.0)
    fegt(c, m, 0.9)
    c.pov.at(c.t0, (20.95, 2.25, 2.70), (20.86, 4.45, 0.45), 0.01, lens=28)
    c.pov.at(c.t0, (20.90, 2.55, 2.45), (20.84, 4.50, 0.48), c.t1 - c.t0)
    wirbel(c, (20.75, 4.3, 1.1), (0.6, 0.6, 0.4), (0.05, 0.0, -0.45), seed=35)


@shot("21b_zu", "neujahr", lambda T: T.W("p16", 3) - 0.05, hq=True)
def s21b(c):
    c.dunst = KLAR
    zx, zy, zz = N.ZETTEL
    g = held(c, (zx - 0.62, -0.62), 168, look=(zx - 0.75, 0.6, 1.3), wind=4, amp=3, arm="schlurfen", bend=(16, 0))
    c.dreh("Gamer_muetze", 1, [(c.t0, 12)])
    c.pov.at(c.t0, (zx - 0.10, -3.05, 1.45), (zx - 0.22, zy, zz - 0.02), 0.01, lens=30)
    c.pov.at(c.t0, (zx - 0.02, -2.15, 1.52), (zx - 0.10, zy, zz), c.t1 - c.t0)


K0 = (8.1, -1.75)


@shot("22a_schuettelst", "neujahr", lambda T: T.S("p17") - 0.05, hq=True)
def s22a(c):
    c.dunst = KLAR
    g = held(c, K0, 0, look=(8.1, -2.5, 3.4), mund="schock", augen="wach", arm=("schlurfen", "letzte"), wind=5, amp=3, bend=(-8, 0), z=0.0)
    c.halte("Gamer", "r", "dose", welt=dict(oben=(0.10, 0.12, -1.0), vorn="kamera", griff=(0.0, 0.035, -0.025)))
    t0, t1 = c.W("p17", 1), c.W("p17", 3)
    c.wackel("Gamer_schulter_r", 0, t0 - 0.1, t1 + 0.35, 11, 6.0)
    c.wackel("Gamer_ellbogen_r", 0, t0 - 0.1, t1 + 0.35, 9, 6.0)
    c.pov.at(c.t0, (7.62, -3.35, 1.42), (8.06, -1.8, 1.62), 0.01, lens=30)
    c.pov.at(c.t0, (7.70, -3.12, 1.44), (8.06, -1.8, 1.66), c.t1 - c.t0)


@shot("22b_leer", "neujahr", lambda T: T.W("p17", 4) - 0.05, hq=True)
def s22b(c):
    c.dunst = KLAR
    g = held(c, K0, 0, look="cam", augen="hundeblick", braue="sorge", mund="normal", arm=("schlurfen", "hochhalten"), wind=5, amp=3, z=0.0)
    c.halte("Gamer", "r", "dose", welt=dict(oben=(0.0, 0.0, -1.0), vorn="kamera", griff=(0.0, 0.035, 0.0)))
    c.pov.at(c.t0, (8.0, -2.95, 1.44), (8.06, -1.8, 1.50), 0.01, lens=30)
    c.pov.at(c.t0, (8.0, -2.80, 1.45), (8.06, -1.8, 1.51), c.t1 - c.t0)
    c.pov.stoss(c.t0 + 0.05, 0.01, 0.4)
    x, y, z = 7.905, -2.03, 1.575             # Öffnung der umgedrehten Dose: der letzte Tropfen
    c.skal("tropfen", [(c.t0, 0.2), (c.t0 + 0.22, 1.0)])
    c.schieb("tropfen", [(c.t0 + 0.22, (x, y, z)), (c.t0 + 0.62, (x, y, z - 0.78))], "in")


@shot("22c_untergegangen", "neujahr", lambda T: T.W("p17", 5) - 0.05)
def s22c(c):
    c.dunst = KLAR
    g = held(c, (8.1, -2.0), 0, look=(8.1, -3.4, 6.0), mund="schock", augen="zu", braue="sorge", arm="jubel", wind=10, amp=6, z=0.0, bend=(-12, 0))
    knien(g)
    c.pov.at(c.t0, (8.05, -4.1, 1.35), (8.1, -1.7, 1.15), 0.01, lens=27)
    c.pov.at(c.t0 + 0.1, (8.0, -5.2, 4.5), (8.1, -1.6, 0.9), c.t1 - c.t0 + 0.3)
    for nm, x, y, r, arm in (("Nachbar1", 6.95, -3.35, 60, "umarmen"), ("Nachbar2", 7.38, -3.12, 240, "umarmen"), ("Nachbar4", 9.35, -3.25, -20, "jubel")):
        f = figur(c, nm, (x, y), r, look="cam", mund="grinsen", arm=arm)
        c.wackel(f"{nm}_torso", 1, c.t0 - 0.5, c.t1 + 0.5, 6, 2.0)
    wirbel(c, (8.1, -3.0, 2.6), (1.5, 1.0, 1.0), (0.1, 0.0, -0.8), seed=37)


@shot("22d_high", "neujahr", lambda T: T.W("p17", 10) - 0.05, fx=["refrain"], hq=True)
def s22d(c):
    c.dunst = KLAR
    t = c.t0 + 0.12
    c.dunst_verlauf = [(c.t0, KLAR), (t, KLAR), (t + 0.7, QUALM), (c.t1 + 1, QUALM)]
    g = held(c, G0, -90, wind=30, amp=12)
    refrain_schlag(c, g, c.W("p17", 14))
    c.pov.at(c.t0, *FERN, 0.01, lens=30)
    c.pov.at(c.W("p17", 13) - 0.05, *NAH, 0.32)
    _qualmstrasse(c, wachsen=True)
