"""Einstellungen für SO HIGH · Folge 5 „Der Baum“ (schnelle Schnitte, etwa ein Bild je Satz, viele Gesichter nah).

Regel dieser Folge: Nach seinem Satz am Riesen ist der Kassierer nie mehr ganz im Bild, bis er im Zimmer aus dem Baum
schaut. Faire Hinweise: der Baum wackelt beim Warten, ist komisch schwer, die Hand winkt aus der Krone, er ruft Hilfe
und flucht an der Tür, und es klopft im Baum.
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


KZ = {"Gamer": 1.65, "Gamer_s": 1.29, "Oma": 1.58, "Kassierer": 1.71, "Kind1": 1.27, "Kind2": 1.27}


def kopf(nm, pos):
    return V((pos[0], pos[1], KZ[nm]))


# ------------------------------------------------------------------ Positionen
SITZ = Z.SITZ                                   # Gamer_s, rot 180 (Blick zum Schreibtisch)
G_RAUM = (0.0, -0.35)                           # stehend im Zimmer (Blick −Y)
ZB = Z.ZBAUM                                    # Stammfuß des Riesen im Zimmer
KAKTUS = V(Z.KAKTUS)
KALENDER = V((-1.05, 1.99, 1.5))
MONI0 = V((-0.36, 1.80, 1.13))                  # linker Monitor (Suche), um 12° gedreht
RIESE = ST.RIESE
KASSE = ST.KASSE
KASS = (8.5, -0.95)                             # Kassierer hinter dem Klapptisch (Blick −Y)
G_LOT = (8.3, -2.15)                            # Gamer vor dem Tisch (Blick +Y: rot 180)
G_RIESE = (10.7, -2.05)                         # Gamer vor dem Riesen
K_RIESE = (10.95, -1.0)                         # Kassierer am Riesen
G_BAUM = (-0.35, -0.55)                         # Gamer im Zimmer vor dem Baum
K_BAUM = (ZB[0] - 0.6, ZB[1] - 0.07)            # Kassierer schaut aus dem Baum (Blick −X)
TRAG = V((0.05, -0.2, 1.45))                    # Stammende auf seiner linken Schulter (Blick −X), relativ zur Wurzel
KIPP = 100.0                                    # Riese liegt: Spitze nach +X, leicht abwärts
FLACH = (0.72, 1.0, 1.0)                        # beim Schleifen platt gedrückt (lokal X ≈ senkrecht)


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


def zimmer(c, baum=False, deko=None):
    """Riese im Zimmer ein/aus; der Schmuck hängt an eigenem Drehpunkt (in 12a noch ungeschmückt)."""
    c.skal("zimmerbaum", [(c.t0, 1.0 if baum else 0.0)])
    c.skal("zimmerbaum_deko", [(c.t0, 1.0 if (baum if deko is None else deko) else 0.0)])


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


def strasse(c, dackel=False):
    set_blinken(c, "lichter_rot", "lichter_gruen")
    if not dackel:
        c.schieb("dackel", [(c.t0, WEG)])


def schlepp(c, x0, x1=None, t0=None, t1=None, y=-1.3, look=None, **kw):
    """Er zieht den Riesen über der linken Schulter nach −X; der Baum folgt der Schulter (gleiche Glättung)."""
    g = gamer(c, (x0, y), -90.0, look=look, **kw)
    g.arm(c.t0, "l", "sack", 0.01)
    g.bend(c.t0, (16.0, 0.0), 0.01)
    p0 = V((x0, y, 0.0)) + TRAG
    keys = [(c.t0, tuple(p0))]
    if x1 is not None:
        g.move(t0, t1, (x1, y, 0.0), walk=True)
        keys = [(c.t0, tuple(p0)), (t0, tuple(p0)), (t1, tuple(V((x1, y, 0.0)) + TRAG))]
    c.schieb("riesenbaum", keys)
    c.dreh("riesenbaum", 1, [(c.t0, KIPP)])
    c.skal("riesenbaum", [(c.t0, FLACH)])
    return g


def krone(x_g, s=4.5, y=-1.3):
    """Punkt auf der Achse des geschleppten Riesen, s Meter vom Stammende (Gamer bei x_g)."""
    p = V((x_g, y, 0.0)) + TRAG
    a = math.radians(KIPP)
    return p + V((math.sin(a), 0.0, math.cos(a))) * s


def arm_aus_krone(c, x_g, t_raus, s=4.5):
    """Kassierer-Arm kommt bei t_raus auf der Straßenseite aus der Krone (Hand oben, Richtung Kamera)."""
    k = krone(x_g, s)
    drin, draussen = k + V((0.0, -0.15, 0.05)), k + V((0.0, -0.55, 0.15))
    c.schieb("karm", [(c.t0, tuple(drin)), (t_raus, tuple(drin)), (t_raus + 0.25, tuple(draussen))], ease="out")
    c.dreh("karm", 0, [(c.t0, 30.0)])
    return draussen


def singt(f, t0, t1, silbe=0.27):
    n = int((t1 - t0) * AN.FPS) + 2
    t = np.arange(n) / AN.FPS
    f.say(t0, 0.55 + 0.45 * np.abs(np.sin(np.pi * t / silbe)))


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


def kassierer_im_baum(c, raus=None, look=None):
    """Kassierer steht im Zimmerbaum (Socke und Lametta auf dem Kopf, Netz um die Schultern); raus: ab wann er den
    Kopf aus den Zweigen schiebt (vorher 0,3 m tiefer im Baum)."""
    k = figur(c, "Kassierer", K_BAUM, -90.0, look=look or kopf("Gamer", G_BAUM), augen="halb", braue="sorge")
    if raus is not None:
        k.place((K_BAUM[0] + 0.3, K_BAUM[1], 0.0), -90.0)
        k.move(raus, raus + 0.35, (K_BAUM[0], K_BAUM[1], 0.0), walk=False)
    k.bend(c.t0, (10.0, 0.0), 0.01)
    k.idle = 0.3
    c.halte("Kassierer", "kopf", "kopfdeko", loc=(0, 0, 0), rot=(0, 0, 0))
    c.halte("Kassierer", "hals", "netzumhang", loc=(0, 0, -0.2), r=0.27, h=0.5)
    return k


# ================================================================== ZIMMER: Tag zehn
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


@shot("01b_tag10", "zimmer", lambda T: T.W("p01", 5))
def s01b(c):
    """„Tag zehn ohne Schlaf.“ – nah auf den Wandkalender: DEZEMBER, 1–9 durchgestrichen (von links, am Monitor vorbei)."""
    g = gamer_s(c, look=KALENDER, schwank=2.2)
    g.arm(c.t0, "beide", "tisch", 0.01)
    g.eyes(c.t0, "halb", 0.01)
    c.pov.shake = 0.4
    c.pov.at(c.t0, (-0.72, 1.06, 1.46), KALENDER + V((0.02, 0, -0.02)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, (-0.84, 1.3, 1.48), KALENDER + V((0.0, 0, -0.01)), max(0.8, c.t1 - c.t0), lens=30)


@shot("01c_keinbaum", "zimmer", lambda T: T.W("p01", 9))
def s01c(c):
    """„Und du hast immer noch keinen Weihnachtsbaum.“ – er schaut sich um, dann Hundeblick, Unterlippe zittert."""
    g = gamer_s(c, look="cam", schwank=0.4)
    g.arm(c.t0, "beide", "tisch", 0.01)
    g.eyes(c.t0, "wach", 0.01)
    g.look(c.t0 + 0.05, (-0.95, SITZ[1] + 0.35, 1.2), 0.25)
    g.look(c.t0 + 0.5, (0.95, SITZ[1] + 0.35, 1.2), 0.3)
    t_k = c.W("p01", 14)
    g.look(t_k - 0.2, "cam", 0.2)
    g.eyes(t_k - 0.15, "hundeblick", 0.15)
    g.brow(t_k - 0.15, "sorge", 0.15)
    c.wackel("Gamer_s_mund", 0, t_k, c.t1, 6.0, 9.0)
    c.pov.shake = 0.2
    k = kopf("Gamer_s", SITZ)
    c.pov.at(c.t0, (0.03, 1.55, 1.3), k + V((0, 0, -0.02)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, (0.02, 1.42, 1.29), None, max(0.6, c.t1 - c.t0), lens=33)


@shot("02a_kaktus", "zimmer", lambda T: T.S("p02"))
def s02a(c):
    """„Letztes Jahr: ein Kaktus mit Lametta.“ – nah: der Kaktus mit Lametta und Stern auf dem Tisch."""
    gamer_s(c, look=KAKTUS, schwank=0.8)
    z = KAKTUS + V((0, 0, 0.18))
    c.pov.shake = 0.2
    c.pov.at(c.t0, z + V((0.2, -0.5, 0.12)), z, 0.01, lens=32)
    c.pov.at(c.t0 + 0.05, z + V((0.14, -0.36, 0.08)), z + V((0, 0, -0.01)), max(0.8, c.t1 - c.t0), lens=34)


@shot("02b_suche", "zimmer", lambda T: T.W("p02", 6))
def s02b(c):
    """„Dieses Jahr: der größte Baum der Stadt.“ – Monitor: Suche „größter weihnachtsbaum der stadt“, Treffer
    „Baumverkauf am Kiosk: XXL, 8 Meter“; Schlag auf „größte“."""
    zimmer(c)
    a = math.radians(12.0)
    n = V((math.sin(a), -math.cos(a), 0.0))
    e = V((math.cos(a), math.sin(a), 0.0))
    m = MONI0 - e * 0.034                     # Mitte des linksbündigen Textblocks
    c.pov.shake = 0.2
    c.pov.at(c.t0, m + n * 0.88 + V((0, 0, 0.02)), m, 0.01, lens=32)
    c.pov.at(c.t0 + 0.05, m + n * 0.77 + V((0, 0, 0.01)), m + V((0, 0, 0.005)), max(0.8, c.t1 - c.t0), lens=32)
    c.pov.stoss(c.W("p02", 9), 0.008, 0.3)


# ------------------------------------------------------------------ Outfit (stehend im Zimmer)
@shot("03a_outfit", "zimmer", lambda T: T.S("p03"))
def s03a(c):
    """„Mütze. Geweih. Lichterkette.“ – Untersicht, entschlossen; die Teile ploppen nacheinander auf."""
    zimmer(c)
    g = gamer(c, G_RAUM, 0.0, look="cam", schwank=0.3, muetze=False, geweih=False, lichter=False)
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
    k = kopf("Gamer", G_RAUM)
    c.pov.at(c.t0, (0.12, -1.55, 1.25), k + V((0, 0, -0.14)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, (0.1, -1.3, 1.3), None, max(0.8, c.t1 - c.t0))
    for t in (t_m, t_g, t_l):
        c.pov.stoss(t + 0.05, 0.008, 0.25)


@shot("03b_hose", "zimmer", lambda T: T.W("p03", 3))
def s03b(c):
    """„Hose? Zweimal kontrolliert.“ – Kamera kippt runter auf die Jeans; er guckt zweimal nach und nickt."""
    zimmer(c)
    g = gamer(c, G_RAUM, 0.0, look="cam", schwank=0.2)
    g.arm(c.t0, "beide", "posen", 0.01)
    g.brow(c.t0, "skeptisch", 0.01)
    t_z = c.W("p03", 4)
    hose = (G_RAUM[0], G_RAUM[1] - 0.1, 0.6)
    g.look(c.t0 + 0.05, hose, 0.2)
    for k in range(2):
        g.bend(t_z + 0.3 * k, (12.0, 0.0), 0.12)
        g.bend(t_z + 0.15 + 0.3 * k, (2.0, 0.0), 0.12)
    g.look(t_z + 0.7, "cam", 0.2)
    g.mund(t_z + 0.7, "grinsen", 0.12)
    c.pov.shake = 0.25
    c.pov.at(c.t0, (0.1, -1.55, 1.45), (0.0, -0.35, 1.45), 0.01, lens=30)
    c.pov.at(c.t0 + 0.12, (0.08, -1.75, 1.0), (0.0, -0.35, 0.6), 0.35, lens=26)
    c.pov.stoss(t_z + 0.05, 0.006, 0.3)


# ================================================================== STRASSE: Baumverkauf
@shot("04a_verkauf", "strasse", lambda T: T.S("p04"))
def s04a(c):
    """„Vor dem Kiosk verkauft der Kassierer jetzt Bäume.“ – Totale: Banner, Bäume, Netzmaschine, der Riese;
    er schlurft von links zum Klapptisch."""
    strasse(c)
    k = figur(c, "Kassierer", KASS, 0.0, look=(6.0, -2.0, 1.4), augen="wach")
    k.idle = 0.5
    t_an = c.t0 + 1.5
    g = gamer(c, (6.1, -2.15), 90.0, look=kopf("Kassierer", KASS), schwank=0.6)
    g.move(c.t0, t_an, (G_LOT[0], G_LOT[1], 0.0), walk=True)
    g.move(t_an, t_an + 0.35, (G_LOT[0], G_LOT[1], 0.0), walk=False, rot=180.0)
    k.look(c.t0 + 0.6, kopf("Gamer", G_LOT), 0.3)
    c.pov.shake = 0.3
    c.pov.at(c.t0, (7.9, -7.6, 1.8), (8.6, -0.8, 2.3), 0.01, lens=17)
    c.pov.at(c.t0 + 0.05, (7.9, -7.2, 1.78), None, max(0.8, c.t1 - c.t0))


@shot("04b_hosenblick", "strasse", lambda T: T.W("p04", 8))
def s04b(c):
    """„Er guckt sofort auf deine Hose.“ – aus deinen Augen: er beugt sich über den Klapptisch, Blick runter, Augen schmal."""
    strasse(c)
    k = figur(c, "Kassierer", KASS, 0.0, look="cam", augen="wach", braue="sorge")
    t_g = c.t0 + 0.15
    k.bend(t_g, (16.0, 0.0), 0.3)
    k.look(t_g, (G_LOT[0], G_LOT[1] + 0.1, 0.6), 0.25)
    k.eyes(t_g, "schmal", 0.15)
    c.pov.shake = 0.3
    kk = kopf("Kassierer", KASS)
    c.pov.at(c.t0, (G_LOT[0] + 0.02, G_LOT[1] + 0.02, 1.66), kk + V((0, -0.1, -0.24)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, (G_LOT[0] + 0.03, G_LOT[1] + 0.16, 1.63), None, max(0.6, c.t1 - c.t0), lens=31)


@shot("04c_allesda", "strasse", lambda T: T.W("p04", 14))
def s04c(c):
    """„Alles da.“ – flach auf die Beine: Jeans in den Tennissocken, Badelatschen; Ruck auf „da“."""
    strasse(c)
    figur(c, "Kassierer", KASS, 0.0, look=(G_LOT[0], G_LOT[1], 0.6), augen="schmal")
    g = gamer(c, G_LOT, 180.0, look=kopf("Kassierer", KASS), schwank=0.2)
    g.arm(c.t0, "beide", "posen", 0.01)
    c.pov.shake = 0.2
    c.pov.at(c.t0, (G_LOT[0] - 0.85, G_LOT[1] - 0.45, 0.72), (G_LOT[0], G_LOT[1], 0.42), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, (G_LOT[0] - 0.72, G_LOT[1] - 0.4, 0.68), None, max(0.5, c.t1 - c.t0), lens=30)
    c.pov.stoss(c.W("p04", 15), 0.008, 0.3)


@shot("05a_zeigen", "strasse", lambda T: T.S("p05"))
def s05a(c):
    """„Du zeigst ganz nach oben.“ – Untersicht: er streckt den Arm zur Spitze des Riesen, Augen leuchten."""
    strasse(c)
    rot = heading(G_RIESE, RIESE)
    g = gamer(c, G_RIESE, rot, look=(RIESE[0], RIESE[1], 8.0), schwank=0.5)
    g.arm(c.t0 + 0.1, "r", "hand_hoch", 0.3)
    g.eyes(c.t0, "riesig", 0.01)
    g.mund(c.t0 + 0.2, "grinsen", 0.12)
    c.pov.shake = 0.3
    c.pov.at(c.t0, (9.35, -3.75, 0.55), (11.3, -1.5, 3.3), 0.01, lens=16)
    c.pov.at(c.t0 + 0.05, (9.45, -3.6, 0.5), (11.4, -1.45, 3.6), max(0.8, c.t1 - c.t0))


@shot("05b_riese", "strasse", lambda T: T.W("p05", 5))
def s05b(c):
    """„Auf den Riesen. Acht fucking Meter.“ – Kamera fährt am Riesen hoch bis zur Spitze; Schlag auf „Meter“."""
    strasse(c)
    t_a = c.W("p05", 8)
    c.pov.shake = 0.25
    c.pov.at(c.t0, (10.0, -5.8, 1.3), (12.2, -1.35, 1.2), 0.01, lens=18)
    c.pov.at(c.t0 + 0.05, (10.0, -5.8, 1.5), (12.2, -1.35, 7.2), max(0.5, t_a - c.t0 - 0.05), lens=18)
    c.pov.stoss(c.W("p05", 10), 0.012, 0.4)


@shot("06k_netz", "strasse", lambda T: T.S("k01"))
def s06k(c):
    """Kassierer: „Der? Moment… ich mach nur schnell das Netz drum.“ – guckt hoch, hebt das Netzbündel, dreht sich
    zum Riesen. Danach ist er nie mehr ganz im Bild."""
    strasse(c)
    rot = heading(K_RIESE, G_RIESE)
    k = figur(c, "Kassierer", K_RIESE, rot, look=kopf("Gamer", G_RIESE), augen="wach")
    k.say(c.S("k01"), c.env("k01"))
    t_der, t_mom, t_netz = c.W("k01", 0), c.W("k01", 1), c.W("k01", 7)
    k.look(t_der, (RIESE[0], RIESE[1], 7.0), 0.2)
    k.eyes(t_der, "riesig", 0.1)
    k.look(t_mom, kopf("Gamer", G_RIESE), 0.2)
    k.eyes(t_mom, "wach", 0.1)
    k.arm(t_mom, "l", "hochhalten", 0.3)             # linke Hand: das Bündel verdeckt sonst sein Gesicht
    c.halte("Kassierer", "l", "netzrolle", loc=(0.0, -0.06, -0.1), rot=(0, 0, 0))
    k.mund(t_netz, "grinsen", 0.12)
    gamer(c, G_RIESE, heading(G_RIESE, K_RIESE), look=kopf("Kassierer", K_RIESE), schwank=0.4)
    c.pov.shake = 0.3
    kk = kopf("Kassierer", K_RIESE)
    c.pov.at(c.t0, (10.22, -2.12, 1.6), kk + V((0.05, 0, -0.1)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, (10.3, -2.0, 1.6), None, max(0.8, c.t1 - c.t0), lens=32)


@shot("06a_warten", "strasse", lambda T: T.S("p06"))
def s06a(c):
    """„Du wartest. Zehn Sekunden. Viel zu lang.“ – er starrt aufs leere Handgelenk, hinter ihm wackelt der Riese."""
    strasse(c)
    g = gamer(c, G_RIESE, 200.0, look=None, schwank=0.6)
    g.arm(c.t0, "l", "handy_schauen", 0.01)
    g.look(c.t0, (G_RIESE[0] + 0.1, G_RIESE[1] - 0.3, 1.1), 0.01)
    g.eyes(c.t0, "schmal", 0.01)
    g.brow(c.t0, "boese", 0.01)
    t_v = c.W("p06", 4)
    g.look(t_v, "cam", 0.2)
    g.eyes(t_v, "halb", 0.12)
    g.bend(t_v, (-4.0, 0.0), 0.3)
    c.wackel("riesenbaum", 0, c.t0 + 0.2, c.t1 + 0.5, 1.3, 2.6)
    c.wackel("riesenbaum", 1, c.t0 + 0.6, c.t1 + 0.5, 1.0, 3.3)
    c.pov.shake = 0.3
    c.pov.at(c.t0, (9.7, -4.2, 1.5), (11.0, -1.6, 2.1), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, (9.75, -4.0, 1.5), None, max(0.8, c.t1 - c.t0))


@shot("06b_fuenfzig", "strasse", lambda T: T.W("p06", 7))
def s06b(c):
    """„Du legst fünfzig Euro hin“ – nah am Klapptisch: seine Hand knallt den Fünfziger hin."""
    strasse(c)
    g = gamer(c, G_LOT, 180.0, look=(KASSE[0], KASSE[1], 0.8), schwank=0.2)
    t_hin = c.WE("p06", 11) - 0.1
    g.arm(c.t0, "r", "geben", 0.01)
    g.bend(c.t0, (10.0, 0.0), 0.01)
    g.bend(t_hin - 0.25, (24.0, 0.0), 0.25)
    c.halte("Gamer", "r", "schein", loc=(0.0, -0.05, -0.1), rot=(0, 0, 0))
    tisch = (KASSE[0] - 0.05, KASSE[1] - 0.05, ST.KASSE_Z + 0.004)
    c.schieb("schein_tisch", [(c.t0, WEG), (t_hin, WEG), (t_hin + 0.01, tisch)], ease="linear")
    c.dreh("schein_tisch", 2, [(c.t0, 8.0)])
    c.skal("handschein_Gamer_r", [(c.t0, 1.0), (t_hin, 1.0), (t_hin + 0.01, 0.0)], ease="linear")
    g.arm(t_hin + 0.1, "r", "stehen", 0.3)
    g.bend(t_hin + 0.1, (4.0, 0.0), 0.3)
    c.pov.shake = 0.25
    c.pov.at(c.t0, (8.72, -0.98, 1.4), (8.32, -1.85, 1.1), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, (8.7, -1.04, 1.38), None, max(0.6, c.t1 - c.t0), lens=25)
    c.pov.stoss(t_hin, 0.008, 0.3)


@shot("06c_mitnehmen", "strasse", lambda T: T.W("p06", 12))
def s06c(c):
    """„und nimmst ihn einfach mit.“ – Totale: er kippt den Riesen auf die Schulter und schleift ihn davon."""
    strasse(c)
    x0, y = RIESE[0] - 0.25, RIESE[1]
    t_a, t_b = c.t0 + 0.05, c.t0 + 0.55
    g = gamer(c, (x0, y), -90.0, look=None, schwank=0.3)
    g.arm(c.t0, "l", "sack", 0.15)
    g.bend(t_a, (16.0, 0.0), 0.4)
    g.move(t_b, c.t1 + 0.6, (x0 - 3.0, y, 0.0), walk=True)
    p_b = V((x0, y, 0.0)) + TRAG
    p_e = V((x0 - 3.0, y, 0.0)) + TRAG
    c.schieb("riesenbaum", [(c.t0, (RIESE[0], RIESE[1], 0.0)), (t_a, (RIESE[0], RIESE[1], 0.0)), (t_b, tuple(p_b))],
             ease="inout")
    c.schieb("riesenbaum", [(t_b, tuple(p_b)), (c.t1 + 0.6, tuple(p_e))], ease="inout")
    c.dreh("riesenbaum", 1, [(c.t0, 0.0), (t_a, 0.0), (t_b, KIPP)], ease="in")
    c.skal("riesenbaum", [(c.t0, (1.0, 1.0, 1.0)), (t_a, (1.0, 1.0, 1.0)), (t_b, FLACH)])   # nur Tupel interpolieren
    c.pov.shake = 0.3
    c.pov.at(c.t0, (10.0, -8.6, 2.1), (11.4, -1.2, 2.5), 0.01, lens=16)
    c.pov.at(c.t0 + 0.05, (9.8, -8.4, 2.0), (11.0, -1.2, 2.2), max(0.8, c.t1 - c.t0))


# ------------------------------------------------------------------ der schwere Heimweg
@shot("07a_schwer", "strasse", lambda T: T.S("p07"))
def s07a(c):
    """„Der Baum ist komisch schwer.“ – vorn mitfahrend: er keucht, vorgebeugt, der Riese schleift hinterher."""
    strasse(c)
    x0, x1 = 6.6, 5.6
    g = schlepp(c, x0, x1, c.t0, c.t1 + 0.3, look=None, schwank=0.4)
    g.bend(c.t0, (24.0, 0.0), 0.01)
    g.eyes(c.t0, "zu", 0.01)
    g.brow(c.t0, "boese", 0.01)
    g.mund(c.t0, "schock", 0.01)
    g.gang = 0.6
    t_k = c.W("p07", 3)
    g.eyes(t_k, "schmal", 0.15)
    g.look(t_k, (x0 + 4.0, -1.3, 0.8), 0.3)
    c.pov.shake = 0.35
    c.pov.at(c.t0, (x0 - 2.5, -3.5, 1.25), (x0 + 1.3, -1.3, 1.05), 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, (x1 - 2.4, -3.45, 1.25), (x1 + 1.3, -1.3, 1.05), max(0.8, c.t1 + 0.3 - c.t0), lens=20)


@shot("07b_dose", "strasse", lambda T: T.W("p07", 5))
def s07b(c):
    """„Egal. Noch eine Dose.“ – er bleibt stehen, Dose aus der Tasche, ZISCH, Kopf in den Nacken."""
    strasse(c)
    xg = 5.4
    g = schlepp(c, xg, look="cam", schwank=0.6)
    g.eyes(c.t0, "halb", 0.01)
    g.arm(c.t0 + 0.05, "r", "dose", 0.25)
    c.halte("Gamer", "r", "dose")
    t_z = c.W("p07", 6)
    g.bend(t_z + 0.2, (-12.0, 0.0), 0.3)
    g.eyes(t_z + 0.2, "zu", 0.1)
    c.pov.shake = 0.3
    k = kopf("Gamer", (xg, -1.3))
    c.pov.at(c.t0, (xg - 1.35, -2.4, 1.6), k + V((0, 0, -0.15)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, (xg - 1.2, -2.25, 1.6), None, max(0.6, c.t1 - c.t0), lens=30)
    c.pov.stoss(t_z, 0.006, 0.25)


@shot("08a_oma", "strasse", lambda T: T.S("p08"))
def s08a(c):
    """„Die Oma bekreuzigt sich. Schon wieder.“ – aus deinen Augen beim Schleifen: die Oma vorn auf dem Gehweg."""
    strasse(c)
    c.schieb("riesenbaum", [(c.t0, WEG)])
    oma = (3.0, -1.95)
    o = figur(c, "Oma", oma, heading(oma, (4.2, -1.35)), look="cam", augen="riesig", braue="schreck")
    o.idle = 0.4
    bekreuzigen(o, c.W("p08", 2))
    t_s = c.W("p08", 4)
    o.look(t_s, (oma[0] + 0.3, oma[1] + 0.3, 3.0), 0.3)
    o.eyes(t_s, "halb", 0.15)
    zuckt(o, t_s + 0.1, c.t1 - 0.1)
    c.pov.shake = 0.45
    ko = kopf("Oma", oma)
    c.pov.at(c.t0, (4.25, -1.3, 1.62), ko + V((0, 0, -0.14)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, (3.9, -1.36, 1.6), None, c.t1 - c.t0 + 0.3, lens=30)


@shot("08b_dackel", "strasse", lambda T: T.W("p08", 6))
def s08b(c):
    """„Ihr Dackel bellt den Baum an.“ – auf Dackelhöhe: er kläfft die vorbeischleifende Krone an."""
    strasse(c, dackel=True)
    schlepp(c, 2.8, 2.2, c.t0, c.t1 + 0.4, schwank=0.4)
    d = (6.0, -2.3)
    c.schieb("dackel", [(c.t0, (d[0], d[1], 0.0))])
    c.dreh("dackel", 2, [(c.t0, 180.0)])
    c.huepf("dackel", c.t0 + 0.1, c.t1, 0.035, 3.6)
    c.wackel("dackel_kopf", 0, c.t0 + 0.1, c.t1, 14.0, 3.6)
    c.wackel("dackel_schwanz", 2, c.t0, c.t1, 30.0, 5.0)
    c.pov.shake = 0.35
    c.pov.at(c.t0, (6.8, -2.55, 0.38), (5.95, -2.1, 0.45), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, (6.74, -2.52, 0.37), None, max(0.6, c.t1 - c.t0))


@shot("09a_kind", "strasse", lambda T: T.S("p09"))
def s09a(c):
    """„Ein Kind winkt dem Baum.“ – der Kleine (Kritzel aus Folge 3) am Bordstein winkt der vorbeischleifenden Krone."""
    strasse(c)
    schlepp(c, 1.6, 1.0, c.t0, c.t1 + 0.4, y=-0.6, schwank=0.4)     # Krone weiter weg vom Bordstein
    kp = (5.6, -2.5)
    k = figur(c, "Kind2", kp, 180.0, look="cam", mund="grinsen", augen="wach")
    c.skal("Kind2_kritzel", [(c.t0, 1.0)])
    k.arm(c.t0, "r", "winken", 0.01)
    c.wackel("Kind2_hand_r", 1, c.t0, c.t1 + 0.3, 20.0, 1.8)
    c.pov.shake = 0.3
    c.pov.at(c.t0, (5.95, -1.6, 1.12), (5.6, -2.5, 0.92), 0.01, lens=26)     # die Krone zieht an ihr vorbei
    c.pov.at(c.t0 + 0.05, (5.4, -1.6, 1.12), None, c.t1 - c.t0 + 0.4)


@shot("09b_winkt", "strasse", lambda T: T.W("p09", 5))
def s09b(c):
    """„Der Baum winkt zurück.“ – nah an der Krone: eine Hand im roten Ärmel schiebt sich raus und winkt."""
    strasse(c)
    xg = 1.0
    schlepp(c, xg, schwank=0.4)
    hand = arm_aus_krone(c, xg, c.t0 + 0.1)
    c.wackel("karm", 1, c.t0 + 0.35, c.t1 + 0.5, 26.0, 2.0)
    c.pov.shake = 0.25
    c.pov.at(c.t0, hand + V((-0.45, -1.85, 0.15)), hand + V((0.0, 0.25, -0.1)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, hand + V((-0.4, -1.65, 0.12)), None, max(0.6, c.t1 - c.t0), lens=30)


@shot("09c_schlafen", "strasse", lambda T: T.W("p09", 9))
def s09c(c):
    """„Okay. Du solltest echt mal schlafen.“ – er guckt zurück zum Baum, dann zu dir: Schlafaugen, langer Blinzler."""
    strasse(c)
    xg = 1.0
    g = schlepp(c, xg, look=(xg + 4.0, -1.5, 1.0), schwank=1.2)
    g.eyes(c.t0, "wach", 0.01)
    g.brow(c.t0, "skeptisch", 0.01)
    t_d = c.W("p09", 10)
    g.look(t_d, "cam", 0.25)
    g.eyes(t_d, "halb", 0.15)
    t_s = c.W("p09", 14)
    g.eyes(t_s, "zu", 0.2)
    g.eyes(t_s + 0.45, "halb", 0.2)
    c.pov.shake = 0.3
    k = kopf("Gamer", (xg, -1.3))
    c.pov.at(c.t0, (xg - 1.05, -1.95, 1.62), k + V((0.05, 0, -0.06)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, (xg - 0.9, -1.85, 1.62), None, max(0.6, c.t1 - c.t0), lens=33)


@shot("10a_hilfe", "strasse", lambda T: T.S("k02"))
def s10a(c):
    """„Hilfe! Hilfe!“ (gedämpft aus dem Baum) – die Krone zappelt, die Hand fuchtelt."""
    strasse(c)
    xg = 1.0
    schlepp(c, xg, schwank=0.4)
    hand = arm_aus_krone(c, xg, c.t0 - 1.0)
    c.wackel("karm", 1, c.t0, c.t1 + 0.5, 34.0, 4.2)
    c.wackel("riesenbaum", 0, c.t0, c.t1 + 0.5, 1.6, 5.0)
    c.pov.shake = 0.45
    c.pov.at(c.t0, hand + V((-0.5, -1.75, 0.0)), hand + V((0.1, 0.3, -0.25)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, hand + V((-0.45, -1.6, 0.0)), None, max(0.5, c.t1 - c.t0))


@shot("10b_singen", "strasse", lambda T: T.S("p10"))
def s10b(c):
    """„Der Baum ruft Hilfe. Du singst einfach lauter.“ – vorn mitfahrend: Arm auf, Augen zu, er schmettert."""
    strasse(c)
    x0, x1 = 0.9, 0.45
    g = schlepp(c, x0, x1, c.t0, c.t1 + 0.3, look=None, schwank=0.6)
    g.bend(c.t0, (6.0, 0.0), 0.01)
    t_s = c.W("p10", 5)
    g.arm(t_s - 0.1, "r", "singen", 0.25)
    g.eyes(t_s - 0.1, "zu", 0.12)
    g.look(t_s - 0.1, (x0 - 3.0, -1.3, 3.0), 0.3)
    singt(g, t_s, c.t1 + 0.2)
    c.pov.shake = 0.35
    c.pov.at(c.t0, (x0 - 1.9, -2.05, 1.55), (x0, -1.3, 1.55), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, (x1 - 1.85, -2.0, 1.55), (x1, -1.3, 1.55), max(0.6, c.t1 - c.t0), lens=26)


@shot("10c_refrain", "strasse", lambda T: T.W("p10", 8))
def s10c(c):
    """„Du bist so fucking high.“ – Gesicht nah, er singt mit geschlossenen Augen; Schlag auf „high“."""
    strasse(c)
    xg = 0.45
    g = schlepp(c, xg, look="cam", schwank=0.8)
    g.bend(c.t0, (4.0, 0.0), 0.01)
    g.eyes(c.t0, "zu", 0.01)
    g.arm(c.t0, "r", "singen", 0.01)
    t_h = c.W("p10", 12)
    singt(g, c.t0, t_h - 0.1)
    refrain_schlag(c, g, t_h)
    c.pov.shake = 0.4
    k = kopf("Gamer", (xg, -1.3))
    c.pov.at(c.t0, (xg - 0.95, -1.75, 1.66), k + V((0, 0, -0.03)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, (xg - 0.8, -1.68, 1.66), None, max(0.5, t_h - c.t0), lens=32)


# ------------------------------------------------------------------ die Haustür
def tuerbaum(c):
    """Der Riese steckt in seiner Haustür: Stammende im Flur, die erste Etage klemmt in der Zarge."""
    c.dreh("haustuer", 2, [(c.t0, 85.0)])
    c.schieb("riesenbaum", [(c.t0, (0.0, 1.0, 1.05))])
    c.dreh("riesenbaum", 0, [(c.t0, 95.0)])
    c.dreh("riesenbaum", 1, [(c.t0, 0.0)])
    c.skal("riesenbaum", [(c.t0, (1.0, 0.8, 1.0))])


@shot("11a_tuer", "strasse", lambda T: T.S("p11"))
def s11a(c):
    """„Zu Hause passt er nicht durch die Tür. Du drückst.“ – schräg von oben: der Riese klemmt in der Haustür, die
    Zweige drücken gegen die Fassade; er stemmt sich seitlich gegen den Baum."""
    strasse(c)
    tuerbaum(c)
    gp = (-1.35, -1.9)
    g = gamer(c, gp, heading(gp, (-0.6, -1.3)), look=(-0.5, -1.0, 1.1), schwank=0.3)
    t_d = c.W("p11", 8)
    g.arm(c.t0, "beide", "schieben", 0.01)
    g.bend(c.t0, (10.0, 0.0), 0.01)
    g.bend(t_d, (28.0, 0.0), 0.2)
    g.eyes(t_d, "zu", 0.12)
    g.mund(t_d, "schock", 0.12)
    g.brow(t_d, "boese", 0.12)
    c.wackel("riesenbaum", 2, t_d, c.t1 + 0.3, 1.2, 3.0)
    c.pov.shake = 0.35
    c.pov.at(c.t0, (1.7, -4.5, 2.6), (-0.45, -1.0, 1.0), 0.01, lens=18)
    c.pov.at(c.t0 + 0.05, (1.55, -4.25, 2.5), None, max(0.8, c.t1 - c.t0))
    c.pov.stoss(t_d, 0.008, 0.3)


@shot("11b_flucht", "strasse", lambda T: T.W("p11", 10))
def s11b(c):
    """„Der Baum flucht.“ – über seine Schulter: die Zweige in der Tür zucken wild, er weicht zurück."""
    strasse(c)
    tuerbaum(c)
    gp = (-1.35, -1.9)
    g = gamer(c, gp, heading(gp, (-0.6, -1.3)), look=(-0.4, -0.9, 1.3), schwank=0.3)
    g.move(c.t0 + 0.1, c.t0 + 0.4, (gp[0] - 0.3, gp[1] - 0.25, 0.0), walk=False)
    g.eyes(c.t0, "riesig", 0.01)
    g.brow(c.t0, "skeptisch", 0.01)
    g.eyes(c.t0 + 0.6, "schmal", 0.15)
    g.bend(c.t0 + 0.45, (-6.0, 6.0), 0.3)
    c.wackel("riesenbaum", 2, c.t0, c.t1 + 0.3, 2.6, 6.0)
    c.wackel("riesenbaum", 0, c.t0 + 0.1, c.t1 + 0.3, 1.5, 7.0)
    c.pov.shake = 0.5
    c.pov.at(c.t0, (-2.65, -3.15, 1.75), (-0.5, -0.9, 1.15), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, (-2.55, -3.0, 1.73), None, max(0.5, c.t1 - c.t0))


# ================================================================== ZIMMER: der Baum ist drin
@shot("12a_decke", "zimmer", lambda T: T.S("p12"))
def s12a(c):
    """„Egal. Du biegst die Spitze unter die Decke.“ – Kamera fährt am Stamm hoch: der Riese knickt unter der Decke
    ab; er stemmt die Arme gegen den umgebogenen Teil. Noch ungeschmückt."""
    zimmer(c, baum=True, deko=False)
    gp = (0.1, -0.3)
    g = gamer(c, gp, 120.0, look=(0.2, -0.6, 2.4), schwank=0.3)
    g.arm(c.t0, "beide", "kopf_schutz", 0.01)
    g.eyes(c.t0, "wach", 0.01)
    g.brow(c.t0, "boese", 0.01)
    g.mund(c.t0, "schock", 0.01)
    t_b = c.W("p12", 2)
    g.bend(t_b, (-10.0, 0.0), 0.3)
    c.pov.shake = 0.3
    c.pov.at(c.t0, (-1.7, -1.8, 0.85), (0.6, -0.7, 1.0), 0.01, lens=16)
    c.pov.at(c.t0 + 0.05, (-1.7, -1.8, 0.9), (0.1, -0.6, 2.15), max(0.8, c.t1 - c.t0 - 0.1), lens=16)


@shot("12b_schmuecken", "zimmer", lambda T: T.W("p12", 8))
def s12b(c):
    """„Und schmückst ihn: Dosen, Socken, Lametta vom Kaktus.“ – er hängt eine Socke auf, dann Lametta."""
    zimmer(c, baum=True)
    gp = (0.1, -1.05)
    g = gamer(c, gp, 70.0, look=(ZB[0], ZB[1] - 0.2, 1.4), schwank=0.3)
    g.mund(c.t0, "grinsen", 0.01)
    t_s, t_l = c.W("p12", 12), c.W("p12", 13)
    g.arm(c.t0, "r", "hochhalten", 0.25)
    c.halte("Gamer", "r", "socke5", loc=(0.0, -0.04, -0.06), rot=(0, 0, 0))
    c.skal("handsocke5_Gamer_r", [(c.t0, 1.0), (t_l - 0.05, 1.0), (t_l, 0.0)], ease="linear")
    c.halte("Gamer", "l", "lametta", loc=(0.0, -0.04, -0.06), rot=(0, 0, 0))
    c.skal("handlametta_Gamer_l", [(c.t0, 0.0), (t_l - 0.05, 0.0), (t_l, 1.0)], ease="linear")
    g.arm(t_l - 0.1, "r", "stehen", 0.3)
    g.arm(t_l - 0.1, "l", "hochhalten", 0.3)
    c.pov.shake = 0.25
    c.pov.at(c.t0, (-1.05, -1.85, 1.5), (0.55, -0.85, 1.4), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, (-0.95, -1.75, 1.5), None, max(0.8, c.t1 - c.t0), lens=26)


@shot("13a_perfekt", "zimmer", lambda T: T.S("p13"))
def s13a(c):
    """„Perfekt.“ – Totale: er steht stolz vor dem geschmückten Riesen, Hände in den Hüften."""
    zimmer(c, baum=True)
    g = gamer(c, G_BAUM, -40.0, look="cam", schwank=0.3)
    g.arm(c.t0, "beide", "posen", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    g.eyes(c.t0, "wach", 0.01)
    c.pov.shake = 0.25
    c.pov.at(c.t0, (-1.55, -1.85, 1.35), (0.3, -0.6, 1.5), 0.01, lens=17)
    c.pov.at(c.t0 + 0.05, (-1.5, -1.8, 1.38), None, max(0.5, c.t1 - c.t0))


@shot("13b_klopf", "zimmer", lambda T: T.W("p13", 1))
def s13b(c):
    """„Dann klopft es. Nicht an der Tür. Im Baum.“ – er guckt zur Tür, dann langsam zum Baum; Kamera schiebt sich
    an die Zweige, die bei jedem Klopfen zucken."""
    zimmer(c, baum=True)
    g = gamer(c, G_BAUM, 60.0, look=(Z.TUER[0], Z.TUER[1], 1.4), schwank=0.2)
    g.eyes(c.t0, "wach", 0.01)
    t_n, t_i = c.W("p13", 4), c.W("p13", 8)
    g.look(t_n, (ZB[0], ZB[1], 1.6), 0.5)
    g.eyes(t_n, "riesig", 0.2)
    g.brow(t_n, "schreck", 0.2)
    for t in (c.W("p13", 2) - 0.02, c.W("p13", 2) + 0.26, c.WE("p13", 8) + 0.03, c.WE("p13", 8) + 0.31):   # = Klopfen im Ton
        for nm in ("zimmerbaum", "zimmerbaum_deko"):
            c.wackel(nm, 0, t, t + 0.22, 1.2, 9.0)
    c.pov.shake = 0.2
    k = kopf("Gamer", G_BAUM)
    c.pov.at(c.t0, (-1.15, -1.3, 1.62), k + V((0.1, 0, -0.05)), 0.01, lens=28)
    c.pov.at(t_i - 0.25, (-0.2, -0.95, 1.6), (ZB[0], ZB[1], 1.55), 0.6, lens=30)


# ================================================================== die Wendung
@shot("14a_kassierer", "zimmer", lambda T: T.S("k03"))
def s14a(c):
    """Kassierer: „Junge… ich wollte nur das Netz drummachen.“ – sein Kopf schiebt sich aus den Zweigen: Socke auf
    dem Kopf, Lametta im Haar, ins Netz gewickelt. Müde."""
    zimmer(c, baum=True)
    k = kassierer_im_baum(c, raus=c.t0 + 0.05)
    k.say(c.S("k03"), c.env("k03"))
    k.eyes(c.W("k03", 5), "schmal", 0.15)
    gamer(c, G_BAUM, heading(G_BAUM, K_BAUM), look=kopf("Kassierer", K_BAUM), schwank=0.2)
    c.pov.shake = 0.2
    kk = kopf("Kassierer", K_BAUM)
    c.pov.at(c.t0, (-0.45, -1.05, 1.68), kk + V((0.0, 0, -0.04)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, (-0.38, -1.0, 1.68), None, max(0.8, c.t1 - c.t0), lens=33)


@shot("14b_weg", "zimmer", lambda T: T.S("p14"))
def s14b(c):
    """„Er hing den ganzen Weg in deinem Baum.“ – zwei im Bild: er erstarrt (Augen riesig), Lichterkette blinkt."""
    zimmer(c, baum=True)
    kassierer_im_baum(c)
    g = gamer(c, G_BAUM, heading(G_BAUM, K_BAUM), look=kopf("Kassierer", K_BAUM), schwank=0.1)
    g.blink_off = True
    g.eyes(c.t0, "riesig", 0.01)
    g.mund(c.t0, "schock", 0.01)
    g.brow(c.t0, "schreck", 0.01)
    c.pov.shake = 0.2
    c.pov.at(c.t0, (-0.75, -2.1, 1.55), (0.05, -0.68, 1.62), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, (-0.7, -2.0, 1.56), None, max(0.8, c.t1 - c.t0))


@shot("14c_fuenf", "zimmer", lambda T: T.W("p14", 8))
def s14c(c):
    """„Und will noch fünf Euro. Fürs Netz.“ – er streckt aus dem Baum die Hand hin, Handfläche nach oben."""
    zimmer(c, baum=True)
    k = kassierer_im_baum(c)
    k.arm(c.t0 + 0.1, "r", "geben", 0.3)
    k.eyes(c.t0, "halb", 0.01)
    k.brow(c.t0, "neutral", 0.01)
    gamer(c, G_BAUM, heading(G_BAUM, K_BAUM), look=kopf("Kassierer", K_BAUM), schwank=0.1)
    c.pov.shake = 0.2
    kk = kopf("Kassierer", K_BAUM)
    c.pov.at(c.t0, (-0.55, -1.1, 1.5), (0.14, -0.7, 1.38), 0.01, lens=24)     # Gesicht (3/4) und hingehaltene Hand
    c.pov.at(c.t0 + 0.05, (-0.5, -1.06, 1.5), None, max(0.6, c.t1 - c.t0), lens=24)
    c.pov.stoss(c.W("p14", 11), 0.008, 0.3)


@shot("14d_refrain", "zimmer", lambda T: T.W("p14", 15))
def s14d(c):
    """„Du bist so fucking high.“ – sein Gesicht nah, Lichterkette blinkt; Schlag auf „high“."""
    zimmer(c, baum=True)
    kassierer_im_baum(c)
    g = gamer(c, G_BAUM, heading(G_BAUM, K_BAUM) - 35.0, look="cam", schwank=0.6)
    g.eyes(c.t0, "leer", 0.01)
    t_h = c.W("p14", 19)
    refrain_schlag(c, g, t_h)
    c.pov.shake = 0.4
    k = kopf("Gamer", G_BAUM)
    c.pov.at(c.t0, (-1.05, -1.3, 1.68), k + V((0, 0, -0.02)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, (-0.95, -1.2, 1.67), None, max(0.5, t_h - c.t0), lens=32)
