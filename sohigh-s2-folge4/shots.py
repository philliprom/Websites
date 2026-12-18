"""Einstellungen für SO HIGH · Staffel 2, Folge 4 „Der Aufzug“ (schnelle Schnitte, etwa ein Bild je Satz).

Rezept („Die Hose“, „Der Tierarzt“, „Der Follower“, „Das Casting“): Der Witz geht auf dich, alle anderen wissen es.
- Erstes Bild = stärkstes Bild: ihr drei eng im Aufzug, alle starren geradeaus in die Kamera, du in der Mitte mit roten
  Augen und Headset.
- Faire Hinweise: der Zettel der Hausverwaltung („Wartung 18.12. … HEUTE!!!“) hängt in der Kabine und draußen, die
  Prüfplakette ist von 2019, die Zentrale schickt einen Techniker.
- Pointe: Die Tür geht auf, die anderen schlafen, du stehst hellwach. „Junge… das war kein Escape Room.“ Er tippt auf
  den Zettel. Du gibst fünf Sterne und fährst nochmal (die Tür schließt sich auf „high“). Zum Schluss schaut der
  Techniker in die Kamera: „Und ihr? Folgt ihm. Aber nehmt die Treppe.“ Oma und der Mann nehmen schon die Treppe.
Augenhöhe (gemessen): stehend du 1,67, Oma 1,60, Mann im Anzug 1,77 (sitzend 1,38), Techniker 1,77. Die Augen liegen
0,12 m vor der Wurzel. Wer spricht (Mann, Oma, Techniker), bewegt die Lippen: `lippen()`.
"""
import json
import math
import os

from mathutils import Vector

import set_aufzug as C

SHOTS = []
V = Vector
HERE = os.path.dirname(os.path.abspath(__file__))
_TL = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
SPRECHER = {"anzug": ("Anzug", "Anzug_s"), "oma": ("Oma",), "techniker": ("Techniker",)}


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


KZ = {"Gamer": 1.67, "Oma": 1.60, "Anzug": 1.77, "Anzug_s": 1.38, "Techniker": 1.77}


def kopf(nm, pos, rot=None, z=0.0):
    """Augenmitte (mit rot: 0,12 m nach vorn, wo die Augen wirklich sitzen)."""
    p = V((pos[0], pos[1], KZ[nm] + z))
    if rot is not None:
        p = p + vorn(rot) * 0.12
    return p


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


def refrain_schlag(c, g, t_h):
    g.eyes(t_h - 0.05, "riesig", 0.08)
    g.mund(t_h - 0.05, "grinsen", 0.1)
    c.pov.stoss(t_h, 0.012, 0.5)


def offen(c, tueren=True):
    """Blick von außen in die Kabine (Puppenhaus): Türwand und Flurwand ausblenden, Türen auch."""
    for nm in ("az_front", "fl_front") + (("az_tuer_l", "az_tuer_r") if tueren else ()):
        c.skal(nm, [(c.t0 - 1.0, 0.0)])


TUER_Y = (C.WAND_S[0] + C.WAND_S[1]) / 2
TUER_ZU = C.TUER_B / 4
TUER_AUF = C.TUER_B / 4 + 0.44


def tueren(c, keys):
    """keys: [(t, 0 = zu … 1 = offen)]."""
    for sx, nm in ((-1, "az_tuer_l"), (1, "az_tuer_r")):
        c.schieb(nm, [(t, (sx * (TUER_ZU + (TUER_AUF - TUER_ZU) * w), TUER_Y, 0.0)) for t, w in keys])


def koffer(c, liegend=False, pos=None):
    if liegend:
        p = pos or (0.02, 0.14)
        c.schieb("az_koffer", [(c.t0 - 1.0, (p[0], p[1] - 0.25, 0.125))])
        c.dreh("az_koffer", 0, [(c.t0 - 1.0, -90.0)])
    elif pos is not None:
        c.schieb("az_koffer", [(c.t0 - 1.0, (pos[0], pos[1], 0.0))])


# ================================================================== Kabine
A0 = (-0.5, 0.2)          # Mann im Anzug (links)
G0 = (0.0, 0.26)          # du (Mitte)
O0 = (0.5, 0.16)          # Oma (rechts)
TUER_CAM = V((0.0, -0.6, 1.6))   # Kamera innen an der Tür
FRONT_CAM = V((0.0, -1.75, 1.45))   # Kamera außen (Puppenhaus, Wände ausgeblendet)


def drei(c, look_a="cam", look_g="cam", look_o="cam", dose=True):
    offen(c)
    a = figur(c, "Anzug", A0, 0.0, look=look_a, augen="wach")
    a.arm(c.t0, "beide", "stehen", 0.01)
    a.schwank = 0.4
    g = figur(c, "Gamer", G0, 0.0, look=look_g, augen="halb")
    g.arm(c.t0, "beide", "stehen", 0.01)
    g.schwank = 1.0
    o = figur(c, "Oma", O0, 0.0, look=look_o, augen="wach")
    o.arm(c.t0, "beide", "kalender", 0.01)
    if dose:
        c.halte("Oma", "r", "keksdose", loc=(0.06, -0.09, -0.05), rot=(90, 0, 0))
    return a, g, o


@shot("01a_refrain", "aufzug", lambda T: 0.0, hq=True)
def s01a(c):
    """Erstes Bild: ihr drei eng im Aufzug, alle starren geradeaus (Aufzug-Schweigen). Auf „high“ reißt du die Augen
    auf, die Kamera fährt an dich heran, die beiden anderen schielen zu dir."""
    a, g, o = drei(c)
    g.eyes(c.t0, "leer", 0.01)
    t_h = c.W("p01", 4)
    refrain_schlag(c, g, t_h)
    gk = kopf("Gamer", G0, 0.0)
    a.look(t_h - 0.1, gk, 0.35)
    o.look(t_h - 0.05, gk, 0.35)
    c.pov.at(c.t0, TUER_CAM + V((0.0, 0.0, -0.08)), gk + V((0, 0, -0.32)), 0.01, lens=15)
    c.pov.at(c.t0 + 0.05, gk + V((0.02, -0.62, 0.02)), gk + V((0, 0, -0.08)), max(0.5, t_h - c.t0), lens=24)


@shot("01b_tag", "aufzug", lambda T: T.W("p01", 5))
def s01b(c):
    """„Tag achtzehn ohne Schlaf.“ – schräg von vorn: dir fallen die Augen zu, du kippst nach vorn gegen nichts und
    schreckst hoch (Schild „432 STUNDEN“)."""
    a, g, o = drei(c, look_g=V((0.0, -2.0, 1.4)))
    t = c.t0
    g.eyes(t + 0.25, "zu", 0.35)
    g.bend(t + 0.2, (18, 0), 0.6)
    g.eyes(t + 1.0, "auf", 0.06)
    g.bend(t + 1.0, (-4, 0), 0.12)
    g.look(t + 1.0, "cam", 0.15)
    gk = kopf("Gamer", G0, 0.0)
    c.pov.at(c.t0, gk + V((0.55, -0.75, -0.12)), gk + V((0, 0, -0.18)), 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, gk + V((0.5, -0.68, -0.12)), None, max(0.8, c.t1 - c.t0), lens=21)


@shot("01c_dose", "aufzug", lambda T: T.W("p01", 9))
def s01c(c):
    """„Du willst nur Energydrinks holen.“ – du hältst die leere Dose kopfüber über den Mund: nichts. Der Mann neben dir
    rückt ein Stück ab."""
    a, g, o = drei(c, look_a=V((0.0, 0.2, 2.0)))
    g.arm(c.t0, "r", "trinken", 0.01)
    c.halte("Gamer", "r", "dose", kipp=110)
    g.look(c.t0, V((0.05, -0.3, 2.6)), 0.01)
    g.eyes(c.t0, "halb", 0.01)
    g.mund(c.t0, "schock", 0.01)
    a.move(c.t0 + 0.2, c.t0 + 0.9, (A0[0] - 0.08, A0[1] + 0.02, 0.0), walk=False)
    a.brow(c.t0 + 0.3, "skeptisch", 0.3)
    gk = kopf("Gamer", G0, 0.0)
    c.pov.at(c.t0, gk + V((-0.2, -0.85, -0.05)), gk + V((0.0, 0, -0.05)), 0.01, lens=21)
    c.pov.at(c.t0 + 0.05, gk + V((-0.18, -0.78, -0.05)), None, max(0.8, c.t1 - c.t0), lens=22)


@shot("01d_rumms", "aufzug", lambda T: T.W("p01", 14))
def s01d(c):
    """„Der Aufzug bleibt stecken.“ – von außen in die Kabine: RUMMS, alles ruckt, ihr knickt ein, das Licht flackert
    (im Schnitt). Die Oma hält ihre Plätzchendose fest."""
    a, g, o = drei(c, look_a=V((-0.4, -2.0, 1.6)), look_g=V((0.0, -2.0, 1.5)), look_o=V((0.5, -2.0, 1.5)))
    t_r = c.WE("p01", 17) + 0.05
    for f, k in ((a, 1.0), (g, 1.3), (o, 0.8)):
        f.bend(t_r, (10 * k, 0), 0.08)
        f.bend(t_r + 0.18, (0, 0), 0.4)
        f.eyes(t_r, "auf", 0.05)
        f.look(t_r + 0.15, V((0.0, 0.0, 2.6)), 0.3)
    a.mund(t_r, "schock", 0.05)
    o.mund(t_r, "schock", 0.05)
    a.arm(t_r + 0.05, "beide", "abwehr", 0.15)
    c.pov.at(c.t0, FRONT_CAM, V((0.0, 0.3, 1.12)), 0.01, lens=21)
    c.pov.at(c.t0 + 0.05, FRONT_CAM + V((0.0, 0.12, 0.0)), None, max(0.8, c.t1 - c.t0), lens=21)
    c.pov.stoss(t_r, 0.07, 0.7)


@shot("02a_drin", "aufzug", lambda T: T.S("p02"))
def s02a(c):
    """„Mit drin: ein Mann im Anzug und eine Oma mit Plätzchen.“ – Schwenk vom Mann (rückt die Krawatte zurecht, schaut
    auf die Uhr) zur Oma (lächelt, hält die Dose hoch)."""
    a, g, o = drei(c, look_a=V((-0.3, -2.0, 1.75)), look_o="cam")
    t_m = c.W("p02", 3) - 0.1
    t_o = c.W("p02", 7) - 0.1
    a.arm(c.t0, "r", "kreuz_brust", 0.3)
    a.arm(t_m + 0.7, "r", "stehen", 0.3)
    a.brow(c.t0, "sorge", 0.2)
    o.mund(t_o, "grinsen", 0.2)
    o.arm(t_o, "beide", "kalender", 0.01)
    ak = kopf("Anzug", A0, 0.0)
    ok = kopf("Oma", O0, 0.0)
    c.pov.at(c.t0, ak + V((0.12, -0.95, -0.12)), ak + V((0, 0, -0.18)), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, ak + V((0.14, -0.9, -0.12)), None, max(0.3, t_o - c.t0 - 0.35), lens=22)
    c.pov.at(t_o - 0.25, ok + V((-0.12, -0.95, -0.12)), ok + V((0, 0, -0.25)), 0.4, lens=22)
    c.pov.at(t_o + 0.2, ok + V((-0.1, -0.88, -0.12)), None, max(0.3, c.t1 - t_o - 0.2), lens=23)


@shot("03a_escape", "aufzug", lambda T: T.S("p03"))
def s03a(c):
    """„Endlich mal ein Escape Room. Ohne Eintritt.“ – von unten ganz nah: dein Grinsen wird breiter, du reibst dir die
    Hände; hinter dir starrt der Mann dich an."""
    a, g, o = drei(c)
    gk = kopf("Gamer", G0, 0.0)
    a.look(c.t0, gk, 0.01)
    a.brow(c.t0, "skeptisch", 0.01)
    g.eyes(c.t0, "wach", 0.01)
    g.mund(c.t0 + 0.25, "grinsen", 0.4)
    g.brow(c.t0 + 0.3, "boese", 0.3)
    g.arm(c.t0 + 0.2, "beide", "schleich", 0.35)
    for k in range(4):
        g.arm(c.t0 + 0.6 + 0.22 * k, "r", "schleich" if k % 2 else "dose", 0.18)
    c.pov.at(c.t0, gk + V((0.08, -0.72, -0.3)), gk + V((0, 0, -0.06)), 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, gk + V((0.05, -0.56, -0.26)), None, max(0.8, c.t1 - c.t0), lens=21)


@shot("04a_fest", "aufzug", lambda T: T.S("a01"))
def s04a(c):
    """„Wir stecken fest!“ – der Mann im Anzug packt sich an den Kopf und ruft es in die Kamera; die Oma nickt
    freundlich, du nickst begeistert."""
    a, g, o = drei(c)
    a.eyes(c.t0, "auf", 0.01)
    a.brow(c.t0, "schreck", 0.01)
    a.arm(c.t0, "beide", "headset", 0.25)
    g.eyes(c.t0, "wach", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    ak = kopf("Anzug", A0, 0.0)
    c.pov.at(c.t0, ak + V((0.15, -0.8, -0.1)), ak + V((0.12, 0, -0.14)), 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, ak + V((0.12, -0.7, -0.08)), None, max(0.6, c.t1 - c.t0), lens=21)
    c.pov.stoss(c.t0 + 0.15, 0.01, 0.3)


@shot("05a_hinweise", "aufzug", lambda T: T.S("p04"))
def s05a(c):
    """„Du suchst Hinweise.“ – von außen: du tastest die Rückwand ab, die anderen drücken sich an die Wände."""
    offen(c)
    a = figur(c, "Anzug", (-0.6, -0.1), 30.0, look=V((0.0, 0.5, 1.4)), augen="wach", braue="skeptisch")
    o = figur(c, "Oma", (0.58, -0.05), -30.0, look=V((0.0, 0.5, 1.4)), augen="wach")
    o.arm(c.t0, "beide", "kalender", 0.01)
    c.halte("Oma", "r", "keksdose", loc=(0.06, -0.09, -0.05), rot=(90, 0, 0))
    g = figur(c, "Gamer", (-0.3, 0.42), 180.0, look=V((-0.3, 1.2, 1.4)), augen="schmal")
    g.arm(c.t0, "beide", "fenster", 0.01)
    g.move(c.t0 + 0.1, c.t1 + 0.4, (0.3, 0.42, 0.0), walk=True, rot=180.0)
    g.look(c.t0 + 0.6, V((0.3, 1.2, 1.2)), 0.5)
    c.pov.at(c.t0, FRONT_CAM + V((0.0, 0.1, 0.05)), V((0.0, 0.3, 1.15)), 0.01, lens=21)
    c.pov.at(c.t0 + 0.05, FRONT_CAM + V((0.08, 0.2, 0.05)), None, max(0.8, c.t1 - c.t0), lens=21)


@shot("05b_plakette", "aufzug", lambda T: T.W("p04", 3))
def s05b(c):
    """„Auf der Plakette steht zwanzig neunzehn.“ – ganz nah an die Prüfplakette, dein Gesicht schiebt sich ins Bild."""
    x, y, z = C.PLAKETTE
    g = figur(c, "Gamer", (x - 0.42, y + 0.22), 120.0, look=V((x, y, z)), augen="schmal")
    g.arm(c.t0, "beide", "stehen", 0.01)
    for nm, p in (("Anzug", A0), ("Oma", O0)):
        f = figur(c, nm, (p[0] - 0.2, p[1] + 0.15), 0.0, look=V((x, y, z)))
    c.a["Oma"].arm(c.t0, "beide", "kalender", 0.01)
    c.halte("Oma", "r", "keksdose", loc=(0.06, -0.09, -0.05), rot=(90, 0, 0))
    ziel = V((x, y, z))
    cam0 = ziel + V((-0.62, -0.18, 0.02))
    c.pov.at(c.t0, cam0, ziel + V((0, 0.05, -0.02)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, ziel + V((-0.36, -0.1, 0.01)), ziel + V((0, 0.03, -0.01)), max(0.8, c.t1 - c.t0), lens=26)


@shot("05c_code", "aufzug", lambda T: T.W("p04", 9))
def s05c(c):
    """„Der Code!“ – du wirbelst zur Kamera herum, Augen riesig, und zeigst auf die Plakette."""
    x, y, z = C.PLAKETTE
    gp = (x - 0.45, y + 0.08)
    g = figur(c, "Gamer", gp, 100.0, look=V((x, y, z)), augen="schmal")
    cam = V((gp[0] - 0.65, gp[1] - 0.55, 1.62))
    g.place((gp[0], gp[1], 0.0), 100.0)
    t = c.t0 + 0.05
    g.look(t, "cam", 0.2)
    g.eyes(t, "riesig", 0.1)
    g.mund(t, "schock", 0.1)
    g.arm(t, "r", "zeigen", 0.2)
    a = figur(c, "Anzug", (A0[0] + 0.05, A0[1] + 0.2), 30.0, look=kopf("Gamer", gp, 100.0), braue="skeptisch")
    gk = kopf("Gamer", gp, 100.0)
    c.pov.at(c.t0, cam, gk + V((0.05, 0, -0.12)), 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, cam + V((0.08, 0.08, 0.0)), None, max(0.5, c.t1 - c.t0), lens=21)
    c.pov.stoss(t + 0.1, 0.012, 0.4)


def am_tableau(c, nm, taste_z, rot=90.0, extra=0.0):
    """Figur vor dem Tastenfeld (Blick +X), so dass der rechte Zeigefinger etwa auf Tastenhöhe ist."""
    tx, ty, tz = C.TAB
    f = figur(c, nm, (tx - 0.62 - extra, ty + 0.18), rot, look=V((tx, ty, taste_z)))
    return f


@shot("06a_tippen", "aufzug", lambda T: T.S("p05"))
def s06a(c):
    """„Du tippst ihn ein.“ – nah am Tastenfeld: dein Finger tippt 2, 0, 1, 9 – die Tasten leuchten nacheinander auf."""
    t0 = c.t0 + 0.12
    dt = max(0.22, min(0.34, (c.W("p05", 4) - t0 - 0.15) / 4))
    keys = []
    for k, n in enumerate((2, 0, 1, 9)):
        x, y, z = C.taste(n)
        t = t0 + k * dt
        keys += [(t - dt * 0.45, (x - 0.05, y, z + 0.006)), (t, (x - 0.008, y, z)), (t + dt * 0.3, (x - 0.045, y, z + 0.004))]
        c.skal(f"az_licht_{n}", [(t - 0.01, 0.001), (t + 0.01, 1.0)], ease="linear")
    x, y, z = C.taste(9)
    keys.append((t0 + 4 * dt + 0.3, (x - 0.16, y + 0.02, z - 0.05)))
    c.schieb("az_finger_g", keys)
    c.dreh("az_finger_g", 1, [(c.t0, 12.0)])
    ziel = V(C.taste(4))
    c.pov.at(c.t0, ziel + V((-0.4, -0.3, 0.06)), ziel + V((0, 0.0, -0.06)), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, ziel + V((-0.36, -0.27, 0.05)), None, max(0.6, c.t1 - c.t0), lens=23)


@shot("06b_nichts", "aufzug", lambda T: T.W("p05", 4))
def s06b(c):
    """„Nichts passiert. Starkes Rätsel.“ – Stille. Dann nickst du anerkennend mit verschränkten Armen; die beiden
    anderen starren dich an."""
    offen(c)
    gp = (0.15, -0.05)
    g = figur(c, "Gamer", gp, 0.0, look=V((0.8, -0.36, 1.2)), augen="halb")
    gk = kopf("Gamer", gp, 0.0)
    a = figur(c, "Anzug", (-0.5, 0.3), 20.0, look=gk, augen="wach", braue="skeptisch")
    o = figur(c, "Oma", (0.55, 0.35), -20.0, look=gk, augen="wach")
    o.arm(c.t0, "beide", "kalender", 0.01)
    c.halte("Oma", "r", "keksdose", loc=(0.06, -0.09, -0.05), rot=(90, 0, 0))
    t_s = c.W("p05", 6) - 0.1
    g.arm(t_s, "beide", "verschraenkt", 0.3)
    g.look(t_s, "cam", 0.3)
    g.brow(t_s, "skeptisch", 0.2)
    g.mund(t_s + 0.1, "grinsen", 0.3)
    for k in range(3):
        g.bend(t_s + 0.25 + 0.3 * k, (7, 0), 0.14)
        g.bend(t_s + 0.4 + 0.3 * k, (0, 0), 0.14)
    c.pov.at(c.t0, FRONT_CAM + V((0.1, 0.35, 0.1)), V((0.1, 0.1, 1.2)), 0.01, lens=21)
    c.pov.at(c.t0 + 0.05, FRONT_CAM + V((0.12, 0.5, 0.12)), None, max(0.8, c.t1 - c.t0), lens=21)


@shot("06c_refrain", "aufzug", lambda T: T.W("p05", 8))
def s06c(c):
    """„Du bist so fucking high.“ – ganz nah: du nickst immer noch, Zoom auf die roten Augen."""
    offen(c)
    gp = (0.15, -0.05)
    g = figur(c, "Gamer", gp, 0.0, look="cam", augen="halb", mund="grinsen")
    g.arm(c.t0, "beide", "verschraenkt", 0.01)
    figur(c, "Anzug", (-0.5, 0.3), 20.0, look=kopf("Gamer", gp, 0.0), braue="skeptisch")
    t_h = c.W("p05", 12)
    refrain_schlag(c, g, t_h)
    gk = kopf("Gamer", gp, 0.0)
    c.pov.at(c.t0, gk + V((0.04, -0.85, -0.04)), gk + V((0, 0, -0.07)), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, gk + V((0.02, -0.5, 0.0)), gk + V((0, 0, -0.04)), max(0.5, t_h - c.t0), lens=26)


@shot("07a_notruf", "aufzug", lambda T: T.S("p06"))
def s07a(c):
    """„Der Mann drückt den Notrufknopf.“ – nah: sein Finger drückt die gelbe Taste mit der Glocke."""
    nx, ny, nz = C.NOTRUF
    t_d = c.W("p06", 4) - 0.05
    c.schieb("az_finger_a", [(c.t0, (nx - 0.2, ny - 0.03, nz + 0.05)), (t_d - 0.25, (nx - 0.08, ny, nz + 0.01)),
                             (t_d, (nx - 0.022, ny, nz)), (t_d + 0.05, (nx - 0.014, ny, nz)),
                             (t_d + 0.6, (nx - 0.014, ny, nz)), (t_d + 0.75, (nx - 0.07, ny, nz + 0.01))])
    c.dreh("az_finger_a", 1, [(c.t0, 10.0)])
    c.schieb_rel("az_notruf", [(t_d - 0.02, (0, 0, 0)), (t_d + 0.05, (0.008, 0, 0)), (t_d + 0.6, (0.008, 0, 0)),
                               (t_d + 0.7, (0, 0, 0))])
    ziel = V((nx, ny, nz))
    c.pov.at(c.t0, ziel + V((-0.42, -0.3, 0.12)), ziel + V((0, 0.02, 0.0)), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, ziel + V((-0.34, -0.25, 0.1)), None, max(0.6, c.t1 - c.t0), lens=24)


@shot("07b_anfaenger", "aufzug", lambda T: T.W("p06", 5))
def s07b(c):
    """„Anfänger. Hinweise kosten Punkte.“ – du schüttelst enttäuscht den Kopf (Schild „−500 PUNKTE“), hinter dir drückt
    der Mann weiter."""
    offen(c)
    gp = (0.0, 0.3)
    g = figur(c, "Gamer", gp, -10.0, look="cam", augen="halb", braue="skeptisch")
    g.arm(c.t0, "beide", "verschraenkt", 0.01)
    nx, ny, nz = C.NOTRUF
    a = am_tableau(c, "Anzug", nz, extra=-0.02)
    a.bend(c.t0, (26, 0), 0.01)
    a.arm(c.t0, "r", "klingeln", 0.01)
    gk = kopf("Gamer", gp, -10.0)
    for k in range(4):
        side = 1 if k % 2 == 0 else -1
        g.look(c.t0 + 0.1 + 0.28 * k, gk + vorn(-10.0) * 2.0 + V((side * 0.6, 0, 0)), 0.24)
    g.look(c.t0 + 1.25, "cam", 0.25)
    c.pov.at(c.t0, gk + V((-0.2, -0.8, -0.08)), gk + V((0.12, 0, -0.18)), 0.01, lens=21)
    c.pov.at(c.t0 + 0.05, gk + V((-0.18, -0.72, -0.08)), None, max(0.8, c.t1 - c.t0), lens=22)


@shot("08a_zentrale", "aufzug", lambda T: T.S("z01"))
def s08a(c):
    """„Der Techniker ist in zwei Stunden da.“ – aus dem Lautsprecher am Tastenfeld: ihr drei schaut gebannt hinein;
    bei „zwei Stunden“ sackt der Mann zusammen, du grinst."""
    tx, ty, tz = C.TAB
    lautsprecher = V(C.tab_punkt(260, 380))
    a = figur(c, "Anzug", (0.05, -0.2), 70.0, look=lautsprecher, augen="auf", braue="sorge")
    g = figur(c, "Gamer", (-0.3, 0.2), 60.0, look=lautsprecher, augen="wach")
    o = figur(c, "Oma", (0.3, 0.35), 90.0, look=lautsprecher, augen="wach")
    o.arm(c.t0, "beide", "kalender", 0.01)
    c.halte("Oma", "r", "keksdose", loc=(0.06, -0.09, -0.05), rot=(90, 0, 0))
    t_z = c.W("z01", 4)
    a.bend(t_z, (14, 0), 0.4)
    a.brow(t_z, "sorge", 0.2)
    a.mund(t_z, "schock", 0.2)
    g.mund(t_z, "grinsen", 0.3)
    g.brow(t_z, "boese", 0.3)
    cam = lautsprecher + V((-0.05, 0.02, 0.02))
    c.pov.at(c.t0, cam, V((-0.1, 0.12, 1.55)), 0.01, lens=15)
    c.pov.at(c.t0 + 0.05, cam + V((-0.04, 0.0, 0.0)), None, max(0.8, c.t1 - c.t0), lens=15.5)


@shot("09a_zeitlimit", "aufzug", lambda T: T.S("p07"))
def s09a(c):
    """„Zwei Stunden Zeitlimit. Du brauchst höchstens zehn Minuten.“ – du lässt die Finger knacken und grinst in die
    Kamera (Schild „2:00:00“); hinten rutscht der Mann an der Wand herunter."""
    offen(c)
    gp = (0.05, 0.1)
    g = figur(c, "Gamer", gp, 0.0, look="cam", augen="wach", mund="grinsen", braue="boese")
    g.arm(c.t0, "beide", "schleich", 0.01)
    for k in range(5):
        g.arm(c.t0 + 0.3 + 0.24 * k, "beide", "dose" if k % 2 == 0 else "schleich", 0.18)
    a = figur(c, "Anzug", (-0.55, 0.42), 25.0, look=V((-0.2, -2.0, 0.8)), augen="halb", braue="sorge")
    a.bend(c.t0 + 0.4, (20, 0), 1.2)
    a.arm(c.t0, "beide", "headset", 0.01)
    o = figur(c, "Oma", (0.55, 0.38), -15.0, look=kopf("Gamer", gp, 0.0), augen="wach")
    o.arm(c.t0, "beide", "kalender", 0.01)
    c.halte("Oma", "r", "keksdose", loc=(0.06, -0.09, -0.05), rot=(90, 0, 0))
    gk = kopf("Gamer", gp, 0.0)
    c.pov.at(c.t0, gk + V((0.15, -0.95, -0.2)), gk + V((0, 0, -0.22)), 0.01, lens=19)
    c.pov.at(c.t0 + 0.05, gk + V((0.1, -0.75, -0.16)), None, max(0.8, c.t1 - c.t0), lens=20)


@shot("10a_netz", "aufzug", lambda T: T.S("p08"))
def s10a(c):
    """„Sein Handy hat kein Netz.“ – der Mann streckt das Handy zur Decke und wedelt (Bildschirm: KEIN NETZ)."""
    ap = (-0.3, 0.05)
    a = figur(c, "Anzug", ap, 0.0, look=V((ap[0] + 0.2, ap[1] - 0.2, 2.3)), augen="auf", braue="sorge")
    a.arm(c.t0, "r", "hochhalten", 0.01)
    c.halte("Anzug", "r", "handy", bild="handy_keinnetz.png", loc=(0.0, -0.035, -0.09), rot=(0, 180, 0))
    for k in range(4):
        a.arm(c.t0 + 0.25 + 0.32 * k, "r", "hochhalten" if k % 2 else "pokal", 0.26)
    # über die linke Schulter auf das hochgehaltene Handy (Handy wandert zwischen z 1.84 und 1.98)
    c.pov.at(c.t0, V((-0.02, 0.42, 1.78)), V((-0.36, -0.31, 1.9)), 0.01, lens=34)
    c.pov.at(c.t0 + 0.05, V((-0.05, 0.34, 1.8)), None, max(0.8, c.t1 - c.t0), lens=36)


@shot("10b_horror", "aufzug", lambda T: T.W("p08", 5))
def s10b(c):
    """„Wie in jedem Horrorspiel.“ – schräge Kamera, das Licht flackert (im Schnitt); du nickst wissend mit schmalen
    Augen, die Oma drückt ihre Dose an sich."""
    offen(c)
    gp = (0.1, 0.15)
    g = figur(c, "Gamer", gp, -10.0, look="cam", augen="schmal", braue="boese", mund="grinsen")
    o = figur(c, "Oma", (0.55, 0.38), -25.0, look=kopf("Gamer", gp, -10.0), augen="auf", braue="sorge")
    o.arm(c.t0, "beide", "kalender", 0.01)
    c.halte("Oma", "r", "keksdose", loc=(0.06, -0.09, -0.05), rot=(90, 0, 0))
    for k in range(2):
        g.bend(c.t0 + 0.3 + 0.45 * k, (8, 0), 0.18)
        g.bend(c.t0 + 0.5 + 0.45 * k, (0, 0), 0.18)
    gk = kopf("Gamer", gp, -10.0)
    c.pov.at(c.t0, gk + V((-0.3, -0.7, -0.22)), gk + V((0.1, 0, -0.12)), 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, gk + V((-0.22, -0.55, -0.18)), None, max(0.8, c.t1 - c.t0), lens=21)
    c.pov.tilt(c.t0, -12.0, 0.01)


@shot("11a_plaetzchen", "aufzug", lambda T: T.S("o01"))
def s11a(c):
    """„Möchtest du ein Plätzchen, Junge?“ – über deine Schulter: die Oma hält dir lächelnd die offene Dose hin."""
    offen(c)
    gp = (-0.05, 0.05)
    op = (0.45, 0.25)
    g = figur(c, "Gamer", gp, heading(gp, op), look=kopf("Oma", op, None), augen="halb")
    o = figur(c, "Oma", op, heading(op, gp), look=kopf("Gamer", gp, None), augen="wach", mund="grinsen")
    o.arm(c.t0, "beide", "kalender", 0.01)
    o.bend(c.t0 + 0.15, (14, 0), 0.45)
    c.halte("Oma", "r", "keksdose", loc=(0.06, -0.09, -0.05), rot=(90, 0, 0))
    o.look(c.t0 + 0.6, "cam", 0.4)
    ok = kopf("Oma", op, heading(op, gp))
    cam = V((0.12, -0.5, 1.66))
    c.pov.at(c.t0, cam, ok + V((-0.16, 0, -0.3)), 0.01, lens=19)
    c.pov.at(c.t0 + 0.05, cam + V((0.04, 0.03, 0.0)), None, max(0.8, c.t1 - c.t0), lens=20)


@shot("12a_leben", "aufzug", lambda T: T.S("p09"))
def s12a(c):
    """„Plus fünfzig Leben.“ – dein Gesicht: Augen riesig, du schiebst dir ein Plätzchen in den Mund (Schild „+50 HP“)."""
    offen(c)
    gp = (-0.05, 0.05)
    op = (0.45, 0.25)
    g = figur(c, "Gamer", gp, heading(gp, op) - 40.0, look="cam", augen="riesig", mund="grinsen")
    g.arm(c.t0, "r", "geben", 0.01)
    g.arm(c.t0 + 0.25, "r", "essen", 0.3)
    c.halte("Gamer", "r", "keks")
    o = figur(c, "Oma", op, heading(op, gp), look=kopf("Gamer", gp, None), augen="wach", mund="grinsen")
    o.arm(c.t0, "r", "geben", 0.01)
    c.halte("Oma", "r", "keksdose", loc=(0.0, -0.08, -0.06), rot=(90, 0, 0))
    gk = kopf("Gamer", gp, heading(gp, op) - 40.0)
    c.pov.at(c.t0, gk + V((-0.2, -0.62, -0.06)), gk + V((0, 0, -0.08)), 0.01, lens=23)
    c.pov.at(c.t0 + 0.05, gk + V((-0.15, -0.52, -0.04)), None, max(0.6, c.t1 - c.t0), lens=24)


@shot("12b_alle", "aufzug", lambda T: T.W("p09", 3))
def s12b(c):
    """„Du nimmst alle.“ – du hältst die ganze Dose im Arm, die Oma hält nur noch den Deckel und schaut fassungslos."""
    offen(c)
    gp = (-0.05, 0.05)
    op = (0.45, 0.25)
    g = figur(c, "Gamer", gp, heading(gp, op) - 25.0, look="cam", augen="wach", mund="grinsen")
    g.arm(c.t0, "beide", "kalender", 0.01)
    c.halte("Gamer", "r", "keksdose", loc=(0.06, -0.09, -0.05), rot=(90, 0, 0))
    o = figur(c, "Oma", op, heading(op, gp), look=V((gp[0], gp[1], 1.1)), augen="auf", mund="schock")
    o.arm(c.t0, "r", "geben", 0.01)
    c.halte("Oma", "r", "deckel", loc=(0.0, -0.08, -0.06), rot=(90, 0, 0))
    a = figur(c, "Anzug", (-0.55, 0.42), 30.0, look=kopf("Gamer", gp, None), augen="auf", braue="skeptisch")
    c.pov.at(c.t0, V((0.05, -0.62, 1.5)), V((0.1, 0.2, 1.2)), 0.01, lens=17)
    c.pov.at(c.t0 + 0.05, V((0.05, -0.56, 1.5)), None, max(0.6, c.t1 - c.t0), lens=17.5)


@shot("12c_refrain", "aufzug", lambda T: T.W("p09", 6))
def s12c(c):
    """„Du bist so fucking high.“ – du drückst die Dose an dich und kaust, Zoom auf die roten Augen."""
    offen(c)
    gp = (-0.05, 0.05)
    g = figur(c, "Gamer", gp, 0.0, look="cam", augen="wach", mund="grinsen")
    g.arm(c.t0, "beide", "kalender", 0.01)
    c.halte("Gamer", "r", "keksdose", loc=(0.06, -0.09, -0.05), rot=(90, 0, 0))
    t_h = c.W("p09", 10)
    for k in range(int(max(0, t_h - c.t0 - 0.2) / 0.22)):
        g.mund(c.t0 + 0.1 + 0.22 * k, "schock" if k % 2 == 0 else "normal", 0.1)
    refrain_schlag(c, g, t_h)
    gk = kopf("Gamer", gp, 0.0)
    c.pov.at(c.t0, gk + V((0.05, -0.9, -0.12)), gk + V((0, 0, -0.14)), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, gk + V((0.02, -0.5, 0.0)), gk + V((0, 0, -0.04)), max(0.5, t_h - c.t0), lens=26)


KOFFER_LIEGT = (0.0, 0.16)


@shot("13a_koffer", "aufzug", lambda T: T.S("p10"))
def s13a(c):
    """„Du steigst auf seinen Koffer.“ – von außen: der Koffer liegt flach in der Mitte, du steigst drauf, der Mann
    streckt protestierend die Hände aus."""
    offen(c)
    koffer(c, liegend=True, pos=KOFFER_LIEGT)
    g = figur(c, "Gamer", (KOFFER_LIEGT[0] + 0.05, KOFFER_LIEGT[1] - 0.45), 180.0, look=V((0.0, 0.3, 2.3)),
              augen="wach")
    g.move(c.t0 + 0.2, c.t0 + 0.9, (KOFFER_LIEGT[0], KOFFER_LIEGT[1], 0.25), walk=True, rot=180.0)
    g.arm(c.t0 + 0.5, "beide", "hand_hoch", 0.4)
    a = figur(c, "Anzug", (-0.55, 0.0), 50.0, look=kopf("Gamer", KOFFER_LIEGT, None, 0.25), augen="auf",
              braue="schreck", mund="schock")
    a.arm(c.t0 + 0.2, "beide", "abwehr", 0.3)
    o = figur(c, "Oma", (0.58, 0.3), -40.0, look=kopf("Gamer", KOFFER_LIEGT, None, 0.25), augen="wach")
    o.arm(c.t0, "r", "geben", 0.01)
    c.halte("Oma", "r", "deckel", loc=(0.0, -0.08, -0.06), rot=(90, 0, 0))
    c.pov.at(c.t0, FRONT_CAM + V((0.0, 0.0, 0.05)), V((0.0, 0.3, 1.25)), 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, FRONT_CAM + V((0.0, 0.1, 0.05)), None, max(0.8, c.t1 - c.t0), lens=20)


@shot("13b_luke", "aufzug", lambda T: T.W("p10", 5))
def s13b(c):
    """„In der Decke: eine Luke. Abgeschlossen.“ – von unten: du drückst mit beiden Händen gegen die Luke
    „NOTAUSSTIEG“, sie rappelt, bleibt aber zu."""
    koffer(c, liegend=True, pos=KOFFER_LIEGT)
    g = figur(c, "Gamer", KOFFER_LIEGT, 180.0, look=V((C.LUKE[0], C.LUKE[1], 2.3)), augen="wach", z=0.25)
    g.arm(c.t0, "beide", "kabel", 0.01)
    t_a = c.W("p10", 10) - 0.1
    for k in range(5):
        g.bend(c.t0 + 0.15 + 0.22 * k, (-6 if k % 2 == 0 else 0, 0), 0.1)
    c.wackel("az_luke", 0, c.t0 + 0.15, t_a + 0.6, 1.2, 9.0)
    g.brow(t_a, "skeptisch", 0.2)
    g.eyes(t_a, "halb", 0.2)
    lx, ly = C.LUKE
    c.pov.at(c.t0, V((lx + 0.42, ly - 0.88, 0.9)), V((lx, ly - 0.15, 2.15)), 0.01, lens=16)
    c.pov.at(c.t0 + 0.05, V((lx + 0.4, ly - 0.84, 0.92)), None, max(0.8, c.t1 - c.t0), lens=16.5)


@shot("13c_extra", "aufzug", lambda T: T.W("p10", 11))
def s13c(c):
    """„Kostet bestimmt extra.“ – du schaust von deinem Koffer herunter trocken in die Kamera."""
    offen(c)
    koffer(c, liegend=True, pos=KOFFER_LIEGT)
    g = figur(c, "Gamer", KOFFER_LIEGT, 0.0, look="cam", augen="halb", braue="skeptisch", z=0.25)
    g.arm(c.t0, "r", "hand_hoch", 0.01)
    g.arm(c.t0, "l", "huefte", 0.01)
    gk = kopf("Gamer", KOFFER_LIEGT, 0.0, 0.25)
    c.pov.at(c.t0, gk + V((0.12, -0.85, -0.3)), gk + V((0, 0, -0.1)), 0.01, lens=21)
    c.pov.at(c.t0 + 0.05, gk + V((0.1, -0.75, -0.26)), None, max(0.6, c.t1 - c.t0), lens=22)


# ================================================================== Tür auf: Techniker
TE0 = (0.12, -1.42)        # Techniker im Flur vor der Tür (Blick +Y in die Kabine)
FLUR_CAM = V((0.3, -3.25, 1.62))
TE_CTA = (-0.1, -2.25)    # Techniker beim Aufruf, nah an der Kamera


def techniker(c, pos=TE0, rot=180.0, look="cam", werkzeug=True):
    t = figur(c, "Techniker", pos, rot, look=look, augen="halb")
    t.arm(c.t0, "beide", "stehen", 0.01)
    if werkzeug:
        c.halte("Techniker", "l", "werkzeug")
    return t


def eingeschlafen(c):
    """Nach zwei Stunden: der Mann sitzt auf seinem Koffer und schläft, die Oma schläft an die Wand gelehnt."""
    koffer(c, pos=(-0.5, 0.25))
    a = figur(c, "Anzug_s", (-0.5, 0.27), 25.0, look=V((-0.3, -1.0, 0.6)), augen="zu", z=0.06)
    a.arm(c.t0, "beide", "sitzen", 0.01)
    a.bend(c.t0, (24, 0), 0.01)
    o = figur(c, "Oma", (0.52, 0.42), -15.0, look=V((0.7, -1.0, 1.2)), augen="zu")
    o.kipp(c.t0, (0, 8), 0.01)
    o.arm(c.t0, "r", "geben", 0.01)
    c.halte("Oma", "r", "deckel", loc=(0.0, -0.08, -0.06), rot=(90, 0, 0))
    return a, o


@shot("14a_spaeter", "aufzug", lambda T: T.S("p11"))
def s14a(c):
    """„Nach zwei Stunden geht die Tür auf.“ – aus dem Flur: die Tür gleitet auf. Drinnen schlafen der Mann (auf dem
    Koffer) und die Oma; du stehst in der Mitte, hellwach, mit der leeren Dose."""
    a, o = eingeschlafen(c)
    g = figur(c, "Gamer", (0.0, 0.05), 0.0, look="cam", augen="riesig")
    g.arm(c.t0, "beide", "kalender", 0.01)
    c.halte("Gamer", "r", "keksdose", loc=(0.06, -0.09, -0.05), rot=(90, 0, 0), n=0)
    t_auf = max(c.t0 + 0.4, c.W("p11", 3) - 0.1)
    tueren(c, [(t_auf, 0.0), (t_auf + 0.9, 1.0)])
    te = techniker(c, pos=(0.62, -1.3), rot=200.0, look=V((0.0, 0.0, 1.5)))
    c.pov.at(c.t0, V((0.05, -2.55, 1.5)), V((0.0, 0.0, 1.2)), 0.01, lens=23)
    c.pov.at(c.t0 + 0.05, V((0.05, -2.3, 1.5)), None, max(0.8, c.t1 - c.t0), lens=23)


@shot("14b_geschafft", "aufzug", lambda T: T.W("p11", 7))
def s14b(c):
    """„Knapp geschafft.“ – du reißt die Arme hoch, die beiden anderen schrecken hoch."""
    a, o = eingeschlafen(c)
    tueren(c, [(c.t0 - 1.0, 1.0)])
    g = figur(c, "Gamer", (0.0, 0.0), 0.0, look="cam", augen="riesig", mund="grinsen")
    g.arm(c.t0 + 0.05, "beide", "jubel", 0.2)
    c.halte("Gamer", "r", "keksdose", loc=(0.06, -0.09, -0.05), rot=(90, 0, 0), n=0)
    for f in (a, o):
        f.eyes(c.t0 + 0.3, "auf", 0.08)
    a.bend(c.t0 + 0.3, (0, 0), 0.2)
    o.kipp(c.t0 + 0.3, (0, 0), 0.2)
    c.pov.at(c.t0, V((0.1, -1.5, 1.55)), V((0.0, 0.1, 1.3)), 0.01, lens=19)
    c.pov.at(c.t0 + 0.05, V((0.1, -1.35, 1.55)), None, max(0.6, c.t1 - c.t0), lens=19)
    c.pov.stoss(c.t0 + 0.1, 0.01, 0.3)
    techniker(c, pos=(0.62, -1.3), rot=200.0, look=kopf("Gamer", (0.0, 0.0), None))


@shot("14c_bestenliste", "aufzug", lambda T: T.W("p11", 9))
def s14c(c):
    """„Du fragst nach der Bestenliste.“ – von der Seite: du trittst aus der Tür und hältst dem Techniker erwartungsvoll
    dein Handy hin; er starrt dich an. Oma und der Mann schleichen hinter dir hinaus."""
    tueren(c, [(c.t0 - 1.0, 1.0)])
    gp = (0.05, -0.78)
    te = techniker(c, pos=TE0, rot=heading(TE0, gp), look=kopf("Gamer", gp, None))
    g = figur(c, "Gamer", gp, heading(gp, TE0), look=kopf("Techniker", TE0, None), augen="wach", mund="grinsen")
    g.arm(c.t0 + 0.1, "r", "hinhalten", 0.3)
    c.halte("Gamer", "r", "handy", bild="handy_sterne.png", loc=(0.0, -0.035, -0.09), rot=(0, 0, 0))
    g.brow(c.t0 + 0.2, "schreck", 0.2)
    for nm, p in (("Oma", (0.45, -0.2)), ("Anzug", (-0.42, -0.25))):
        f = figur(c, nm, p, 180.0 + (20 if nm == "Oma" else -20), look=kopf("Techniker", TE0, None), augen="halb",
                  braue="sorge")
    c.pov.at(c.t0, V((1.4, -1.12, 1.62)), V((0.08, -1.08, 1.45)), 0.01, lens=19)
    c.pov.at(c.t0 + 0.05, V((1.32, -1.1, 1.62)), None, max(0.6, c.t1 - c.t0), lens=19.5)


@shot("15a_junge", "aufzug", lambda T: T.S("t01"))
def s15a(c):
    """„Junge… das war kein Escape Room.“ – nah: der Techniker, ganz trocken, schüttelt langsam den Kopf."""
    tueren(c, [(c.t0 - 1.0, 1.0)])
    gp = (0.05, -0.78)
    te = techniker(c, pos=TE0, rot=heading(TE0, gp), look=kopf("Gamer", gp, None))
    te.brow(c.t0, "skeptisch", 0.01)
    figur(c, "Gamer", gp, heading(gp, TE0), look=kopf("Techniker", TE0, None), augen="wach", mund="grinsen")
    tk = kopf("Techniker", TE0, heading(TE0, gp))
    for k in range(3):
        side = 1 if k % 2 == 0 else -1
        te.look(c.t0 + 0.5 + 0.35 * k, tk + V((side * 0.5, 1.0, -0.1)), 0.3)
    te.look(c.t0 + 1.6, kopf("Gamer", gp, None), 0.3)
    c.pov.at(c.t0, tk + V((0.18, 0.62, -0.05)), tk + V((0, 0, -0.1)), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, tk + V((0.15, 0.55, -0.04)), None, max(0.6, c.t1 - c.t0), lens=23)


@shot("15b_zettel", "aufzug", lambda T: T.W("t01", 6))
def s15b(c):
    """„Der Aufzug war kaputt.“ – er tippt auf den Zettel neben der Tür: „ACHTUNG! … HEUTE!!!“"""
    tueren(c, [(c.t0 - 1.0, 1.0)])
    zx, zy, zz = C.ZETTEL_FLUR
    tp = (zx + 0.45, zy - 0.62)
    te = techniker(c, pos=tp, rot=heading(tp, (zx, zy)) - 15.0, look=V((zx, zy, zz)))
    te.brow(c.t0, "skeptisch", 0.01)
    spitze = V((zx + 0.03, zy - 0.008, zz - 0.04))
    weg = V((0.04, -0.035, 0.0))
    keys = [(c.t0, spitze + V((0.3, -0.25, -0.1))), (c.t0 + 0.35, spitze + weg)]
    for k in range(3):
        t = c.t0 + 0.45 + 0.28 * k
        keys += [(t, spitze), (t + 0.14, spitze + weg)]
    c.schieb("az_finger_t", keys)
    c.dreh("az_finger_t", 2, [(c.t0, 140.0)])
    ziel = V((zx, zy, zz))
    c.pov.at(c.t0, ziel + V((-0.1, -0.9, 0.0)), ziel + V((0.05, 0, -0.03)), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, ziel + V((-0.08, -0.78, 0.0)), None, max(0.6, c.t1 - c.t0), lens=23)


@shot("16a_sterne", "aufzug", lambda T: T.S("p12"))
def s16a(c):
    """„Du gibst trotzdem fünf Sterne.“ – du hältst dein Handy in die Kamera: fünf Sterne (Schild ★★★★★)."""
    tueren(c, [(c.t0 - 1.0, 1.0)])
    gp = (0.05, -0.85)
    g = figur(c, "Gamer", gp, 20.0, look="cam", augen="wach", mund="grinsen")
    g.arm(c.t0, "r", "hinhalten", 0.01)
    c.halte("Gamer", "r", "handy", bild="handy_sterne.png", loc=(-0.02, -0.06, -0.085), rot=(101, 3, -26))   # aufrecht, Bildschirm zur Kamera
    techniker(c, pos=(0.65, -1.45), rot=heading((0.65, -1.45), gp), look=kopf("Gamer", gp, None))
    # Handy (bei x 0.08, y −1.47, z 1.47) links, Gesicht rechts daneben; Techniker bleibt außerhalb des Bildes
    c.pov.at(c.t0, V((0.3, -1.95, 1.56)), V((-0.02, -1.0, 1.52)), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, V((0.27, -1.88, 1.56)), None, max(0.6, c.t1 - c.t0), lens=23)


@shot("16b_nochmal", "aufzug", lambda T: T.W("p12", 5))
def s16b(c):
    """„Und fährst nochmal. Level zwei.“ – aus dem Flur: du gehst zurück in die Kabine, drückst eine Taste und winkst;
    der Techniker, die Oma und der Mann schauen fassungslos zu. Die Tür geht zu."""
    g = figur(c, "Gamer", (0.05, -1.0), 180.0, look=V((0.05, 0.5, 1.6)), augen="wach", mund="grinsen")
    g.move(c.t0 + 0.05, c.t0 + 0.75, (0.05, 0.05, 0.0), walk=True, rot=180.0)
    g.move(c.t0 + 0.8, c.t0 + 1.2, (0.05, 0.05, 0.0), walk=False, rot=0.0)
    g.look(c.t0 + 0.9, "cam", 0.3)
    g.arm(c.t0 + 1.2, "r", "winken", 0.3)
    t_zu = max(c.t0 + 1.4, c.W("p12", 8) - 0.2)
    tueren(c, [(c.t0 - 1.0, 1.0), (t_zu, 1.0), (c.t1, 0.7)])
    techniker(c, pos=(0.68, -1.55), rot=heading((0.68, -1.55), (0.05, 0.0)), look=V((0.05, 0.0, 1.6)))
    o = figur(c, "Oma", (-0.75, -1.65), heading((-0.75, -1.65), (0.05, 0.0)), look=V((0.05, 0.0, 1.6)),
              augen="auf", mund="schock")
    a = figur(c, "Anzug", (-1.15, -1.45), heading((-1.15, -1.45), (0.05, 0.0)), look=V((0.05, 0.0, 1.6)),
              augen="auf", braue="schreck")
    c.pov.at(c.t0, V((0.0, -2.95, 1.55)), V((0.0, -0.2, 1.35)), 0.01, lens=19)
    c.pov.at(c.t0 + 0.05, V((0.0, -2.75, 1.55)), None, max(0.8, c.t1 - c.t0), lens=20)


@shot("16c_refrain", "aufzug", lambda T: T.W("p12", 10))
def s16c(c):
    """„Du bist so fucking high.“ – nah durch die sich schließende Tür: dein Grinsen, die Türen treffen sich auf
    „high“."""
    gp = (0.05, 0.05)
    g = figur(c, "Gamer", gp, 0.0, look="cam", augen="wach", mund="grinsen")
    g.arm(c.t0, "r", "winken", 0.01)
    t_h = c.W("p12", 14)
    tueren(c, [(c.t0, 0.7), (t_h - 0.55, 0.62), (t_h + 0.02, 0.0)])
    refrain_schlag(c, g, t_h - 0.3)
    gk = kopf("Gamer", gp, 0.0)
    c.pov.at(c.t0, gk + V((0.0, -1.45, -0.05)), gk + V((0, 0, -0.08)), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, gk + V((0.0, -1.2, -0.02)), gk + V((0, 0, -0.05)), max(0.5, t_h - c.t0), lens=26)


@shot("17a_cta", "aufzug", lambda T: T.S("t02"), hq=True)
def s17a(c):
    """„Und ihr? Folgt ihm. Aber nehmt die Treppe.“ – der Techniker dreht sich zur Kamera; hinter ihm die geschlossene
    Aufzugstür, links gehen die Oma und der Mann schon die Treppe hoch. Bei „Folgt ihm“ zeigt er auf den Aufzug, bei
    „Treppe“ zur Treppe (FOLGEN-Pfeil im Schnitt)."""
    tueren(c, [(c.t0 - 1.0, 0.0)])
    tp = TE_CTA
    te = techniker(c, pos=tp, rot=heading(tp, (0.05, -0.8)), look=V((0.05, -0.8, 1.6)), werkzeug=False)
    te.move(c.t0 + 0.05, c.t0 + 0.5, (tp[0], tp[1], 0.0), walk=False, rot=heading(tp, (FLUR_CAM[0], FLUR_CAM[1])))
    te.look(c.t0 + 0.1, "cam", 0.3)
    te.brow(c.t0 + 0.1, "skeptisch", 0.2)
    t_f = c.W("t02", 2)
    t_t = c.W("t02", 5)
    te.arm(t_f - 0.1, "r", "zeigen_hinten", 0.3)
    te.arm(t_t - 0.2, "r", "stehen", 0.25)
    te.arm(t_t, "l", "zeigen", 0.3)
    te.look(t_t, V((-2.4, -1.5, 1.9)), 0.3)
    te.look(t_t + 0.7, "cam", 0.3)
    # Oma und der Mann steigen die Treppe hoch (steigt nach Westen, 0,17 m je 0,28 m)
    x0 = C.TREPPE_X[1]

    def hoehe(x):
        return 0.0 if x > x0 else 0.085 + (x0 - x) * 0.17 / 0.28

    for nm, y, xs in (("Oma", -1.35, x0 - 0.3), ("Anzug", -1.8, x0 + 0.2)):
        f = figur(c, nm, (xs, y), -90.0, look=None, augen="halb", z=hoehe(xs))
        f.gang = 0.8
        xe = xs - 0.5 * (c.t1 - c.t0 + 1.0)
        f.move(c.t0, c.t1 + 1.0, (xe, y, hoehe(xe)), walk=True, rot=-90.0)
    c.pov.at(c.t0, FLUR_CAM, V((-0.62, -1.5, 1.42)), 0.01, lens=17)
    c.pov.at(c.t0 + 0.05, FLUR_CAM + V((-0.03, 0.12, 0.0)), None, max(0.8, c.t1 - c.t0), lens=17.5)
