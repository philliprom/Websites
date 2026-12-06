"""Einstellungen für SO HIGH · Folge 1 „Die Sonne“ (schnelle Schnitte, etwa ein Bild je Satz, viele Gesichter nah).

Jede Einstellung beginnt zu einer Zeit aus der Zeitleiste (Abschnitt-Start S, Wortbeginn W) und läuft bis zur nächsten.
Kopfhöhen: stehender Gamer Kopfmitte z ≈ 1,65 (Augen 1,67), sitzend ≈ 1,29. Gesicht ≈ 0,15 vor der Kopfmitte.
"""
import math

from mathutils import Vector

import set_kiosk as K
import set_strasse as SS
import set_zimmer as Z

SHOTS = []
V = Vector
WEG = (0.0, -80.0, -40.0)


def shot(sid, set_, start):
    def deco(fn):
        SHOTS.append(dict(id=sid, set=set_, start=start, fn=fn))
        return fn
    return deco


def heading(frm, to):
    dx, dy = to[0] - frm[0], to[1] - frm[1]
    return math.degrees(math.atan2(dx, -dy))


def vorn(pos, rot, d, z):
    """Punkt d Meter vor einer Figur (Blickrichtung rot) in Höhe z."""
    a = math.radians(rot)
    return V((pos[0] + d * math.sin(a), pos[1] - d * math.cos(a), z))


def kopf(pos, sitzt=False):
    return V((pos[0], pos[1], 1.29 if sitzt else 1.65))


# ------------------------------------------------------------------ Positionen
SITZ = Z.SITZ                                   # Gamer_s, rot 180 (Blick zum Schreibtisch)
G_KUEHL = (1.02, 1.15)                          # vor dem Kühlschrank (Blick +X)
G_MITTE = (0.55, -0.35)                         # Zimmermitte (Blick −Y)
G_FENSTER = (-1.55, 0.45)                       # am Fenster (Blick −X)
TUER_IN = (0.0, 0.62)                           # im Flur hinter der Haustür
TUER_AUS = (0.0, -0.4)                          # vor der Haustür
ROT_SONNE = heading(TUER_AUS, SS.SONNE)
VERSTECK = (2.6, -0.35)                         # hinter den Mülltonnen
KIOSK_AUS = (9.2, -0.45)
LAUF_Y = -1.75                                  # Rennweg auf dem Gehweg (vor den Tonnen, die stehen bei y −1,05)
K_GAMER = (0.0, 0.42)                           # an der Theke (Blick +Y)


def roll(c, offset=Z.ROLL_START):
    """Rollladen am Anfang fast zu (heller Streifen unten)."""
    c.schieb("rollladen", [(c.t0, (Z.FENSTER[0] - 0.02, Z.FENSTER[1], Z.F_U + Z.F_H / 2 + offset))])


def tuer_offen(c):
    """Die Haustür steht offen (er hat sie beim Rausgehen nicht zugemacht)."""
    c.dreh("haustuer", 2, [(c.t0, 100.0)])


def gamer_s(c, look="cam", schwank=1.5):
    g = c.a["Gamer_s"]
    g.place((SITZ[0], SITZ[1], 0.0), 180)
    g.schwank = schwank
    g.look(c.t0, look, 0.01)
    return g


def gamer(c, pos, rot, look=None, schwank=1.2):
    g = c.a["Gamer"]
    g.place((pos[0], pos[1], 0.0), rot)
    g.schwank = schwank
    g.look(c.t0, look, 0.01)
    return g


# ================================================================== ZIMMER
@shot("00a_refrain", "zimmer", lambda T: 0.0)
def s00a(c):
    """„Du bist so fucking high.“ – Gesicht nah, vom Monitor aus gesehen, langsamer Ranzoom."""
    g = gamer_s(c)
    g.bend(c.t0, (-4.0, 0.0), 0.01)
    k = kopf(SITZ, True)
    c.pov.shake = 0.35
    c.pov.at(c.t0, (0.07, 1.55, 1.34), k + V((0, 0.12, 0.0)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, None, None, 2.2, lens=36)
    c.schieb("rollladen", [(c.t0, (Z.FENSTER[0] - 0.02, Z.FENSTER[1], Z.F_U + Z.F_H / 2 + Z.ROLL_START))])


@shot("00b_zimmer", "zimmer", lambda T: T.W("p01", 5))
def s00b(c):
    """„Drei Tage durchgezockt, null Schlaf.“ – das ganze Zimmer: Dosen, Monitore, er hängt im Stuhl."""
    g = gamer_s(c, look=(0.36, 1.78, 1.13), schwank=2.0)
    g.bend(c.t0, (-10.0, 6.0), 0.01)
    g.arm(c.t0, "beide", "tisch", 0.01)
    c.pov.shake = 0.6
    c.pov.at(c.t0, (1.42, 1.98, 1.78), (-0.35, 0.55, 0.62), 0.01, lens=17)
    c.pov.at(c.t0 + 0.05, (1.30, 1.90, 1.70), None, 2.6)
    c.schieb("rollladen", [(c.t0, (Z.FENSTER[0] - 0.02, Z.FENSTER[1], Z.F_U + Z.F_H / 2 + Z.ROLL_START))])


@shot("03_energy", "zimmer", lambda T: T.S("p02"))
def s03(c):
    """„Dein Energy ist leer.“ – Dose vor dem Gesicht, er schüttelt sie."""
    roll(c)
    g = gamer_s(c, look=None)
    g.arm(c.t0, "r", "dose", 0.01)
    g.look(c.t0, (0.28, 1.25, 1.3), 0.01)
    c.halte("Gamer_s", "r", "dose")
    c.wackel("Gamer_s_hand_r", 0, c.t0 + 0.25, c.t0 + 1.2, 24.0, 7.0)
    c.pov.shake = 0.4
    k = kopf(SITZ, True)
    c.pov.at(c.t0, (0.62, 1.62, 1.42), k + V((0.14, 0.16, -0.02)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, (0.58, 1.58, 1.40), None, 1.4)


@shot("04_kuehl", "zimmer", lambda T: T.W("p02", 4))
def s04(c):
    """„Dein scheiß Kühlschrank ist leer.“ – Kamera im Kühlschrank (oberstes Fach, Senfglas vorn), Tür geht auf,
    er starrt rein."""
    roll(c)
    g = gamer(c, G_KUEHL, 90.0, look=(1.72, 1.26, 1.32), schwank=1.0)
    g.bend(c.t0, (14.0, 0.0), 0.01)
    g.arm(c.t0, "r", "greifen", 0.01)
    g.eyes(c.t0, "leer", 0.01)
    c.dreh("kuehl_tuer", 2, [(c.t0, 0.0), (c.t0 + 0.35, 108.0)], ease="out")
    c.pov.shake = 0.3
    c.pov.at(c.t0, (1.96, 1.15, 1.33), (1.3, 1.15, 1.47), 0.01, lens=22)


@shot("05_kopf", "zimmer", lambda T: T.W("p02", 9))
def s05(c):
    """„Dein Kopf ist leer.“ – ganz nah, leerer Blick, winzige Pupillen."""
    roll(c)
    g = gamer(c, G_MITTE, 0.0, look="cam", schwank=2.5)
    g.eyes(c.t0, "leer", 0.01)
    c.pov.shake = 0.3
    k = kopf(G_MITTE)
    c.pov.at(c.t0, k + V((0.0, -0.62, 0.02)), k + V((0, 0, 0.0)), 0.01, lens=34)
    c.pov.at(c.t0 + 0.05, k + V((0.0, -0.5, 0.02)), None, 1.4)
    c.pov.tilt(c.t0, 6.0, 0.01)


@shot("06_raus", "zimmer", lambda T: T.S("p03"))
def s06(c):
    """„Du musst raus. Zum ersten Mal seit fucking Montag.“ – er steht auf, schlurft zur Tür."""
    roll(c)
    g = gamer(c, G_MITTE, 0.0, look=None, schwank=1.5)
    t_geh = c.W("p03", 3)
    ziel = (Z.TUER[0] - 0.05, Z.TUER[1] + 0.55)
    g.move(t_geh, t_geh + 1.9, (ziel[0], ziel[1], 0.0), walk=True, rot=heading(G_MITTE, ziel))
    g.look(c.t0, (1.25, -2.0, 1.4), 0.3)
    c.pov.shake = 0.7
    c.pov.at(c.t0, (-0.9, -1.55, 1.05), (0.55, -0.35, 1.35), 0.01, lens=20)
    c.pov.at(t_geh, None, (1.0, -1.3, 1.2), 1.6)


# ================================================================== STRASSE
@shot("07_tuer", "strasse", lambda T: T.S("p04"))
def s07(c):
    """„Du machst die Haustür auf, …“ – von der Straße: Tür knarzt auf, er steht im Flur (Socken, Headset)."""
    g = gamer(c, TUER_IN, 0.0, look=None, schwank=1.2)
    t_auf = c.W("p04", 4)
    c.dreh("haustuer", 2, [(c.t0, 0.0), (t_auf - 0.15, 0.0), (t_auf + 0.55, 100.0)], ease="out")
    g.move(t_auf + 0.35, t_auf + 1.3, (TUER_AUS[0], TUER_AUS[1], 0.0), walk=True)
    g.eyes(t_auf + 0.1, "zu", 0.15)
    g.arm(t_auf + 0.1, "r", "augen_schutz", 0.3)
    c.pov.shake = 0.6
    c.pov.at(c.t0, (0.55, -3.9, 1.45), (0.0, 0.0, 1.25), 0.01, lens=24)
    c.pov.at(t_auf, (0.5, -3.6, 1.45), None, 1.5)


@shot("08_sonne", "strasse", lambda T: T.W("p04", 6))
def s08(c):
    """„… und da hängt er: ein riesiger, gelber Feuerball am Himmel.“ – über die Schulter zur Riesensonne."""
    tuer_offen(c)
    g = gamer(c, TUER_AUS, ROT_SONNE, look=SS.SONNE, schwank=1.0)
    g.eyes(c.t0, "zu", 0.01)
    g.arm(c.t0, "r", "augen_schutz", 0.01)
    c.punkte["sonne"] = "sonne"
    c.pov.shake = 0.5
    k = kopf(TUER_AUS)
    c.pov.at(c.t0, k + V((0.42, 0.62, -0.38)), V(SS.SONNE) + V((0, 0, -26)), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, k + V((0.36, 0.55, -0.32)), V(SS.SONNE) + V((0, 0, -16)), 2.8, lens=26)


@shot("09_augen", "strasse", lambda T: T.S("p05"))
def s09(c):
    """„Er brennt dir die fucking Augen raus. Atomunfall. Hundert Prozent.“ – Gesicht nah, zugekniffen."""
    tuer_offen(c)
    g = gamer(c, TUER_AUS, ROT_SONNE, look=SS.SONNE, schwank=0.8)
    g.eyes(c.t0, "zu", 0.01)
    g.brow(c.t0, "sorge", 0.01)
    c.pov.shake = 0.5
    k = kopf(TUER_AUS)
    c.pov.at(c.t0, vorn(TUER_AUS, ROT_SONNE, 0.62, 1.62), k, 0.01, lens=30)
    c.pov.stoss(c.W("p05", 5), 0.012, 0.5)


@shot("10_refrain", "strasse", lambda T: T.W("p05", 10))
def s10(c):
    """„Du bist so fucking high.“ (2) – Ranzoom, Schlafaugen, er schwankt."""
    tuer_offen(c)
    g = gamer(c, TUER_AUS, ROT_SONNE, look="cam", schwank=2.5)
    g.eyes(c.t0, "halb", 0.01)
    c.pov.shake = 0.4
    k = kopf(TUER_AUS)
    c.pov.at(c.t0, vorn(TUER_AUS, ROT_SONNE, 0.75, 1.64), k, 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, None, None, 1.3, lens=44)


@shot("11_voegel", "strasse", lambda T: T.S("p06"))
def s11(c):
    """„Und dann die Kackvögel. Hunderte. Die schreien alle gleichzeitig.“ – Untersicht auf die Leitung."""
    gamer(c, TUER_AUS, 180.0)
    c.a["Gamer"].place(WEG, 0)
    for k, (nm, fq) in enumerate(zip(SS.VOEGEL_GRUPPEN, (5.5, 7.0, 6.2))):
        c.huepf(nm, c.t0 + 0.1 * k, c.t1 + 1.0, 0.07, fq)
    c.punkte["sonne"] = "sonne"
    c.pov.shake = 0.8
    c.pov.at(c.t0, (1.2, -0.9, 1.6), (1.6, -2.15, 7.0), 0.01, lens=19)
    c.pov.at(c.t0 + 0.05, (1.0, -1.0, 1.6), (1.0, -2.15, 7.0), 3.0)


def schwarm(c, gruppe, mitte, n=7):
    """Die Vögel einer Gruppe verlassen den Draht und schwirren wild um einen Punkt (Kopf)."""
    import random
    rnd = random.Random(gruppe)
    for k in range(n):
        ph, om = rnd.uniform(0, 2 * math.pi), rnd.choice((-1, 1)) * rnd.uniform(5.0, 8.0)
        r, h = rnd.uniform(0.42, 0.75), rnd.uniform(-0.05, 0.45)
        keys, t = [], c.t0 - 0.15
        while t < c.t1 + 0.6:
            a = ph + om * (t - c.t0)
            rr = r + rnd.uniform(-0.12, 0.12)
            keys.append((t, (mitte[0] + rr * math.cos(a), mitte[1] + rr * math.sin(a) * 0.8,
                             mitte[2] + h + rnd.uniform(-0.15, 0.15))))
            t += 0.13
        c.schieb(f"{gruppe}_v{k}", keys)


@shot("12_angriff", "strasse", lambda T: T.W("p06", 9))
def s12(c):
    """„Das ist kein Gesang, das ist ein scheiß Angriff.“ – er duckt sich, Arme über dem Kopf."""
    tuer_offen(c)
    cam = (-0.95, -2.05, 1.2)
    g = gamer(c, TUER_AUS, heading(TUER_AUS, cam), look=(0.5, -2.15, 7.0), schwank=0.5)
    g.eyes(c.t0, "auf", 0.01)
    g.arm(c.t0 + 0.15, "beide", "kopf_schutz", 0.25)
    g.bend(c.t0 + 0.15, (24.0, 0.0), 0.3)
    for k, (nm, fq) in enumerate(zip(SS.VOEGEL_GRUPPEN[:2], (6.5, 8.0))):
        c.huepf(nm, c.t0, c.t1 + 1.0, 0.09, fq)
    schwarm(c, "voegel_c", (TUER_AUS[0], TUER_AUS[1] - 0.2, 1.95))
    c.pov.shake = 1.0
    c.pov.at(c.t0, cam, (0.0, -0.45, 1.75), 0.01, lens=22)
    c.pov.stoss(c.W("p06", 17), 0.02, 0.6)


@shot("13_muellmann", "strasse", lambda T: T.S("p07"))
def s13(c):
    """„Ein Typ in Neonweste kommt auf dich zu.“ – er kommt den Gehweg entlang, zieht seine Tonne."""
    tuer_offen(c)
    gamer(c, TUER_AUS, -90.0)
    c.a["Gamer"].place(WEG, 0)
    m = c.a["Muellmann"]
    p0, p1 = (-7.0, -1.2), (-1.4, -0.9)
    m.place((p0[0], p0[1], 0.0), heading(p0, p1))
    m.move(c.t0, c.W("p07", 8), (p1[0], p1[1], 0.0), walk=True)
    m.look(c.t0, "cam", 0.01)
    m.arm(c.t0, "l", "winken", 0.01)
    m.mouth_closed = 0.8
    c.schieb("tonne_m", [(c.t0, (p0[0] - 0.9, p0[1] - 0.1, 0.0)), (c.W("p07", 8), (p1[0] - 0.9, p1[1] - 0.1, 0.0))],
             ease="linear")
    c.pov.shake = 0.5
    c.pov.at(c.t0, (0.25, -0.55, 1.62), (-4.0, -1.1, 1.35), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, None, (-2.2, -1.0, 1.5), 2.0)


@shot("14_laecheln", "strasse", lambda T: T.W("p07", 8))
def s14(c):
    """„Und er lächelt.“ – Müllmann ganz nah, breites Grinsen."""
    gamer(c, TUER_AUS, -90.0)
    c.a["Gamer"].place(WEG, 0)
    m = c.a["Muellmann"]
    p = (-1.4, -0.9)
    rot = heading(p, TUER_AUS)
    m.place((p[0], p[1], 0.0), rot)
    m.look(c.t0, "cam", 0.01)
    m.mouth_closed = 0.85
    m.brow(c.t0, "schreck", 0.01)
    c.schieb("tonne_m", [(c.t0, (p[0] - 0.9, p[1] - 0.1, 0.0))])
    c.pov.shake = 0.3
    k = V((p[0], p[1], 1.08 * 0.86 + 0.79 + 0.04))
    c.pov.at(c.t0, vorn(p, rot, 0.7, k.z), k, 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, vorn(p, rot, 0.55, k.z), None, 1.2)


@shot("15_niemand", "strasse", lambda T: T.W("p07", 11))
def s15(c):
    """„Niemand lächelt in der Apokalypse. Niemand.“ – sein Gesicht, Augen weit, er weicht zurück."""
    tuer_offen(c)
    rot = heading(TUER_AUS, (-1.4, -0.9))
    g = gamer(c, TUER_AUS, rot, look=(-1.4, -0.9, 1.75), schwank=0.6)
    g.eyes(c.t0, "auf", 0.01)
    g.brow(c.t0, "schreck", 0.01)
    g.arm(c.t0, "beide", "abwehr", 0.3)
    g.move(c.t0 + 0.3, c.t1, (TUER_AUS[0] + 0.25, TUER_AUS[1] + 0.12, 0.0), walk=True)
    c.pov.shake = 0.4
    k = kopf(TUER_AUS)
    c.pov.at(c.t0, vorn(TUER_AUS, rot, 0.85, 1.6), k, 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, vorn(TUER_AUS, rot, 0.6, 1.62), None, 2.0)
    c.pov.tilt(c.t0, -7.0, 0.01)


def _lauf(t0, t1):
    """Rennweg vom Haus zum Kiosk (x 0,6 -> 8,6 auf dem Gehweg, y = LAUF_Y)."""
    x0, x1 = 0.6, 8.6
    def x(t):
        u = min(1.0, max(0.0, (t - t0) / (t1 - t0)))
        return x0 + (x1 - x0) * u * u * (3 - 2 * u)       # wie Actor.move (smoothstep)
    return x


@shot("16_rennen", "strasse", lambda T: T.S("p08"))
def s16(c):
    """„Du rennst.“ – von der Seite, er rennt den Gehweg entlang."""
    t0, t1 = c.S("p08") - 0.2, c.S("p09") + 1.2
    tuer_offen(c)
    g = gamer(c, (0.6, LAUF_Y), -90.0, look=None, schwank=0.0)
    g.place((0.6, LAUF_Y, 0.0), -90.0)
    g.move(t0, t1, (8.6, LAUF_Y, 0.0), walk=True)
    g.gang = 1.9
    g.arm(c.t0, "beide", "rennen", 0.01)
    g.bend(c.t0, (12.0, 0.0), 0.01)
    x = _lauf(t0, t1)
    c.pov.shake = 1.0
    c.pov.linear = True
    for k in range(9):
        t = c.t0 + k * 0.25
        c.pov.at(t, (x(t) + 0.6, -5.6, 1.3), (x(t) + 0.4, LAUF_Y, 1.0), 0.25, lens=22)


@shot("17_socken", "strasse", lambda T: T.W("p08", 2))
def s17(c):
    """„In Socken.“ – Kamera auf Fußhöhe, weiße Socken auf dem Gehweg."""
    t0, t1 = c.S("p08") - 0.2, c.S("p09") + 1.2
    tuer_offen(c)
    g = gamer(c, (0.6, LAUF_Y), -90.0, schwank=0.0)
    g.move(t0, t1, (8.6, LAUF_Y, 0.0), walk=True)
    g.gang = 1.9
    g.arm(c.t0, "beide", "rennen", 0.01)
    g.bend(c.t0, (12.0, 0.0), 0.01)
    x = _lauf(t0, t1)
    c.pov.shake = 1.2
    c.pov.linear = True
    # Kamera innerhalb der Pollerreihe (y −2,4), damit kein Poller durchs Bild wischt; Blick etwas unter die Füße,
    # damit die Socken oberhalb der Wort-Untertitel (y 1000) liegen
    for k in range(8):
        t = c.t0 + k * 0.2
        c.pov.at(t, (x(t) - 0.3, LAUF_Y - 0.55, 0.2), (x(t) + 0.1, LAUF_Y, 0.0), 0.2, lens=18)


@shot("18_headset", "strasse", lambda T: T.W("p08", 4))
def s18(c):
    """„Mit Headset. Du bist so fucking high.“ (3) – von vorn, er rennt auf die Kamera zu."""
    t0, t1 = c.S("p08") - 0.2, c.S("p09") + 1.2
    tuer_offen(c)
    g = gamer(c, (0.6, LAUF_Y), -90.0, look="cam", schwank=0.0)
    g.move(t0, t1, (8.6, LAUF_Y, 0.0), walk=True)
    g.gang = 1.9
    g.arm(c.t0, "beide", "rennen", 0.01)
    g.bend(c.t0, (10.0, 0.0), 0.01)
    x = _lauf(t0, t1)
    c.pov.shake = 1.0
    c.pov.linear = True
    for k in range(14):
        t = c.t0 + k * 0.25
        c.pov.at(t, (x(t) + 1.7, LAUF_Y - 0.25, 1.62), (x(t) + 0.1, LAUF_Y, 1.58), 0.25, lens=26)


@shot("19_kiosk", "strasse", lambda T: T.S("p09"))
def s19(c):
    """„Du rettest dich in den Kiosk.“ – er hechtet zur Kiosktür."""
    t0, t1 = c.S("p08") - 0.2, c.S("p09") + 1.2
    g = gamer(c, (0.6, LAUF_Y), -90.0, schwank=0.0)
    g.move(t0, t1, (8.6, LAUF_Y, 0.0), walk=True)
    g.move(t1, t1 + 0.6, (9.2, -0.15, 0.0), walk=True, rot=heading((8.6, LAUF_Y), (9.2, 0.0)))
    g.gang = 1.9
    g.arm(c.t0, "beide", "rennen", 0.01)
    g.bend(c.t0, (12.0, 0.0), 0.01)
    c.pov.shake = 0.8
    c.pov.at(c.t0, (7.2, -4.4, 1.5), (8.9, -0.6, 1.3), 0.01, lens=22)


# ================================================================== KIOSK
@shot("20_sekte", "kiosk", lambda T: T.W("p09", 6))
def s20(c):
    """„Drinnen sind alle gut drauf, wie eine Drecks-Sekte.“ – sein Blick von der Tür: alle drehen sich um und strahlen."""
    gamer(c, K_GAMER, 180.0)
    c.a["Gamer"].place(WEG, 0)
    c.wackel("gloeckchen", 0, c.t0, c.t0 + 1.2, 22.0, 9.0)
    cam = V((-1.2, -1.9, 1.62))
    for k, (nm, pos, r0) in enumerate((("Kassierer", K.KASSIERER, 0.0), ("Oma", (-0.75, 0.05), 90.0),
                                       ("Joggerin", (0.25, -0.25), -90.0))):
        a = c.a[nm]
        a.place((pos[0], pos[1], 0.0), r0)
        a.mouth_closed = 0.85
        t_dreh = c.t0 + 0.25 + 0.15 * k
        a.look(c.t0, None, 0.01)
        a.look(t_dreh, "cam", 0.3)
        a.move(t_dreh, t_dreh + 0.4, (pos[0], pos[1], 0.0), walk=False, rot=heading(pos, cam))
        a.brow(t_dreh, "schreck", 0.2)
    c.pov.shake = 0.6
    c.pov.at(c.t0, cam, (-0.03, 0.31, 1.5), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, None, None, 2.6, lens=28)


@shot("21_kasse", "kiosk", lambda T: T.S("p10"))
def s21(c):
    """„Der Typ an der Kasse sagt: Guten Morgen!“ – der Kassierer strahlt."""
    gamer(c, K_GAMER, 180.0)
    c.a["Gamer"].place(WEG, 0)
    k = c.a["Kassierer"]
    k.place((K.KASSIERER[0], K.KASSIERER[1], 0.0), 0.0)
    k.mouth_closed = 0.8
    k.look(c.t0, "cam", 0.01)
    k.brow(c.S("k01"), "schreck", 0.15)
    k.arm(c.S("k01") - 0.1, "l", "winken", 0.3)
    k.say(c.S("k01"), c.env("k01"))
    for nm, pos in (("Oma", K.OMA), ("Joggerin", K.JOGGERIN)):
        c.a[nm].place((pos[0], pos[1], 0.0), heading(pos, K_GAMER))
        c.a[nm].mouth_closed = 0.85
    c.pov.shake = 0.35
    kk = V((K.KASSIERER[0], K.KASSIERER[1], 1.05 * 0.86 + 0.79 + 0.03))
    c.pov.at(c.t0, (0.25, 0.55, 1.72), kk, 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, (0.27, 0.75, 1.72), None, 2.0)


@shot("22_morgen", "kiosk", lambda T: T.S("p11"))
def s22(c):
    """„Morgen? MORGEN?! Du bist so fucking high.“ (4) – sein Gesicht, er schreit es fast."""
    g = gamer(c, K_GAMER, 180.0, look="cam", schwank=0.8)
    g.eyes(c.t0, "auf", 0.01)
    g.brow(c.t0, "schreck", 0.01)
    g.say(c.S("p11"), c.env_teil("p11", 0, 1))
    g.eyes(c.W("p11", 2), "halb", 0.2)
    g.brow(c.W("p11", 2), "neutral", 0.3)
    g.schwank = 2.2
    for nm, pos in (("Kassierer", K.KASSIERER), ("Oma", K.OMA), ("Joggerin", K.JOGGERIN)):
        c.a[nm].place((pos[0], pos[1], 0.0), heading(pos, K_GAMER))
        c.a[nm].mouth_closed = 0.85
    c.pov.shake = 0.4
    k = kopf(K_GAMER)
    c.pov.at(c.t0, (0.0, 1.05, 1.66), k, 0.01, lens=28)
    c.pov.stoss(c.W("p11", 1), 0.02, 0.5)
    c.pov.at(c.W("p11", 2), None, None, 1.2, lens=42)


@shot("23_dosen", "kiosk", lambda T: T.S("p12"))
def s23(c):
    """„Du kaufst zwölf Energy. Für den Bunker.“ – zwölf Dosen knallen auf die Theke."""
    g = gamer(c, K_GAMER, 180.0, look=(0.0, 0.92, 1.1), schwank=0.5)
    g.brow(c.t0, "boese", 0.01)
    g.look(c.W("p12", 4), "cam", 0.3)
    t_k = c.W("p12", 2)
    sicht = K.DOSEN12
    c.schieb("dosen12", [(c.t0, K.VERSTECK), (t_k - 0.01, K.VERSTECK), (t_k, (sicht[0], sicht[1], sicht[2] + 0.25)),
                         (t_k + 0.12, sicht)], ease="in")
    for nm, pos in (("Kassierer", K.KASSIERER), ("Oma", K.OMA), ("Joggerin", K.JOGGERIN)):
        c.a[nm].place((pos[0], pos[1], 0.0), heading(pos, K_GAMER))
        c.a[nm].mouth_closed = 0.85
    c.pov.shake = 0.5
    c.pov.at(c.t0, (0.45, 1.2, 1.15), (-0.04, 0.58, 1.42), 0.01, lens=20)
    c.pov.stoss(t_k + 0.1, 0.02, 0.45)


# ================================================================== STRASSE (zurück)
@shot("24_hoeher", "strasse", lambda T: T.S("p13"))
def s24(c):
    """„Draußen ist der Drecks-Feuerball höher.“ – er kommt mit der Tüte raus und schaut hoch."""
    rot = heading(KIOSK_AUS, SS.SONNE_HOCH)
    g = gamer(c, (KIOSK_AUS[0], KIOSK_AUS[1] + 0.35), rot, look=SS.SONNE_HOCH, schwank=0.8)
    g.move(c.t0, c.t0 + 0.6, (KIOSK_AUS[0], KIOSK_AUS[1], 0.0), walk=True)
    g.eyes(c.t0 + 0.3, "zu", 0.15)
    g.arm(c.t0, "l", "tuete", 0.01)
    c.halte("Gamer", "l", "tuete")
    c.schieb("sonne", [(c.t0, SS.SONNE_HOCH)])
    c.pov.shake = 0.6
    k = kopf(KIOSK_AUS)
    c.pov.at(c.t0, (KIOSK_AUS[0] - 0.9, KIOSK_AUS[1] - 1.6, 0.85), k + V((0, 0, 0.1)), 0.01, lens=20)


@shot("25_verfolgt", "strasse", lambda T: T.W("p13", 5))
def s25(c):
    """„Er verfolgt dich.“ – die Sonne, langsam näher, die Kamera zittert."""
    gamer(c, KIOSK_AUS, 0.0)
    c.a["Gamer"].place(WEG, 0)
    nah = V(SS.SONNE_HOCH) * 0.82 + V(KIOSK_AUS + (1.6,)) * 0.18
    c.schieb("sonne", [(c.t0, SS.SONNE_HOCH), (c.t1 + 0.3, tuple(nah))], ease="in")
    c.punkte["sonne"] = "sonne"
    c.pov.shake = 1.5
    p = V((KIOSK_AUS[0], KIOSK_AUS[1], 1.6))
    c.pov.at(c.t0, p, V(SS.SONNE_HOCH), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, None, None, 1.4, lens=30)


@shot("26_anruf", "strasse", lambda T: T.S("p14"))
def s26(c):
    """„Du rufst Mama an …“ – hinter den Mülltonnen, das Handy zeigt „Mama“."""
    rot = heading(VERSTECK, (VERSTECK[0], -3.0))
    g = gamer(c, VERSTECK, rot, look=None, schwank=0.4)
    g.bend(c.t0, (14.0, 0.0), 0.01)
    g.arm(c.t0, "r", "handy_schauen", 0.01)
    g.look(c.t0, (VERSTECK[0] - 0.12, VERSTECK[1] - 0.35, 1.25), 0.01)
    c.halte("Gamer", "r", "handy", bild="handy_mama.png", loc=(0.0, -0.05, -0.08), rot=(-75, 0, 180))
    tuer_offen(c)
    c.pov.shake = 0.4
    c.pov.at(c.t0, (VERSTECK[0] + 0.05, -1.5, 1.12), (VERSTECK[0], VERSTECK[1] - 0.3, 1.48), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, (VERSTECK[0] + 0.05, -1.42, 1.14), None, 2.5)


@shot("27_fluestern", "strasse", lambda T: T.W("p14", 4))
def s27(c):
    """„… und flüsterst: Mama, am Himmel ist was Gelbes. Es geht nicht weg.“ – Handy am Ohr, Blick nach oben."""
    rot = heading(VERSTECK, (VERSTECK[0], -3.0))
    tuer_offen(c)
    g = gamer(c, VERSTECK, rot, look=(VERSTECK[0] - 1.0, -3.0, 1.9), schwank=0.4)
    g.bend(c.t0, (16.0, 0.0), 0.01)
    g.arm(c.t0, "r", "telefon", 0.01)
    c.halte("Gamer", "r", "handy", loc=(0.0, -0.03, -0.06), rot=(0, 0, 90))
    g.say(c.S("p14"), c.env_teil("p14", 6, 15))
    g.look(c.W("p14", 8), (VERSTECK[0] + 1.0, -3.0, 2.4), 0.25)
    g.look(c.W("p14", 11), SS.SONNE, 0.25)
    g.brow(c.t0, "sorge", 0.01)
    c.pov.shake = 0.4
    k = V((VERSTECK[0], VERSTECK[1], 1.65 - 0.06))
    c.pov.at(c.t0, vorn(VERSTECK, rot, 0.9, 1.5), k, 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, vorn(VERSTECK, rot, 0.75, 1.52), None, 3.0)


@shot("28_still", "strasse", lambda T: T.S("p15"))
def s28(c):
    """„Mama ist still. Drei fucking Sekunden lang.“ – er wartet, Grillen zirpen."""
    rot = heading(VERSTECK, (VERSTECK[0], -3.0))
    tuer_offen(c)
    g = gamer(c, VERSTECK, rot, look="cam", schwank=0.8)
    g.bend(c.t0, (6.0, 0.0), 0.01)
    g.arm(c.t0, "r", "telefon", 0.01)
    c.halte("Gamer", "r", "handy", loc=(0.0, -0.03, -0.06), rot=(0, 0, 90))
    c.pov.shake = 0.15
    k = V((VERSTECK[0], VERSTECK[1], 1.6))
    c.pov.at(c.t0, vorn(VERSTECK, rot, 0.8, 1.56), k, 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, vorn(VERSTECK, rot, 0.62, 1.57), None, max(0.5, c.t1 - c.t0 - 0.1))


@shot("29_sonne_mama", "strasse", lambda T: T.S("m01"))
def s29(c):
    """„Schatz… das ist die Sonne.“ – Augen auf, Erkenntnis (oder auch nicht)."""
    rot = heading(VERSTECK, (VERSTECK[0], -3.0))
    tuer_offen(c)
    g = gamer(c, VERSTECK, rot, look="cam", schwank=0.3)
    g.bend(c.t0, (5.0, 0.0), 0.01)
    g.arm(c.t0, "r", "telefon", 0.01)
    c.halte("Gamer", "r", "handy", loc=(0.0, -0.03, -0.06), rot=(0, 0, 90))
    g.eyes(c.W("m01", 4) - 0.05, "auf", 0.12)
    g.brow(c.W("m01", 4) - 0.05, "schreck", 0.12)
    c.pov.shake = 0.15
    k = V((VERSTECK[0], VERSTECK[1], 1.6))
    c.pov.at(c.t0, vorn(VERSTECK, rot, 0.88, 1.56), k, 0.01, lens=30)
    c.pov.at(c.W("m01", 4), vorn(VERSTECK, rot, 0.7, 1.58), None, 0.25)


@shot("30_rein", "strasse", lambda T: T.S("p16"))
def s30(c):
    """„Du gehst wieder rein.“ – zurück ins Haus, Tür knallt zu."""
    g = gamer(c, VERSTECK, heading(VERSTECK, TUER_IN), look=None, schwank=1.0)
    g.eyes(c.t0, "halb", 0.01)
    t_rein = c.t0 + 1.05
    g.move(c.t0, c.t0 + 0.6, (TUER_AUS[0] + 0.05, TUER_AUS[1], 0.0), walk=True, rot=heading(VERSTECK, TUER_AUS))
    g.move(c.t0 + 0.6, t_rein, (TUER_IN[0], TUER_IN[1] + 0.4, 0.0), walk=True, rot=180.0)
    c.dreh("haustuer", 2, [(c.t0, 100.0), (t_rein, 100.0), (t_rein + 0.22, 0.0)], ease="in")
    c.pov.shake = 0.6
    c.pov.at(c.t0, (1.0, -3.6, 1.45), (0.6, -0.2, 1.2), 0.01, lens=24)
    c.pov.stoss(t_rein + 0.22, 0.02, 0.5)


# ================================================================== ZIMMER (Ende)
@shot("31_rollladen", "zimmer", lambda T: T.W("p16", 4))
def s31(c):
    """„Rollladen runter.“ – das Licht verschwindet, RATTATATA."""
    g = gamer(c, G_FENSTER, -90.0, look=(Z.FENSTER[0], Z.FENSTER[1], 1.6), schwank=0.5)
    g.arm(c.t0, "l", "kabel", 0.01)
    oben = (Z.FENSTER[0] - 0.02, Z.FENSTER[1], Z.F_U + Z.F_H / 2 + Z.ROLL_AUF)
    unten = (Z.FENSTER[0] - 0.02, Z.FENSTER[1], Z.F_U + Z.F_H / 2)
    c.schieb("rollladen", [(c.t0, oben), (c.t0 + 0.1, oben), (c.t0 + 0.7, unten)], ease="linear")
    c.pov.shake = 0.6
    c.pov.at(c.t0, (-0.2, -0.75, 1.5), (-1.95, 0.5, 1.5), 0.01, lens=20)
    c.pov.stoss(c.t0 + 0.72, 0.015, 0.4)


@shot("32_tag4", "zimmer", lambda T: T.W("p16", 6))
def s32(c):
    """„Tag vier.“ – zurück im Stuhl, Monitorlicht, wie am Anfang (Schleife)."""
    g = gamer_s(c, look="cam", schwank=2.0)
    g.bend(c.t0, (-4.0, 0.0), 0.01)
    k = kopf(SITZ, True)
    c.pov.shake = 0.35
    c.pov.at(c.t0, (0.07, 1.55, 1.34), k + V((0, 0.12, 0.0)), 0.01, lens=36)
    c.pov.at(c.t0 + 0.05, None, None, 2.0, lens=30)
