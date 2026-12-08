"""Einstellungen für SO HIGH · Folge 4 „Heiligabend“ (schnelle Schnitte, etwa ein Bild je Satz, viele Gesichter nah).

Regel dieser Folge: Das echte Datum ist nie lesbar im Bild, bis Mama es sagt (Wandkalender steht auf NOVEMBER, Handy
bleibt in der Tasche). Faire Hinweise im Bild: Tag NEUN, Schulkinder, Adventskalender im Kiosk, Türchen 1–8 offen,
Adventskranz mit ZWEI brennenden Kerzen, Mama im Bademantel, kein Baum. Erst ganz am Ende: Handy mit 27. Dezember.
Kopfmitten: Gamer 1,65 (sitzend 1,29), Oma 1,58, Müllmann 1,76, Kassierer 1,71, Kinder 1,27, Typ 1,64,
Joggerin 1,64, Mama 1,64.
"""
import math
import os

import numpy as np
from mathutils import Vector

import anim as AN
import set_eltern as E
import set_kiosk as K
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


def vorn(pos, rot, d, z):
    """Punkt d Meter vor einer Figur (Blickrichtung rot) in Höhe z."""
    a = math.radians(rot)
    return V((pos[0] + d * math.sin(a), pos[1] - d * math.cos(a), z))


def rechts(rot):
    """Richtung zur rechten Hand einer Figur mit Drehung rot (Blick (sin, −cos))."""
    a = math.radians(rot)
    return V((-math.cos(a), -math.sin(a), 0.0))


KZ = {"Gamer": 1.65, "Gamer_s": 1.29, "Oma": 1.58, "Muellmann": 1.76, "Kassierer": 1.71, "Kind1": 1.27,
      "Kind2": 1.27, "Typ": 1.64, "Joggerin": 1.64, "Mama": 1.64}


def kopf(nm, pos):
    return V((pos[0], pos[1], KZ[nm]))


# ------------------------------------------------------------------ Positionen
SITZ = Z.SITZ                                   # Gamer_s, rot 180 (Blick zum Schreibtisch)
G_RAUM = (0.0, -0.35)                           # stehend im Zimmer (Blick −Y)
BETT = (-1.5, 0.12, 0.64)                       # Wurzel des liegenden Gamers (Füße), Kopf nach −Y auf dem Kissen
KOPF_BETT = V((BETT[0], BETT[1] - 1.65, BETT[2] + 0.02))
TUETE_BETT = (-1.08, -1.72, 0.67)               # Kiosk-Tüte neben seinem Kopf auf dem Bett (Elch guckt raus)
G_TUER = (0.0, -0.15)                           # in seiner Haustür (Straße)
G_STR = (0.9, -1.5)                             # auf dem Gehweg vor seinem Haus
KIND_K = (8.25, -1.6)                           # Kind mit Adventskalender vor dem Kiosk
G_KIND = (8.75, -1.15)                          # er steht beim Kind
G_THEKE = (0.3, 0.52)                           # Kiosk: vor der Theke (Blick +Y: rot 180)
KASS = K.KASSIERER
MAMA = E.MAMA                                   # in der Tür (Blick −Y)
G_ELT = E.G_TUER                                # vor der Tür der Eltern (Blick +Y: rot 180)
G_KL = (0.62, -0.62)                            # an der Klingel (rechte Hand)
G_HUG, MAMA_HUG = (0.0, 0.2), (0.0, 0.6)        # Umarmung in der Tür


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
    """Lichterkette im Set (Gruppen …_rot / …_gruen) blinkt abwechselnd."""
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
    """Weihnachts-Outfit: Mütze (Haarstacheln weg, sonst stechen sie durch), Geweih, blinkende Lichterkette."""
    c.skal(f"{nm}_muetze", [(c.t0, 1.0 if muetze else 0.0)])
    c.skal(f"{nm}_stacheln", [(c.t0, 0.0 if muetze else 1.0)])
    c.skal(f"{nm}_geweih", [(c.t0, 1.0 if geweih else 0.0)])
    c.skal(f"{nm}_lichter", [(c.t0, 1.0 if lichter else 0.0)])
    if lichter:
        blinken(c, f"{nm}_lichter", c.t0, c.t1)


def gamer_s(c, look="cam", schwank=1.5):
    """Tag neun am Schreibtisch (noch ohne Outfit)."""
    g = c.a["Gamer_s"]
    g.place((SITZ[0], SITZ[1], 0.0), 180)
    g.schwank = schwank
    g.look(c.t0, look, 0.01)
    return g


def gamer(c, pos, rot, look=None, schwank=1.0, **kw):
    """Der Gamer im Weihnachts-Outfit (Mütze, Geweih, Lichterkette, Jeans in Tennissocken, Badelatschen)."""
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


def strasse(c):
    """Straße: Lichterkette am Haus blinkt, Kalender und Schokostück des Kindes liegen weg."""
    set_blinken(c, "lichter_rot", "lichter_gruen")
    c.schieb("dackel", [(c.t0, WEG)])
    c.schieb("kalkind", [(c.t0, WEG)])
    c.schieb("schokokind", [(c.t0, WEG)])


def kiosk(c):
    set_blinken(c, "klichter_rot", "klichter_gruen")


def kind2(c, pos, rot, **kw):
    f = figur(c, "Kind2", pos, rot, **kw)
    c.skal("Kind2_kritzel", [(c.t0, 1.0)])   # der Kleine aus Folge 3 (Autogramm-Kritzel im Gesicht)
    return f


def singt(f, t0, t1, silbe=0.27):
    """Mund auf und zu im Takt (Ständchen; eigene Tonspur kommt im Schnitt)."""
    n = int((t1 - t0) * AN.FPS) + 2
    t = np.arange(n) / AN.FPS
    f.say(t0, 0.55 + 0.45 * np.abs(np.sin(np.pi * t / silbe)))


def elch_singt(c, name, t0, t1):
    """Plüsch-Elch singt: Kopf wippt, Maul auf und zu, Nase blinkt."""
    c.wackel(f"{name}_kopf", 1, t0, t1, 14.0, 2.2)
    km, kn = [(c.t0, (1.0, 1.0, 1.0))], [(c.t0, 1.0)]
    t, k = t0, 0
    while t < t1:
        km += [(t, (1.0, 1.0, 1.0)), (t + 0.09, (1.25, 1.0, 2.6)), (t + 0.2, (1.0, 1.0, 1.0))]
        kn += [(t, 1.0 if k % 2 == 0 else 0.55), (t + 0.2, 1.0 if k % 2 == 0 else 0.55)]
        t += 0.24
        k += 1
    c.skal(f"{name}_maul", km, ease="linear")
    c.skal(f"{name}_nase", kn, ease="linear")


def papa(c, look=(3.4, 5.0, 0.9)):
    """Papa liegt auf dem Sofa: sitzend gebaut, Rücken an der Armlehne, Beine lang auf der Sitzfläche."""
    p = c.a["Papa"]
    p.place((E.PAPA[0], E.PAPA[1], 0.0), 90)
    p.bend(c.t0, (-30.0, 0.0), 0.01)
    p.look(c.t0, look, 0.01)
    p.arm(c.t0, "beide", "bauch", 0.01)
    p.idle = 0.5

    def beine(self, t):
        for s_ in ("l", "r"):
            self.o[f"knie_{s_}"].rotation_euler = (math.radians(8), 0, 0)
    p.extra.append(beine)
    return p


def eltern(c, tuer=100.0, mit_papa=True):
    """Elternhaus: Tür offen (oder zu), Kerzen am Adventskranz flackern, Papa auf dem Sofa."""
    c.dreh("elterntuer", 2, [(c.t0, tuer)])
    for k in range(2):
        c.wackel(f"adventskranz_flamme_{k}", 1, c.t0, c.t1 + 1.0, 7.0, 3.1 + k)
    if mit_papa:
        return papa(c)


def zuckt(f, t0, t1, amp=4.0, takt=0.3):
    """Kopfschütteln über die Oberkörper-Neigung (links/rechts)."""
    t, k = t0, 0
    while t < t1:
        f.bend(t, (0.0, amp if k % 2 == 0 else -amp), takt * 0.5)
        t += takt
        k += 1
    f.bend(t, (0.0, 0.0), 0.2)


def refrain_schlag(c, g, t_h):
    g.eyes(t_h - 0.05, "riesig", 0.08)
    g.mund(t_h - 0.05, "grinsen", 0.1)
    c.pov.stoss(t_h, 0.012, 0.5)


# ================================================================== ZIMMER: Tag neun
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


@shot("01b_tag9", "zimmer", lambda T: T.W("p01", 5))
def s01b(c):
    """„Tag neun ohne Schlaf.“ – flach über den Schreibtisch: Dosen, er hängt im Stuhl und schwankt."""
    g = gamer_s(c, look=(0.36, 1.78, 1.13), schwank=2.4)
    g.bend(c.t0, (-10.0, 6.0), 0.01)
    g.arm(c.t0, "beide", "tisch", 0.01)
    g.eyes(c.t0, "leer", 0.01)
    c.pov.shake = 0.5
    c.pov.at(c.t0, (0.3, 1.68, 0.93), (-0.03, 0.9, 1.1), 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, (0.27, 1.62, 0.94), None, 2.0)


@shot("01c_rechnung", "zimmer", lambda T: T.W("p01", 9))
def s01c(c):
    """„Du hast nachgerechnet:“ – von oben auf den Notizblock: Tag 9, 216 h, 216 : 9 = 24, HEUTE = 24.12."""
    g = gamer_s(c, look=Z.NOTIZ)
    g.arm(c.t0, "r", "tisch", 0.01)
    c.halte("Gamer_s", "r", "stift", rot=(70, 0, 0))
    n = V(Z.NOTIZ)
    c.pov.shake = 0.25
    c.pov.at(c.t0, n + V((0.03, -0.17, 0.46)), n + V((0.0, 0.02, 0.0)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, n + V((0.02, -0.12, 0.36)), n + V((0.0, -0.01, 0.0)), max(0.6, c.t1 - c.t0))


@shot("01d_heute", "zimmer", lambda T: T.W("p01", 12))
def s01d(c):
    """„Heute ist Heiligabend.“ – ganz nah: Augen auf, breites Grinsen, Nicken (Schild HEUTE: 24.12. mit Haken)."""
    g = gamer_s(c, look="cam", schwank=0.4)
    g.blink_off = True
    g.eyes(c.t0, "riesig", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    g.brow(c.t0, "schreck", 0.01)
    g.arm(c.t0, "beide", "tisch", 0.01)
    for k in range(3):
        g.bend(c.t0 + 0.1 + 0.28 * k, (9.0, 0.0), 0.12)
        g.bend(c.t0 + 0.24 + 0.28 * k, (-3.0, 0.0), 0.12)
    c.pov.shake = 0.3
    k = kopf("Gamer_s", SITZ)
    c.pov.at(c.t0, (0.05, 1.42, 1.33), k + V((0, 0, -0.02)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, (0.04, 1.36, 1.32), None, 1.2)
    c.pov.stoss(c.t0 + 0.02, 0.008, 0.3)


@shot("02a_geschenk", "zimmer", lambda T: T.S("p02"))
def s02a(c):
    """„Und du hast kein einziges fucking Geschenk.“ – Blick durchs Zimmer, dann Panik: Hände an den Kopf."""
    g = gamer_s(c, look="cam", schwank=0.6)
    g.eyes(c.t0, "wach", 0.01)
    t_g = c.W("p02", 6)
    g.look(c.t0 + 0.1, (-0.65, SITZ[1] + 0.95, 1.3), 0.25)
    g.look(c.t0 + 0.55, (0.65, SITZ[1] + 0.95, 1.3), 0.3)
    g.look(t_g - 0.15, "cam", 0.15)
    g.eyes(t_g - 0.1, "riesig", 0.1)
    g.mund(t_g - 0.1, "schock", 0.1)
    g.brow(t_g - 0.1, "schreck", 0.1)
    g.arm(t_g - 0.2, "beide", "headset", 0.2)
    c.pov.shake = 0.4
    k = kopf("Gamer_s", SITZ)
    c.pov.at(c.t0, (0.1, 1.58, 1.35), k + V((0, 0, -0.06)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, (0.08, 1.5, 1.34), None, 1.0)
    c.pov.stoss(t_g, 0.012, 0.4)


@shot("02b_oma", "zimmer", lambda T: T.W("p02", 7))
def s02b(c):
    """„Nicht mal für Oma.“ – Hundeblick, Unterlippe zittert, langsame Ranfahrt."""
    g = gamer_s(c, look="cam", schwank=0.2)
    g.eyes(c.t0, "hundeblick", 0.01)
    g.brow(c.t0, "sorge", 0.01)
    g.arm(c.t0, "beide", "tisch", 0.01)
    c.wackel("Gamer_s_mund", 0, c.t0 + 0.15, c.t1, 6.0, 9.0)
    c.pov.shake = 0.15
    k = kopf("Gamer_s", SITZ)
    c.pov.at(c.t0, (0.03, 1.55, 1.3), k + V((0, 0, -0.02)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, (0.02, 1.4, 1.29), None, max(0.6, c.t1 - c.t0), lens=34)


# ------------------------------------------------------------------ Mission Weihnachten (stehend im Zimmer)
@shot("03a_mission", "zimmer", lambda T: T.S("p03"))
def s03a(c):
    """„Mission Weihnachten: Mütze. Rentiergeweih. Lichterkette.“ – Untersicht, entschlossen; die Teile ploppen
    nacheinander auf (Mütze, Geweih, Lichterkette fängt an zu blinken)."""
    g = gamer(c, G_RAUM, 0.0, look="cam", schwank=0.3, muetze=False, geweih=False, lichter=False)
    g.brow(c.t0, "boese", 0.01)
    g.eyes(c.t0, "wach", 0.01)
    g.arm(c.t0, "beide", "posen", 0.01)
    t_m, t_g, t_l = c.W("p03", 2), c.W("p03", 3), c.W("p03", 4)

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


@shot("03b_hose", "zimmer", lambda T: T.W("p03", 5))
def s03b(c):
    """„Und diesmal: mit Hose.“ – Kamera kippt vom Gesicht runter: Jeans in den Tennissocken, Badelatschen."""
    g = gamer(c, G_RAUM, 0.0, look="cam", schwank=0.2)
    g.arm(c.t0, "beide", "posen", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    g.brow(c.t0, "skeptisch", 0.01)
    t_h = c.W("p03", 7)
    c.pov.shake = 0.25
    c.pov.at(c.t0, (0.1, -1.55, 1.45), (0.0, -0.35, 1.5), 0.01, lens=30)
    c.pov.at(t_h - 0.3, (0.08, -1.75, 1.0), (0.0, -0.35, 0.55), 0.35, lens=26)
    c.pov.stoss(t_h + 0.1, 0.006, 0.3)


# ================================================================== STRASSE: alle entspannt
@shot("04a_draussen", "strasse", lambda T: T.S("p04"))
def s04a(c):
    """„Draußen: Weihnachtsstress?“ – er tritt aus der Haustür, Lichter blinken, er schaut sich erwartungsvoll um."""
    strasse(c)
    c.dreh("haustuer", 2, [(c.t0, 80.0)])
    g = gamer(c, G_TUER, 0.0, look=(-3.0, -6.0, 1.6), schwank=0.5)
    g.move(c.t0, c.t0 + 0.9, (0.0, -0.85, 0.0), walk=True)
    g.eyes(c.t0, "wach", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    g.look(c.t0 + 0.9, (3.0, -6.0, 1.6), 0.35)
    g.arm(c.t0 + 0.9, "beide", "posen", 0.3)
    c.pov.shake = 0.4
    c.pov.at(c.t0, (0.35, -2.5, 1.5), (0.0, -0.5, 1.35), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, (0.3, -2.3, 1.52), (0.0, -0.85, 1.4), max(0.8, c.t1 - c.t0))


@shot("04b_entspannt", "strasse", lambda T: T.W("p04", 2))
def s04b(c):
    """„Fehlanzeige. Alle sind so fucking entspannt.“ – Totale: Oma schlendert mit Dackel, Typ schlürft Kaffee,
    Müllmann winkt gemütlich bei den Tonnen. Alle lächeln ihn an."""
    strasse(c)
    ziel = kopf("Gamer", G_STR)
    o = figur(c, "Oma", (-0.45, -2.1), 90.0, look=ziel, mund="grinsen", augen="wach")
    o.gang = 0.6
    o.move(c.t0, c.t1 + 1.0, (0.2, -2.1, 0.0), walk=True)
    c.schieb("dackel", [(c.t0, (0.0, -2.45, 0.0)), (c.t1 + 1.0, (0.65, -2.45, 0.0))], ease="linear")
    c.dreh("dackel", 2, [(c.t0, 90.0)])
    ty = (2.0, -2.05)
    t = figur(c, "Typ", ty, -25.0, look=ziel, mund="grinsen", augen="wach")
    t.arm(c.t0, "r", "essen", 0.01)
    c.halte("Typ", "r", "kaffee")
    mu = (2.75, -1.35)
    m = figur(c, "Muellmann", mu, -20.0, look=ziel, mund="grinsen", augen="wach")
    m.arm(c.t0, "r", "winken", 0.01)
    c.wackel("Muellmann_hand_r", 1, c.t0, c.t1, 18.0, 1.6)
    for f in (o, t, m):
        f.idle = 0.6
    g = gamer(c, G_STR, 0.0, look=kopf("Oma", (-0.2, -2.1)), schwank=0.6)
    g.eyes(c.t0, "wach", 0.01)
    g.brow(c.t0, "skeptisch", 0.01)
    g.look(c.t0 + 0.7, kopf("Typ", ty), 0.3)
    g.look(c.t0 + 1.4, kopf("Muellmann", mu), 0.3)
    c.pov.shake = 0.3
    c.pov.at(c.t0, (1.2, -6.2, 1.75), (1.2, -1.6, 1.1), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, (1.1, -5.9, 1.72), None, max(0.8, c.t1 - c.t0))


@shot("05a_kinder", "strasse", lambda T: T.S("p05"))
def s05a(c):
    """„Die Kinder gehen zur Schule.“ – zwei Kinder mit Schulranzen laufen an ihm vorbei, er guckt ihnen nach."""
    strasse(c)
    k1 = figur(c, "Kind1", (3.0, -2.65), -90.0, look=None, augen="wach")
    k2 = kind2(c, (3.5, -2.3), -90.0, look=None, augen="wach")
    for f in (k1, k2):
        p0 = f.base_pos
        f.move(c.t0, c.t1 + 0.6, (p0.x - 2.4, p0.y, 0.0), walk=True)
        f.gang = 1.1
    g = gamer(c, G_STR, 0.0, look=(3.0, -2.6, 1.0), schwank=0.4)
    g.eyes(c.t0, "wach", 0.01)
    g.look(c.t0 + 0.5, (0.6, -2.6, 1.0), 1.0)
    g.brow(c.t0 + 0.3, "skeptisch", 0.2)
    c.pov.shake = 0.35
    c.pov.at(c.t0, (2.4, -4.6, 1.25), (1.8, -1.9, 1.0), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, (2.0, -4.6, 1.25), (1.1, -1.9, 1.0), max(0.8, c.t1 - c.t0))


@shot("05b_streber", "strasse", lambda T: T.W("p05", 5))
def s05b(c):
    """„An Heiligabend. Krasse fucking Streber.“ – nah: er schüttelt langsam den Kopf; hinter ihm laufen die Kinder
    mit ihren Ranzen davon."""
    strasse(c)
    k1 = figur(c, "Kind1", (1.3, -2.75), -90.0, look=None)
    k2 = kind2(c, (1.75, -2.45), -90.0, look=None)
    for f in (k1, k2):
        p0 = f.base_pos
        f.move(c.t0, c.t1 + 0.6, (p0.x - 2.2, p0.y, 0.0), walk=True)
        f.gang = 1.1
    r = 150.0
    g = gamer(c, G_STR, r, look="cam", schwank=0.3)
    g.brow(c.t0, "skeptisch", 0.01)
    g.eyes(c.t0, "schmal", 0.01)
    g.arm(c.t0, "beide", "verschraenkt", 0.01)
    t_s = c.W("p05", 7)
    zuckt(g, t_s - 0.1, t_s + 0.75, amp=5.0, takt=0.26)
    g.eyes(t_s + 0.75, "wach", 0.12)
    c.pov.shake = 0.3
    k = kopf("Gamer", G_STR)
    c.pov.at(c.t0, vorn(G_STR, r, 1.1, 1.62), k + V((0, 0, -0.08)), 0.01, lens=32)
    c.pov.at(c.t0 + 0.05, vorn(G_STR, r, 0.92, 1.62), None, max(0.8, c.t1 - c.t0))


# ================================================================== KIOSK
@shot("06a_kling", "kiosk", lambda T: T.S("p06"))
def s06a(c):
    """„Im Kiosk kaufst du alles, was blinkt.“ – Tür auf (KLING!), er steht im Eingang und blinkt; drinnen blinkt
    die Lichterkette überm Regal."""
    kiosk(c)
    c.dreh("kiosk_tuer", 2, [(c.t0, 0.0), (c.t0 + 0.05, 0.0), (c.t0 + 0.45, -55.0)], ease="out")
    c.wackel("gloeckchen", 1, c.t0, c.t1 + 0.4, 24.0, 5.0)
    tx, ty = K.TUER
    figur(c, "Kassierer", KASS, 0.0, look=(tx, ty + 0.5, 1.6))
    g = gamer(c, (tx, ty + 0.1), 180.0, look=(0.3, 1.0, 1.2), schwank=0.4)
    g.move(c.t0 + 0.3, c.t0 + 1.2, (tx + 0.1, ty + 0.75, 0.0), walk=True)
    g.mund(c.t0, "grinsen", 0.01)
    g.eyes(c.t0, "riesig", 0.01)
    g.look(c.t0 + 1.2, (-0.9, 1.4, 1.5), 0.3)
    c.pov.shake = 0.3
    c.pov.at(c.t0, (tx + 1.1, ty + 2.3, 1.55), (tx, ty + 0.45, 1.35), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, (tx + 1.0, ty + 2.15, 1.55), (tx + 0.1, ty + 0.75, 1.4), max(0.8, c.t1 - c.t0))


@shot("06b_elch", "kiosk", lambda T: T.W("p06", 7))
def s06b(c):
    """„Einen singenden Elch.“ – der Plüschelch auf der Theke singt (Kopf wippt, Maul auf und zu, Nase blinkt)."""
    kiosk(c)
    figur(c, "Kassierer", KASS, 0.0, look=K.ELCH)
    elch_singt(c, "elch", c.t0 + 0.05, c.t1 + 0.3)
    e = V(K.ELCH)
    c.pov.shake = 0.2
    c.pov.at(c.t0, e + V((0.12, -0.62, 0.22)), e + V((0.0, 0.0, 0.2)), 0.01, lens=34)
    c.pov.at(c.t0 + 0.05, e + V((0.1, -0.5, 0.2)), None, max(0.6, c.t1 - c.t0))


@shot("06c_duftbaum", "kiosk", lambda T: T.W("p06", 10))
def s06c(c):
    """„Und einen Duftbaum für Papa.“ – er hält stolz einen Duftbaum hoch, Grinsen."""
    kiosk(c)
    figur(c, "Kassierer", KASS, 0.0, look=kopf("Gamer", G_THEKE))
    g = gamer(c, G_THEKE, 0.0, look="cam", schwank=0.3)
    g.mund(c.t0, "grinsen", 0.01)
    g.brow(c.t0, "skeptisch", 0.01)
    g.arm(c.t0, "r", "hochhalten", 0.01)
    c.halte("Gamer", "r", "duftbaum", loc=(0.0, -0.04, -0.12), rot=(180, 0, 0), s=2.4)
    c.pov.shake = 0.3
    k = kopf("Gamer", G_THEKE)
    c.pov.at(c.t0, vorn(G_THEKE, 0.0, 1.05, 1.55), k + V((-0.08, 0, -0.12)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, vorn(G_THEKE, 0.0, 0.92, 1.55), None, max(0.6, c.t1 - c.t0))


@shot("07a_erkennt", "kiosk", lambda T: T.S("p07"))
def s07a(c):
    """„Der Kassierer erkennt dich sofort.“ – über seine Schulter: der Kassierer reißt die Augen auf (der schon wieder)."""
    kiosk(c)
    k = figur(c, "Kassierer", KASS, 0.0, look=kopf("Gamer", G_THEKE), augen="wach")
    k.eyes(c.t0 + 0.25, "riesig", 0.12)
    k.brow(c.t0 + 0.25, "schreck", 0.12)
    k.mund(c.t0 + 0.25, "schock", 0.12)
    g = gamer(c, G_THEKE, 180.0, look=kopf("Kassierer", KASS))
    g.idle = 0.4
    c.pov.shake = 0.3
    kk = kopf("Kassierer", KASS)
    c.pov.at(c.t0, (G_THEKE[0] - 0.35, G_THEKE[1] - 0.55, 1.78), kk + V((0, 0, -0.1)), 0.01, lens=34)
    c.pov.at(c.t0 + 0.05, (G_THEKE[0] - 0.3, G_THEKE[1] - 0.45, 1.78), None, max(0.6, c.t1 - c.t0))


@shot("07b_hose", "kiosk", lambda T: T.W("p07", 5))
def s07b(c):
    """„Und guckt als Erstes auf deine Hose.“ – Ich-Sicht: er beugt sich über die Theke, Blick runter … erleichtert."""
    kiosk(c)
    k = figur(c, "Kassierer", KASS, 0.0, look=kopf("Gamer", G_THEKE), augen="wach", braue="sorge")
    k.idle = 0.2
    t_g, t_h = c.W("p07", 6), c.W("p07", 11)
    k.bend(t_g - 0.1, (17.0, 0.0), 0.35)
    k.look(t_g, (G_THEKE[0], G_THEKE[1] + 0.1, 0.6), 0.3)
    k.eyes(t_g, "schmal", 0.15)
    k.look(t_h + 0.3, kopf("Gamer", G_THEKE), 0.4)
    k.bend(t_h + 0.3, (0.0, 0.0), 0.4)
    k.eyes(t_h + 0.35, "wach", 0.2)
    k.brow(t_h + 0.35, "neutral", 0.2)
    k.mund(t_h + 0.4, "grinsen", 0.15)
    c.pov.shake = 0.3
    kk = kopf("Kassierer", KASS)
    c.pov.at(c.t0, (G_THEKE[0] + 0.05, G_THEKE[1] + 0.05, 1.62), kk + V((0, 0, -0.12)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, (G_THEKE[0] + 0.05, G_THEKE[1] + 0.15, 1.62), None, max(0.5, c.t1 - c.t0), lens=34)


@shot("08_kalender", "kiosk", lambda T: T.S("k01"))
def s08(c):
    """Kassierer: „Willst du noch einen Adventskalender?“ – freundlich, hält einen Kalender hoch."""
    kiosk(c)
    k = figur(c, "Kassierer", KASS, 0.0, look="cam", augen="wach", mund="grinsen")
    k.mund(c.S("k01") - 0.05, "normal", 0.08)
    k.say(c.S("k01"), c.env("k01"))
    k.arm(c.t0, "beide", "kalender", 0.01)
    kal = V((KASS[0], KASS[1] - 0.37, 1.2))
    c.schieb("kalkasse", [(c.t0, tuple(kal - V((0, 0, 0.22)))), (c.t0 + 0.25, tuple(kal))], ease="out")
    c.dreh("kalkasse", 0, [(c.t0, -16.0)])
    c.pov.shake = 0.3
    kk = kopf("Kassierer", KASS)
    c.pov.at(c.t0, (G_THEKE[0] + 0.05, G_THEKE[1] + 0.1, 1.6), kk + V((0, 0, -0.28)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, (G_THEKE[0] + 0.05, G_THEKE[1] + 0.2, 1.6), None, max(0.6, c.t1 - c.t0))


@shot("09a_heiligabend", "kiosk", lambda T: T.S("p08"))
def s09a(c):
    """„Einen Adventskalender? An Heiligabend?“ – er starrt ungläubig: Augen zusammengekniffen, Kopf schief."""
    kiosk(c)
    figur(c, "Kassierer", KASS, 0.0, look=kopf("Gamer", G_THEKE), mund="grinsen")
    g = gamer(c, G_THEKE, 0.0, look="cam", schwank=0.2)
    g.brow(c.t0, "skeptisch", 0.01)
    g.eyes(c.t0, "schmal", 0.01)
    g.bend(c.t0 + 0.2, (0.0, 8.0), 0.3)
    g.mund(c.W("p08", 2), "schock", 0.1)
    g.eyes(c.W("p08", 3), "riesig", 0.1)
    c.pov.shake = 0.3
    k = kopf("Gamer", G_THEKE)
    c.pov.at(c.t0, vorn(G_THEKE, 0.0, 0.85, 1.62), k + V((0, 0, -0.04)), 0.01, lens=34)
    c.pov.at(c.t0 + 0.05, vorn(G_THEKE, 0.0, 0.7, 1.62), None, max(0.6, c.t1 - c.t0))
    c.pov.stoss(c.W("p08", 3), 0.006, 0.3)


@shot("09b_verpeilt", "kiosk", lambda T: T.W("p08", 4))
def s09b(c):
    """„Der Typ ist so fucking verpeilt.“ – mitleidiger Blick in die Kamera, langsames Kopfschütteln."""
    kiosk(c)
    figur(c, "Kassierer", KASS, 0.0, look=kopf("Gamer", G_THEKE), mund="grinsen")
    g = gamer(c, G_THEKE, 0.0, look="cam", schwank=0.2)
    g.brow(c.t0, "sorge", 0.01)
    g.eyes(c.t0, "halb", 0.01)
    zuckt(g, c.t0 + 0.15, c.t0 + 1.2, amp=7.0, takt=0.34)
    c.pov.shake = 0.25
    k = kopf("Gamer", G_THEKE)
    c.pov.at(c.t0, vorn(G_THEKE, 0.0, 0.75, 1.64), k + V((0, 0, -0.06)), 0.01, lens=36)
    c.pov.at(c.t0 + 0.05, vorn(G_THEKE, 0.0, 0.66, 1.64), None, max(0.6, c.t1 - c.t0))


# ================================================================== STRASSE: Türchen neun
def kalender_kind(c, r, offen_ab=None, kipp=-24.0, aussen=False, d=0.27, z=0.84):
    """Adventskalender in den Händen des Kindes (Bild zum Kind, um kipp Grad nach oben gekippt; aussen: Bild nach
    vorn, das Kind zeigt ihn her); offen_ab: Klappe 9 geht auf."""
    p = vorn(KIND_K, r, d, z)
    c.schieb("kalkind", [(c.t0, tuple(p))])
    c.dreh("kalkind", 0, [(c.t0, kipp)])
    c.dreh("kalkind", 2, [(c.t0, r + (0.0 if aussen else 180.0))])
    if offen_ab is None:
        c.dreh("kalkind_tuer9", 2, [(c.t0, -115.0)])
    else:
        c.dreh("kalkind_tuer9", 2, [(c.t0, 0.0), (offen_ab, 0.0), (offen_ab + 0.45, -115.0)], ease="out")
    return p


@shot("10a_tuerchen", "strasse", lambda T: T.S("p09"))
def s10a(c):
    """„Draußen öffnet ein Kind gerade Türchen Nummer neun.“ – das Kind hält den Kalender stolz in die Kamera,
    sein Gesicht guckt drüber: Türchen 1–8 sind schon offen, jetzt klappt die 9 auf."""
    strasse(c)
    k2 = kind2(c, KIND_K, 0.0, look="cam", augen="wach", mund="grinsen")
    k2.arm(c.t0, "beide", "kalender", 0.01)
    p = kalender_kind(c, 0.0, offen_ab=c.W("p09", 5) - 0.1, kipp=-10.0, aussen=True, d=0.31, z=0.95)
    c.pov.shake = 0.2
    c.pov.at(c.t0, (KIND_K[0] + 0.05, KIND_K[1] - 1.7, 1.27), p + V((0, 0, 0.1)), 0.01, lens=40)
    c.pov.at(c.t0 + 0.05, (KIND_K[0] + 0.04, KIND_K[1] - 1.58, 1.25), None, max(0.6, c.t1 - c.t0))


@shot("10b_rueckstand", "strasse", lambda T: T.W("p09", 8))
def s10b(c):
    """„Der Kleine ist so im Rückstand.“ – er schaut mitleidig auf das Kind runter, das fröhlich hochguckt."""
    strasse(c)
    r = heading(KIND_K, G_KIND)
    k2 = kind2(c, KIND_K, r, look=kopf("Gamer", G_KIND), augen="wach", mund="grinsen")
    k2.arm(c.t0, "beide", "kalender", 0.01)
    kalender_kind(c, r)
    g = gamer(c, G_KIND, heading(G_KIND, KIND_K), look=kopf("Kind2", KIND_K), schwank=0.3)
    g.brow(c.t0, "sorge", 0.01)
    g.eyes(c.t0, "hundeblick", 0.01)
    g.bend(c.t0, (12.0, 0.0), 0.01)
    g.arm(c.t0, "r", "tuete", 0.01)
    c.halte("Gamer", "r", "tuete4")
    c.pov.shake = 0.3
    mitte = V(((KIND_K[0] + G_KIND[0]) / 2, (KIND_K[1] + G_KIND[1]) / 2, 1.3))
    d = V((G_KIND[0] - KIND_K[0], G_KIND[1] - KIND_K[1], 0.0)).normalized()
    quer = V((d.y, -d.x, 0.0))
    c.pov.at(c.t0, mitte + quer * 1.65 + V((0, 0, 0.05)), mitte, 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, mitte + quer * 1.45 + V((0, 0, 0.05)), None, max(0.6, c.t1 - c.t0))


@shot("11a_schenkt", "strasse", lambda T: T.S("p10"))
def s11a(c):
    """„Er schenkt dir seine Schokolade. Aus Mitleid.“ – Ich-Sicht von oben: das Kind hält ihm die Schokolade hin,
    Mitleidsblick."""
    strasse(c)
    r = heading(KIND_K, G_KIND)
    k2 = kind2(c, KIND_K, r, look="cam", augen="hundeblick", braue="sorge")
    k2.arm(c.t0, "r", "geben", 0.3)
    c.halte("Kind2", "r", "schokostueck", loc=(0.0, -0.06, -0.05), rot=(90, 0, 0), s=2.6)
    k2.mund(c.W("p10", 5), "normal", 0.1)
    c.pov.shake = 0.35
    kk = kopf("Kind2", KIND_K)
    hand = vorn(KIND_K, r, 0.4, 0.95)
    c.pov.at(c.t0, (G_KIND[0], G_KIND[1], 1.6), (kk + hand) / 2, 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, (G_KIND[0] - 0.05, G_KIND[1] - 0.05, 1.56), None, max(0.6, c.t1 - c.t0))


@shot("11b_refrain", "strasse", lambda T: T.W("p10", 7))
def s11b(c):
    """„Du bist so fucking high.“ – er stemmt die Schokolade wie einen Pokal über den Kopf, breites Grinsen; Schlag
    auf „high“."""
    strasse(c)
    r = -15.0
    g = gamer(c, G_KIND, r, look="cam", schwank=0.4)
    g.eyes(c.t0, "wach", 0.01)
    g.arm(c.t0, "r", "pokal", 0.01)
    g.arm(c.t0, "l", "tuete", 0.01)
    c.halte("Gamer", "r", "schokostueck", loc=(0.0, -0.03, -0.1), rot=(180, 0, 0), s=2.8)
    c.halte("Gamer", "l", "tuete4")
    t_h = c.W("p10", 11)
    g.bend(t_h - 0.05, (-6.0, 0.0), 0.12)
    refrain_schlag(c, g, t_h)
    c.pov.shake = 0.45
    k = kopf("Gamer", G_KIND)
    c.pov.at(c.t0, vorn(G_KIND, r, 1.3, 1.62), k + V((0, 0, 0.02)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, vorn(G_KIND, r, 1.1, 1.62), None, max(0.5, t_h - c.t0))


# ================================================================== ZU DEN ELTERN
@shot("12a_sprint", "strasse", lambda T: T.S("p11"))
def s12a(c):
    """„Du sprintest zu deinen Eltern.“ – er rennt mit der Tüte den Gehweg lang, Lichter blinken, Kamera fährt mit."""
    strasse(c)
    g = gamer(c, (2.5, -1.7), -90.0, look=None, schwank=0.0)
    g.gang = 1.9
    g.move(c.t0, c.t1 + 0.3, (-4.0, -1.7, 0.0), walk=True)
    g.arm(c.t0, "l", "rennen", 0.01)
    g.arm(c.t0, "r", "tuete", 0.01)
    g.eyes(c.t0, "riesig", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    c.halte("Gamer", "r", "tuete4")
    c.pov.shake = 0.6
    c.pov.linear = True
    dt = c.t1 + 0.3 - c.t0
    c.pov.at(c.t0, (1.6, -3.7, 1.4), (2.0, -1.7, 1.2), 0.01, lens=24)
    c.pov.at(c.t0 + 0.01, (-3.4, -3.7, 1.4), (-3.2, -1.7, 1.2), dt)


@shot("12b_klingel", "eltern", lambda T: T.W("p11", 5))
def s12b(c):
    """„Klingelst.“ – Finger auf der Klingel (DING DONG), daneben die Tür mit Kranz."""
    eltern(c, tuer=0.0, mit_papa=False)
    g = gamer(c, G_KL, 180.0, look=E.KLINGEL, schwank=0.2)
    g.arm(c.t0, "r", "klingeln", 0.12)
    g.arm(c.t0, "l", "tuete", 0.01)
    c.halte("Gamer", "l", "tuete4")
    kl = V(E.KLINGEL)
    c.pov.shake = 0.25
    c.pov.at(c.t0, kl + V((0.5, -0.62, 0.22)), kl + V((-0.25, 0.0, 0.05)), 0.01, lens=30)
    c.pov.stoss(c.t0 + 0.15, 0.006, 0.3)


@shot("12c_singen", "eltern", lambda T: T.W("p11", 6))
def s12c(c):
    """„Und singst „Stille Nacht“. Alle Strophen.“ – er singt vor der Tür mit offenen Armen und geschlossenen Augen,
    Lichter blinken; die Kamera zoomt langsam auf (alle Strophen)."""
    eltern(c, tuer=0.0, mit_papa=False)
    g = gamer(c, G_ELT, 135.0, look=(1.0, 0.6, 2.4), schwank=0.6)
    g.arm(c.t0, "beide", "singen", 0.15)
    g.eyes(c.t0, "zu", 0.01)
    g.brow(c.t0, "sorge", 0.01)
    g.mund(c.t0, "schock", 0.01)
    singt(g, c.t0 + 0.1, c.t1 + 0.5)
    for k in range(6):
        g.bend(c.t0 + 0.4 * k, (-4.0, 5.0 if k % 2 == 0 else -5.0), 0.38)
    c.halte("Gamer", "l", "tuete4")
    c.pov.shake = 0.25
    k = kopf("Gamer", G_ELT)
    c.pov.at(c.t0, (1.25, -0.22, 1.5), k + V((0, 0, -0.12)), 0.01, lens=32)
    c.pov.at(c.t0 + 0.05, (1.3, -0.25, 1.5), k + V((0, 0.1, -0.45)), max(1.0, c.t1 - c.t0), lens=18)


@shot("13a_mama", "eltern", lambda T: T.S("p12"))
def s13a(c):
    """„Mama macht auf.“ – die Tür schwingt auf, Mama steht da (Ich-Sicht)."""
    eltern(c)
    c.dreh("elterntuer", 2, [(c.t0, 0.0), (c.t0 + 0.08, 0.0), (c.t0 + 0.5, 100.0)], ease="out")
    m = figur(c, "Mama", MAMA, 0.0, look="cam", mund="normal")
    m.idle = 0.3
    c.pov.shake = 0.35
    c.pov.at(c.t0, (G_ELT[0] + 0.02, G_ELT[1] - 0.2, 1.62), kopf("Mama", MAMA) + V((0, 0, -0.42)), 0.01, lens=24)


@shot("13b_bademantel", "eltern", lambda T: T.W("p12", 3))
def s13b(c):
    """„Im Bademantel.“ – ganz: rosa Bademantel, Hausschuhe, Turban."""
    eltern(c)
    m = figur(c, "Mama", MAMA, 0.0, look="cam", mund="normal")
    m.idle = 0.3
    m.arm(c.t0, "beide", "verschraenkt", 0.01)
    c.pov.shake = 0.3
    c.pov.at(c.t0, (0.45, -1.75, 1.15), (0.0, MAMA[1], 0.95), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, (0.4, -1.6, 1.15), None, max(0.6, c.t1 - c.t0))


@shot("13c_gurken", "eltern", lambda T: T.W("p12", 5))
def s13c(c):
    """„Mit Gurken im Gesicht.“ – nah: grüne Maske, Gurkenscheiben auf den Augen. Ranfahrt."""
    eltern(c)
    m = figur(c, "Mama", MAMA, 0.0, look="cam", mund="normal")
    m.idle = 0.2
    m.arm(c.t0, "beide", "verschraenkt", 0.01)
    c.pov.shake = 0.2
    k = kopf("Mama", MAMA)
    c.pov.at(c.t0, (0.04, -0.6, 1.64), k + V((0, 0, -0.06)), 0.01, lens=36)
    c.pov.at(c.t0 + 0.05, (0.03, -0.42, 1.64), None, max(0.6, c.t1 - c.t0))
    c.pov.stoss(c.t0 + 0.05, 0.005, 0.25)


@shot("14a_kein_baum", "eltern", lambda T: T.S("p13"))
def s14a(c):
    """„Kein Baum.“ – die leere Ecke: nur der leere Christbaumständer."""
    eltern(c)
    s = V((E.STAENDER[0], E.STAENDER[1], 0.25))
    c.pov.shake = 0.2
    c.pov.at(c.t0, s + V((1.3, -1.9, 1.15)), s + V((0.0, 0.1, 0.35)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, s + V((1.1, -1.6, 1.0)), None, max(0.5, c.t1 - c.t0))


@shot("14b_kein_essen", "eltern", lambda T: T.W("p13", 2))
def s14b(c):
    """„Kein Essen.“ – der Esstisch: nur Obstschale und Zeitung."""
    eltern(c)
    t = V((E.ESSTISCH[0], E.ESSTISCH[1], 0.78))
    c.pov.shake = 0.2
    c.pov.at(c.t0, t + V((0.9, -1.5, 0.75)), t, 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, t + V((0.8, -1.35, 0.7)), None, max(0.5, c.t1 - c.t0))


@shot("14c_papa", "eltern", lambda T: T.W("p13", 4))
def s14c(c):
    """„Papa liegt auf dem Sofa. Mit Chips.“ – Papa im Jogginganzug, Chipstüte auf dem Bauch; vorn der Adventskranz
    mit zwei brennenden Kerzen. Er dreht den Kopf zur Kamera, Hand in der Tüte (KNISTER)."""
    p = eltern(c)
    t_c = c.W("p13", 9)
    p.look(t_c - 0.2, "cam", 0.25)
    p.arm(t_c - 0.25, "r", "greifen", 0.2)
    c.wackel("Papa_hand_r", 0, t_c, c.t1 + 0.3, 14.0, 6.0)
    c.pov.shake = 0.25
    c.pov.at(c.t0, (0.72, 3.9, 1.12), (0.05, 5.95, 0.78), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, (0.66, 4.05, 1.08), None, max(0.8, c.t1 - c.t0))


@shot("15a_ohnein", "eltern", lambda T: T.S("p14"))
def s15a(c):
    """„Oh nein. Die haben Weihnachten vergessen.“ – sein Gesicht: Schock, dann Mitleid (Lippe zittert)."""
    eltern(c)
    figur(c, "Mama", MAMA, 0.0, look=kopf("Gamer", G_ELT))
    g = gamer(c, G_ELT, 180.0, look="cam", schwank=0.3)
    g.blink_off = True
    g.eyes(c.t0, "riesig", 0.01)
    g.mund(c.t0, "schock", 0.01)
    g.brow(c.t0, "schreck", 0.01)
    t_v = c.W("p14", 2)
    g.eyes(t_v, "hundeblick", 0.2)
    g.brow(t_v, "sorge", 0.2)
    g.mund(t_v, "normal", 0.15)
    c.wackel("Gamer_mund", 0, t_v + 0.2, c.t1, 6.0, 9.0)
    c.pov.shake = 0.3
    k = kopf("Gamer", G_ELT)
    c.pov.at(c.t0, (G_ELT[0] - 0.05, G_ELT[1] + 0.85, 1.64), k + V((0, 0, -0.06)), 0.01, lens=32)
    c.pov.at(c.t0 + 0.05, (G_ELT[0] - 0.04, G_ELT[1] + 0.7, 1.64), None, max(0.6, c.t1 - c.t0))
    c.pov.stoss(c.t0 + 0.03, 0.008, 0.3)


@shot("15b_umarmen", "eltern", lambda T: T.W("p14", 6))
def s15b(c):
    """„Du nimmst Mama ganz fest in den Arm.“ – von drinnen, seitlich: er drückt sie, Mama steif; eine Gurke rutscht."""
    eltern(c)
    m = figur(c, "Mama", MAMA_HUG, 0.0, look=None)
    m.mund(c.t0, "schock", 0.01)
    m.idle = 0.1
    g = gamer(c, G_HUG, 180.0, look=None, schwank=0.0)
    g.eyes(c.t0, "zu", 0.01)
    g.brow(c.t0, "sorge", 0.01)
    t_a = c.W("p14", 7)
    g.arm(t_a - 0.1, "beide", "umarmen", 0.25)
    g.bend(t_a + 0.1, (8.0, 0.0), 0.25)
    for k in range(3):
        g.bend(t_a + 0.4 + 0.3 * k, (8.0, 4.0 if k % 2 == 0 else -4.0), 0.15)
    t_g = c.W("p14", 10)
    c.schieb_rel("Mama_gurke_l", [(c.t0, (0, 0, 0)), (t_g, (0, 0, 0)), (t_g + 0.35, (0.0, -0.01, -0.07))], ease="in")
    c.dreh("Mama_gurke_l", 1, [(c.t0, 0.0), (t_g, 0.0), (t_g + 0.35, -25.0)], ease="in")
    c.pov.shake = 0.3
    c.pov.at(c.t0, (1.62, 0.86, 1.52), (0.0, 0.4, 1.38), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, (1.5, 0.84, 1.52), None, max(0.6, c.t1 - c.t0))


@shot("16_zwei_wochen", "eltern", lambda T: T.E("p14") + 0.15)
def s16(c):
    """Mama: „Schatz… Heiligabend ist in zwei Wochen.“ – nah: Pause, dann schiebt sie eine Gurke hoch und guckt dich an."""
    eltern(c)
    m = figur(c, "Mama", MAMA, 0.0, look="cam", mund="normal", augen="wach")
    m.idle = 0.25
    m.say(c.S("m01"), c.env("m01"))
    t0 = c.t0 + 0.1
    m.arm(t0, "l", "kreuz_stirn", 0.3)
    c.schieb_rel("Mama_gurke_l", [(c.t0, (0, 0, 0)), (t0, (0, 0, 0)), (t0 + 0.35, (0.0, -0.012, 0.075))], ease="out")
    c.dreh("Mama_gurke_l", 0, [(c.t0, 0.0), (t0, 0.0), (t0 + 0.35, -35.0)], ease="out")
    m.brow(c.W("m01", 4), "skeptisch", 0.2)
    c.pov.shake = 0.2
    k = kopf("Mama", MAMA)
    c.pov.at(c.t0, (0.05, -0.38, 1.63), k + V((0, 0, -0.05)), 0.01, lens=36)
    c.pov.at(c.t0 + 0.05, (0.04, -0.3, 1.63), None, max(0.6, c.t1 - c.t0))


# ================================================================== HEIM, SCHLAFEN, 27. DEZEMBER
@shot("17a_heim", "strasse", lambda T: T.S("p15"))
def s17a(c):
    """„Du gehst heim.“ – er schlurft heim, Kopf hängt, Lichter blinken müde, Tüte baumelt."""
    strasse(c)
    g = gamer(c, (3.3, -1.75), -90.0, look=(0.0, -1.9, 0.8), schwank=1.5)
    g.gang = 0.55
    g.move(c.t0, c.t1 + 0.6, (2.2, -1.75, 0.0), walk=True)
    g.eyes(c.t0, "halb", 0.01)
    g.brow(c.t0, "sorge", 0.01)
    g.bend(c.t0, (14.0, 0.0), 0.01)
    g.arm(c.t0, "r", "tuete", 0.01)
    c.halte("Gamer", "r", "tuete4")
    c.pov.shake = 0.3
    c.pov.at(c.t0, (0.35, -2.05, 1.4), (3.0, -1.72, 1.15), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, (0.45, -2.05, 1.4), (2.6, -1.72, 1.15), max(0.6, c.t1 - c.t0))


def liegt(c, augen="zu"):
    """Er liegt angezogen auf dem Bett (Mütze, Geweih, Lichterkette), Kopf auf dem Kissen; die Tüte liegt daneben."""
    g = c.a["Gamer"]
    g.place(BETT, 180.0)
    g.kipp(c.t0, (-90.0, 0.0), 0.01)
    g.look(c.t0, None, 0.01)
    g.eyes(c.t0, augen, 0.01)
    g.idle = 0.3
    outfit(c)
    c.schieb("tuete", [(c.t0, TUETE_BETT)])
    c.dreh("tuete", 2, [(c.t0, 200.0)])
    return g


@shot("17b_schlaf", "zimmer", lambda T: T.W("p15", 3))
def s17b(c):
    """„Und schläfst. Endlich.“ – von oben: er liegt im Outfit im Bett, Augen zu, glückliches Lächeln."""
    g = liegt(c)
    g.mund(c.W("p15", 5), "grinsen", 0.3)
    c.pov.shake = 0.15
    c.pov.at(c.t0, KOPF_BETT + V((0.0, 0.55, 1.15)), KOPF_BETT + V((0.0, 0.18, 0.0)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, KOPF_BETT + V((0.0, 0.45, 0.95)), None, max(0.8, c.t1 - c.t0))


@shot("17c_aufwachen", "zimmer", lambda T: T.W("p15", 6))
def s17c(c):
    """„Du wachst auf: am siebenundzwanzigsten Dezember.“ – Ich-Sicht im Bett: Handy über dem Gesicht,
    Sperrbildschirm „Sonntag, 27. Dezember“, 37 verpasste Anrufe von Mama."""
    import cast as C
    liegt(c, augen="wach")
    C.pov_haende(c.pov.cam, phone_tex=os.path.join(HERE, "assets", "handy_2712.png"), sleeve="#6a45c2",
                 skin="#f0c6a6")
    c.pov.shake = 0.3
    k = KOPF_BETT
    c.pov.at(c.t0, k + V((0.0, 0.02, 0.14)), k + V((0.0, 0.5, 1.5)), 0.01, lens=24)
    c.pov.stoss(c.W("p15", 10), 0.006, 0.3)


@shot("17d_verpennt", "zimmer", lambda T: T.W("p15", 12))
def s17d(c):
    """„Weihnachten? Verpennt.“ – von oben, Crash-Zoom: Augen riesig, Mund auf."""
    g = liegt(c, augen="riesig")
    g.blink_off = True
    g.mund(c.t0, "schock", 0.01)
    g.brow(c.t0, "schreck", 0.01)
    c.pov.shake = 0.4
    k = KOPF_BETT
    c.pov.at(c.t0, k + V((0.0, 0.3, 1.25)), k + V((0.0, 0.08, 0.0)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.02, k + V((0.0, 0.18, 0.62)), None, 0.25, lens=30)
    c.pov.stoss(c.W("p15", 13), 0.01, 0.4)


@shot("17e_refrain", "zimmer", lambda T: T.W("p15", 14))
def s17e(c):
    """„Du bist so fucking high.“ – er grinst breit, Lichter blinken; neben ihm singt der Elch aus der Tüte.
    Schlag auf „high“."""
    g = liegt(c, augen="leer")
    t_h = c.W("p15", 18)
    refrain_schlag(c, g, t_h)
    elch_singt(c, "tuete_elch", t_h + 0.28, c.t1 + 1.5)
    c.pov.shake = 0.35
    ziel = V(((KOPF_BETT.x + TUETE_BETT[0]) / 2, (KOPF_BETT.y + TUETE_BETT[1]) / 2, 0.76))
    c.pov.at(c.t0, ziel + V((0.12, 0.62, 0.8)), ziel, 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, ziel + V((0.1, 0.5, 0.66)), None, max(0.5, t_h - c.t0))
