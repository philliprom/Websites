"""Einstellungen für SO HIGH · Folge 6 „Weihnachtsmarkt“ (schnelle Schnitte, etwa ein Bild je Satz, viele Gesichter nah).

Faire Hinweise auf die Pointe (Kinderpunsch): Preistafel „Kinderpunsch 3 €“ neben dem Stand, die Tasse mit Rentiergesicht,
Sahne und Streuseln, und der Kassierer filmt den Tanz schon beim Umarmen. Das Etikett am Topf zeigt zur Seitenwand; erst
in 13a dreht er den Topf: KINDERPUNSCH 0,0 %.
Kopfmitten: Gamer 1,65 (sitzend 1,29), Oma 1,58, Kassierer 1,71, Kinder 1,27.
"""
import math
import os

import numpy as np
from mathutils import Vector

import anim as AN
import set_strasse as ST
import set_zimmer as Z

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = []
V = Vector
WEG = (0.0, -80.0, -40.0)


def shot(sid, set_, start, **kw):
    def deco(fn):
        SHOTS.append(dict(id=sid, set=set_, start=start, fn=fn, **kw))
        return fn
    return deco


def heading(frm, to):
    dx, dy = to[0] - frm[0], to[1] - frm[1]
    return math.degrees(math.atan2(dx, -dy))


def richtung(rot):
    """Blickrichtung einer Figur mit Drehung rot (rot 0 schaut nach −Y)."""
    a = math.radians(rot)
    return V((math.sin(a), -math.cos(a), 0.0))


KZ = {"Gamer": 1.65, "Gamer_s": 1.29, "Gamerk_s": 1.29, "Oma": 1.58, "Kassierer": 1.71, "Kind1": 1.27, "Kind2": 1.27,
      "Kind3": 1.27, "Kind4": 1.27}


def kopf(nm, pos, z=0.0):
    return V((pos[0], pos[1], KZ[nm] + z))


# ------------------------------------------------------------------ Positionen: Zimmer
SITZ = Z.SITZ                                   # Gamer_s, rot 180 (Blick zum Schreibtisch)
ZB = Z.ZBAUM                                    # Stammfuß des Riesen aus Folge 5 (steht noch im Zimmer)
KALENDER = V((-1.05, 1.99, 1.5))
MONI0 = V((-0.36, 1.80, 1.13))                  # linker Monitor (Suche), um 12° gedreht
G_BAUM = (-0.35, -0.55)                         # Gamer im Zimmer vor dem Baum

# ------------------------------------------------------------------ Positionen: Markt
M = V((ST.M[0], ST.M[1], 0.0))                  # Mitte des Karussells
KP = (8.0, -2.62)                               # Kassierer im Punschstand (Blick −Y)
GP = (8.0, -4.12)                               # Gamer vor der Theke (rot 180)
TOPF = V((ST.TOPF[0], ST.TOPF[1], ST.THEKE_Z))
OMA_P = (6.5, -4.25)                            # Oma an der Ecke zwischen Punsch- und Lebkuchenbude
G_OMA = (6.05, -4.3)                            # Gamer bei der Umarmung
OMA_WEG = (5.55, -3.9)                          # Oma schaut beim Tanz zu
OMA_HINTEN = (10.3, -4.55)                      # Oma mit Dackel hinten am Waffelstand (10a)
D_TANZ = (6.5, -4.3)                            # Dackel tanzt (aufrecht, Blick −X)
G_TANZ = (5.95, -4.3)                           # Gamer tanzt (Blick +X)
KINDER = [(9.7, -8.85), (10.2, -8.9), (10.7, -8.9), (11.2, -8.85)]   # Kinderchor vor der Tanne
G_CHOR = (11.75, -7.95)                         # er dirigiert von der Seite
CHOR_MITTE = (10.45, -8.9)
NADEL_LOC = (0.0, -0.02, 0.05)                  # Tannennadeln im Vollbart (am Kopf des Kassierers)
KAR_RR = ST.KAR_R * 0.62                        # Radius der Autos
KAR_Z = 0.12                                    # Wurzel des Sitzenden im Auto (Hüfte ≈ 0,62: Knie über dem Rand)
SITZ_AUTO = (KAR_RR, -0.15)                     # im Drehteil bei Winkel 0 (Auto 0 fährt nach +Y)
TASSE = dict(loc=(0.0, -0.06, -0.08), rot=(180, 0, 0), s=1.8)      # Riesentasse in der Hand
HANDY_HIN = dict(loc=(0.0, -0.03, -0.09), rot=(90, 0, 0))          # mit Pose „hinhalten“: hochkant, Bildschirm zu dir


# ------------------------------------------------------------------ Helfer
def blinken(c, name, t0, t1, takt=0.3):
    """Lichterkette der Figur blinkt: Gruppe a und b abwechselnd (Skalierung 1 / 0)."""
    ka, kb = [], []
    t, k = t0 - 0.02, 0
    while t < t1 + takt:
        a = 1.0 if k % 2 == 0 else 0.0
        ka += [(t, a), (t + takt - 0.01, a)]
        kb += [(t, 1.0 - a), (t + takt - 0.01, 1.0 - a)]
        t += takt
        k += 1
    c.skal(f"{name}_a", ka, ease="linear")
    c.skal(f"{name}_b", kb, ease="linear")


def set_blinken(c, rot, gruen, takt=0.4):
    kr, kg = [], []
    t, k = c.t0 - 0.02, 0
    while t < c.t1 + takt:
        a = 1.0 if k % 2 == 0 else 0.0
        kr += [(t, a), (t + takt - 0.01, a)]
        kg += [(t, 1.0 - a), (t + takt - 0.01, 1.0 - a)]
        t += takt
        k += 1
    c.skal(rot, kr, ease="linear")
    c.skal(gruen, kg, ease="linear")


def outfit(c, nm="Gamer", muetze=True, geweih=True, lichter=True):
    c.skal(f"{nm}_muetze", [(c.t0, 1.0 if muetze else 0.0)])
    c.skal(f"{nm}_stacheln", [(c.t0, 0.0 if muetze else 1.0)])
    c.skal(f"{nm}_geweih", [(c.t0, 1.0 if geweih else 0.0)])
    c.skal(f"{nm}_lichter", [(c.t0, 1.0 if lichter else 0.0)])
    if lichter:
        blinken(c, f"{nm}_lichter", c.t0, c.t1)


def zimmer(c):
    """Der Riese aus Folge 5 steht geschmückt im Zimmer (knickt unter der Decke ab)."""
    c.skal("zimmerbaum", [(c.t0, 1.0)])
    c.skal("zimmerbaum_deko", [(c.t0, 1.0)])


def gamer_s(c, look="cam", schwank=1.5):
    zimmer(c)
    g = c.a["Gamer_s"]
    g.place((SITZ[0], SITZ[1], 0.0), 180)
    g.schwank = schwank
    g.look(c.t0, look, 0.01)
    return g


def gamer(c, pos, rot, look=None, schwank=1.0, **kw):
    """Der Gamer im Outfit (Mütze, Geweih, Lichterkette, Jeans in Tennissocken, Badelatschen)."""
    g = c.a["Gamer"]
    g.place((pos[0], pos[1], 0.0), rot)
    g.schwank = schwank
    g.look(c.t0, look, 0.01)
    outfit(c, **kw)
    return g


def figur(c, nm, pos, rot, look="cam", mund=None, augen=None, braue=None):
    f = c.a[nm]
    f.place((pos[0], pos[1], 0.0), rot)
    f.look(c.t0, look, 0.01)
    if mund:
        f.mund(c.t0, mund, 0.01)
    if augen:
        f.eyes(c.t0, augen, 0.01)
    if braue:
        f.brow(c.t0, braue, 0.01)
    return f


def singt(f, t0, t1, silbe=0.27, tief=0.55):
    n = int((t1 - t0) * AN.FPS) + 2
    t = np.arange(n) / AN.FPS
    f.say(t0, tief + (1 - tief) * np.abs(np.sin(np.pi * t / silbe)))


def zuckt(f, t0, t1, amp=4.0, takt=0.3):
    t, k = t0, 0
    while t < t1:
        f.bend(t, (0.0, amp if k % 2 == 0 else -amp), takt * 0.5)
        t += takt
        k += 1
    f.bend(t, (0.0, 0.0), 0.2)


def bekreuzigen(f, t0, seite_="r", dt=0.24):
    for k, pose in enumerate(("kreuz_stirn", "kreuz_brust", "kreuz_gegen", "kreuz_selbst")):
        f.arm(t0 + k * dt, seite_, pose, dt * 0.8)
    f.arm(t0 + 4 * dt + 0.1, seite_, "stehen", 0.35)


def refrain_schlag(c, g, t_h):
    g.eyes(t_h - 0.05, "riesig", 0.08)
    g.mund(t_h - 0.05, "grinsen", 0.1)
    c.pov.stoss(t_h, 0.012, 0.5)


# ------------------------------------------------------------------ Markt
def phi(t, schnell=False, t0=0.0, a0=0.0):
    """Drehwinkel des Karussells (Grad, gegen den Uhrzeigersinn)."""
    return a0 + (90.0 if schnell else 34.0) * (t - t0)


def im_kreis(p, a_deg):
    """Punkt p (relativ zur Karussellmitte, Drehteil bei 0°) nach Drehung um a_deg in Weltkoordinaten (z = 0)."""
    a = math.radians(a_deg)
    return V((M.x + p[0] * math.cos(a) - p[1] * math.sin(a), M.y + p[0] * math.sin(a) + p[1] * math.cos(a), 0.0))


def markt(c, dackel=False, karussell=None):
    """Lichter blinken, das Karussell dreht sich langsam (oder nach karussell(t)), der Dackel ist weg."""
    set_blinken(c, "lichter_rot", "lichter_gruen")
    f = karussell or phi
    c.dreh("karussell", 2, [(c.t0 - 0.1, f(c.t0 - 0.1)), (c.t1 + 0.2, f(c.t1 + 0.2))], ease="linear")
    if not dackel:
        c.schieb("dackel", [(c.t0, WEG)])
    c.wackel("s_topf_kelle_stiel", 2, c.t0, c.t1 + 0.3, 6.0, 0.7)


def kassierer(c, look="cam", augen="wach", braue=None, mund=None, rot=0.0, pos=KP):
    """Der Kassierer im Punschstand, noch Tannennadeln im Vollbart."""
    k = figur(c, "Kassierer", pos, rot, look=look, augen=augen, braue=braue, mund=mund)
    k.idle = 0.5
    c.halte("Kassierer", "kopf", "nadeln", loc=NADEL_LOC)
    return k


def oma(c, pos=OMA_P, rot=None, look="cam", **kw):
    o = figur(c, "Oma", pos, heading(pos, G_OMA) if rot is None else rot, look=look, **kw)
    o.idle = 0.4
    return o


def dackel(c, pos, rot, aufrecht=False):
    z = 0.1 if aufrecht else 0.0
    c.schieb("dackel", [(c.t0, (pos[0], pos[1], z))])
    c.dreh("dackel", 2, [(c.t0, rot)])
    c.dreh("dackel", 0, [(c.t0, -60.0 if aufrecht else 0.0)])
    c.wackel("dackel_schwanz", 2, c.t0, c.t1 + 0.3, 30.0, 5.0)


def fahrer(c, f, look=None, schwank=0.6):
    """Der Gamer (sitzend gebaut) eingequetscht im Feuerwehrauto des Karussells; fährt mit dem Drehteil mit."""
    g = c.a["Gamerk_s"]
    b = im_kreis(SITZ_AUTO, 0.0)
    g.place((b.x, b.y, KAR_Z), 180.0)
    g.follow = lambda t: im_kreis(SITZ_AUTO, f(t)) - V((b.x, b.y, 0.0))
    g.drehen = lambda t: f(t)
    g.schwank = schwank
    g.look(c.t0, look, 0.01)
    g.arm(c.t0, "beide", "tisch", 0.01)
    outfit(c, nm="Gamerk_s")
    return g


def mitfahren(c, f, cam, ziel, lens):
    """Kamera fährt auf dem Drehteil mit (Punkte relativ zur Karussellmitte bei 0°, (x, y, z)); Bild für Bild genau."""
    c.pov.linear = True
    k0 = int(math.floor(c.t0 * AN.FPS)) - 1
    k1 = int(math.ceil(c.t1 * AN.FPS)) + 2
    for k in range(k0, k1 + 1):
        t = k / AN.FPS
        a = f(t)
        p = im_kreis(cam[:2], a) + V((0, 0, cam[2]))
        g = im_kreis(ziel[:2], a) + V((0, 0, ziel[2]))
        c.pov.at(t - 0.0005, p, g, 0.0004, lens=lens if k == k0 else None)


def kreis_lauf(c, g, r, a0, w, t0, t1):
    """Er läuft im Kreis um das Karussell (Winkel a0 in Grad, w Grad/s gegen den Uhrzeigersinn)."""
    b = im_kreis((r, 0.0), a0)
    g.place((b.x, b.y, 0.0), a0 - 180.0)
    g.move(t0, t1, (b.x, b.y, 0.0), walk=True)          # nur für die Schritte; die Bahn kommt aus follow
    g.follow = lambda t: im_kreis((r, 0.0), a0 + w * (min(max(t, t0), t1) - t0)) - V((b.x, b.y, 0.0))
    g.drehen = lambda t: w * (min(max(t, t0), t1) - t0)


def tasse(c, nm="Gamer", seite="r", **kw):
    c.halte(nm, seite, "tasse", **dict(TASSE, **kw))


# ================================================================== ZIMMER: Tag elf
@shot("01a_refrain", "zimmer", lambda T: 0.0)
def s01a(c):
    """„Du bist so fucking high.“ – Gesicht nah im Monitorlicht, leerer Blick; auf „high“ reißt er die Augen auf."""
    g = gamer_s(c, look="cam", schwank=1.8)
    g.eyes(c.t0, "leer", 0.01)
    g.arm(c.t0, "beide", "tisch", 0.01)
    t_h = c.W("p01", 4)
    g.bend(t_h - 0.05, (-6.0, 0.0), 0.12)
    refrain_schlag(c, g, t_h)
    c.pov.shake = 0.5
    k = kopf("Gamer_s", SITZ)
    c.pov.at(c.t0, (0.1, 1.58, 1.36), k + V((0, 0, 0.02)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, (0.08, 1.45, 1.34), None, max(0.5, t_h - c.t0), lens=30)


@shot("01b_tag11", "zimmer", lambda T: T.W("p01", 5))
def s01b(c):
    """„Tag elf ohne Schlaf.“ – nah auf den Wandkalender: DEZEMBER, 1–10 durchgestrichen."""
    g = gamer_s(c, look=KALENDER, schwank=2.2)
    g.arm(c.t0, "beide", "tisch", 0.01)
    g.eyes(c.t0, "halb", 0.01)
    c.pov.shake = 0.4
    c.pov.at(c.t0, (-0.72, 1.06, 1.46), KALENDER + V((0.02, 0, -0.02)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, (-0.84, 1.3, 1.48), KALENDER + V((0.0, 0, -0.01)), max(0.8, c.t1 - c.t0), lens=30)


@shot("01c_suche", "zimmer", lambda T: T.W("p01", 9))
def s01c(c):
    """„Heute: Weihnachtsmarkt.“ – Monitor: Suche „weihnachtsmarkt in der nähe“, Treffer „vor dem Kiosk, 4 Buden“."""
    zimmer(c)
    a = math.radians(12.0)
    n = V((math.sin(a), -math.cos(a), 0.0))
    e = V((math.cos(a), math.sin(a), 0.0))
    m = MONI0 - e * 0.034                     # Mitte des linksbündigen Textblocks
    c.pov.shake = 0.2
    c.pov.at(c.t0, m + n * 0.88 + V((0, 0, 0.02)), m, 0.01, lens=32)
    c.pov.at(c.t0 + 0.05, m + n * 0.77 + V((0, 0, 0.01)), m + V((0, 0, 0.005)), max(0.8, c.t1 - c.t0), lens=32)
    c.pov.stoss(c.W("p01", 10), 0.008, 0.3)


@shot("01d_menschen", "zimmer", lambda T: T.W("p01", 11))
def s01d(c):
    """„Unter Menschen.“ – sein Gesicht: Augen riesig, Mund auf, er weicht zurück."""
    g = gamer_s(c, look="cam", schwank=0.5)
    g.arm(c.t0, "beide", "tisch", 0.01)
    g.eyes(c.t0, "halb", 0.01)
    t_m = c.W("p01", 12)
    g.eyes(t_m - 0.1, "riesig", 0.1)
    g.brow(t_m - 0.1, "schreck", 0.1)
    g.mund(t_m - 0.1, "schock", 0.1)
    g.bend(t_m - 0.1, (-10.0, 0.0), 0.35)
    c.wackel("Gamer_s_mund", 0, t_m, c.t1 + 0.3, 6.0, 9.0)
    c.pov.shake = 0.3
    k = kopf("Gamer_s", SITZ)
    c.pov.at(c.t0, (0.04, 1.5, 1.3), k + V((0, 0, -0.01)), 0.01, lens=30)
    c.pov.at(t_m - 0.1, (0.03, 1.36, 1.3), None, 0.4, lens=36)
    c.pov.stoss(t_m, 0.008, 0.3)


@shot("02a_baum", "zimmer", lambda T: T.S("p02"))
def s02a(c):
    """„Der Baum von gestern steht noch im Zimmer.“ – Totale: der geschmückte Riese knickt unter der Decke ab; er
    beäugt ihn misstrauisch."""
    zimmer(c)
    g = gamer(c, G_BAUM, 10.0, look=(ZB[0], ZB[1], 1.7), schwank=0.3)
    g.eyes(c.t0, "schmal", 0.01)
    g.brow(c.t0, "skeptisch", 0.01)
    g.arm(c.t0, "beide", "verschraenkt", 0.01)
    c.pov.shake = 0.25
    c.pov.at(c.t0, (-1.55, -1.85, 1.35), (0.3, -0.6, 1.5), 0.01, lens=17)
    c.pov.at(c.t0 + 0.05, (-1.5, -1.8, 1.38), None, max(0.5, c.t1 - c.t0))


@shot("02b_ohr", "zimmer", lambda T: T.W("p02", 8))
def s02b(c):
    """„Er klopft nicht mehr. Gutes Zeichen.“ – seitlich ans Baum gelehnt, lauscht; dann zu dir: Grinsen, Siegerfaust."""
    zimmer(c)
    rot = -20.0
    g = gamer(c, G_BAUM, rot, look=tuple(kopf("Gamer", G_BAUM) + richtung(rot) * 2.0 + V((0.9, 0, -0.3))), schwank=0.2)
    g.eyes(c.t0, "schmal", 0.01)
    g.brow(c.t0, "skeptisch", 0.01)
    g.bend(c.t0, (6.0, 14.0), 0.01)
    t_g = c.W("p02", 12)
    g.bend(t_g - 0.15, (0.0, 0.0), 0.3)
    g.look(t_g - 0.15, "cam", 0.25)
    g.eyes(t_g - 0.1, "wach", 0.12)
    g.brow(t_g - 0.1, "neutral", 0.12)
    g.mund(t_g, "grinsen", 0.12)
    g.arm(t_g, "r", "faust", 0.25)
    c.pov.shake = 0.2
    k = kopf("Gamer", G_BAUM)
    d = richtung(rot)
    c.pov.at(c.t0, k + d * 1.15 + V((0.15, 0, -0.03)), k + V((0.12, 0, -0.06)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, k + d * 1.0 + V((0.15, 0, -0.03)), None, max(0.6, c.t1 - c.t0), lens=30)
    c.pov.stoss(t_g + 0.1, 0.006, 0.25)


@shot("03a_outfit", "zimmer", lambda T: T.S("p03"))
def s03a(c):
    """„Mütze. Geweih. Lichterkette.“ – Untersicht, entschlossen; die Teile ploppen nacheinander auf."""
    zimmer(c)
    g = gamer(c, G_BAUM, -40.0, look="cam", schwank=0.3, muetze=False, geweih=False, lichter=False)
    g.brow(c.t0, "boese", 0.01)
    g.eyes(c.t0, "wach", 0.01)
    g.arm(c.t0, "beide", "posen", 0.01)
    t_m, t_g, t_l = c.W("p03", 0), c.W("p03", 1), c.W("p03", 2)

    def pop(t):
        return [(c.t0, 0.0), (t - 0.03, 0.0), (t + 0.09, 1.18), (t + 0.18, 1.0)]
    c.skal("Gamer_muetze", pop(t_m), ease="out")
    c.skal("Gamer_stacheln", [(c.t0, 1.0), (t_m - 0.03, 1.0), (t_m + 0.02, 0.0)], ease="linear")
    c.skal("Gamer_geweih", pop(t_g), ease="out")
    c.skal("Gamer_lichter", pop(t_l), ease="out")
    blinken(c, "Gamer_lichter", t_l + 0.15, c.t1)
    g.mund(t_l + 0.1, "grinsen", 0.12)
    c.pov.shake = 0.3
    k = kopf("Gamer", G_BAUM)
    d = richtung(-40.0)
    c.pov.at(c.t0, k + d * 1.25 + V((0, 0, -0.4)), k + V((0, 0, -0.14)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, k + d * 1.05 + V((0, 0, -0.35)), None, max(0.8, c.t1 - c.t0))
    for t in (t_m, t_g, t_l):
        c.pov.stoss(t + 0.05, 0.008, 0.25)


@shot("03b_hose", "zimmer", lambda T: T.W("p03", 3))
def s03b(c):
    """„Hose? Dreimal kontrolliert.“ – Kamera kippt runter auf die Jeans; er guckt dreimal nach und nickt."""
    zimmer(c)
    g = gamer(c, G_BAUM, -40.0, look="cam", schwank=0.2)
    g.arm(c.t0, "beide", "posen", 0.01)
    g.brow(c.t0, "skeptisch", 0.01)
    t_z = c.W("p03", 4)
    d = richtung(-40.0)
    b = V((G_BAUM[0], G_BAUM[1], 0.0))
    hose = b + d * 0.1 + V((0, 0, 0.6))
    g.look(c.t0 + 0.05, tuple(hose), 0.2)
    for k in range(3):
        g.bend(t_z + 0.24 * k, (12.0, 0.0), 0.1)
        g.bend(t_z + 0.12 + 0.24 * k, (2.0, 0.0), 0.1)
    g.look(t_z + 0.75, "cam", 0.2)
    g.mund(t_z + 0.75, "grinsen", 0.12)
    c.pov.shake = 0.25
    c.pov.at(c.t0, b + d * 1.2 + V((0, 0, 1.45)), b + V((0, 0, 1.45)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.12, b + d * 1.4 + V((0, 0, 1.0)), b + V((0, 0, 0.6)), 0.35, lens=26)
    c.pov.stoss(t_z + 0.05, 0.006, 0.3)


# ================================================================== MARKT
@shot("04a_markt", "markt", lambda T: T.S("p04"))
def s04a(c):
    """„Auf dem Markt …“ – von hoch hinter dem Torbogen: vier Buden, Karussell, Lichterketten; er schlurft rein."""
    markt(c, dackel=True)
    kassierer(c, look=(6.0, -5.0, 1.4))
    oma(c, OMA_WEG, rot=heading(OMA_WEG, M), look=(M.x, M.y, 1.2))
    dackel(c, (OMA_WEG[0] + 0.35, OMA_WEG[1] - 0.25), 120.0)
    for k, nm in enumerate(("Kind1", "Kind4")):
        p = ((5.75, -8.4), (6.9, -8.75))[k]
        figur(c, nm, p, heading(p, M), look=(M.x, M.y, 1.2), mund="grinsen")
    g = gamer(c, (-0.2, -5.75), 90.0, look=None, schwank=0.8)
    g.move(c.t0, c.t1 + 0.5, (2.9, -5.75, 0.0), walk=True)
    g.eyes(c.t0, "riesig", 0.01)
    c.pov.shake = 0.3
    c.pov.at(c.t0, (-2.5, -6.0, 2.3), (7.0, -6.2, 1.5), 0.01, lens=18)
    c.pov.at(c.t0 + 0.05, (-2.1, -6.0, 2.25), None, max(0.8, c.t1 - c.t0))


@shot("04b_stand", "markt", lambda T: T.W("p04", 5))
def s04b(c):
    """„… verkauft der Kassierer jetzt Punsch.“ – der Stand schräg von vorn: Schild PUNSCH, Preistafel, er
    rührt im dampfenden Topf."""
    markt(c)
    k = kassierer(c, look=(TOPF.x, TOPF.y, TOPF.z), augen="halb")
    k.bend(c.t0, (14.0, 0.0), 0.01)
    k.arm(c.t0, "l", "greifen", 0.01)
    c.wackel("Kassierer_schulter_l", 2, c.t0, c.t1 + 0.3, 14.0, 1.4)
    c.pov.shake = 0.25
    c.pov.at(c.t0, (6.35, -4.75, 1.55), (8.0, -2.85, 1.55), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, (6.5, -4.6, 1.55), None, max(0.8, c.t1 - c.t0), lens=23)


@shot("04c_nadeln", "markt", lambda T: T.W("p04", 8))
def s04c(c):
    """„In seinem Bart hängen noch Nadeln.“ – nah: Tannennadeln im Vollbart; er guckt hoch, Augen halb."""
    markt(c)
    k = kassierer(c, look="cam", augen="halb", braue="sorge")
    k.idle = 0.25
    c.pov.shake = 0.2
    kk = kopf("Kassierer", KP)
    c.pov.at(c.t0, (KP[0] + 0.06, KP[1] - 0.8, 1.58), kk + V((0, 0, -0.1)), 0.01, lens=32)
    c.pov.at(c.t0 + 0.05, (KP[0] + 0.05, KP[1] - 0.66, 1.56), kk + V((0, 0, -0.12)), max(0.6, c.t1 - c.t0), lens=36)


@shot("05a_hosenblick", "markt", lambda T: T.S("p05"))
def s05a(c):
    """„Er guckt sofort auf deine Hose.“ – aus deinen Augen: er beugt sich über die Theke, Blick runter, Augen schmal."""
    markt(c)
    k = kassierer(c, look="cam", augen="wach", braue="sorge")
    t_g = c.t0 + 0.15
    k.bend(t_g, (20.0, 0.0), 0.3)
    k.look(t_g, (GP[0], GP[1] + 0.1, 0.6), 0.25)
    k.eyes(t_g, "schmal", 0.15)
    c.pov.shake = 0.3
    kk = kopf("Kassierer", KP)
    c.pov.at(c.t0, (GP[0] + 0.02, GP[1] + 0.05, 1.64), kk + V((0, -0.12, -0.26)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, (GP[0] + 0.03, GP[1] + 0.2, 1.62), None, max(0.6, c.t1 - c.t0), lens=30)


@shot("05b_allesda", "markt", lambda T: T.W("p05", 6))
def s05b(c):
    """„Alles da.“ – flach auf die Beine: Jeans in den Tennissocken, Badelatschen auf dem Pflaster; Ruck auf „da“."""
    markt(c)
    kassierer(c, look=(GP[0], GP[1], 0.6), augen="schmal")
    g = gamer(c, GP, 180.0, look=kopf("Kassierer", KP), schwank=0.2)
    g.arm(c.t0, "beide", "posen", 0.01)
    c.pov.shake = 0.2
    c.pov.at(c.t0, (GP[0] - 0.85, GP[1] - 0.5, 0.72), (GP[0], GP[1], 0.42), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, (GP[0] - 0.72, GP[1] - 0.44, 0.68), None, max(0.5, c.t1 - c.t0), lens=30)
    c.pov.stoss(c.W("p05", 7), 0.008, 0.3)


@shot("05c_bestellen", "markt", lambda T: T.W("p05", 8))
def s05c(c):
    """„Du bestellst einen Punsch. Den größten.“ – über die Schulter des Kassierers: er reckt die Hand ganz hoch."""
    markt(c)
    kassierer(c, look=kopf("Gamer", GP), augen="wach")
    g = gamer(c, GP, 180.0, look=kopf("Kassierer", KP), schwank=0.4)
    g.arm(c.t0, "r", "zeigen", 0.2)
    t_g = c.W("p05", 12)
    g.arm(t_g - 0.1, "r", "hand_hoch", 0.2)
    g.eyes(t_g - 0.1, "riesig", 0.1)
    g.mund(t_g, "grinsen", 0.1)
    c.pov.shake = 0.25
    kg = kopf("Gamer", GP)
    c.pov.at(c.t0, (KP[0] + 0.38, KP[1] + 0.3, 1.78), kg + V((0, 0, 0.05)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, (KP[0] + 0.34, KP[1] + 0.2, 1.76), None, max(0.6, c.t1 - c.t0), lens=26)
    c.pov.stoss(t_g, 0.008, 0.3)


@shot("06k_allem", "markt", lambda T: T.S("k01"))
def s06k(c):
    """Kassierer: „Den größten? Für dich… mach ich ihn mit allem.“ – zwinkert, hebt die Riesentasse mit Sahnehaube."""
    markt(c)
    k = kassierer(c, look="cam", augen="wach")
    k.say(c.S("k01"), c.env("k01"))
    t_d, t_m = c.W("k01", 2), c.W("k01", 7)
    k.eyes(c.t0, "riesig", 0.1)
    k.eyes(t_d, "schmal", 0.15)
    k.brow(t_d, "skeptisch", 0.15)
    k.mund(t_d + 0.3, "grinsen", 0.12)
    k.arm(t_m - 0.25, "r", "hochhalten", 0.3)
    tasse(c, "Kassierer")
    c.skal("handtasse_Kassierer_r", [(c.t0, 0.0), (t_m - 0.1, 0.0), (t_m + 0.05, 1.15), (t_m + 0.15, 1.0)], ease="out")
    c.pov.shake = 0.3
    kk = kopf("Kassierer", KP)
    c.pov.at(c.t0, (KP[0] - 0.18, KP[1] - 1.25, 1.62), kk + V((0, 0, -0.04)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, (KP[0] - 0.14, KP[1] - 1.1, 1.64), kk + V((0, 0, 0.04)), max(0.8, c.t1 - c.t0), lens=28)


@shot("06a_schlucke", "markt", lambda T: T.S("p06"))
def s06a(c):
    """„Drei Schlucke. Dir wird warm.“ – von der Seite: drei große Schlucke aus der Riesentasse, dann HICKS."""
    markt(c)
    kassierer(c, look=kopf("Gamer", GP), augen="schmal", mund="grinsen")
    g = gamer(c, GP, 180.0, look=None, schwank=0.4)
    g.arm(c.t0, "r", "dose", 0.01)
    tasse(c)
    t_a = c.W("p06", 0)
    t_d = min(c.W("p06", 2) - 0.16, c.WE("p06", 1) + 0.08) + 0.05    # HICKS in der Pause nach „Schlucke.“ (wie sound.py)
    for k in range(3):
        t = t_a + 0.05 + 0.3 * k
        g.bend(t, (-14.0, 0.0), 0.12)
        g.bend(t + 0.15, (-6.0, 0.0), 0.12)
    g.eyes(c.t0, "zu", 0.01)
    g.eyes(t_d - 0.05, "riesig", 0.06)
    g.mund(t_d - 0.05, "schock", 0.06)
    g.bend(t_d - 0.05, (8.0, 0.0), 0.08)
    g.bend(t_d + 0.15, (0.0, 0.0), 0.3)
    g.eyes(t_d + 0.5, "halb", 0.3)
    g.mund(t_d + 0.5, "grinsen", 0.2)
    g.look(t_d - 0.1, "cam", 0.12)                         # HICKS: Gesicht zur Kamera
    c.pov.shake = 0.3
    k = kopf("Gamer", GP)
    c.pov.at(c.t0, (GP[0] + 0.9, GP[1] + 0.5, 1.6), k + V((-0.02, 0.06, -0.1)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, (GP[0] + 0.82, GP[1] + 0.46, 1.6), None, max(0.8, c.t1 - c.t0), lens=30)
    c.pov.stoss(t_d, 0.012, 0.35)


@shot("06b_drunk", "markt", lambda T: T.W("p06", 5))
def s06b(c):
    """„Du bist dir sicher: Du bist so fucking drunk.“ – Gesicht nah, er schwankt stark, Bild kippt; Schlag auf
    „drunk“."""
    markt(c)
    g = gamer(c, GP, 180.0, look="cam", schwank=3.2)
    g.arm(c.t0, "r", "dose", 0.01)
    tasse(c)
    g.eyes(c.t0, "halb", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    t_d = c.W("p06", 13)
    zuckt(g, c.t0 + 0.1, t_d - 0.2, amp=5.0, takt=0.55)
    refrain_schlag(c, g, t_d)
    c.pov.shake = 0.6
    c.pov.tilt(c.t0, -6.0, 0.01)
    c.pov.tilt(c.t0 + 0.05, 7.0, 0.9)
    c.pov.tilt(c.t0 + 0.95, -5.0, 0.9)
    c.pov.tilt(t_d - 0.1, 0.0, 0.2)
    k = kopf("Gamer", GP)
    c.pov.at(c.t0, (GP[0] + 0.08, GP[1] + 0.95, 1.66), k + V((0, 0, -0.02)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, (GP[0] + 0.06, GP[1] + 0.82, 1.66), None, max(0.5, t_d - c.t0), lens=32)


@shot("07a_oma", "markt", lambda T: T.S("p07"))
def s07a(c):
    """„Du umarmst die Oma. Sie bekreuzigt sich.“ – er drückt die steife Oma; hinten filmt der Kassierer schon mit."""
    markt(c, dackel=True)
    k = kassierer(c, look=(6.3, -4.3, 1.4), rot=heading(KP, (6.3, -4.3)), augen="wach", mund="grinsen")
    k.arm(c.t0, "r", "foto", 0.01)
    c.halte("Kassierer", "r", "handy")
    cam = (6.6, -5.65, 1.45)
    o = oma(c, rot=heading(OMA_P, cam), look="cam", augen="riesig", braue="schreck", mund="schock")
    dackel(c, (OMA_P[0] - 0.45, OMA_P[1] - 0.35), 30.0)
    gp = (OMA_P[0] + 0.4, OMA_P[1] - 0.02)
    g = gamer(c, (gp[0] + 0.35, gp[1] - 0.2), heading(gp, OMA_P), look=kopf("Oma", OMA_P), schwank=0.4)
    g.move(c.t0, c.t0 + 0.35, (gp[0], gp[1], 0.0), walk=True)
    g.arm(c.t0, "beide", "umarmen", 0.3)
    g.eyes(c.t0 + 0.3, "zu", 0.15)
    g.mund(c.t0 + 0.3, "grinsen", 0.1)
    g.bend(c.t0 + 0.3, (8.0, 0.0), 0.2)
    t_s = c.W("p07", 4)
    g.move(t_s - 0.1, t_s + 0.3, (gp[0] + 0.3, gp[1] - 0.15, 0.0), walk=False)
    g.arm(t_s - 0.1, "beide", "stehen", 0.3)
    g.bend(t_s - 0.1, (0.0, 0.0), 0.3)
    g.eyes(t_s, "halb", 0.15)
    bekreuzigen(o, c.W("p07", 5))
    c.pov.shake = 0.3
    c.pov.at(c.t0, cam, (6.85, -4.2, 1.4), 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, (cam[0], cam[1] + 0.12, cam[2]), None, max(0.8, c.t1 - c.t0), lens=21)


@shot("07b_tanz", "markt", lambda T: T.W("p07", 7))
def s07b(c):
    """„Du tanzt mit ihrem Dackel. Der Dackel führt.“ – Seite an Seite zur Kamera: der Dackel macht Männchen und hüpft,
    er reißt die Arme hoch und hüpft mit; dann hüpft der Dackel zur Seite und dreht sich, er macht es nach."""
    markt(c, dackel=True)
    k = kassierer(c, look=(6.3, -4.4, 0.8), rot=heading(KP, (6.3, -4.4)), augen="wach", mund="grinsen")
    k.arm(c.t0, "r", "foto", 0.01)
    c.halte("Kassierer", "r", "handy")
    oma(c, OMA_WEG, rot=heading(OMA_WEG, D_TANZ), look=(D_TANZ[0], D_TANZ[1], 0.5), augen="riesig", braue="schreck")
    t_f = c.W("p07", 12)
    d0 = (6.6, -4.45)
    z = 0.1
    c.schieb("dackel", [(c.t0, (d0[0], d0[1], z)), (t_f, (d0[0], d0[1], z)), (t_f + 0.45, (d0[0] + 0.5, d0[1], z))])
    c.huepf("dackel", c.t0, c.t1 + 0.3, 0.05, 2.3)
    c.dreh("dackel", 0, [(c.t0, -60.0)])
    c.dreh("dackel", 2, [(c.t0, 0.0), (t_f + 0.4, 0.0), (t_f + 0.9, 360.0)])
    c.wackel("dackel_schwanz", 2, c.t0, c.t1 + 0.3, 30.0, 5.0)
    g0 = (6.0, -4.35)
    g = gamer(c, g0, 0.0, look="cam", schwank=0.6)
    g.arm(c.t0, "beide", "jubel", 0.01)
    c.wackel("Gamer_schulter_r", 0, c.t0, c.t1 + 0.3, 22.0, 2.3)
    c.wackel("Gamer_schulter_l", 0, c.t0, c.t1 + 0.3, 22.0, 2.3)
    g.eyes(c.t0, "zu", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    c.huepf("Gamer_root", c.t0, c.t1 + 0.3, 0.07, 2.3)
    zuckt(g, c.t0 + 0.05, t_f - 0.1, amp=8.0, takt=0.43)
    t_n = t_f + 0.25                                      # er macht es dem Dackel nach
    g.look(t_n, (d0[0] + 0.5, d0[1], 0.5), 0.2)
    g.eyes(t_n, "riesig", 0.1)
    g.move(t_n, t_n + 0.45, (g0[0] + 0.5, g0[1], 0.0), walk=True)
    g.move(t_n + 0.45, t_n + 0.95, (g0[0] + 0.5, g0[1], 0.0), walk=False, rot=360.0)
    g.look(t_n + 1.0, "cam", 0.2)
    c.pov.shake = 0.35
    c.pov.at(c.t0, (6.3, -6.35, 1.25), (6.35, -4.4, 0.95), 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, (6.45, -6.25, 1.25), (6.55, -4.4, 0.95), max(0.8, c.t1 - c.t0), lens=20)


@shot("08a_karussell", "markt", lambda T: T.S("p08"))
def s08a(c):
    """„Du fährst Kinderkarussell. Elf Runden.“ – er eingequetscht im kleinen Feuerwehrauto, Knie über dem Rand; zwei
    Kinder starren."""
    t0 = c.S("p08")

    def f(t):
        return phi(t, True, t0, 120.0)
    markt(c, karussell=f)
    g = fahrer(c, f, look="cam", schwank=0.4)
    g.eyes(c.t0, "riesig", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    g.arm(c.W("p08", 3), "r", "jubel", 0.25)
    for k, nm in enumerate(("Kind1", "Kind4")):
        p = ((5.75, -8.4), (6.9, -8.75))[k]
        kd = figur(c, nm, p, heading(p, M), look=(M.x, M.y, 0.9), mund="schock", augen="riesig")
        if k == 1:
            kd.arm(c.t0 + 0.4, "r", "zeigen", 0.3)
    kassierer(c, look=(M.x, M.y, 1.0), rot=heading(KP, M), augen="schmal")
    c.pov.shake = 0.3
    c.pov.at(c.t0, (5.6, -9.35, 1.5), (8.0, -6.3, 1.05), 0.01, lens=18)
    c.pov.at(c.t0 + 0.05, (5.7, -9.2, 1.5), None, max(0.8, c.t1 - c.t0))


@shot("08b_runde", "markt", lambda T: T.W("p08", 5))
def s08b(c):
    """„Eine für jeden Tag ohne Schlaf.“ – die Kamera fährt mit: er steht still im Bild, der Markt wirbelt vorbei;
    ihm wird schlecht."""
    t0 = c.S("p08")

    def f(t):
        return phi(t, True, t0, 120.0)
    markt(c, karussell=f)
    g = fahrer(c, f, look="cam", schwank=1.6)
    g.eyes(c.t0, "riesig", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    t_s = c.W("p08", 9)
    g.eyes(t_s - 0.3, "leer", 0.3)
    g.mund(t_s - 0.3, "schock", 0.2)
    g.brow(t_s - 0.3, "sorge", 0.3)
    c.pov.shake = 0.4
    mitfahren(c, f, (SITZ_AUTO[0] + 0.08, SITZ_AUTO[1] + 0.95, 1.32), (SITZ_AUTO[0], SITZ_AUTO[1], 1.38), 24)


@shot("09a_chor", "markt", lambda T: T.S("p09"))
def s09a(c):
    """„Du dirigierst den Kinderchor. Laut. Falsch.“ – vier Kinder vor der Tanne singen, er dirigiert wild; bei
    „Falsch“ halten sich zwei die Ohren zu."""
    markt(c)
    t_l, t_f = c.W("p09", 4), c.W("p09", 5)
    for k, nm in enumerate(("Kind1", "Kind2", "Kind3", "Kind4")):
        p = KINDER[k]
        kd = figur(c, nm, p, 180.0, look=kopf("Gamer", G_CHOR, -0.2), mund="grinsen", augen="wach")
        kd.idle = 0.6
        singt(kd, c.t0 + 0.05 * k, t_f, silbe=0.3, tief=0.35)
        if k in (1, 3):
            kd.arm(t_f, "beide", "headset", 0.2)
            kd.brow(t_f, "boese", 0.12)
            kd.eyes(t_f, "zu", 0.12)
    c.skal("Kind2_kritzel", [(c.t0, 1.0)])
    g = gamer(c, G_CHOR, heading(G_CHOR, CHOR_MITTE), look=(CHOR_MITTE[0], CHOR_MITTE[1], 1.2), schwank=0.8)
    g.arm(c.t0, "beide", "singen", 0.15)
    c.wackel("Gamer_ellbogen_r", 0, c.t0, c.t1 + 0.3, 34.0, 2.6)
    c.wackel("Gamer_ellbogen_l", 0, c.t0, c.t1 + 0.3, 30.0, 2.1)
    g.eyes(c.t0, "zu", 0.01)
    singt(g, t_l - 0.1, c.t1 + 0.3, silbe=0.35)
    c.pov.shake = 0.3
    c.pov.at(c.t0, (9.3, -7.2, 1.5), (10.85, -8.45, 1.15), 0.01, lens=18)
    c.pov.at(c.t0 + 0.05, (9.4, -7.3, 1.48), None, max(0.8, c.t1 - c.t0))
    c.pov.stoss(t_l, 0.008, 0.25)
    c.pov.stoss(t_f, 0.01, 0.3)


@shot("09b_refrain", "markt", lambda T: T.W("p09", 6))
def s09b(c):
    """„Du bist so fucking high.“ – sein Gesicht nah, Augen zu, er schmettert; Schlag auf „high“."""
    markt(c)
    for k, nm in enumerate(("Kind1", "Kind2", "Kind3", "Kind4")):
        figur(c, nm, KINDER[k], 180.0, look=kopf("Gamer", G_CHOR, -0.2), mund="schock", augen="riesig")
    c.skal("Kind2_kritzel", [(c.t0, 1.0)])
    rot = heading(G_CHOR, CHOR_MITTE)
    g = gamer(c, G_CHOR, rot, look="cam", schwank=0.8)
    g.arm(c.t0, "beide", "singen", 0.01)
    c.wackel("Gamer_ellbogen_r", 0, c.t0, c.t1 + 0.3, 34.0, 2.6)
    g.eyes(c.t0, "zu", 0.01)
    t_h = c.W("p09", 10)
    singt(g, c.t0, t_h - 0.1, silbe=0.3)
    refrain_schlag(c, g, t_h)
    c.pov.shake = 0.4
    d = richtung(rot)
    k = kopf("Gamer", G_CHOR)
    c.pov.at(c.t0, k + d * 0.95, k + V((0, 0, -0.03)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, k + d * 0.82, None, max(0.5, t_h - c.t0), lens=32)


@shot("10a_ausgang", "markt", lambda T: T.S("p10"))
def s10a(c):
    """„Du willst nach Hause. Aber du findest den Ausgang nicht.“ – er kommt den Gang entlang, guckt links und
    rechts, bleibt ratlos stehen."""
    markt(c, dackel=True)
    oma(c, OMA_HINTEN, rot=heading(OMA_HINTEN, (6.0, -6.0)), look=kopf("Gamer", (6.0, -5.6)), augen="schmal",
        braue="skeptisch")
    dackel(c, (OMA_HINTEN[0] - 0.35, OMA_HINTEN[1] - 0.2), -120.0)
    g = gamer(c, (6.0, -8.45), 180.0, look=None, schwank=0.8)
    t_n = c.W("p10", 9)
    g.move(c.t0, t_n, (6.0, -5.35, 0.0), walk=True)
    g.eyes(c.t0, "wach", 0.01)
    g.look(c.t0 + 0.3, (4.0, -6.6, 1.5), 0.3)
    g.look(c.t0 + 1.2, (8.5, -6.3, 1.5), 0.3)
    g.look(c.W("p10", 4), (4.0, -5.0, 1.6), 0.3)
    g.look(t_n - 0.3, "cam", 0.3)
    g.eyes(t_n - 0.2, "hundeblick", 0.2)
    g.brow(t_n - 0.2, "sorge", 0.2)
    c.pov.shake = 0.3
    c.pov.at(c.t0, (5.75, -3.85, 1.62), (6.0, -7.4, 1.35), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, (5.8, -3.9, 1.62), (6.0, -5.6, 1.55), max(0.8, c.t1 - c.t0), lens=26)


@shot("10b_buden", "markt", lambda T: T.W("p10", 10))
def s10b(c):
    """„Der Markt hat vier Buden.“ – von oben: vier Buden um ein Karussell; er läuft im Kreis."""
    markt(c, dackel=True)
    kassierer(c, look=(M.x, M.y, 1.0), augen="schmal")
    oma(c, OMA_WEG, rot=heading(OMA_WEG, M), look=(M.x, M.y, 1.0))
    dackel(c, (OMA_WEG[0] + 0.35, OMA_WEG[1] - 0.25), 150.0)
    for k, nm in enumerate(("Kind1", "Kind2", "Kind3", "Kind4")):
        figur(c, nm, KINDER[k], 180.0, look=(M.x, M.y, 1.0), mund="grinsen")
    c.skal("Kind2_kritzel", [(c.t0, 1.0)])
    g = gamer(c, (0, 0), 0.0, look=None, schwank=0.6)
    kreis_lauf(c, g, 2.15, 195.0, 46.0, c.t0, c.t1 + 0.4)
    g.gang = 1.3
    c.pov.shake = 0.2
    c.pov.at(c.t0, (M.x, M.y - 1.6, 12.4), (M.x, M.y + 0.15, 0.0), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, (M.x, M.y - 1.5, 11.6), None, max(0.8, c.t1 - c.t0))
    c.pov.stoss(c.W("p10", 13), 0.01, 0.3)


@shot("11a_handy", "markt", lambda T: T.S("p11"))
def s11a(c):
    """„Da hält dir der Kassierer sein Handy hin.“ – aus deinen Augen: wieder am Punschstand; er hält dir das Handy auf
    Brusthöhe hin (darauf: du mit dem Dackel) und guckt mit großen Augen."""
    markt(c)
    k = kassierer(c, look="cam", augen="wach", mund="grinsen", rot=18.0)
    k.bend(c.t0, (12.0, 0.0), 0.01)
    k.arm(c.t0, "r", "hinhalten", 0.01)
    k.move(c.t0, c.t0 + 0.3, (KP[0], KP[1] - 0.12, 0.0), walk=False)
    c.halte("Kassierer", "r", "handy", loc=HANDY_HIN["loc"], rot=HANDY_HIN["rot"], bild="handy_tanz.png")
    c.pov.shake = 0.3
    kk = kopf("Kassierer", KP)
    c.pov.at(c.t0, (GP[0] + 0.0, GP[1] + 0.05, 1.5), kk + V((-0.03, -0.6, -0.22)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, (GP[0] + 0.0, GP[1] + 0.15, 1.5), None, max(0.6, c.t1 - c.t0), lens=26)


@shot("11b_viral", "markt", lambda T: T.W("p11", 8), fx=["viral"])
def s11b(c):
    """„Darauf: du. Mit dem Dackel. Hunderttausend Aufrufe.“ – sein Gesicht links, rechts schiebt sich das Handy ins
    Bild (Tanz-Video, Zähler rast auf 100.000)."""
    markt(c)
    kassierer(c, look=kopf("Gamer", GP), augen="wach", mund="grinsen")
    g = gamer(c, GP, 180.0, look=(GP[0] - 0.25, GP[1] + 0.6, 1.45), schwank=0.4)
    g.eyes(c.t0, "halb", 0.01)
    t_h = c.W("p11", 13)
    g.eyes(t_h - 0.1, "riesig", 0.1)
    g.mund(t_h - 0.1, "schock", 0.1)
    g.brow(t_h - 0.1, "schreck", 0.1)
    c.pov.shake = 0.25
    k = kopf("Gamer", GP)
    c.pov.at(c.t0, (GP[0] - 0.15, GP[1] + 1.35, 1.6), k + V((-0.24, 0, -0.14)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, (GP[0] - 0.15, GP[1] + 1.25, 1.6), None, max(0.8, c.t1 - c.t0), lens=29)
    c.pov.stoss(t_h, 0.01, 0.35)


@shot("12k_kinderpunsch", "markt", lambda T: T.S("k02"))
def s12k(c):
    """Kassierer: „Und Junge… das war Kinderpunsch.“ – trocken, Augen halb; bei „Kinderpunsch“ zeigt er auf den Topf."""
    markt(c)
    k = kassierer(c, look="cam", augen="halb", braue="skeptisch")
    k.say(c.S("k02"), c.env("k02"))
    k.bend(c.t0, (8.0, 0.0), 0.01)
    t_k = c.W("k02", 4)
    k.arm(t_k - 0.2, "l", "runter_zeigen", 0.25)
    k.look(t_k - 0.2, (TOPF.x, TOPF.y, TOPF.z + 0.3), 0.25)
    k.look(t_k + 0.45, "cam", 0.25)
    c.pov.shake = 0.25
    kk = kopf("Kassierer", KP)
    c.pov.at(c.t0, (KP[0] + 0.05, KP[1] - 1.15, 1.63), kk + V((0.12, 0, -0.12)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, (KP[0] + 0.08, KP[1] - 1.05, 1.62), None, max(0.8, c.t1 - c.t0), lens=27)


@shot("13a_null", "markt", lambda T: T.S("p12"))
def s13a(c):
    """„Null Prozent.“ – nah am Topf: er dreht ihn, das Etikett kommt rum: KINDERPUNSCH 0,0 %."""
    markt(c)
    k = kassierer(c, look=(TOPF.x, TOPF.y, TOPF.z + 0.2), augen="halb")
    k.arm(c.t0, "l", "greifen", 0.01)
    k.bend(c.t0, (12.0, 0.0), 0.01)
    c.dreh("s_topf", 2, [(c.t0, 90.0), (c.t0 + 0.1, 90.0), (c.t0 + 0.45, 0.0)])
    c.pov.shake = 0.2
    lab = TOPF + V((0.0, -0.215, 0.17))
    c.pov.at(c.t0, lab + V((-0.02, -0.62, 0.1)), lab, 0.01, lens=32)
    c.pov.at(c.t0 + 0.05, lab + V((-0.02, -0.55, 0.08)), None, max(0.6, c.t1 - c.t0), lens=33)
    c.pov.stoss(c.t0 + 0.45, 0.008, 0.3)


@shot("13b_sahne", "markt", lambda T: T.W("p12", 2))
def s13b(c):
    """„Mit Sahne und Streuseln.“ – er hält die Riesentasse vor sich hin; von oben: Sahnehaube, bunte Streusel,
    Rentiergesicht; dahinter sein Sahnebart."""
    markt(c)
    g = gamer(c, GP, 180.0, look=(GP[0] + 0.18, GP[1] + 0.5, 1.2), schwank=0.3)
    g.arm(c.t0, "r", "geben", 0.01)
    tasse(c, rot=(90, 0, 0))
    c.halte("Gamer", "kopf", "sahne")
    g.eyes(c.t0, "halb", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    c.pov.shake = 0.2
    ziel = V((GP[0] + 0.18, GP[1] + 0.5, 1.25))
    c.pov.at(c.t0, (GP[0] + 0.05, GP[1] + 1.1, 1.66), ziel, 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, (GP[0] + 0.06, GP[1] + 1.0, 1.64), None, max(0.6, c.t1 - c.t0), lens=30)


@shot("13c_refrain", "markt", lambda T: T.W("p12", 6))
def s13c(c):
    """„Du bist nicht drunk. Du bist so fucking high.“ – sein Gesicht mit Sahnebart: erst enttäuscht, dann der
    leere Blick; Schlag auf „high“."""
    markt(c)
    g = gamer(c, GP, 180.0, look="cam", schwank=1.2)
    c.halte("Gamer", "kopf", "sahne")
    g.eyes(c.t0, "hundeblick", 0.01)
    g.brow(c.t0, "sorge", 0.01)
    t_b, t_h = c.W("p12", 10), c.W("p12", 14)
    c.wackel("Gamer_mund", 0, c.t0 + 0.2, t_b, 6.0, 9.0)
    g.eyes(t_b, "leer", 0.2)
    g.brow(t_b, "neutral", 0.2)
    refrain_schlag(c, g, t_h)
    c.pov.shake = 0.4
    k = kopf("Gamer", GP)
    c.pov.at(c.t0, (GP[0] + 0.06, GP[1] + 0.9, 1.66), k + V((0, 0, -0.03)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, (GP[0] + 0.05, GP[1] + 0.75, 1.66), None, max(0.5, t_h - c.t0), lens=33)
