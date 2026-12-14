"""Einstellungen für SO HIGH · Staffel 2, Folge 1 „Der Tierarzt“ (schnelle Schnitte, etwa ein Bild je Satz).

Rezept („Die Hose“): Der Witz geht auf dich, alle anderen haben es längst verstanden.
- Erstes Bild = stärkstes Bild: du mit roten Augen im Wartezimmer, links von dir steht ein Dackel auf dem Stuhl und
  starrt dich an, rechts eine Oma mit Katzenbox auf dem Schoß. Auf „high“ reißt du die Augen auf.
- Faire Hinweise: lauter Tiere im Wartezimmer, das Schild draußen ist halb zugeschneit („… ARZT“), Poster „Geimpft?“,
  die Frau am Empfang fragt „Wie alt ist er denn?“, im Behandlungszimmer ZECKEN! FLÖHE! WÜRMER!
- Pointe: „Junge… ich bin Tierarzt.“, danach rutscht draußen der Schnee vom Schild: TIERARZT. Du gehst glücklich mit
  rotem Zeckenhalsband heim.
Kopfmitten (gemessen): stehend du 1,65, Empfang 1,62, Typ 1,68, Dr. Krause 1,76; sitzend du 1,29, Oma 1,24, Typ 1,31.
"""
import math

import numpy as np
from mathutils import Vector

import set_praxis as PX

SHOTS = []
V = Vector
WEG = PX.VERSTECK


def shot(sid, set_, start, **kw):
    def deco(fn):
        SHOTS.append(dict(id=sid, set=set_, start=start, fn=fn, **kw))
        return fn
    return deco


def heading(frm, to):
    dx, dy = to[0] - frm[0], to[1] - frm[1]
    return math.degrees(math.atan2(dx, -dy))


KZ = {"Gamer": 1.65, "Gamer_s": 1.29, "Oma_s": 1.24, "Typ_s": 1.31, "Typ": 1.68, "Empfang": 1.62, "Tierarzt": 1.76}
SY = PX.STUHL_Y
G_SITZ = PX.GAMER_PLATZ
OMA = PX.OMA_PLATZ
TYP = PX.TYP_PLATZ
EMPF = PX.EMPFANG_POS
KUNDE = PX.KUNDE_POS
BX, BY = PX.BZ
G_BZ = (BX + 0.75, -0.45)            # du im Behandlungszimmer (vor dem Tisch)
T_BZ = (BX - 0.55, -0.25)            # Dr. Krause, wenn er vor dir steht
T_TUER = (PX.BX_[0] + 0.45, PX.BZ_TUER[1])   # Dr. Krause in der Tür
AX, AY = PX.AUSSEN
FY = PX.FASSADE_Y
G_DRAUSSEN = (AX - 0.15, FY - 1.55)  # du vor der Praxis (auf dem Gehweg)
SCHILD = V(PX.SCHILD)
OMA_SEITENBLICK = V((OMA[0] - 0.42, SY - 0.95, 1.2))   # Oma schielt zu dir rüber, das Gesicht bleibt vorn


def kopf(nm, pos, z=0.0):
    return V((pos[0], pos[1], KZ[nm] + z))


def figur(c, nm, pos, rot, look="cam", mund=None, augen=None, braue=None, z=0.0):
    f = c.a[nm]
    f.place((pos[0], pos[1], z), rot)
    f.look(c.t0, look, 0.01)
    if mund:
        f.mund(c.t0, mund, 0.01)
    if augen:
        f.eyes(c.t0, augen, 0.01)
    if braue:
        f.brow(c.t0, braue, 0.01)
    return f


def bekreuzigen(f, t0, seite_="r", dt=0.24, ende="sitzen"):
    for k, pose in enumerate(("kreuz_stirn", "kreuz_brust", "kreuz_gegen2", "kreuz_selbst")):
        f.arm(t0 + k * dt, seite_, pose, dt * 0.8)
    f.arm(t0 + 4 * dt + 0.1, seite_, ende, 0.35)


def refrain_schlag(c, g, t_h):
    g.eyes(t_h - 0.05, "riesig", 0.08)
    g.mund(t_h - 0.05, "grinsen", 0.1)
    c.pov.stoss(t_h, 0.012, 0.5)


def flach(c):
    c.pov.shake = 0.25


def kauen(t0, dauer, takt=3.2):
    """Mund-Hüllkurve fürs Kauen (auf und zu)."""
    n = int(dauer * 30) + 2
    t = np.arange(n) / 30.0
    return (0.55 + 0.45 * np.sin(2 * math.pi * takt * t - math.pi / 2)) * 0.9


# ------------------------------------------------------------------ Bausteine je Ort
def wartezimmer(c, hund="stuhl", hund_blick=55.0, box_rot=-60.0, augen_box=None, empfang=True):
    """Dackel (auf dem Stuhl neben dir, Kopf zu dir gedreht), Katzenbox auf Omas Schoß, Türen zu, Empfangsfrau an der
    Theke (tippt). augen_box: (t_an, t_aus) Katzenaugen in der Box leuchten auf."""
    c.dreh("w_tuer", 2, [(c.t0, 0.0)])
    if hund == "stuhl":
        c.schieb("hund", [(c.t0, PX.HUND_STUHL)])
        c.dreh("hund", 2, [(c.t0, 0.0)])
        c.dreh("hund_kopf", 2, [(c.t0, hund_blick)])
        c.dreh("hund_kopf", 0, [(c.t0, -14.0)])
        c.wackel("hund_schwanz", 2, c.t0, c.t1 + 0.3, 25.0, 4.0)
    elif hund is None:
        c.schieb("hund", [(c.t0, WEG)])
    c.schieb("katzenbox", [(c.t0, PX.BOX_SCHOSS)])
    c.dreh("katzenbox", 2, [(c.t0, box_rot)])
    if augen_box is None:
        c.skal("katzenbox_augen", [(c.t0, 0.001)])
    else:
        a, b = augen_box
        c.skal("katzenbox_augen", [(c.t0, 0.001), (a, 0.001), (a + 0.08, 1.0), (b, 1.0), (b + 0.08, 0.001)])
    if empfang:
        e = figur(c, "Empfang", EMPF, -90.0, look=V((PX.THEKE[0] + 0.05, PX.THEKE[1] + PX.MON_DY, 1.35)), augen="wach")
        e.arm(c.t0, "beide", "tisch", 0.01)
        e.idle = 0.5
        return e
    return None


def sitzreihe(c, look_g="cam", typ=True, oma_look=None):
    """Du, Oma und (optional) der Typ auf ihren Stühlen; gibt (du, Oma) zurück."""
    g = figur(c, "Gamer_s", G_SITZ, 0.0, look=look_g)
    g.schwank = 1.2
    g.arm(c.t0, "beide", "sitzen", 0.01)
    o = figur(c, "Oma_s", OMA, 0.0, look=oma_look if oma_look is not None else OMA_SEITENBLICK,
              augen="schmal", braue="skeptisch")
    o.idle = 0.4
    o.arm(c.t0, "beide", "sitzen", 0.01)
    if typ:
        t = figur(c, "Typ_s", TYP, 0.0, look=None)
        t.arm(c.t0, "beide", "sitzen", 0.01)
        t.idle = 0.5
    return g, o


def praxis_zu(c):
    """Draußen: Haustür zu, Schnee liegt auf „TIER“."""
    c.dreh("a_tuer", 2, [(c.t0, 0.0)])
    c.schieb("schnee_tier", [(c.t0, PX.SCHNEE_TIER)])


def bz(c, tuer=0.0):
    c.dreh("bz_tuer", 2, [(c.t0, tuer)])


# ================================================================== Tag fünfzehn: Wartezimmer
@shot("01a_refrain", "praxis", lambda T: 0.0, hq=True)
def s01a(c):
    """Erstes Bild: du zwischen Dackel (steht auf dem Stuhl, starrt dich an) und Oma mit Katzenbox, rote Augen.
    Auf „high“ reißt du die Augen auf, die Kamera fährt an dich heran."""
    wartezimmer(c)
    g, o = sitzreihe(c, look_g="cam", typ=False)
    g.eyes(c.t0, "leer", 0.01)
    t_h = c.W("p01", 4)
    refrain_schlag(c, g, t_h)
    c.pov.shake = 0.4
    k = kopf("Gamer_s", G_SITZ)
    c.pov.at(c.t0, (G_SITZ[0] + 0.02, SY - 2.15, 1.12), k + V((0.0, 0, -0.27)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, (G_SITZ[0] + 0.02, SY - 1.6, 1.2), k + V((0.0, 0, -0.16)), max(0.5, t_h - c.t0), lens=26)


@shot("01b_augen", "praxis", lambda T: T.W("p01", 5))
def s01b(c):
    """„Tag fünfzehn ohne Schlaf. Deine Augen sind so rot“ – ganz nah: rote Augen, Augenringe, Headset."""
    wartezimmer(c)
    g, o = sitzreihe(c, look_g="cam", typ=False)
    g.eyes(c.t0, "halb", 0.01)
    g.schwank = 1.8
    t_rot = c.W("p01", 9)
    g.eyes(t_rot, "riesig", 0.15)
    g.eyes(t_rot + 0.5, "halb", 0.3)
    c.pov.shake = 0.35
    k = kopf("Gamer_s", G_SITZ)
    c.pov.at(c.t0, k + V((0.1, -0.72, 0.02)), k + V((0, 0, -0.02)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, k + V((0.06, -0.5, 0.02)), k + V((0, 0, 0.0)), max(0.8, c.t1 - c.t0), lens=32)


@shot("01c_termin", "praxis", lambda T: T.W("p01", 14))
def s01c(c):
    """„Mama hat dir einen Arzttermin gemacht.“ – die Reihe von der Seite: Typ, Dackel auf dem Stuhl, du, Oma mit Box;
    alle schauen dich an, du nickst zufrieden."""
    wartezimmer(c)
    g, o = sitzreihe(c, look_g="cam", typ=True)
    g.eyes(c.t0, "halb", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    c.a["Typ_s"].look(c.t0, kopf("Gamer_s", G_SITZ), 0.01)
    c.a["Typ_s"].eyes(c.t0, "schmal", 0.01)
    flach(c)
    c.pov.at(c.t0, (G_SITZ[0] + 1.75, SY - 1.6, 1.15), (G_SITZ[0] - 0.55, SY + 0.05, 0.95), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, (G_SITZ[0] + 1.6, SY - 1.5, 1.15), None, max(0.8, c.t1 - c.t0), lens=23)


# ================================================================== draußen: das Schild
@shot("02a_schild", "praxis", lambda T: T.S("p02"))
def s02a(c):
    """„Doktor Krause. Das Schild war halb zugeschneit.“ – von unten aufs Praxisschild: „Dr. Krause“, darunter
    nur „… ARZT“, auf TIER liegt ein dicker Schneeklumpen. Du stehst davor und schaust hoch."""
    praxis_zu(c)
    g = figur(c, "Gamer", G_DRAUSSEN, 180.0, look=SCHILD + V((0, 0, -0.1)))
    g.eyes(c.t0, "halb", 0.01)
    g.schwank = 1.0
    flach(c)
    c.pov.at(c.t0, (AX - 0.25, FY - 3.1, 1.35), SCHILD + V((0.15, 0, -0.45)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, (AX - 0.4, FY - 2.6, 1.45), SCHILD + V((0.05, 0, -0.35)), max(0.8, c.t1 - c.t0), lens=27)


@shot("02b_egal", "praxis", lambda T: T.W("p02", 7))
def s02b(c):
    """„Egal. Arzt ist Arzt.“ – du drehst dich zur Kamera, nickst, Daumen hoch, gehst zur Tür."""
    praxis_zu(c)
    g = figur(c, "Gamer", G_DRAUSSEN, 180.0, look=SCHILD)
    g.eyes(c.t0, "halb", 0.01)
    t_a = c.W("p02", 8)
    g.look(c.t0 + 0.25, "cam", 0.3)
    g.mund(t_a - 0.1, "grinsen", 0.12)
    g.arm(t_a - 0.15, "r", "faust", 0.25)
    g.move(c.t0 + 0.05, c.t0 + 0.45, (G_DRAUSSEN[0], G_DRAUSSEN[1], 0.0), walk=False, rot=0.0)
    g.arm(c.WE("p02", 10) + 0.05, "r", "stehen", 0.3)
    c.pov.shake = 0.3
    c.pov.at(c.t0, (AX + 0.55, FY - 3.4, 1.55), (AX - 0.35, FY - 0.8, 1.85), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, (AX + 0.5, FY - 3.2, 1.55), None, max(0.8, c.t1 - c.t0), lens=23)


# ================================================================== Wartezimmer: Geruch, Katzenbox
@shot("03a_hund", "praxis", lambda T: T.S("p03"))
def s03a(c):
    """„Im Wartezimmer riecht es nach nassem Hund.“ – du und der Dackel nebeneinander, beide schnuppern in die Luft."""
    wartezimmer(c, hund_blick=70.0)
    g, o = sitzreihe(c, look_g=V((G_SITZ[0] - 0.3, SY - 1.0, 1.6)), typ=False)
    g.eyes(c.t0, "halb", 0.01)
    c.dreh("hund_kopf", 0, [(c.t0, -14.0), (c.t0 + 0.4, -30.0), (c.t0 + 0.8, -22.0), (c.t0 + 1.2, -32.0)])
    c.pov.shake = 0.35
    mitte = V(((G_SITZ[0] + PX.HUND_STUHL[0]) / 2, SY, 1.0))
    c.pov.at(c.t0, mitte + V((0.25, -1.45, 0.1)), mitte + V((0.0, 0, -0.02)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, mitte + V((0.22, -1.3, 0.1)), None, max(0.8, c.t1 - c.t0), lens=27)


@shot("03b_hoodie", "praxis", lambda T: T.W("p03", 7))
def s03b(c):
    """„Du riechst an deinem Hoodie. Könnte hinkommen.“ – du steckst die Nase in die Achsel, der Dackel auch;
    dann nickst du zufrieden."""
    wartezimmer(c, hund_blick=78.0)
    g, o = sitzreihe(c, look_g="cam", typ=False)
    g.eyes(c.t0, "halb", 0.01)
    t_r = c.W("p03", 8)
    k = kopf("Gamer_s", G_SITZ)
    g.arm(t_r - 0.2, "l", "jubel", 0.3)
    g.look(t_r - 0.2, k + V((0.45, 0.05, -0.35)), 0.25)
    g.bend(t_r - 0.2, (12.0, 22.0), 0.3)
    c.dreh("hund_kopf", 0, [(c.t0, -10.0), (t_r, -10.0), (t_r + 0.3, 8.0)])
    t_k = c.W("p03", 12)
    g.arm(t_k - 0.1, "l", "sitzen", 0.35)
    g.bend(t_k - 0.1, (0.0, 0.0), 0.35)
    g.look(t_k - 0.1, "cam", 0.25)
    g.mund(t_k, "grinsen", 0.12)
    c.pov.shake = 0.35
    c.pov.at(c.t0, k + V((0.42, -0.98, -0.1)), k + V((0.1, 0, -0.18)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, k + V((0.38, -0.9, -0.1)), None, max(0.8, c.t1 - c.t0), lens=27)


@shot("04a_box", "praxis", lambda T: T.S("p04"))
def s04a(c):
    """„Eine Oma hat eine Box mit Luftlöchern dabei.“ – Oma mit der Katzenbox auf dem Schoß, Luftlöcher, sie schaut
    misstrauisch zu dir."""
    wartezimmer(c)
    g, o = sitzreihe(c, look_g=V((OMA[0], SY - 0.2, 0.85)), typ=False)
    g.eyes(c.t0, "halb", 0.01)
    flach(c)
    b = V(PX.BOX_SCHOSS) + V((0, 0, 0.2))
    c.pov.at(c.t0, b + V((-0.4, -1.25, 0.38)), b + V((0.02, 0, 0.22)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, b + V((-0.36, -1.12, 0.36)), None, max(0.8, c.t1 - c.t0), lens=27)


@shot("04b_miau", "praxis", lambda T: T.W("p04", 8))
def s04b(c):
    """„Die Box miaut. Du miaust zurück.“ – in der Box leuchten zwei Augen auf; du beugst dich zur Box und miaust."""
    t_m = c.W("p04", 10)
    t_d = c.W("p04", 12)
    wartezimmer(c, augen_box=(t_m - 0.1, c.t1 + 1.0))
    g, o = sitzreihe(c, look_g=V((OMA[0] - 0.2, SY - 0.25, 0.85)), typ=False)
    g.eyes(c.t0, "halb", 0.01)
    g.eyes(t_m, "riesig", 0.1)
    g.bend(t_m + 0.1, (14.0, -16.0), 0.35)
    g.mund(t_d - 0.05, "schock", 0.08)
    g.mund(c.WE("p04", 13) + 0.05, "grinsen", 0.12)
    o.eyes(t_d, "riesig", 0.1)
    o.mund(t_d, "schock", 0.1)
    c.pov.shake = 0.35
    b = V(PX.BOX_SCHOSS) + V((0, 0, 0.22))
    c.pov.at(c.t0, b + V((-0.2, -1.45, 0.38)), b + V((-0.36, 0.1, 0.24)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, b + V((-0.2, -1.32, 0.36)), None, max(0.8, c.t1 - c.t0), lens=25)


@shot("04c_kreuz", "praxis", lambda T: T.W("p04", 14))
def s04c(c):
    """„Sie bekreuzigt sich.“ – Oma nah, entsetzt, sie bekreuzigt sich; im Hintergrund du mit Grinsen."""
    wartezimmer(c, augen_box=(c.t0 - 1.0, c.t1 + 1.0))
    g, o = sitzreihe(c, look_g=kopf("Oma_s", OMA), typ=False, oma_look=V((OMA[0] - 0.55, SY - 0.9, 1.25)))
    g.mund(c.t0, "grinsen", 0.01)
    o.eyes(c.t0, "riesig", 0.01)
    o.mund(c.t0, "schock", 0.01)
    o.brow(c.t0, "schreck", 0.01)
    bekreuzigen(o, c.t0 + 0.1, "r", dt=0.2)
    c.pov.shake = 0.35
    k = kopf("Oma_s", OMA)
    c.pov.at(c.t0, k + V((-0.38, -0.95, -0.02)), k + V((0.0, 0, -0.14)), 0.01, lens=27)
    c.pov.at(c.t0 + 0.05, k + V((-0.33, -0.85, -0.02)), None, max(0.8, c.t1 - c.t0), lens=28)


# ================================================================== Bello, bitte!
@shot("05a_bello", "praxis", lambda T: T.S("s00"))
def s05a(c):
    """„Bello, bitte!“ – die Frau am Empfang ruft ins Wartezimmer (Hand am Mund)."""
    wartezimmer(c)
    e = figur(c, "Empfang", EMPF, -90.0, look=V((-1.0, SY - 0.4, 1.3)), augen="wach")
    e.arm(c.t0, "r", "tisch", 0.01)
    e.arm(c.t0, "l", "fluestern", 0.2)
    e.say(c.S("s00"), c.env("s00"))
    sitzreihe(c, typ=True)
    c.pov.shake = 0.3
    k = kopf("Empfang", EMPF)
    c.pov.at(c.t0, k + V((-1.1, -0.55, -0.1)), k + V((0, 0, -0.12)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, k + V((-1.0, -0.5, -0.1)), None, max(0.8, c.t1 - c.t0), lens=29)


@shot("05b_typ", "praxis", lambda T: T.S("p05"))
def s05b(c):
    """„Ein Typ steht auf. Der heißt Bello.“ – der Typ steht vor seinem Stuhl auf, der Dackel springt vom Stuhl und
    wedelt; du schaust ihm nach."""
    wartezimmer(c, hund=None)
    g, o = sitzreihe(c, look_g=kopf("Typ", (TYP[0] + 0.2, SY - 0.5)), typ=True)
    g.eyes(c.t0, "halb", 0.01)
    ts = c.t0 + 0.3                     # Wechsel sitzend → stehend (beide kurz unter dem Boden versteckt)
    c.a["Typ_s"].move(ts, ts + 0.004, WEG, walk=False)
    t = figur(c, "Typ", (WEG[0], WEG[1]), 0.0, look=V((PX.THEKE[0], 0.3, 1.6)), z=WEG[2])
    t.move(ts, ts + 0.004, (TYP[0], SY - 0.32, -0.1), walk=False)
    t.move(ts + 0.004, ts + 0.16, (TYP[0], SY - 0.32, 0.0), walk=False)
    t.move(c.t0 + 0.9, c.t1 + 1.5, (TYP[0] + 1.6, SY - 0.75, 0.0), walk=True, rot=heading(TYP, (1.4, 1.6)))
    hz = PX.HUND_STUHL
    c.schieb("hund", [(c.t0, hz), (c.t0 + 0.35, hz), (c.t0 + 0.6, (hz[0] + 0.05, SY - 0.55, 0.0)),
                      (c.t1 + 1.5, (hz[0] + 1.75, SY - 0.95, 0.0))])
    c.dreh("hund", 2, [(c.t0, 0.0), (c.t0 + 0.35, 0.0), (c.t0 + 0.7, 70.0)])
    c.dreh("hund_kopf", 0, [(c.t0, -20.0)])
    c.wackel("hund_schwanz", 2, c.t0, c.t1 + 0.3, 35.0, 6.0)
    c.wackel("hund", 0, c.t0 + 0.6, c.t1 + 0.3, 4.0, 5.0)
    flach(c)
    c.pov.at(c.t0, (TYP[0] + 0.45, SY - 2.55, 1.25), (TYP[0] + 0.55, SY - 0.2, 0.95), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, (TYP[0] + 0.75, SY - 2.45, 1.25), (TYP[0] + 0.85, SY - 0.3, 0.95), max(0.8, c.t1 - c.t0),
             lens=22)


@shot("05c_eltern", "praxis", lambda T: T.W("p05", 7))
def s05c(c):
    """„Krasse fucking Eltern.“ – du nah, schüttelst den Kopf, mitleidig."""
    wartezimmer(c, hund=None)
    g, o = sitzreihe(c, look_g=V((1.0, SY - 1.0, 1.5)), typ=False)
    g.eyes(c.t0, "schmal", 0.01)
    g.brow(c.t0, "skeptisch", 0.01)
    t1 = c.W("p05", 8)
    g.look(t1, V((0.2, SY - 1.4, 1.4)), 0.2)
    g.look(t1 + 0.25, V((1.0, SY - 1.4, 1.4)), 0.2)
    g.look(t1 + 0.5, "cam", 0.25)
    c.pov.shake = 0.35
    k = kopf("Gamer_s", G_SITZ)
    c.pov.at(c.t0, k + V((0.25, -0.78, -0.02)), k + V((0.02, 0, -0.03)), 0.01, lens=29)
    c.pov.at(c.t0 + 0.05, k + V((0.2, -0.66, -0.02)), None, max(0.8, c.t1 - c.t0), lens=30)


# ================================================================== Anmeldung: Frage und Antwort
def theke(c, g_look=None, e_look=None):
    """Du an der Theke (Blick +X), die Frau dahinter tippt (Blick auf den Monitor)."""
    wartezimmer(c, hund=None, empfang=False)
    g = figur(c, "Gamer", KUNDE, 90.0, look=g_look if g_look is not None else kopf("Empfang", EMPF))
    g.eyes(c.t0, "halb", 0.01)
    g.schwank = 1.0
    mon = V((PX.THEKE[0] + 0.05, PX.THEKE[1] + PX.MON_DY, 1.36))
    e = figur(c, "Empfang", EMPF, -90.0, look=e_look if e_look is not None else mon, augen="wach")
    e.arm(c.t0, "beide", "tisch", 0.01)
    e.idle = 0.35
    c.wackel(e.o["hand_l"].name, 0, c.t0, c.t1 + 0.3, 10.0, 7.0)
    c.wackel(e.o["hand_r"].name, 0, c.t0, c.t1 + 0.3, 10.0, 6.3)
    return g, e


def cam_empfang(c, nah=False):
    k = kopf("Empfang", EMPF)
    if nah:
        c.pov.at(c.t0, k + V((-0.85, -0.42, 0.02)), k + V((0, 0, -0.08)), 0.01, lens=32)
        c.pov.at(c.t0 + 0.05, k + V((-0.78, -0.38, 0.02)), None, max(0.6, c.t1 - c.t0), lens=33)
    else:   # über deine Schulter
        c.pov.at(c.t0, k + V((-1.62, -0.34, -0.02)), k + V((0, 0, -0.16)), 0.01, lens=28)
        c.pov.at(c.t0 + 0.05, k + V((-1.5, -0.31, -0.02)), None, max(0.6, c.t1 - c.t0), lens=29)


def cam_du(c, nah=False):
    k = kopf("Gamer", KUNDE)
    if nah:
        c.pov.at(c.t0, k + V((0.8, -0.35, 0.0)), k + V((0, 0, -0.05)), 0.01, lens=32)
        c.pov.at(c.t0 + 0.05, k + V((0.72, -0.32, 0.0)), None, max(0.6, c.t1 - c.t0), lens=33)
    else:   # über ihre Schulter (vor dem Regal an der Ostwand)
        c.pov.at(c.t0, k + V((1.25, -0.38, 0.02)), k + V((0, 0, -0.12)), 0.01, lens=28)
        c.pov.at(c.t0 + 0.05, k + V((1.18, -0.36, 0.02)), None, max(0.6, c.t1 - c.t0), lens=29)


@shot("06a_dran", "praxis", lambda T: T.S("p06"))
def s06a(c):
    """„Dann du. Sie guckt nicht mal hoch.“ – über deine Schulter: sie tippt, schaut nur auf den Monitor."""
    g, e = theke(c)
    c.pov.shake = 0.3
    cam_empfang(c)


@shot("07a_alt", "praxis", lambda T: T.S("s01"))
def s07a(c):
    """„Wie alt ist er denn?“ – sie nah, tippt, ohne aufzusehen."""
    g, e = theke(c)
    e.say(c.S("s01"), c.env("s01"))
    c.pov.shake = 0.25
    cam_empfang(c, nah=True)


@shot("07b_26", "praxis", lambda T: T.S("p07"))
def s07b(c):
    """„Sechsundzwanzig.“ – du, stolz."""
    g, e = theke(c)
    g.say(c.S("p07"), c.env("p07"))
    c.pov.shake = 0.3
    cam_du(c)


@shot("07c_geimpft", "praxis", lambda T: T.S("s02"))
def s07c(c):
    """„Ist er geimpft?“ – sie."""
    g, e = theke(c)
    e.say(c.S("s02"), c.env("s02"))
    c.pov.shake = 0.25
    cam_empfang(c, nah=True)


@shot("07d_alles", "praxis", lambda T: T.S("p08"))
def s07d(c):
    """„Gegen alles.“ – du, Faust hoch, todernst."""
    g, e = theke(c)
    g.arm(c.t0, "l", "faust", 0.2)
    g.eyes(c.t0, "schmal", 0.01)
    g.say(c.S("p08"), c.env("p08"))
    c.pov.shake = 0.3
    cam_du(c, nah=True)


@shot("07e_stubenrein", "praxis", lambda T: T.S("s03"))
def s07e(c):
    """„Ist er stubenrein?“ – sie (immer noch tippend)."""
    g, e = theke(c)
    e.say(c.S("s03"), c.env("s03"))
    c.pov.shake = 0.25
    cam_empfang(c)


@shot("07f_meistens", "praxis", lambda T: T.S("p09"))
def s07f(c):
    """„Meistens. Du bist so fucking high.“ – du schaust kurz zur Seite, dann Refrain: Augen auf, Grinsen."""
    g, e = theke(c)
    k = kopf("Gamer", KUNDE)
    g.look(c.t0, k + V((-0.3, -1.0, -0.2)), 0.2)
    g.say(c.W("p09", 0), c.env_teil("p09", 0, 0)[int((c.W("p09", 0) - c.S("p09")) * 30):])
    t_h = c.W("p09", 5)
    g.look(c.W("p09", 1) - 0.1, "cam", 0.2)
    refrain_schlag(c, g, t_h)
    c.pov.shake = 0.35
    c.pov.at(c.t0, k + V((0.82, -0.3, 0.0)), k + V((0, 0, -0.06)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, k + V((0.66, -0.26, 0.0)), k + V((0, 0, -0.03)), max(0.6, t_h - c.t0), lens=32)


# ================================================================== Behandlungszimmer
@shot("10a_poster", "praxis", lambda T: T.S("p10"))
def s10a(c):
    """„Im Behandlungszimmer hängen Poster. Zecken. Flöhe. Würmer.“ – du stehst vor der Wand, die Kamera springt
    von Poster zu Poster."""
    bz(c)
    g = figur(c, "Gamer", (BX + 1.55, 1.55), heading((BX + 1.55, 1.55), (BX, 2.4)), look=V((BX, 2.4, 1.72)))
    g.eyes(c.t0, "halb", 0.01)
    flach(c)
    y = PX.BY_[1]
    z = PX.POSTER_Z
    c.pov.at(c.t0, (BX + 0.3, y - 3.2, 1.55), (BX + 0.4, y, z - 0.1), 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, (BX + 0.3, y - 3.0, 1.55), None, max(0.6, c.W("p10", 4) - c.t0), lens=21)
    for k, (x, _d) in enumerate(PX.POSTER_BZ):
        t = c.W("p10", 4 + k)
        c.pov.at(t - 0.04, (x, y - 1.45, z - 0.05), (x, y, z), 0.12, lens=26)


@shot("10b_praxis", "praxis", lambda T: T.W("p10", 7))
def s10b(c):
    """„Krasse scheiß Praxis.“ – du nah, angewidert (die Würmer im Rücken)."""
    bz(c)
    pos = (BX + 1.55, 1.55)
    g = figur(c, "Gamer", pos, heading(pos, (BX + 0.6, -0.5)), look="cam")
    g.eyes(c.t0, "schmal", 0.01)
    g.brow(c.t0, "boese", 0.01)
    g.mund(c.t0, "schock", 0.01)
    c.pov.shake = 0.35
    k = kopf("Gamer", pos)
    c.pov.at(c.t0, k + V((-0.45, -0.75, -0.02)), k + V((0, 0, -0.06)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, k + V((-0.4, -0.66, -0.02)), None, max(0.6, c.t1 - c.t0), lens=31)


@shot("11a_doktor", "praxis", lambda T: T.S("p11"))
def s11a(c):
    """„Der Doktor guckt dich an. Sehr lange. Dann sagt er:“ – Dr. Krause steht in der Tür, starrt dich an;
    du starrst zurück (über deine Schulter, langsame Fahrt auf ihn)."""
    bz(c, tuer=92.0)
    tz = figur(c, "Tierarzt", T_TUER, heading(T_TUER, G_BZ), look=kopf("Gamer", G_BZ), augen="schmal",
               braue="skeptisch")
    tz.idle = 0.2
    tz.arm(c.t0, "beide", "stehen", 0.01)
    g = figur(c, "Gamer", G_BZ, heading(G_BZ, T_TUER), look=kopf("Tierarzt", T_TUER))
    g.eyes(c.t0, "halb", 0.01)
    g.idle = 0.3
    t_l = c.W("p11", 5)
    tz.eyes(t_l, "riesig", 0.6)
    k = kopf("Tierarzt", T_TUER)
    c.pov.shake = 0.2
    c.pov.at(c.t0, kopf("Gamer", G_BZ) + V((0.35, -0.5, 0.05)), k + V((0, 0, -0.2)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, k + V((1.05, -0.28, -0.03)), k + V((0, 0, -0.05)), max(0.8, c.t1 - c.t0), lens=32)


@shot("12a_sitz", "praxis", lambda T: T.S("t01"))
def s12a(c):
    """„Sitz.“ – Dr. Krause zeigt auf den Boden."""
    bz(c, tuer=92.0)
    tz = figur(c, "Tierarzt", T_BZ, heading(T_BZ, G_BZ), look=kopf("Gamer", G_BZ), augen="schmal", braue="boese")
    tz.arm(c.t0, "r", "runter_zeigen", 0.15)
    tz.say(c.S("t01"), c.env("t01"))
    g = figur(c, "Gamer", G_BZ, heading(G_BZ, T_BZ), look=kopf("Tierarzt", T_BZ))
    g.eyes(c.t0, "halb", 0.01)
    c.pov.shake = 0.25
    mx = (T_BZ[0] + G_BZ[0]) / 2 + 0.04
    c.pov.at(c.t0, (mx, -2.25, 1.38), (mx, -0.35, 1.12), 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, (mx, -2.2, 1.37), None, max(0.6, c.t1 - c.t0), lens=20)


@shot("12b_sitzt", "praxis", lambda T: T.S("p12"))
def s12b(c):
    """„Du sitzt.“ – zack, du sitzt auf dem Boden wie ein Hund, Hundeblick nach oben."""
    bz(c, tuer=92.0)
    tz = figur(c, "Tierarzt", T_BZ, heading(T_BZ, G_BZ), look=kopf("Gamer_s", G_BZ, -0.46), augen="schmal")
    tz.arm(c.t0, "r", "runter_zeigen", 0.01)
    g = figur(c, "Gamer_s", G_BZ, heading(G_BZ, T_BZ), look=kopf("Tierarzt", T_BZ), z=-0.46)
    g.eyes(c.t0, "hundeblick", 0.01)
    g.arm(c.t0, "beide", "sitzen", 0.01)
    c.pov.stoss(c.t0 + 0.02, 0.02, 0.4)
    c.pov.shake = 0.25
    k = kopf("Gamer_s", G_BZ, -0.46)
    kt = kopf("Tierarzt", T_BZ)
    c.pov.at(c.t0, kt + V((0.12, -0.42, 0.12)), k + V((0, 0, -0.12)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, kt + V((0.2, -0.42, 0.08)), None, max(0.6, c.t1 - c.t0), lens=29)


@shot("13a_brav", "praxis", lambda T: T.S("t02"))
def s13a(c):
    """„Braver Junge.“ – er tätschelt dir den Kopf; du grinst mit Hundeblick."""
    bz(c, tuer=92.0)
    pos_t = (G_BZ[0] - 0.5, G_BZ[1] + 0.02)
    tz = figur(c, "Tierarzt", pos_t, heading(pos_t, G_BZ), look=kopf("Gamer_s", G_BZ, -0.46), augen="wach")
    tz.bend(c.t0, (16.0, 0.0), 0.3)
    tz.arm(c.t0, "r", "runter_zeigen", 0.01)
    tz.say(c.S("t02"), c.env("t02"))
    c.wackel(tz.o["schulter_r"].name, 0, c.t0 + 0.1, c.t1, 8.0, 3.0)
    g = figur(c, "Gamer_s", G_BZ, heading(G_BZ, pos_t), look=kopf("Tierarzt", pos_t), z=-0.46)
    g.eyes(c.t0, "hundeblick", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    g.arm(c.t0, "beide", "sitzen", 0.01)
    c.pov.shake = 0.25
    m = V(((G_BZ[0] + pos_t[0]) / 2, G_BZ[1], 1.05))
    c.pov.at(c.t0, m + V((0.15, -1.75, 0.1)), m + V((0, 0, -0.05)), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, m + V((0.12, -1.6, 0.1)), None, max(0.6, c.t1 - c.t0), lens=23)


@shot("13b_leckerli", "praxis", lambda T: T.S("p13"))
def s13b(c):
    """„Er gibt dir ein Leckerli. Schmeckt nach Rind.“ – er hält dir einen Knochen hin, du schnappst ihn und kaust."""
    bz(c, tuer=92.0)
    pos_t = (G_BZ[0] - 0.5, G_BZ[1] + 0.02)
    tz = figur(c, "Tierarzt", pos_t, heading(pos_t, G_BZ), look=kopf("Gamer_s", G_BZ, -0.46), augen="wach")
    tz.bend(c.t0, (12.0, 0.0), 0.01)
    tz.arm(c.t0, "r", "geben", 0.25)
    t_n = c.W("p13", 4) + 0.1                    # bei „Leckerli“ schnappst du zu
    tz.arm(t_n + 0.2, "r", "stehen", 0.4)
    tz.bend(t_n + 0.2, (0.0, 0.0), 0.4)
    c.halte("Tierarzt", "r", "leckerli")
    c.halte("Gamer_s", "r", "leckerli")
    c.skal("handleckerli_Tierarzt_r", [(c.t0, 1.0), (t_n, 1.0), (t_n + 0.02, 0.001)], ease="linear")
    c.skal("handleckerli_Gamer_s_r", [(c.t0, 0.001), (t_n, 0.001), (t_n + 0.02, 1.0)], ease="linear")
    g = figur(c, "Gamer_s", G_BZ, heading(G_BZ, pos_t), look=V((pos_t[0] + 0.2, pos_t[1], 1.0)), z=-0.46)
    g.eyes(c.t0, "hundeblick", 0.01)
    g.arm(c.t0, "l", "sitzen", 0.01)
    g.arm(c.t0, "r", "sitzen", 0.01)
    g.arm(t_n - 0.15, "r", "essen", 0.15)
    t_k = c.W("p13", 5)
    g.say(t_k - 0.1, kauen(t_k - 0.1, c.t1 - t_k + 1.0))
    g.eyes(t_k, "halb", 0.2)
    g.look(t_k, "cam", 0.3)
    c.pov.shake = 0.3
    k = kopf("Gamer_s", G_BZ, -0.46)
    c.pov.at(c.t0, k + V((0.1, -1.2, 0.3)), k + V((-0.3, 0, 0.1)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, k + V((0.12, -1.05, 0.25)), k + V((-0.2, 0, 0.05)), max(0.6, c.t1 - c.t0), lens=25)


@shot("13c_refrain", "praxis", lambda T: T.W("p13", 8))
def s13c(c):
    """„Du bist so fucking high.“ – nah: du kaust, Knochen in der Hand, Augen auf, Grinsen."""
    bz(c, tuer=92.0)
    pos_t = (G_BZ[0] - 0.5, G_BZ[1] + 0.02)
    tz = figur(c, "Tierarzt", pos_t, heading(pos_t, G_BZ), look=kopf("Gamer_s", G_BZ, -0.46), augen="schmal")
    c.halte("Gamer_s", "r", "leckerli")
    g = figur(c, "Gamer_s", G_BZ, heading(G_BZ, pos_t), look="cam", z=-0.46)
    g.eyes(c.t0, "halb", 0.01)
    g.arm(c.t0, "r", "essen", 0.01)
    g.arm(c.t0, "l", "sitzen", 0.01)
    g.say(c.t0, kauen(c.t0, c.t1 - c.t0 + 1.0))
    t_h = c.W("p13", 12)
    refrain_schlag(c, g, t_h)
    c.pov.shake = 0.4
    k = kopf("Gamer_s", G_BZ, -0.46)
    c.pov.at(c.t0, k + V((0.3, -0.8, 0.12)), k + V((0, 0, -0.04)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, k + V((0.22, -0.58, 0.1)), k + V((0, 0, -0.02)), max(0.6, t_h - c.t0), lens=30)


# ================================================================== die Pointe
@shot("14a_hund", "praxis", lambda T: T.S("t03"))
def s14a(c):
    """„Und… wo ist denn der Hund?“ – er schaut sich im Zimmer um, dann zu dir runter."""
    bz(c, tuer=92.0)
    pos_t = (G_BZ[0] - 0.62, G_BZ[1] + 0.05)
    tz = figur(c, "Tierarzt", pos_t, heading(pos_t, G_BZ), look=V((pos_t[0] + 0.6, -2.2, 0.5)), augen="wach",
               braue="sorge")
    tz.say(c.S("t03"), c.env("t03"))
    tz.look(c.t0, V((pos_t[0] + 0.6, -2.2, 0.5)), 0.01)
    tz.look(c.t0 + 0.55, V((pos_t[0] - 0.4, -2.0, 0.5)), 0.35)
    tz.look(c.W("t03", 4), kopf("Gamer_s", G_BZ, -0.46), 0.3)
    g = figur(c, "Gamer_s", G_BZ, heading(G_BZ, pos_t), look=kopf("Tierarzt", pos_t), z=-0.46)
    g.eyes(c.t0, "halb", 0.01)
    g.arm(c.t0, "beide", "sitzen", 0.01)
    c.pov.shake = 0.25
    k = kopf("Tierarzt", pos_t)
    c.pov.at(c.t0, k + V((0.75, -0.9, -0.45)), k + V((0, 0, -0.05)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, k + V((0.68, -0.82, -0.42)), None, max(0.6, c.t1 - c.t0), lens=27)


@shot("14b_keinen", "praxis", lambda T: T.S("p14"))
def s14b(c):
    """„Du hast keinen Hund.“ – du auf dem Boden, schaust dich auch um, leerer Blick."""
    bz(c, tuer=92.0)
    pos_t = (G_BZ[0] - 0.62, G_BZ[1] + 0.05)
    # der Doktor steht hinter der Kamera (nicht im Bild)
    g = figur(c, "Gamer_s", G_BZ, heading(G_BZ, pos_t), look=V((G_BZ[0] - 0.3, 1.8, 0.6)), z=-0.46)
    g.eyes(c.t0, "leer", 0.01)
    g.arm(c.t0, "beide", "sitzen", 0.01)
    g.look(c.t0 + 0.5, "cam", 0.3)        # leerer Blick in die Kamera
    g.look(c.t1 - 0.35, kopf("Tierarzt", pos_t), 0.25)
    c.pov.shake = 0.3
    k = kopf("Gamer_s", G_BZ, -0.46)      # von vorn, leicht von oben (aus Sicht des Doktors)
    c.pov.at(c.t0, k + V((-0.82, 0.12, 0.3)), k + V((0, 0, -0.1)), 0.01, lens=27)
    c.pov.at(c.t0 + 0.05, k + V((-0.74, 0.1, 0.27)), None, max(0.6, c.t1 - c.t0), lens=28)


@shot("14c_tierarzt", "praxis", lambda T: T.S("t04"))
def s14c(c):
    """„Junge… ich bin Tierarzt.“ – ganz nah auf Dr. Krause, müde, todernst; langsame Fahrt."""
    bz(c, tuer=92.0)
    pos_t = (G_BZ[0] - 0.62, G_BZ[1] + 0.05)
    tz = figur(c, "Tierarzt", pos_t, heading(pos_t, G_BZ), look="cam", augen="schmal", braue="skeptisch")
    tz.idle = 0.15
    tz.say(c.S("t04"), c.env("t04"))
    c.a["Tierarzt"].arm(c.t0, "beide", "verschraenkt", 0.01)
    g = figur(c, "Gamer_s", G_BZ, heading(G_BZ, pos_t), look=kopf("Tierarzt", pos_t), z=-0.46)
    g.arm(c.t0, "beide", "sitzen", 0.01)
    flach(c)
    k = kopf("Tierarzt", pos_t)
    c.pov.at(c.t0, k + V((0.45, -0.95, -0.18)), k + V((0, 0, -0.1)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, k + V((0.3, -0.66, -0.1)), k + V((0, 0, -0.05)), max(0.8, c.t1 - c.t0), lens=32)


# ================================================================== Heimweg mit Halsband
@shot("15a_heim", "praxis", lambda T: T.S("p15"))
def s15a(c):
    """„Du gehst heim. Mit Halsband.“ – die Glastür geht auf, du kommst heraus, rotes Halsband um den Hals,
    stolz wie ein Hund nach dem Tierarzt."""
    praxis_zu(c)
    c.dreh("a_tuer", 2, [(c.t0, 0.0), (c.t0 + 0.05, 0.0), (c.t0 + 0.45, -80.0)], ease="out")
    tx = PX.TUER_A[0]
    g = figur(c, "Gamer", (tx, FY + 0.2), 0.0, look="cam")
    g.eyes(c.t0, "halb", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    g.move(c.t0 + 0.15, c.t1 + 0.6, (tx - 0.35, FY - 1.9, 0.0), walk=True)
    c.halte("Gamer", "hals", "halsband")
    c.pov.shake = 0.3
    c.pov.at(c.t0, (tx + 0.2, FY - 3.6, 1.5), (tx - 0.1, FY - 0.6, 1.4), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, (tx + 0.15, FY - 3.4, 1.5), (tx - 0.2, FY - 1.0, 1.4), max(0.6, c.t1 - c.t0), lens=25)


@shot("15b_halsband", "praxis", lambda T: T.W("p15", 5))
def s15b(c):
    """„Gegen Zecken. Hält sechs Monate.“ – nah: du zupfst stolz am Halsband; hinter dir rutscht der Schnee vom
    Schild: TIERARZT."""
    praxis_zu(c)
    pos = (AX + 0.05, FY - 1.75)
    g = figur(c, "Gamer", pos, 15.0, look="cam")
    g.eyes(c.t0, "halb", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    g.arm(c.t0, "r", "brust_zeigen", 0.2)
    c.halte("Gamer", "hals", "halsband")
    t_s = c.W("p15", 7)
    sx, sy, sz = PX.SCHNEE_TIER
    c.schieb("schnee_tier", [(c.t0, (sx, sy, sz)), (t_s, (sx, sy, sz)), (t_s + 0.25, (sx, sy - 0.12, sz - 0.25)),
                             (t_s + 0.6, (sx + 0.05, sy - 0.45, sz - 2.6))], ease="in")
    c.dreh("schnee_tier", 0, [(c.t0, 0.0), (t_s, 0.0), (t_s + 0.6, -60.0)], ease="in")
    c.pov.shake = 0.3
    k = kopf("Gamer", pos)
    c.pov.at(c.t0, k + V((0.45, -1.45, 0.05)), k + V((-0.5, 0, 0.25)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, k + V((0.42, -1.35, 0.05)), None, max(0.6, c.t1 - c.t0), lens=24)


@shot("15c_refrain", "praxis", lambda T: T.W("p15", 10))
def s15c(c):
    """„Du bist so fucking high.“ – du mit Halsband vor dem Schild TIERARZT, Refrain mit Zoom."""
    c.dreh("a_tuer", 2, [(c.t0, 0.0)])
    c.schieb("schnee_tier", [(c.t0, WEG)])
    pos = (AX + 0.05, FY - 1.75)
    g = figur(c, "Gamer", pos, 15.0, look="cam")
    g.eyes(c.t0, "halb", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    c.halte("Gamer", "hals", "halsband")
    t_h = c.W("p15", 14)
    refrain_schlag(c, g, t_h)
    c.pov.shake = 0.4
    k = kopf("Gamer", pos)
    c.pov.at(c.t0, k + V((0.5, -1.9, -0.05)), k + V((-0.55, 0, 0.3)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, k + V((0.35, -1.3, -0.02)), k + V((-0.35, 0, 0.18)), max(0.6, t_h - c.t0), lens=26)
