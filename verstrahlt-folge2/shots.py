"""Einstellungen für SO HIGH · Folge 2 „Der Nikolaus“ (schnelle Schnitte, etwa ein Bild je Satz, viele Gesichter nah).

Jede Einstellung beginnt zu einer Zeit aus der Zeitleiste (Abschnitt-Start S, Wortbeginn W) und läuft bis zur nächsten.
Kopfhöhen: stehender Gamer Kopfmitte z ≈ 1,65, sitzend ≈ 1,29; Nikolaus (Müllmann, h 1,08) ≈ 1,76.
fx: Effekte im Schnitt („spion“: Blick durch den Türspion, „rotgruen“: Gesicht im Licht der Lichterkette).
"""
import math

from mathutils import Vector

import set_flur as F
import set_strasse as SS
import set_zimmer as Z

SHOTS = []
V = Vector
WEG = (0.0, -80.0, -40.0)
AN, AUS = (0.0, 0.0, 0.0), (0.0, 0.0, -60.0)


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


def kopf(pos, sitzt=False, z0=0.0):
    return V((pos[0], pos[1], (1.29 if sitzt else 1.65) + z0))


NIKO_Z = 1.76


def nkopf(pos):
    return V((pos[0], pos[1], NIKO_Z))


# ------------------------------------------------------------------ Positionen
SITZ = Z.SITZ                                   # Gamer_s, rot 180 (Blick zum Schreibtisch)
G_FENSTER = (-1.55, 0.45)                       # am Fenster (Blick −X, rot −90)
ROLL_ZU = (Z.FENSTER[0] - 0.02, Z.FENSTER[1], Z.F_U + Z.F_H / 2)
ROLL_OFFEN = (Z.FENSTER[0] - 0.02, Z.FENSTER[1], Z.F_U + Z.F_H / 2 + Z.ROLL_AUF)
TUER_AUS = (0.0, -0.4)                          # vor der Haustür (Straße)
TUER_IN = (0.0, 0.42)                           # im Türrahmen (Straße)
STIEFEL = (SS.MATTE[0] + 0.05, SS.MATTE[1] + 0.05)
N_KLINGEL = (0.62, -0.68)                       # Nikolaus an der Klingel (rot 180)
N_TUER = (0.08, -0.8)                           # Nikolaus vor der Tür, Blick zum Türspion (rot 180)
SPION_AUSSEN = V((0.0, -0.06, SS.SPION_Z))      # Kamera am Türspion (Blick nach draußen)
N_BOSS = (3.2, -9.45)                           # unter der Laterne gegenüber (Mast genau hinter ihm)
N_LICHTER = (0.9, -10.9)                        # vor dem Haus mit der Lichterkette
F_HINTER = (0.0, 0.62)                          # Flur: hinter der Barrikade (rot 0: Blick zur Tür)
F_SPION = (0.0, 0.45)                           # Flur: an der Tür (vorgebeugt)


def gamer_s(c, look="cam", schwank=1.5):
    g = c.a["Gamer_s"]
    g.place((SITZ[0], SITZ[1], 0.0), 180)
    g.schwank = schwank
    g.look(c.t0, look, 0.01)
    return g


def gamer(c, pos, rot, look=None, schwank=1.2, z=0.0):
    g = c.a["Gamer"]
    g.place((pos[0], pos[1], z), rot)
    g.schwank = schwank
    g.look(c.t0, look, 0.01)
    return g


def niko(c, pos, rot, look=None):
    n = c.a["Nikolaus"]
    n.place((pos[0], pos[1], 0.0), rot)
    n.look(c.t0, look, 0.01)
    n.arm(c.t0, "l", "sack", 0.01)
    n.mouth_closed = 0.8
    return n


def roll(c, offen=False):
    c.schieb("rollladen", [(c.t0, ROLL_OFFEN if offen else ROLL_ZU)])


def zimmer_anfang(c):
    """Anfang: Stiefel und Papierchen gibt es noch nicht."""
    c.schieb("stiefel", [(c.t0, WEG)])
    c.schieb("papierchen", [(c.t0, WEG)])


def lichter(c):
    """Lichterkette gegenüber: aus bis „Gegenüber blinken …“, dann Wechselblinken; auf „Rot. Grün. Rot. Grün.“ genau
    im Takt der Wörter; danach blinkt sie weiter bis zum Ende."""
    t9 = c.S("p09")
    w = [c.W("p09", k) for k in range(4, 9)]
    ev = [(-10.0, False, False)]
    t, flip = t9 + 0.05, True
    while t < w[0] - 0.08:
        ev.append((t, flip, not flip))
        flip = not flip
        t += 0.3
    ev += [(w[0], True, False), (w[1], False, True), (w[2], True, False), (w[3], False, True)]
    t, flip = w[4], True
    while t < c.t1 + 1.0:
        ev.append((t, flip, not flip))
        flip = not flip
        t += 0.42
    for grp, idx in (("lichter_rot", 1), ("lichter_gruen", 2)):
        keys = []
        for e in ev:
            val = AN if e[idx] else AUS
            if keys:
                keys.append((e[0] - 0.002, keys[-1][1]))
            keys.append((e[0], val))
        c.schieb(grp, keys, ease="linear")


def bart_spricht(c, lid):
    """Der Kostümbart wippt beim Sprechen mit (der Mund ist darunter versteckt)."""
    env = c.env(lid)
    t0 = c.S(lid)
    keys = [(c.t0, (0.0, 0.0, 0.0))]
    for i, e in enumerate(env):
        keys.append((t0 + i / 30.0, (0.0, -0.004 * min(1.0, e), -0.016 * min(1.0, e))))
    keys.append((t0 + len(env) / 30.0 + 0.05, (0.0, 0.0, 0.0)))
    c.schieb_rel("Nikolaus_bart", keys, ease="linear")


BART_UNTEN = (0.0, -0.035, -0.25)               # Bart heruntergerutscht (relativ)


def bart_unten(c, t=None, dauer=0.45):
    if t is None:
        c.schieb_rel("Nikolaus_bart", [(c.t0, BART_UNTEN)])
        c.dreh("Nikolaus_bart", 0, [(c.t0, -20.0)])
    else:
        c.schieb_rel("Nikolaus_bart", [(c.t0, (0, 0, 0)), (t, (0, 0, 0)), (t + dauer * 0.4, (0.0, -0.02, -0.06)),
                                       (t + dauer, BART_UNTEN)], ease="in")
        c.dreh("Nikolaus_bart", 0, [(c.t0, 0.0), (t, 0.0), (t + dauer, -20.0)], ease="in")


def mond_hinter(c, cam, ziel, abstand=170.0, hoch=0.0):
    """Mond auf die Verlängerung Kamera -> Ziel legen (steht im Bild hinter dem Ziel)."""
    d = (V(ziel) - V(cam)).normalized()
    p = V(cam) + d * abstand + V((0, 0, hoch))
    c.schieb("mond", [(c.t0, tuple(p))])


# ================================================================== ZIMMER (Anfang)
@shot("00a_refrain", "zimmer", lambda T: 0.0)
def s00a(c):
    """„Du bist so fucking high.“ – Gesicht nah, vom Monitor aus, langsamer Ranzoom (wie Folge 1)."""
    zimmer_anfang(c)
    roll(c)
    g = gamer_s(c)
    g.bend(c.t0, (-4.0, 0.0), 0.01)
    k = kopf(SITZ, True)
    c.pov.shake = 0.35
    c.pov.at(c.t0, (0.07, 1.55, 1.34), k + V((0, 0.12, 0.0)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, None, None, 2.2, lens=36)


@shot("00b_zimmer", "zimmer", lambda T: T.W("p01", 5))
def s00b(c):
    """„Tag fünf. Immer noch null Schlaf.“ – das ganze Zimmer, er hängt im Stuhl."""
    zimmer_anfang(c)
    roll(c)
    g = gamer_s(c, look=(0.36, 1.78, 1.13), schwank=2.2)
    g.bend(c.t0, (-10.0, 6.0), 0.01)
    g.arm(c.t0, "beide", "tisch", 0.01)
    g.eyes(c.t0, "leer", 0.01)
    c.pov.shake = 0.6
    c.pov.at(c.t0, (1.42, 1.98, 1.78), (-0.35, 0.55, 0.62), 0.01, lens=17)
    c.pov.at(c.t0 + 0.05, (1.30, 1.90, 1.70), None, 2.6)


@shot("02_fenster", "zimmer", lambda T: T.S("p02"))
def s02(c):
    """„Draußen ist es dunkel. Um halb fünf.“ – er zieht den Rollladen hoch: draußen Nacht, Schnee, Fenster gegenüber."""
    zimmer_anfang(c)
    lichter(c)
    g = gamer(c, G_FENSTER, -90.0, look=(-8.0, 0.4, 1.6), schwank=0.8)
    g.arm(c.t0, "r", "kabel", 0.01)
    g.arm(c.t0 + 0.9, "r", "stehen", 0.4)
    t_hoch = c.t0 + 0.1
    c.schieb("rollladen", [(c.t0, ROLL_ZU), (t_hoch, ROLL_ZU), (t_hoch + 0.8, ROLL_OFFEN)], ease="out")
    c.pov.shake = 0.5
    c.pov.at(c.t0, (-0.62, 0.0, 1.78), (-6.0, 0.75, 1.75), 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, (-0.75, 0.05, 1.76), None, 2.2)


@shot("02b_triumph", "zimmer", lambda T: T.W("p02", 7))
def s02b(c):
    """„Die Drecks-Sonne hat endlich aufgegeben.“ – Siegerfaust am Fenster, zufriedener Blick nach draußen."""
    zimmer_anfang(c)
    roll(c, offen=True)
    lichter(c)
    g = gamer(c, G_FENSTER, -90.0, look=(-8.0, 0.2, 3.0), schwank=0.6)
    g.arm(c.t0 + 0.1, "l", "faust", 0.25)
    g.brow(c.t0, "skeptisch", 0.01)
    g.eyes(c.t0, "halb", 0.01)
    g.look(c.W("p02", 10), "cam", 0.3)
    c.pov.shake = 0.4
    k = kopf(G_FENSTER)
    c.pov.at(c.t0, (-1.98, 0.98, 1.6), k + V((-0.1, 0.0, 0.02)), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, (-1.98, 0.9, 1.62), None, 1.8)


# ================================================================== FLUR / STRASSE: Klopfen, Stiefel
@shot("03_klopf", "flur", lambda T: T.S("p03"))
def s03(c):
    """„Dann klopft es. Dreimal.“ – Flur, er erstarrt, die Haustür bebt bei jedem Klopfen."""
    c.schieb("barrikade", [(c.t0, WEG)])
    c.schieb("barrikade_letzte", [(c.t0, WEG)])
    g = gamer(c, (-0.25, 1.55), 0.0, look=(0.0, 0.0, 1.4), schwank=0.3)
    g.eyes(c.W("p03", 1), "auf", 0.1)
    g.brow(c.W("p03", 1), "schreck", 0.1)
    for t in klopfzeiten(c):
        c.wackel("haustuer", 2, t, t + 0.16, 1.4, 22.0)
    c.pov.shake = 0.4
    c.pov.at(c.t0, (0.72, 2.95, 1.55), (-0.05, 0.0, 1.2), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, (0.68, 2.75, 1.52), None, 2.0)
    for t in klopfzeiten(c):
        c.pov.stoss(t, 0.006, 0.25)


def klopfzeiten(c):
    """Drei Klopfer: auf „klopft“, auf „Dreimal“ und kurz danach."""
    a = c.W("p03", 1)
    b = c.W("p03", 3)
    return [a, b, b + 0.3]


@shot("03b_stiefel", "strasse", lambda T: T.W("p03", 4))
def s03b(c):
    """„Vor deiner Tür steht ein fucking Stiefel.“ – flach vom Gehweg: Stiefel vorn, die Tür geht auf, er lugt raus."""
    lichter(c)
    t_auf = c.t0 + 0.1
    c.dreh("haustuer", 2, [(c.t0, 0.0), (t_auf, 0.0), (t_auf + 0.55, 70.0)], ease="out")
    g = gamer(c, (0.12, 0.55), 0.0, look=(STIEFEL[0], STIEFEL[1], 0.2), schwank=0.6)
    g.bend(c.t0, (12.0, 0.0), 0.01)
    g.bend(t_auf + 0.5, (18.0, 0.0), 0.5)          # beugt sich zum Stiefel vor
    g.eyes(c.t0, "halb", 0.01)
    g.brow(c.t0 + 0.6, "skeptisch", 0.2)
    g.move(t_auf + 0.15, t_auf + 0.9, (0.1, 0.22, 0.0), walk=True)
    c.pov.shake = 0.5
    # flach über dem Gehweg, leicht von rechts: Stiefel links unten im sicheren Bereich (über der TikTok-Beschreibung,
    # neben den Untertiteln), er rechts in der Tür
    c.pov.at(c.t0, (1.1, -2.3, 0.3), (0.2, 0.0, 0.54), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, (1.08, -2.24, 0.3), None, 2.0)


@shot("04_schoko", "strasse", lambda T: T.S("p04"))
def s04(c):
    """„Voll mit Schokolade.“ – ganz nah: Schoko-Nikolaus, Mandarinen, Goldtaler."""
    lichter(c)
    c.dreh("haustuer", 2, [(c.t0, 70.0)])
    gamer(c, TUER_IN, 0.0)
    c.a["Gamer"].place(WEG, 0)
    c.pov.shake = 0.25
    ziel = V((STIEFEL[0] + 0.01, STIEFEL[1] + 0.02, 0.3))
    c.pov.at(c.t0, (0.36, -0.92, 0.62), ziel, 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, (0.3, -0.8, 0.58), None, 1.6, lens=36)


@shot("04b_niemand", "strasse", lambda T: T.W("p04", 3))
def s04b(c):
    """„Niemand schenkt dir was. Niemand.“ – von unten: er starrt misstrauisch auf den Stiefel."""
    lichter(c)
    c.dreh("haustuer", 2, [(c.t0, 70.0)])
    g = gamer(c, (0.05, 0.2), 0.0, look=(STIEFEL[0], STIEFEL[1], 0.25), schwank=0.5)
    g.bend(c.t0, (10.0, 0.0), 0.01)
    g.brow(c.t0, "boese", 0.01)
    g.eyes(c.t0, "halb", 0.01)
    g.look(c.W("p04", 7), "cam", 0.2)
    c.pov.shake = 0.35
    c.pov.at(c.t0, (0.22, -0.82, 0.5), (0.05, 0.05, 1.6), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, (0.2, -0.72, 0.52), None, 1.6)


@shot("04c_falle", "strasse", lambda T: T.W("p04", 8))
def s04c(c):
    """„Das ist eine Falle.“ – sein Blick: Crash-Zoom auf den Stiefel."""
    lichter(c)
    c.dreh("haustuer", 2, [(c.t0, 70.0)])
    gamer(c, TUER_IN, 0.0)
    c.a["Gamer"].place(WEG, 0)
    c.pov.shake = 0.6
    ziel = V((STIEFEL[0], STIEFEL[1], 0.24))
    c.pov.at(c.t0, (0.02, 0.15, 1.58), ziel, 0.01, lens=22)
    c.pov.at(c.W("p04", 11) - 0.1, None, None, 0.28, lens=62)
    c.pov.stoss(c.W("p04", 11) + 0.18, 0.02, 0.5)


def stiefel_am_ohr(c, pos, rot):
    """Stiefel aufrecht neben dem rechten Ohr, Spitze nach außen (Seitenansicht von vorn)."""
    a = math.radians(rot)
    rechts = V((-math.cos(a), -math.sin(a), 0.0))
    p = kopf(pos) + rechts * 0.24 + V((0.0, 0.0, -0.17))
    c.schieb("stiefel", [(c.t0, tuple(p))])
    c.dreh("stiefel", 2, [(c.t0, rot - 90.0)])


@shot("05_ohr", "strasse", lambda T: T.S("p05"))
def s05(c):
    """„Du hältst dein Ohr dran. Er tickt nicht. Noch nicht.“ – er hält den Stiefel ans Ohr und lauscht."""
    lichter(c)
    c.dreh("haustuer", 2, [(c.t0, 70.0)])
    stiefel_am_ohr(c, TUER_AUS, 20.0)
    g = gamer(c, TUER_AUS, 20.0, look=(-1.0, -3.0, 1.4), schwank=0.0)
    g.arm(c.t0, "r", "stiefel_ohr", 0.01)
    g.eyes(c.t0, "zu", 0.01)
    g.brow(c.t0, "sorge", 0.01)
    g.eyes(c.W("p05", 8), "auf", 0.1)
    g.brow(c.W("p05", 8), "schreck", 0.1)
    c.pov.shake = 0.35
    k = kopf(TUER_AUS)
    c.pov.at(c.t0, vorn(TUER_AUS, 20.0, 1.05, 1.5) + V((-0.25, 0, 0)), k, 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, vorn(TUER_AUS, 20.0, 0.9, 1.52) + V((-0.25, 0, 0)), None, 2.4)


@shot("05b_refrain", "strasse", lambda T: T.W("p05", 10))
def s05b(c):
    """„Du bist so fucking high.“ (2) – Ranzoom, Stiefel noch am Ohr."""
    lichter(c)
    c.dreh("haustuer", 2, [(c.t0, 70.0)])
    stiefel_am_ohr(c, TUER_AUS, 20.0)
    g = gamer(c, TUER_AUS, 20.0, look="cam", schwank=0.0)
    g.arm(c.t0, "r", "stiefel_ohr", 0.01)
    g.eyes(c.t0, "halb", 0.01)
    c.pov.shake = 0.4
    k = kopf(TUER_AUS)
    c.pov.at(c.t0, vorn(TUER_AUS, 20.0, 0.78, 1.64), k, 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, None, None, 1.3, lens=44)


# ================================================================== STRASSE: der alte Mann
N_WEG0, N_WEG1 = (-11.5, SS.GEGEN_GEH), (-4.2, SS.GEGEN_GEH)


def schleichen(n, t0, t1, p0, p1):
    n.place((p0[0], p0[1], 0.0), heading(p0, p1))
    n.move(t0, t1, (p1[0], p1[1], 0.0), walk=True)
    n.gang = 0.75
    n.bend(t0, (16.0, 0.0), 0.01)
    n.arm(t0, "r", "schleich", 0.01)


def n_pos(t, t0, t1, p0, p1):
    u = min(1.0, max(0.0, (t - t0) / (t1 - t0)))
    u = u * u * (3 - 2 * u)
    return (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u)


def weg_zeiten(c):
    return c.S("p06"), c.W("p06", 15) + 0.4


@shot("06_strasse", "strasse", lambda T: T.S("p06"))
def s06(c):
    """„Auf der Straße schleicht ein alter Mann von Haus zu Haus.“ – über seine Schulter: gegenüber schleicht er."""
    lichter(c)
    c.dreh("haustuer", 2, [(c.t0, 70.0)])
    c.schieb("stiefel", [(c.t0, WEG)])
    g = gamer(c, (0.3, -0.35), heading((0.3, -0.35), (-7.0, -10.0)), look=(-7.0, -10.75, 1.5), schwank=0.3)
    g.bend(c.t0, (6.0, 0.0), 0.01)
    n = c.a["Nikolaus"]
    t0, t1 = weg_zeiten(c)
    schleichen(n, t0, t1, N_WEG0, N_WEG1)
    n.look(c.t0, (-4.0, -0.5, 1.5), 0.01)
    n.look(c.t0 + 1.2, (-10.0, -12.3, 1.5), 0.4)
    n.mouth_closed = 0.8
    c.pov.shake = 0.5
    c.pov.at(c.t0, (0.55, 0.3, 1.85), (-9.2, -10.75, 1.3), 0.01, lens=34)     # er bleibt links der TikTok-Knöpfe
    c.pov.at(c.t0 + 0.05, None, (-7.2, -10.75, 1.3), c.t1 - c.t0)


@shot("06b_rot", "strasse", lambda T: T.W("p06", 9))
def s06b(c):
    """„In Rot.“ – nah: roter Mantel, Gürtel, Schnalle."""
    lichter(c)
    c.dreh("haustuer", 2, [(c.t0, 70.0)])
    gamer(c, TUER_IN, 0.0)
    c.a["Gamer"].place(WEG, 0)
    n = c.a["Nikolaus"]
    t0, t1 = weg_zeiten(c)
    schleichen(n, t0, t1, N_WEG0, N_WEG1)
    n.arm(c.t0, "l", "sack", 0.01)
    p0 = n_pos(c.t0, t0, t1, N_WEG0, N_WEG1)
    p1 = n_pos(c.t1, t0, t1, N_WEG0, N_WEG1)
    rot = heading(N_WEG0, N_WEG1)
    c.pov.shake = 0.4
    c.pov.at(c.t0, vorn(p0, rot, 1.55, 1.15) + V((0, 0.5, 0)), V((p0[0], p0[1], 1.2)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, vorn(p1, rot, 1.35, 1.12) + V((0, 0.5, 0)), V((p1[0], p1[1], 1.2)), c.t1 - c.t0)


@shot("06c_bart", "strasse", lambda T: T.W("p06", 11))
def s06c(c):
    """„Mit Bart.“ – Gesicht nah: weißer Rauschebart, die Augen huschen hin und her."""
    lichter(c)
    c.dreh("haustuer", 2, [(c.t0, 70.0)])
    gamer(c, TUER_IN, 0.0)
    c.a["Gamer"].place(WEG, 0)
    n = c.a["Nikolaus"]
    p = (-5.6, SS.GEGEN_GEH)
    rot = heading(N_WEG0, N_WEG1)
    n.place((p[0], p[1], 0.0), rot)
    n.bend(c.t0, (10.0, 0.0), 0.01)
    n.arm(c.t0, "r", "schleich", 0.01)
    n.arm(c.t0, "l", "sack", 0.01)
    n.mouth_closed = 0.8
    n.look(c.t0, vorn(p, rot, 3.0, 1.7) + V((0, 2.5, 0)), 0.01)
    n.look(c.t0 + 0.35, vorn(p, rot, 3.0, 1.7) + V((0, -2.5, 0)), 0.15)
    n.look(c.t0 + 0.7, vorn(p, rot, 3.0, 1.7) + V((0, 2.5, 0)), 0.15)
    k = nkopf(p) + V((0, 0, -0.06))
    c.pov.shake = 0.3
    c.pov.at(c.t0, vorn(p, rot, 0.78, 1.66) + V((0, 0.2, 0)), k, 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, vorn(p, rot, 0.68, 1.66) + V((0, 0.2, 0)), None, 1.0)


@shot("06d_sack", "strasse", lambda T: T.W("p06", 13))
def s06d(c):
    """„Mit einem riesigen Sack.“ – Untersicht von hinten: der Sack vor dem Mond."""
    lichter(c)
    gamer(c, TUER_IN, 0.0)
    c.a["Gamer"].place(WEG, 0)
    n = c.a["Nikolaus"]
    p = (-4.6, SS.GEGEN_GEH)
    rot = heading(N_WEG0, N_WEG1)
    n.place((p[0], p[1], 0.0), rot)
    n.move(c.t0, c.t1 + 0.6, (p[0] + 0.9, p[1], 0.0), walk=True)
    n.gang = 0.75
    n.bend(c.t0, (16.0, 0.0), 0.01)
    n.arm(c.t0, "r", "schleich", 0.01)
    n.arm(c.t0, "l", "sack", 0.01)
    cam = V((p[0] - 1.25, p[1] + 0.55, 0.25))
    ziel = V((p[0] + 0.1, p[1], 1.75))
    mond_hinter(c, cam, ziel + V((0.0, 0.0, 0.35)))
    c.pov.shake = 0.4
    c.pov.at(c.t0, cam, ziel, 0.01, lens=18)
    c.pov.at(c.t0 + 0.05, cam + V((0.15, 0, 0.02)), None, 1.2, lens=20)


@shot("07_laesst", "strasse", lambda T: T.S("p07"))
def s07(c):
    """„Er nimmt nichts mit. Er lässt was da.“ – an einer Tür gegenüber bückt er sich zum Stiefel, schaut sich um."""
    lichter(c)
    gamer(c, TUER_IN, 0.0)
    c.a["Gamer"].place(WEG, 0)
    n = c.a["Nikolaus"]
    x, y = SS.GEGEN_TUEREN[1]
    p = (x + 0.3, y + 1.0)
    n.place((p[0], p[1], 0.0), 0.0)
    n.arm(c.t0, "l", "sack", 0.01)
    n.arm(c.t0, "r", "greifen", 0.01)
    n.bend(c.t0, (38.0, 0.0), 0.01)
    n.look(c.t0, (x + 0.2, y + 0.4, 0.2), 0.01)
    t_hoch = c.W("p07", 4)
    n.bend(t_hoch, (8.0, 0.0), 0.35)
    n.arm(t_hoch, "r", "schleich", 0.35)
    n.look(t_hoch + 0.2, "cam", 0.3)
    n.mouth_closed = 0.8
    c.pov.shake = 0.4
    c.pov.at(c.t0, (x + 1.6, y + 3.9, 1.3), (x + 0.2, y + 0.6, 0.85), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, (x + 1.5, y + 3.7, 1.3), None, 2.0)


@shot("07b_boss", "strasse", lambda T: T.W("p07", 8))
def s07b(c):
    """„Das ist kein Einbrecher. Das ist der fucking Endgegner.“ – extreme Untersicht unter der Laterne, er dreht
    langsam den Kopf zu dir. (Im Schnitt: Boss-Balken.)"""
    lichter(c)
    gamer(c, TUER_IN, 0.0)
    c.a["Gamer"].place(WEG, 0)
    n = niko(c, N_BOSS, 180.0, look=(-6.0, -8.0, 1.5))
    n.idle = 0.3
    cam = V((N_BOSS[0] - 0.15, N_BOSS[1] + 1.85, 0.28))
    ziel = nkopf(N_BOSS) + V((0, 0, 0.05))
    mond_hinter(c, cam, ziel + V((-0.6, 0.0, 0.9)))
    c.pov.shake = 0.3
    c.pov.at(c.t0, cam, ziel, 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, cam + V((0.0, -0.3, 0.05)), None, c.t1 - c.t0, lens=28)


@shot("07c_endgegner", "strasse", lambda T: T.W("p07", 12))
def s07c(c):
    """„Das ist der fucking Endgegner.“ – nah von unten: er dreht langsam den Kopf zu dir, böser Blick."""
    lichter(c)
    gamer(c, TUER_IN, 0.0)
    c.a["Gamer"].place(WEG, 0)
    n = niko(c, N_BOSS, 180.0, look=(-6.0, -8.0, 1.5))
    n.look(c.t0 + 0.1, "cam", 0.7)
    n.brow(c.t0 + 0.3, "boese", 0.4)
    n.idle = 0.2
    k = nkopf(N_BOSS)
    cam = V((N_BOSS[0] - 0.12, N_BOSS[1] + 1.0, 0.95))
    mond_hinter(c, cam, k + V((-0.3, 0.0, 0.7)))
    c.pov.shake = 0.25
    c.pov.at(c.t0, cam, k + V((0, 0, -0.05)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, cam + V((0.0, -0.18, 0.05)), None, c.t1 - c.t0, lens=36)


# ================================================================== FLUR: Barrikade
@shot("08_barrikade", "flur", lambda T: T.S("p08"))
def s08(c):
    """„Du baust eine Barrikade. Aus vierzig leeren Energy-Dosen.“ – er setzt die letzte Dose auf die Pyramide."""
    g = gamer(c, (0.42, 0.66), -30.0, look=(F.LETZTE[0], F.BARRIKADE_Y, 0.6), schwank=0.2)
    g.bend(c.t0, (34.0, 0.0), 0.01)
    g.arm(c.t0, "r", "greifen", 0.01)
    g.eyes(c.t0, "halb", 0.01)
    g.brow(c.t0, "sorge", 0.01)
    t_setz = c.W("p08", 7) + 0.1
    lx, lz = F.LETZTE
    c.schieb("barrikade_letzte", [(c.t0, (lx + 0.12, 0.44, 0.92)), (t_setz - 0.6, (lx + 0.05, 0.3, lz + 0.16)),
                                  (t_setz - 0.15, (lx + 0.01, F.BARRIKADE_Y, lz + 0.07)),
                                  (t_setz, (lx, F.BARRIKADE_Y, lz + 0.002))], ease="inout")
    g.bend(t_setz + 0.2, (6.0, 0.0), 0.4)
    g.arm(t_setz + 0.2, "r", "stehen", 0.4)
    g.look(t_setz + 0.5, "cam", 0.3)
    c.pov.shake = 0.35
    c.pov.at(c.t0, (-0.85, 1.45, 1.25), (0.1, 0.3, 0.55), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, (-0.8, 1.38, 1.22), None, 2.4)


@shot("08b_refrain", "flur", lambda T: T.W("p08", 8))
def s08b(c):
    """„Du bist so fucking high.“ (3) – hinter der Pyramide, stolz, Ranzoom."""
    g = gamer(c, F_HINTER, 0.0, look="cam", schwank=2.2)
    g.eyes(c.t0, "halb", 0.01)
    c.pov.shake = 0.4
    k = kopf(F_HINTER)
    c.pov.at(c.t0, (0.1, 0.07, 1.05), k + V((0, -0.12, 0.0)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, None, None, 1.3, lens=38)


# ================================================================== LICHTER
@shot("09_lichter", "strasse", lambda T: T.S("p09"))
def s09(c):
    """„Gegenüber blinken scheiß Lichter. Rot. Grün.“ – das Haus gegenüber, die Kette blinkt."""
    lichter(c)
    gamer(c, TUER_IN, 0.0)
    c.a["Gamer"].place(WEG, 0)
    c.pov.shake = 0.5
    c.pov.at(c.t0, (0.5, -2.4, 1.6), (0.45, -12.3, 4.6), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, (0.5, -2.5, 1.6), None, c.t1 - c.t0, lens=55)


@shot("09b_gesicht", "zimmer", lambda T: T.W("p09", 6), fx=["rotgruen"])
def s09b(c):
    """„Rot. Grün.“ – sein Gesicht am Fenster im Licht der Kette (Farbe im Schnitt)."""
    roll(c, offen=True)
    lichter(c)
    g = gamer(c, G_FENSTER, -90.0, look=(-12.0, 0.4, 3.2), schwank=0.3)
    g.eyes(c.t0, "auf", 0.01)
    g.brow(c.t0, "schreck", 0.01)
    c.pov.shake = 0.3
    k = kopf(G_FENSTER)
    c.pov.at(c.t0, (-2.02, 0.66, 1.66), k + V((-0.12, 0.0, 0.0)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, (-2.02, 0.6, 1.66), None, 1.0)


@shot("09c_signale", "strasse", lambda T: T.W("p09", 8))
def s09c(c):
    """„Die senden Signale. An den Endgegner.“ – er steht unter der Kette, schaut hoch, dann zu dir."""
    lichter(c)
    gamer(c, TUER_IN, 0.0)
    c.a["Gamer"].place(WEG, 0)
    n = niko(c, N_LICHTER, 180.0, look=(0.45, -12.2, 8.3))
    n.look(c.W("p09", 11), "cam", 0.5)
    n.brow(c.W("p09", 11), "boese", 0.3)
    c.pov.shake = 0.4
    c.pov.at(c.t0, (1.5, -3.6, 1.35), (0.75, -11.0, 3.1), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, (1.45, -3.9, 1.35), None, 2.0)


# ================================================================== KLINGEL, TÜRSPION
@shot("10_klingel", "strasse", lambda T: T.S("p10"))
def s10(c):
    """„Dann klingelt es.“ – weißer Handschuh drückt den Klingelknopf."""
    lichter(c)
    n = niko(c, N_KLINGEL, 180.0, look=(SS.KLINGEL[0], SS.KLINGEL[1], SS.KLINGEL[2]))
    n.arm(c.t0, "r", "stehen", 0.01)
    n.arm(c.W("p10", 1) - 0.35, "r", "klingeln", 0.3)
    c.pov.shake = 0.3
    kx, ky, kz = SS.KLINGEL
    c.pov.at(c.t0, (kx + 0.42, ky - 0.5, kz + 0.06), (kx - 0.02, ky - 0.05, kz), 0.01, lens=28)
    c.pov.stoss(c.W("p10", 1), 0.006, 0.3)


@shot("10b_spion", "flur", lambda T: T.W("p10", 3))
def s10b(c):
    """„Du schaust durch den Türspion.“ – sein Auge am Spion (über die Dosen gebeugt)."""
    g = gamer(c, F_SPION, 0.0, look=(0.0, -2.0, 1.55), schwank=0.1)
    g.bend(c.t0, (20.0, 0.0), 0.01)
    g.eyes(c.t0, "zu", 0.01)
    g.arm(c.t0, "beide", "abwehr", 0.01)
    c.pov.shake = 0.25
    c.pov.at(c.t0, (0.9, 0.25, 1.55), (0.0, 0.15, 1.5), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, (0.82, 0.25, 1.55), None, 1.4)


@shot("k01_spion", "strasse", lambda T: T.S("k01"), fx=["spion"])
def sk01(c):
    """„Na, warst du dieses Jahr auch brav?“ – durch den Türspion: der Nikolaus beugt sich ganz nah heran."""
    lichter(c)
    n = niko(c, N_TUER, 180.0, look="cam")
    n.bend(c.t0, (16.0, 0.0), 0.01)
    n.bend(c.t0 + 0.4, (22.0, 0.0), 1.0)
    bart_spricht(c, "k01")
    c.pov.shake = 0.15
    c.pov.at(c.t0, SPION_AUSSEN, SPION_AUSSEN + V((0.0, -2.0, -0.1)), 0.01, lens=10)


# ================================================================== FLUR: „Brav?“
@shot("11_brav", "flur", lambda T: T.S("p11"))
def s11(c):
    """„Brav? BRAV?!“ – er fährt von der Tür zurück."""
    g = gamer(c, F_SPION, 0.0, look="cam", schwank=0.3)
    g.bend(c.t0, (6.0, 0.0), 0.01)
    g.bend(c.t0 + 0.1, (-6.0, 0.0), 0.25)
    g.move(c.t0 + 0.05, c.t0 + 0.4, (0.0, 0.86, 0.0), walk=False)
    g.eyes(c.t0 + 0.05, "auf", 0.08)
    g.brow(c.t0 + 0.05, "schreck", 0.08)
    g.arm(c.t0 + 0.1, "beide", "abwehr", 0.2)
    c.pov.shake = 0.5
    c.pov.at(c.t0, (0.12, 0.04, 1.56), (0.0, 0.8, 1.6), 0.01, lens=22)
    c.pov.stoss(c.W("p11", 1), 0.012, 0.4)


@shot("11b_refrain", "flur", lambda T: T.W("p11", 2))
def s11b(c):
    """„Du bist so fucking high.“ (4) – Ranzoom aufs Gesicht."""
    p = (0.0, 0.86)
    g = gamer(c, p, 0.0, look="cam", schwank=2.4)
    g.eyes(c.t0, "auf", 0.01)
    g.eyes(c.t0 + 0.5, "halb", 0.3)
    c.pov.shake = 0.4
    k = kopf(p)
    c.pov.at(c.t0, (0.08, 0.12, 1.62), k, 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, None, None, 1.3, lens=46)


@shot("12_schrei", "flur", lambda T: T.S("p12"))
def s12(c):
    """„Du schreist durch die Tür: Nimm alles! Aber nicht das Headset!“ – er brüllt, hält sein Headset fest."""
    p = (0.0, 0.86)
    g = gamer(c, p, 0.0, look=(0.0, 0.0, 1.55), schwank=0.4)
    g.say(c.S("p12"), c.env_teil("p12", 5, 10))
    g.brow(c.t0, "boese", 0.01)
    g.eyes(c.t0, "auf", 0.01)
    g.arm(c.t0, "beide", "abwehr", 0.01)
    g.bend(c.W("p12", 5), (8.0, 0.0), 0.15)
    c.pov.shake = 0.6
    c.pov.at(c.t0, (0.12, 0.1, 1.5), kopf(p) + V((0, 0, -0.05)), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, (0.1, 0.16, 1.52), None, 2.0)
    c.pov.stoss(c.W("p12", 5), 0.012, 0.35)


@shot("12b_headset", "flur", lambda T: T.W("p12", 7))
def s12b(c):
    """„Aber nicht das Headset!“ – nah: beide Hände packen die Ohrmuscheln."""
    p = (0.0, 0.86)
    g = gamer(c, p, 0.0, look="cam", schwank=0.3)
    g.say(c.S("p12"), c.env_teil("p12", 5, 10))
    g.brow(c.t0, "boese", 0.01)
    g.eyes(c.t0, "auf", 0.01)
    g.arm(c.t0, "beide", "abwehr", 0.01)
    g.arm(c.t0 + 0.05, "beide", "headset", 0.2)
    c.pov.shake = 0.5
    k = kopf(p)
    c.pov.at(c.t0, (-0.12, 0.3, 1.62), k, 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, (-0.1, 0.36, 1.62), None, 1.4)
    c.pov.stoss(c.W("p12", 10), 0.015, 0.4)


# ================================================================== STRASSE: der Bart rutscht
@shot("13_bart", "strasse", lambda T: T.S("p13"))
def s13(c):
    """„Da rutscht ihm der Bart runter.“ – von der Seite: der Kostümbart rutscht."""
    lichter(c)
    n = niko(c, N_TUER, 180.0, look=(0.0, 0.0, 1.55))
    n.bend(c.t0, (10.0, 0.0), 0.01)
    t = c.W("p13", 1)
    bart_unten(c, t, 0.5)
    n.eyes(t + 0.2, "auf", 0.1)
    n.brow(t + 0.2, "schreck", 0.1)
    n.look(t + 0.3, (N_TUER[0] + 0.15, N_TUER[1] + 0.5, 1.05), 0.2)      # kurzer Blick runter zum Bart
    n.look(t + 0.95, (0.0, 0.0, 1.55), 0.2)                              # und erwischt zurück zum Spion
    c.pov.shake = 0.35
    k = nkopf(N_TUER)
    c.pov.at(c.t0, (N_TUER[0] + 0.6, -0.15, 1.62), k + V((0, 0, -0.18)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, (N_TUER[0] + 0.56, -0.15, 1.6), None, 1.5)


@shot("13b_muellmann", "strasse", lambda T: T.W("p13", 6), fx=["spion"])
def s13b(c):
    """„Und darunter: der fucking Müllmann.“ – durch den Spion: Schnurrbart, Grinsen, Warnweste."""
    lichter(c)
    p = (0.06, -0.84)
    n = niko(c, p, 180.0, look="cam")
    n.bend(c.t0, (14.0, 0.0), 0.01)
    bart_unten(c)
    n.mouth_closed = 0.95
    c.pov.shake = 0.15
    c.pov.at(c.t0, SPION_AUSSEN, SPION_AUSSEN + V((0.0, -2.0, -0.15)), 0.01, lens=10)


@shot("14_laecheln", "strasse", lambda T: T.S("p14"), fx=["spion"])
def s14(c):
    """„Und er lächelt. Schon wieder.“ – ganz nah am Spion, er grinst und winkt."""
    lichter(c)
    p = (0.04, -0.62)
    n = niko(c, p, 180.0, look="cam")
    n.bend(c.t0, (12.0, 0.0), 0.01)
    n.bend(c.t0 + 0.2, (15.0, 0.0), 0.8)
    bart_unten(c)
    n.mouth_closed = 1.0
    n.arm(c.W("p14", 3) - 0.1, "r", "winken", 0.25)
    c.wackel("Nikolaus_hand_r", 1, c.W("p14", 3) + 0.15, c.t1 + 0.5, 22.0, 3.0)
    c.pov.shake = 0.15
    c.pov.at(c.t0, SPION_AUSSEN, SPION_AUSSEN + V((0.0, -2.0, -0.12)), 0.01, lens=10)


# ================================================================== FLUR: Anruf
F_HOCK = -0.42                                   # er hockt hinter der Barrikade (Wurzel abgesenkt)


@shot("15_anruf", "flur", lambda T: T.S("p15"))
def s15(c):
    """„Du rufst Mama an und flüsterst:“ – geduckt hinter den Dosen, auf dem Handy steht „Mama“."""
    g = gamer(c, F_HINTER, 0.0, look=None, schwank=0.3, z=F_HOCK)
    g.bend(c.t0, (10.0, 0.0), 0.01)
    g.arm(c.t0, "r", "handy_schauen", 0.01)
    g.look(c.t0, (F_HINTER[0] - 0.1, F_HINTER[1] - 0.35, 1.65 + F_HOCK - 0.45), 0.01)
    c.halte("Gamer", "r", "handy", bild="handy_mama.png", loc=(0.0, -0.05, -0.08), rot=(-75, 0, 180))
    c.pov.shake = 0.35
    k = kopf(F_HINTER, z0=F_HOCK)
    c.pov.at(c.t0, (-0.92, 0.1, 1.15), V((0.06, 0.36, 1.0)), 0.01, lens=20)          # schräg von vorn: Gesicht + Handy
    c.pov.at(c.t0 + 0.05, (-0.86, 0.12, 1.14), None, 1.8)


@shot("15b_fluestern", "flur", lambda T: T.W("p15", 6))
def s15b(c):
    """„Mama, der Müllmann verteilt Schokolade. An alle. Freiwillig.“ – Handy am Ohr, Blick zur Tür."""
    g = gamer(c, F_HINTER, 0.0, look=(0.0, 0.0, 1.4), schwank=0.3, z=F_HOCK)
    g.bend(c.t0, (12.0, 0.0), 0.01)
    g.arm(c.t0, "r", "telefon", 0.01)
    c.halte("Gamer", "r", "handy", loc=(0.0, -0.03, -0.06), rot=(0, 0, 90))
    g.say(c.S("p15"), c.env_teil("p15", 6, 13))
    g.eyes(c.t0, "auf", 0.01)
    g.brow(c.t0, "sorge", 0.01)
    c.pov.shake = 0.3
    k = kopf(F_HINTER, z0=F_HOCK)
    c.pov.at(c.t0, (-0.36, 0.06, 1.28), k + V((0.0, -0.1, 0.0)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, (-0.32, 0.1, 1.27), None, 3.0)


@shot("15c_freiwillig", "flur", lambda T: T.W("p15", 11))
def s15c(c):
    """„An alle. Freiwillig.“ – ganz nah, Augen weit, Flüstern."""
    g = gamer(c, F_HINTER, 0.0, look="cam", schwank=0.2, z=F_HOCK)
    g.bend(c.t0, (10.0, 0.0), 0.01)
    g.arm(c.t0, "r", "telefon", 0.01)
    c.halte("Gamer", "r", "handy", loc=(0.0, -0.03, -0.06), rot=(0, 0, 90))
    g.say(c.S("p15"), c.env_teil("p15", 6, 13))
    g.eyes(c.t0, "auf", 0.01)
    g.brow(c.t0, "schreck", 0.01)
    c.pov.shake = 0.2
    k = kopf(F_HINTER, z0=F_HOCK)
    c.pov.at(c.t0, (0.06, 0.12, 1.2), k + V((0.0, -0.1, 0.0)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, (0.06, 0.18, 1.2), None, 1.6)


@shot("16_seufz", "flur", lambda T: T.S("p16"))
def s16(c):
    """„Mama seufzt. Schon wieder.“ – er wartet, Handy am Ohr."""
    g = gamer(c, F_HINTER, 0.0, look="cam", schwank=0.8, z=F_HOCK)
    g.bend(c.t0, (8.0, 0.0), 0.01)
    g.arm(c.t0, "r", "telefon", 0.01)
    c.halte("Gamer", "r", "handy", loc=(0.0, -0.03, -0.06), rot=(0, 0, 90))
    g.eyes(c.t0, "halb", 0.01)
    c.pov.shake = 0.15
    k = kopf(F_HINTER, z0=F_HOCK)
    c.pov.at(c.t0, (0.1, 0.1, 1.25), k, 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, (0.1, 0.15, 1.25), None, max(0.5, c.t1 - c.t0 - 0.1))


@shot("m01_nikolaus", "flur", lambda T: T.S("m01"))
def sm01(c):
    """„Schatz… heute ist Nikolaus.“ – Augen auf, Erkenntnis (oder auch nicht)."""
    g = gamer(c, F_HINTER, 0.0, look="cam", schwank=0.3, z=F_HOCK)
    g.bend(c.t0, (6.0, 0.0), 0.01)
    g.arm(c.t0, "r", "telefon", 0.01)
    c.halte("Gamer", "r", "handy", loc=(0.0, -0.03, -0.06), rot=(0, 0, 90))
    t = c.W("m01", 3) - 0.05
    g.eyes(t, "auf", 0.12)
    g.brow(t, "schreck", 0.12)
    c.pov.shake = 0.15
    k = kopf(F_HINTER, z0=F_HOCK)
    c.pov.at(c.t0, (0.08, 0.06, 1.25), k, 0.01, lens=28)
    c.pov.at(t + 0.05, (0.08, 0.2, 1.25), None, 0.25)


# ================================================================== ZIMMER (Ende)
STIEFEL_TISCH = (0.42, 1.45, 0.77)               # leerer Stiefel vorn rechts auf dem Schreibtisch
STIEFEL_ESSEN = (0.35, 1.35, 0.77)               # beim Essen: vorn an der Tischkante (unten rechts im Bild)

@shot("17_essen", "zimmer", lambda T: T.S("p17"))
def s17(c):
    """„Du isst den Stiefel leer.“ – im Stuhl, Stiefel auf dem Schoß, Papierchen überall, Schoko-Nikolaus im Mund."""
    roll(c, offen=True)
    lichter(c)
    c.schieb("stiefel", [(c.t0, STIEFEL_ESSEN)])
    c.dreh("stiefel", 2, [(c.t0, 54.0)])
    g = gamer_s(c, look=(0.0, 1.6, 1.25), schwank=1.2)
    g.arm(c.t0, "r", "essen", 0.01)
    c.halte("Gamer_s", "r", "schoko", loc=(0.0, -0.05, 0.03), rot=(180, 0, 0))
    g.eyes(c.t0, "halb", 0.01)
    g.say(c.t0 + 0.1, [0.0, 0.6, 1.0, 0.4, 0.0, 0.5, 0.9, 0.3, 0.0, 0.6, 1.0, 0.2] * 4)
    c.pov.shake = 0.4
    c.pov.at(c.t0, (1.0, 1.6, 1.3), (0.0, 1.0, 1.1), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, (0.95, 1.55, 1.28), None, 1.6)


@shot("17b_rollladen", "zimmer", lambda T: T.W("p17", 5))
def s17b(c):
    """„Rollladen runter.“ – draußen blinkt es noch, dann RATTATATA."""
    lichter(c)
    g = gamer(c, G_FENSTER, -90.0, look=(Z.FENSTER[0], Z.FENSTER[1], 1.6), schwank=0.5)
    g.arm(c.t0, "l", "kabel", 0.01)
    c.schieb("rollladen", [(c.t0, ROLL_OFFEN), (c.t0 + 0.1, ROLL_OFFEN), (c.t0 + 0.7, ROLL_ZU)], ease="linear")
    c.pov.shake = 0.6
    c.pov.at(c.t0, (-0.2, -0.75, 1.5), (-1.95, 0.5, 1.5), 0.01, lens=20)
    c.pov.stoss(c.t0 + 0.72, 0.015, 0.4)


@shot("17c_tag6", "zimmer", lambda T: T.W("p17", 7))
def s17c(c):
    """„Schon wieder. Tag sechs.“ – zurück im Stuhl, Monitorlicht, wie am Anfang (Schleife)."""
    roll(c)
    c.schieb("stiefel", [(c.t0, STIEFEL_TISCH)])
    c.dreh("stiefel", 2, [(c.t0, 54.0)])
    g = gamer_s(c, look="cam", schwank=2.0)
    g.bend(c.t0, (-4.0, 0.0), 0.01)
    k = kopf(SITZ, True)
    c.pov.shake = 0.35
    c.pov.at(c.t0, (0.07, 1.55, 1.34), k + V((0, 0.12, 0.0)), 0.01, lens=36)
    c.pov.at(c.t0 + 0.05, None, None, 2.0, lens=30)
