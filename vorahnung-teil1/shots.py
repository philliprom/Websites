"""Einstellungen für DIE VORAHNUNG · Teil 1 (Set „bus“). In der Vision steht der Bus, die Welt zieht vorbei
(welt_bruecke fährt −y); Kurve und Absturz drehen/verschieben welt_dreh (Drehpunkt am Bus). Danach steht der Bus vor
der Schule (welt_schule), am Ende fährt er ohne Finn, Emil, Lara und Herrn Wolff los."""
import math
import random

from mathutils import Euler, Vector

from details_bus import SEG as BR_SEG, Y0 as BR_Y0, Y1 as BR_Y1
import zeitlupe as ZL
from set_bus import BODEN, EMIL, FAHRER, FINN_AUGE, LARA, LASTER_Y, SPEED, WEG as WEG_WELT

SHOTS = []


def shot(sid, set_, start):
    def deco(fn):
        SHOTS.append(dict(id=sid, set=set_, start=start, fn=fn))
        return fn
    return deco


def heading(frm, to):
    dx, dy = to[0] - frm[0], to[1] - frm[1]
    return math.degrees(math.atan2(dx, -dy))


FINN = Vector(FINN_AUGE)
FINN_STEH = Vector((0.2, 3.1, BODEN + 1.67))           # Finn steht im Gang
FAHRER_KOPF = Vector((FAHRER[0], FAHRER[1], BODEN + 1.4))
WOLFF_POS = (0.05, 4.85, BODEN)
VORN = Vector((0.0, 30.0, 2.0))
AUSSEN = Vector((3.4, 1.2, 0.2 + 1.67))                # Finn auf dem Gehweg
E2, L2, W2 = (2.6, 3.4, 0.2), (4.35, 3.5, 0.2), (3.55, 4.7, 0.2)
WEG = (0.0, -60.0, -20.0)
ROHRE = [(-0.62, 1.68), (0.0, 1.68), (0.62, 1.68), (-0.31, 2.2), (0.31, 2.2)]


def kopf_sitz(p, dz=0.0):
    return Vector((p[0], p[1], BODEN + 1.31 + dz))


def kopf_steh(p, dz=0.0, h=1.67):
    return Vector((p[0], p[1], p[2] + h + dz))


EMIL_KOPF, LARA_KOPF = kopf_sitz(EMIL), kopf_sitz(LARA)
LARA_BLICK = FINN + Vector((-0.35, -0.05, 0.18))       # Finn dreht sich in den Gang (sonst verdeckt die eigene Lehne)
WOLFF_KOPF = kopf_steh(WOLFF_POS, h=1.74)


def fahrt(c, mit_welt=True):
    """Brücke zieht vorbei (Bus steht), Schule weg."""
    if mit_welt:
        c.schieb("welt_bruecke", [(c.t0, (0, -SPEED * c.t0, 0)), (c.t1, (0, -SPEED * c.t1, 0))], ease="linear")
    c.schieb("welt_schule", [(c.t0, WEG_WELT)])
    c.schieb("bus", [(c.t0, (0, 0, 0))])
    c.dreh("bustuer", 2, [(c.t0, 0.0)])


def schule(c, tuer=80.0, bus=(0, 0, 0)):
    c.schieb("welt_dreh", [(c.t0, WEG_WELT)])            # Brücke und Laster weg
    for k in range(5):
        c.schieb(f"rohr_{k + 1}", [(c.t0, WEG_WELT)])
    c.schieb("gurt", [(c.t0, WEG_WELT)])
    c.schieb("welt_schule", [(c.t0, (0, 0, 0))])
    if tuer is not None:
        c.dreh("bustuer", 2, [(c.t0, tuer)])
    if bus is not None:
        c.schieb("bus", [(c.t0, bus)])


def leute(c, innen=True, wolff=None):
    e, l, f, e2, l2, w = (c.a[n] for n in ("Emil", "Lara", "Fahrer", "Emil2", "Lara2", "Wolff"))
    for a in (e, l, e2, l2, w):
        a.place(WEG, 0)
    f.place((FAHRER[0], FAHRER[1], BODEN), 180)
    f.look(c.t0, VORN, 0.01)
    if innen:
        e.place((EMIL[0], EMIL[1], BODEN), 180)
        l.place((LARA[0], LARA[1], BODEN), 180)
        e.look(c.t0, "cam", 0.01)
        l.look(c.t0, "cam", 0.01)
    else:
        e2.place(E2, heading(E2, AUSSEN))
        l2.place(L2, heading(L2, AUSSEN))
        e2.look(c.t0, "cam", 0.01)
        l2.look(c.t0, "cam", 0.01)
    if wolff:
        w.place(wolff, heading(wolff, FINN if innen else AUSSEN))
        w.look(c.t0, "cam", 0.01)
    return e, l, f, e2, l2, w


def handy(c, n, pos, richtung=(0, 1)):
    p, (dx, dy) = Vector(pos), richtung
    c.pov.at(c.t0, pos=p + Vector((0, 0, -0.04)), target=p + Vector((0.55 * dx, 0.55 * dy, -0.95)), dur=0.01, lens=22)
    c.pov.at(c.t0 + 0.2, target=p + Vector((0.6 * dx, 0.6 * dy, -0.9)), dur=1.5)
    c.phone(f"r{n}", raise_at=c.t0, lower_at=c.t1 - 0.25)
    c.pov.shake = 0.6


# ---------------------------------------------------------------- Vision: Bus auf der Brücke
@shot("02_lara", "bus", lambda c: c.S("v02") - 0.25)
def s02(c):
    fahrt(c)
    e, l, f, *_ = leute(c)
    l.brow(c.t0, "sorge", 0.01)
    l.say(c.S("v02"), c.env("v02"))
    c.pov.at(c.t0, pos=LARA_BLICK, target=LARA_KOPF + Vector((0.05, 0.0, -0.05)), dur=0.01, lens=20)
    c.pov.shake = 0.6
    c.phone(None)


@shot("03_laster", "bus", lambda c: c.S("v03") - 0.25)   # endet bei 04a (E(v03) + 0.3)
def s03(c):
    fahrt(c)
    e, l, f, *_ = leute(c)
    e.say(c.S("v03"), c.env("v03"))
    e.arm(c.S("v03") + 0.2, "r", "zeigen", 0.3)
    e.look(c.S("v03"), Vector((0.0, LASTER_Y - 3.0, 2.0)), 0.3)
    c.pov.at(c.t0, pos=FINN, target=EMIL_KOPF + Vector((0.05, 0.05, -0.05)), dur=0.01, lens=20)
    c.pov.at(c.t0 + 0.35, target=Vector((0.0, LASTER_Y - 3.0, 2.0)), dur=0.5, lens=30)
    c.pov.at(c.S("v03") + 1.0, target=Vector((0.0, LASTER_Y - 2.2, 2.35)), dur=0.9, lens=60)   # der lose Gurt
    c.pov.shake = 0.45
    c.phone(None)


def crash_zeiten(c):
    """Gleiche Formeln wie timeline.py (riss, aussen) und sound.py."""
    A = c.E("v02")                                     # Gurt reißt nach Laras Satz
    z = dict(gurt=A + 0.55, riss=c.S("v04") - 0.15, aussen=c.E("v04") + 0.15)
    z["aufprall"], z["fall"] = z["aussen"] + 0.6, z["aussen"] + 1.05
    return z


def rohr_keys(ts, p0, p1, halbe, dauer, z_end=0.3):
    """Rohr überschlägt sich (je halbe Drehung 180°), springt auf der Fahrbahn: senkrecht hoch (Mitte 2,4 m), waagrecht unten."""
    keys, n = [], 2 * halbe
    for i_ in range(n + 1):
        u = i_ / n
        zz = p0[2] if i_ == 0 else (2.4 if i_ % 2 else (z_end if i_ == n else 0.3))
        keys.append((ts + dauer * u, (p0[0] + (p1[0] - p0[0]) * u, p0[1] + (p1[1] - p0[1]) * u, zz), 90.0 * i_))
    return keys


def crash_rohre(c, z, weg_ab=None):
    if weg_ab is not None:
        for k in range(5):
            c.schieb(f"rohr_{k + 1}", [(c.t0, WEG_WELT)])
        c.schieb("gurt", [(c.t0, WEG_WELT)])
        return
    tg, tr = z["gurt"], z["riss"]
    y0 = LASTER_Y - 2.2
    bahnen = {
        3: rohr_keys(tg + 0.08, (-0.31, y0, 2.2), (-2.6, -2.0), 3, tr + 0.5 - tg),
        4: rohr_keys(tg + 0.12, (0.31, y0, 2.2), (0.25, 8.3), 2, tr - tg - 0.12, z_end=2.2),   # in die Frontscheibe
        0: rohr_keys(tg + 0.3, (-0.62, y0, 1.68), (-3.0, -6.0), 3, tr + 0.7 - tg),
        1: rohr_keys(tg + 0.38, (0.0, y0, 1.68), (2.4, -5.0), 3, tr + 0.75 - tg),
        2: rohr_keys(tg + 0.46, (0.62, y0, 1.68), (3.0, -8.0), 4, tr + 0.9 - tg),
    }
    for k, bahn in bahnen.items():
        n = f"rohr_{k + 1}"
        if weg_ab is not None:
            c.schieb(n, [(c.t0, WEG_WELT)])
            continue
        c.schieb(n, [(c.t0, bahn[0][1])] + [(t, p) for t, p, _ in bahn], ease="linear")
        c.dreh(n, 0, [(c.t0, 0.0)] + [(t, r) for t, _, r in bahn], ease="linear")
    yg = LASTER_Y - 2.2
    if weg_ab is not None:
        c.schieb("gurt", [(c.t0, WEG_WELT)])
        return
    c.schieb("gurt", [(c.t0, (0, yg, 2.5)), (tg, (0, yg, 2.5)), (tg + 0.12, (1.2, yg - 0.6, 3.6)), (tg + 0.45, (3.5, yg - 5.0, 4.5)),
                      (tg + 1.2, (6.0, yg - 16.0, 0.5))], ease="linear")
    c.dreh("gurt", 1, [(c.t0, 0.0), (tg, 0.0), (tg + 0.45, 300.0), (tg + 1.2, 720.0)], ease="linear")
    c.dreh("gurt", 0, [(c.t0, 0.0), (tg, 0.0), (tg + 1.2, 200.0)], ease="linear")
    c.dreh("laster", 2, [(c.t0, 0.0), (tg + 0.1, 0.0), (tg + 0.4, 6.0), (tg + 0.7, -5.0), (tg + 1.0, 4.0), (tg + 1.3, -2.0)],
           ease="inout")                                           # Laster schlingert


@shot("04a_gurt", "bus", lambda c: c.E("v02") + 0.3)
def s04a(c):
    z = crash_zeiten(c)
    fahrt(c)
    leute(c)
    crash_rohre(c, z)
    c.pov.at(c.t0, pos=FINN, target=Vector((0.0, LASTER_Y - 2.2, 2.4)), dur=0.01, lens=70)
    c.pov.at(z["gurt"] + 0.05, target=Vector((0.3, LASTER_Y - 2.8, 2.6)), dur=0.35, lens=85)
    c.pov.shake = 0.35
    c.phone(None)


@shot("04b_rohre", "bus", lambda c: c.E("v02") + 0.85)
def s04b(c):
    z = crash_zeiten(c)
    fahrt(c)
    e, l, f, *_ = leute(c)
    e.brow(c.t0, "schreck", 0.01)
    crash_rohre(c, z)
    c.pov.at(c.t0, pos=FINN, target=Vector((0.1, 16.0, 1.6)), dur=0.01, lens=24)
    c.pov.at(c.t0 + 0.1, target=Vector((0.25, 9.0, 2.0)), dur=z["riss"] - c.t0, lens=20)   # es kommt auf uns zu
    c.pov.shake = 0.9
    c.phone(None)


@shot("04c_fahrer", "bus", lambda c: c.S("v04") - 0.1)
def s04c(c):
    z = crash_zeiten(c)
    fahrt(c, mit_welt=False)
    c.schieb("welt_bruecke", [(c.t0, (0, -SPEED * c.t0, 0)), (c.t1, (0, -SPEED * c.t1, 0))], ease="linear")
    c.dreh("welt_dreh", 2, [(c.t0, 0.0), (c.t1, 16.0)], ease="in")            # er reißt das Lenkrad herum
    c.schieb("welt_dreh", [(c.t0, (0, 0, 0)), (c.t1, (-1.8, 0, 0))], ease="in")
    crash_rohre(c, z)
    e, l, f, *_ = leute(c)
    f.brow(c.t0, "schreck", 0.01)
    f.say(c.S("v04"), c.env("v04"))
    f.look(c.t0, "cam", 0.01)
    f.look(c.S("v04") + 0.5, VORN, 0.2)
    f.bend(c.t0 + 0.1, (-6, 28), 0.25)
    e.brow(c.t0, "schreck", 0.01)
    c.pov.at(c.t0, pos=FINN, target=FAHRER_KOPF + Vector((0.15, 0.35, 0.0)), dur=0.01, lens=20)
    c.pov.tilt(c.t0, -7, 0.08)
    c.pov.tilt(c.t1 - 0.35, 12, 0.35)
    c.pov.shake = 1.6
    c.phone(None)


def crash_effekte(c, ta, tf, te, funken_ab=None):
    """Funken (Bus schrammt am Geländer), Glassplitter aus dem Fenster, fliegende Geländerteile (Wurfparabeln,
    dichte Schlüssel); das Geländer bricht an der Kontaktstelle auf: Abschnitte werden nach außen gedrückt, reißen ab
    und stürzen mit (Rückmeldung: „der Bus glitscht durch die Leitplanke“)."""
    r = random.Random(int(ta * 1000))
    dt = 1 / 30
    ky = 5.6                                           # Kontaktstelle vorn rechts (Bus-y)

    def flug(name, t_an, t_aus, p0, v):
        keys = [(c.t0, WEG_WELT), (t_an - 0.01, WEG_WELT)]
        for i in range(int((t_aus - t_an) / dt) + 1):
            d = i * dt
            keys.append((t_an + d, (p0[0] + v[0] * d, p0[1] + v[1] * d, p0[2] + v[2] * d - 4.9 * d * d)))
        if t_aus < te:
            keys.append((t_aus + 0.01, WEG_WELT))
        c.schieb(name, keys, ease="linear")

    f0 = ta - 0.12 if funken_ab is None else funken_ab
    for k in range(28):
        t_an = f0 + (tf - f0) * k / 28
        v = (r.uniform(-1.0, 2.5), r.uniform(-16.0, -9.0), r.uniform(1.0, 4.5))
        p0 = (3.15 + r.uniform(-0.2, 0.2), ky + 1.4 * max(t_an - ta, 0) / (tf - ta) + r.uniform(-0.3, 0.3), 0.8 + r.uniform(-0.3, 0.2))
        flug(f"funke_{k + 1}", t_an, min(te, t_an + r.uniform(0.25, 0.45)), p0, v)
        c.dreh(f"funke_{k + 1}", 0, [(c.t0, math.degrees(math.atan2(-v[1], v[2])))])
    for k in range(18):
        flug(f"scherbe_{k + 1}", ta + 0.03, te, (1.3, r.uniform(4.3, 5.9), r.uniform(1.7, 2.7)),
             (r.uniform(2.0, 5.5), r.uniform(-6.0, 1.0), r.uniform(0.5, 3.5)))
        c.dreh(f"scherbe_{k + 1}", k % 3, [(ta, 0.0), (te, r.uniform(400, 900))], ease="linear")
    for k in range(12):
        flug(f"splitter_{k + 1}", ta + 0.02 * (k % 4), te, (3.3, ky + r.uniform(-0.5, 1.5), r.uniform(0.5, 1.1)),
             (r.uniform(0.8, 2.5), r.uniform(-13.0, -6.0), r.uniform(1.5, 4.5)))
        c.dreh(f"splitter_{k + 1}", k % 3, [(ta, 0.0), (te, r.uniform(300, 800))], ease="linear")
    lo, hi = ky + SPEED * ta - 4.0, ky + SPEED * tf + 3.0
    for k in range(int((BR_Y1 - BR_Y0) / BR_SEG) + 1):
        ya = BR_Y0 + k * BR_SEG
        if ya + BR_SEG < lo or ya > hi:
            continue
        hinten = ya + BR_SEG < ky + SPEED * ta - 0.3       # schon vorbei (nur geschrammt): reißt erst mit, wenn der Bus kippt
        tk = tf + 0.08 if hinten else min(max((ya - ky) / SPEED, ta - 0.05), tf)
        abreissen(c, f"gel_seg_{k}", tk, te, ya + BR_SEG / 2, schwach=hinten)


def abreissen(c, name, tk, te, ym, schwach=False):
    """Geländer-Abschnitt (Ursprung = Brückenursprung) wird an der Kante (Gelenk x 3,3 / z 0) vom Bus nach außen gedrückt
    (0,12 s), reißt ab und fliegt/fällt mit Drehung. Dichte Schlüssel je Bild, Lage so, dass das Gelenk mitgeht."""
    P = Vector((3.3, ym, 0.0))
    tp, vy = 0.12, (2.0 if schwach else 4.0)            # vy: vom Bus mitgerissen (Brückenkoordinaten)
    th_end, spin = (25.0, 160.0) if schwach else (40.0, 260.0)
    dreh_z = 25.0 if int(ym // BR_SEG) % 2 else -25.0
    kl, k1, k2 = [], [], []
    for i in range(int(round((te - c.t0) * 30)) + 2):
        t = c.t0 + i / 30
        if t < tk:
            off, th, ph = Vector((0, 0, 0)), 0.0, 0.0
        elif t < tk + tp:
            u = (t - tk) / tp
            u = u * (2 - u)
            off, th, ph = Vector((0.7 * u, 0.15 * vy * u, 0.1 * u)), th_end * u, 0.0
        else:
            d = t - tk - tp
            off = Vector((0.7 + 2.0 * d, 0.15 * vy + vy * d, 0.1 + 1.0 * d - 4.9 * d * d))
            th, ph = th_end + spin * d, dreh_z * d
        R = Euler((0.0, math.radians(th), math.radians(ph)), "XYZ").to_matrix()
        L = P - R @ P + off
        kl.append((t, (L.x, L.y, L.z)))
        k1.append((t, th))
        k2.append((t, ph))
    c.schieb(name, kl, ease="linear")
    c.dreh(name, 1, k1, ease="linear")
    c.dreh(name, 2, k2, ease="linear")


def aussen_crash(c, ta, tf):
    """Außenkamera neben der Brücke: Bus kracht durchs Geländer (ta) und kippt über die Kante (tf)."""
    fahrt(c)
    crash_rohre(c, None, weg_ab=c.t0)
    c.schieb("bus", [(c.t0, (0.2, 0, 0)), (ta, (0.38, 0.4, 0.0)), (tf, (2.6, 1.4, -1.0)), (c.t1 + 0.3, (4.5, 2.2, -4.0))], ease="in")
    c.dreh("bus", 2, [(c.t0, -4.0), (ta, -12.0), (tf, -20.0)], ease="linear")
    c.dreh("bus", 1, [(c.t0, 0.0), (ta, 2.0), (tf, 26.0)], ease="in")
    c.dreh("bus", 0, [(c.t0, 0.0), (ta, 0.0), (tf, -12.0)], ease="in")
    crash_effekte(c, ta, tf, c.t1 + 0.1)
    e, l, f, *_ = leute(c)
    for a in (e, l, f):
        a.place(WEG, 0)
    c.pov.at(c.t0, pos=Vector((7.5, -3.5, 1.2)), target=Vector((1.8, 4.5, 1.3)), dur=0.01, lens=20)
    c.pov.at(ta - 0.1, target=Vector((3.0, 4.5, 1.0)), dur=0.4, lens=22)
    c.pov.tilt(ta, -4, 0.08)
    c.pov.tilt(ta + 0.1, 3, 0.3)
    c.pov.shake = 0.8
    c.phone(None)


def fall_innen(c, lara=True):
    """Innen: durch die Frontscheibe rasen die Pfeiler vorbei, das Wasser kommt immer schneller."""
    fahrt(c, mit_welt=False)
    c.schieb("welt_bruecke", [(c.t0, (0, -SPEED * c.t0, 0)), (c.t1, (0, -SPEED * c.t1, 0))], ease="linear")
    c.dreh("welt_dreh", 2, [(c.t0, 20.0), (c.t1, 26.0)], ease="linear")
    c.dreh("welt_dreh", 0, [(c.t0, 18.0), (c.t1, 62.0)], ease="in")
    c.schieb("welt_dreh", [(c.t0, (-3.5, 0, 2.0)), (c.t1, (-6.0, 6.0, 49.0))], ease="in")
    crash_rohre(c, None, weg_ab=c.t0)
    for k in range(10):
        c.schieb(f"splitter_{k + 1}", [(c.t0, WEG_WELT)])
    e, l, f, *_ = leute(c)
    e.brow(c.t0, "schreck", 0.01)
    e.bend(c.t0, (-15, 30), 0.2)
    l.brow(c.t0, "schreck", 0.01)
    if lara:
        l.say(c.S("v05"), c.env("v05"))
    c.pov.at(c.t0, pos=FINN, target=FINN + Vector((-0.4, 3.0, -1.2)), dur=0.01, lens=18)
    c.pov.at(c.t0 + 0.1, target=FINN + Vector((-0.5, 3.0, -2.0)), dur=c.t1 - c.t0, lens=16)
    c.pov.tilt(c.t0, 22, 0.01)
    c.pov.tilt(c.t0 + 0.05, 38, c.t1 - c.t0)
    c.pov.shake = 2.0
    c.phone(None)


def vorschau_crash(c):
    """Haken (0 s bis zum weißen Blitz), ganz von außen: Der Bus schlingert schon aufs Geländer zu, kracht durch (ta),
    kippt über die Kante (tf) und stürzt in die Tiefe; die Kamera schwenkt mit nach unten. Dichte Schlüssel, damit die
    Bewegung flüssig bleibt (kein Abbremsen an jedem Schlüssel)."""
    ta, tf, te = 0.45, 0.9, c.t1 + 0.1
    c.zeit = ZL.anim                                    # Zeitlupe beim Durchbruch (render_shot.py: Bildzeit -> Animationszeit)
    fahrt(c)
    crash_rohre(c, None, weg_ab=c.t0)

    def ecke_x(ps):                                     # Bus-x, bei dem die vordere rechte Ecke (1,25 | 6,0) bei x 2,80 liegt
        return 2.80 - (1.25 * math.cos(math.radians(ps)) + 6.0 * math.sin(math.radians(-ps)))
    pos, yaw, roll, pitch = [], [], [], []
    n = int(round((te - c.t0) * 30)) + 1
    for i in range(n):
        t = c.t0 + i / 30
        if t <= ta:                                     # schrammt: vordere rechte Ecke genau an der Leitplanke, rattert
            u = max(0.0, (t - c.t0) / (ta - c.t0))
            ps = -5.0 - 2.0 * u
            rat = 0.5 * math.sin(2 * math.pi * 11 * t)
            p, r = (ecke_x(ps), 0.2 * u, 0.0), (ps, 2.0 * u + rat, 0.3 * rat)
        elif t <= tf:
            u = (t - ta) / (tf - ta)
            x1 = ecke_x(-7.0)
            p, r = (x1 + (2.8 - x1) * u * u, 0.2 + 1.0 * u, -0.9 * u * u), (-7.0 - 13.0 * u, 2.0 + 24.0 * u * u, -12.0 * u * u)
        else:
            d = t - tf
            p = (2.8 + 2.6 * d - 0.6 * d * d, 1.2 + 0.5 * d, -0.9 - 2.0 * d - 4.9 * d * d)
            r = (-20.0 - 5.0 * d, 26.0 + 30.0 * d, -12.0 - 16.0 * d)
        pos.append((t, p)); yaw.append((t, r[0])); roll.append((t, r[1])); pitch.append((t, r[2]))
    c.schieb("bus", pos, ease="linear")
    c.dreh("bus", 2, yaw, ease="linear")
    c.dreh("bus", 1, roll, ease="linear")
    c.dreh("bus", 0, pitch, ease="linear")
    crash_effekte(c, ta, tf, te, funken_ab=c.t0)
    e, l, f, *_ = leute(c)
    for a in (e, l, f):
        a.place(WEG, 0)
    c.pov.at(c.t0, pos=Vector((7.5, -3.5, 1.2)), target=Vector((1.8, 4.5, 1.3)), dur=0.01, lens=20)
    c.pov.at(ta - 0.1, target=Vector((3.0, 4.5, 1.0)), dur=0.4, lens=22)
    c.pov.at(tf, pos=Vector((9.0, -5.0, 1.0)), target=Vector((4.5, 2.5, -5.0)), dur=0.8, lens=20)
    c.pov.at(tf + 0.8, target=Vector((5.0, 2.5, -14.0)), dur=c.t1 - tf - 0.8, lens=20)
    c.pov.tilt(ta, -4, 0.08)
    c.pov.tilt(ta + 0.1, 3, 0.3)
    c.pov.shake = 0.8
    c.phone(None)


@shot("00a_vorschau", "bus", lambda c: 0.0)
def s00a(c):
    vorschau_crash(c)                                   # Sekunde 0 bis zum Blitz: Crash und Sturz von außen


@shot("04d_aussen", "bus", lambda c: c.E("v04") + 0.15)
def s04d(c):
    z = crash_zeiten(c)
    aussen_crash(c, z["aufprall"], z["fall"])


@shot("04e_fall", "bus", lambda c: c.E("v04") + 1.2)
def s04e(c):
    fall_innen(c)


# ---------------------------------------------------------------- Wirklichkeit: der Bus steht noch vor der Schule
@shot("05_aufwachen", "bus", lambda c: c.S("w01") - 0.45)
def s05(c):
    schule(c)
    e, l, f, *_ = leute(c)
    e.brow(c.t0, "sorge", 0.01)
    e.say(c.S("w01"), c.env("w01"))
    c.pov.at(c.t0, pos=FINN + Vector((0, 0, -0.1)), target=EMIL_KOPF + Vector((0.1, 0.5, 0.4)), dur=0.01, lens=18)
    c.pov.at(c.t0 + 0.1, pos=FINN, target=EMIL_KOPF + Vector((0.05, 0.05, -0.05)), dur=0.5, lens=18)
    c.pov.tilt(c.t0, 9, 0.01)
    c.pov.tilt(c.t0 + 0.1, 0, 0.5)
    c.pov.shake = 0.9
    c.phone(None)


@shot("06_gesehen", "bus", lambda c: c.S("w02") - 0.2)
def s06(c):
    schule(c)
    e, l, f, *_ = leute(c)
    e.brow(c.t0, "skeptisch", 0.01)
    c.pov.at(c.t0, pos=FINN, target=EMIL_KOPF + Vector((0.05, 0.05, -0.05)), dur=0.01, lens=18)
    c.pov.at(c.S("w02") + 0.5, target=Vector((7.0, 7.0, 2.6)), dur=0.6, lens=20)    # raus: die Schule, alles ruhig
    c.pov.shake = 0.6
    c.phone(None)


@shot("07_dejavu", "bus", lambda c: c.S("w03") - 0.2)
def s07(c):
    schule(c)
    e, l, f, *_ = leute(c)
    l.brow(c.t0, "sorge", 0.01)
    l.say(c.S("w03"), c.env("w03"))
    c.pov.at(c.t0, pos=LARA_BLICK, target=LARA_KOPF + Vector((0.05, 0.0, -0.05)), dur=0.01, lens=20)
    c.pov.at(c.t0 + 0.1, target=LARA_KOPF + Vector((0.04, 0.0, -0.04)), dur=c.t1 - c.t0, lens=32)   # langsam ran
    c.pov.shake = 0.4
    c.phone(None)


@shot("08_regel1", "bus", lambda c: c.buzz(1) - 0.1)
def s08(c):
    schule(c)
    leute(c)
    handy(c, 1, FINN)


@shot("09_aufstehen", "bus", lambda c: c.S("w04") - 0.3)
def s09(c):
    schule(c)
    e, l, f, e2, l2, w = leute(c, wolff=WOLFF_POS)
    e.brow(c.t0, "schreck", 0.01)
    w.brow(c.S("w05") - 0.2, "boese", 0.2)
    w.say(c.S("w05"), c.env("w05"))
    c.pov.at(c.t0, pos=FINN, target=Vector((0.0, -2.0, 2.3)), dur=0.01, lens=20)
    c.pov.at(c.t0 + 0.1, pos=FINN_STEH, target=Vector((0.0, -4.0, 2.3)), dur=0.45, lens=20)   # steht auf, nach hinten
    c.pov.at(c.S("w05") - 0.25, target=WOLFF_KOPF + Vector((0, 0, -0.05)), dur=0.35, lens=22)
    c.pov.shake = 0.9
    c.phone(None)


@shot("10_wolff", "bus", lambda c: c.S("w06") - 0.2)
def s10(c):
    schule(c)
    e, l, f, e2, l2, w = leute(c, wolff=WOLFF_POS)
    w.brow(c.t0, "boese", 0.01)
    w.say(c.S("w07"), c.env("w07"))
    w.arm(c.S("w07") + 0.1, "r", "zeigen", 0.3)
    c.pov.at(c.t0, pos=FINN_STEH, target=WOLFF_KOPF + Vector((0, 0, -0.05)), dur=0.01, lens=24)
    c.pov.shake = 0.6
    c.phone(None)


@shot("11_mitkommen", "bus", lambda c: c.S("w08") - 0.2)
def s11(c):
    schule(c)
    e, l, f, e2, l2, w = leute(c, wolff=WOLFF_POS)
    e.say(c.S("w08"), c.env("w08"))
    l.say(c.S("w09"), c.env("w09"))
    c.pov.at(c.t0, pos=FINN_STEH, target=EMIL_KOPF + Vector((0, 0, -0.05)), dur=0.01, lens=22)
    c.pov.at(c.S("w09") - 0.25, target=LARA_KOPF + Vector((0, 0, -0.05)), dur=0.35, lens=22)
    c.pov.shake = 0.5
    c.phone(None)


# ---------------------------------------------------------------- draußen: der Bus fährt ohne sie
@shot("12_abfahrt", "bus", lambda c: c.S("w10") - 2.6)
def s12(c):
    schule(c, tuer=None, bus=None)
    tz, tab = c.t0 + 0.9, c.t0 + 1.3                    # Tür zu (timeline.py: countdown endet), Bus fährt los
    c.dreh("bustuer", 2, [(c.t0, 80.0), (c.t0 + 0.3, 80.0), (tz, 0.0)])
    c.schieb("bus", [(c.t0, (0, 0, 0)), (tab, (0, 0, 0)), (c.t1, (0, 34.0, 0))], ease="in")
    e, l, f, e2, l2, w = leute(c, innen=False, wolff=W2)
    f.move(tab, c.t1, (FAHRER[0], FAHRER[1] + 34.0, BODEN), walk=False)
    for a in (e2, l2, w):
        a.look(c.t0, Vector((0.5, 8.0, 2.0)), 0.01)
    e2.look(c.S("w10") - 0.1, "cam", 0.3)
    e2.say(c.S("w10"), c.env("w10"))
    c.pov.at(c.t0, pos=AUSSEN, target=Vector((1.1, 5.0, 1.7)), dur=0.01, lens=20)
    c.pov.at(tab + 0.3, target=Vector((0.6, 22.0, 2.0)), dur=1.2, lens=22)
    c.pov.at(c.S("w10") - 0.1, target=kopf_steh(E2, -0.05), dur=0.4, lens=24)
    c.pov.shake = 0.5
    c.phone(None)


@shot("13_spaeter", "bus", lambda c: c.E("w10") + 0.2)
def s13(c):
    schule(c, tuer=0.0, bus=WEG_WELT)
    e, l, f, e2, l2, w = leute(c, innen=False, wolff=W2)
    f.place(WEG, 0)
    w.arm(c.t0, "r", "liste", 0.01)
    c.phone_prop = "Wolff"
    w.look(c.t0, Vector((0.0, 20.0, 1.8)), 0.01)
    w.say(c.S("w11"), c.env("w11"))
    w.brow(c.S("w11") + 0.3, "schreck", 0.3)
    w.look(c.S("w11") + 0.8, "cam", 0.3)
    c.pov.at(c.t0, pos=AUSSEN, target=kopf_steh(W2, -0.05, h=1.74), dur=0.01, lens=34)
    c.pov.shake = 0.5
    c.phone(None)


@shot("14_woher", "bus", lambda c: c.S("w12") - 0.2)
def s14(c):
    schule(c, tuer=0.0, bus=WEG_WELT)
    e, l, f, e2, l2, w = leute(c, innen=False, wolff=W2)
    f.place(WEG, 0)
    l2.brow(c.t0, "schreck", 0.01)
    l2.say(c.S("w12"), c.env("w12"))
    c.pov.at(c.t0, pos=AUSSEN, target=kopf_steh(L2, -0.05), dur=0.01, lens=26)
    c.pov.shake = 0.45
    c.phone(None)


@shot("15_regel2", "bus", lambda c: c.buzz(2) - 0.1)
def s15(c):
    schule(c, tuer=0.0, bus=WEG_WELT)
    leute(c, innen=False, wolff=W2)[2].place(WEG, 0)
    handy(c, 2, AUSSEN)


@shot("16_emil", "bus", lambda c: c.S("w13") - 0.2)
def s16(c):
    schule(c, tuer=0.0, bus=WEG_WELT)
    e, l, f, e2, l2, w = leute(c, innen=False, wolff=W2)
    f.place(WEG, 0)
    e2.brow(c.t0, "schreck", 0.01)
    e2.say(c.S("w13"), c.env("w13"))
    c.pov.at(c.t0, pos=AUSSEN, target=kopf_steh(E2, -0.05), dur=0.01, lens=26)
    c.pov.shake = 0.45
    c.phone(None)


@shot("17_regel3", "bus", lambda c: c.buzz(3) - 0.1)
def s17(c):
    schule(c, tuer=0.0, bus=WEG_WELT)
    leute(c, innen=False, wolff=W2)[2].place(WEG, 0)
    handy(c, 3, AUSSEN)


@shot("18_ende", "bus", lambda c: c.S("w14") - 0.3)
def s18(c):
    schule(c, tuer=0.0, bus=WEG_WELT)
    e, l, f, e2, l2, w = leute(c, innen=False, wolff=W2)
    f.place(WEG, 0)
    l2.brow(c.t0, "sorge", 0.01)
    l2.move(c.t0 + 0.1, c.t0 + 0.8, (3.9, 2.4, 0.2), walk=True, rot=heading((3.9, 2.4), AUSSEN))
    l2.arm(c.S("w14") + 0.3, "r", "zeigen", 0.3)
    l2.say(c.S("w14"), c.env("w14"))
    c.pov.at(c.t0, pos=AUSSEN, target=kopf_steh(L2, -0.05), dur=0.01, lens=24)
    c.pov.at(c.t0 + 0.8, target=kopf_steh((3.9, 2.4, 0.2), -0.1), dur=0.6, lens=20)
    c.pov.shake = 0.4
    c.phone(None)
