"""Einstellungen für SO HIGH · Folge 7 „Die Schlange“ (schnelle Schnitte, etwa ein Bild je Satz, viele Gesichter nah).

Regeln aus der Auswertung von Folge 3–6:
- Erstes Bild = stärkstes Bild: er ragt mit roten Augen, Mütze, Geweih und Lichterkette aus einer Schlange voller Kinder.
- Der Weihnachtsmann ist bis p09 („Der Verkäufer: roter Mantel“) NIE im Bild: Er sitzt in der Hütte hinter dem
  geschlossenen Vorhang. Faire Hinweise: lauter Kinder, „Lieber Weihnachtsmann“ auf den Zetteln, die Oma, „Ho! Ho! Ho!“
  hinter dem Vorhang, die Lollis. Das Schild WEIHNACHTSMANN hängt innen an der Rückwand.
- Rückgriff auf frühere Folgen nur als Bonus am Ende: Der Weihnachtsmann ist der Kassierer (schwarzer Vollbart unter dem
  Kostümbart, seine Stimme, „Junge…“).
Kopfmitten: Gamer 1,65, Oma 1,58, Mütter ≈ 1,64, Kinder 1,27; sitzend (Wurzel auf dem Boden) Gamer 1,29, WM ≈ 1,35.
Die Schlange schaut nach +X (rot 90) zur Hütte.
"""
import math
import os

import numpy as np
from mathutils import Vector

import anim as AN
import set_strasse as ST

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


KZ = {"Gamer": 1.65, "Gamerk_s": 1.29, "WM_s": 1.36, "Oma": 1.58, "Mutter1": 1.64, "Mutter2": 1.64}
for _k in range(1, 8):
    KZ[f"Kind{_k}"] = 1.27


def kopf(nm, pos, z=0.0):
    return V((pos[0], pos[1], KZ[nm] + z))


# ------------------------------------------------------------------ Positionen
QY = ST.QY
VX = ST.VX
R = 90.0                                         # Blick der Schlange (+X, zur Hütte)
GQ = (7.8, QY)                                  # du in der Schlange
POS = {
    "Kind1": (9.55, QY + 0.04),
    "Kind2": (8.98, QY + 0.2),
    "Mutter1": (9.02, QY - 0.24),
    "Kind3": (8.45, QY - 0.02),
    "Oma": (7.15, QY + 0.08),
    "Kind4": (6.55, QY - 0.04),
    "Mutter2": (6.0, QY + 0.22),
    "Kind5": (5.95, QY - 0.22),
    "Kind6": (5.35, QY + 0.04),
    "Kind7": (4.75, QY - 0.06),
}
DACKEL = (7.12, QY - 0.32)
RUECK_Y = QY + 1.02                              # Rückweg der Kinder mit Lolli (außen an der Absperrung)
THRON = ST.THRON
WM = (THRON[0] - 0.05, THRON[1])                # Weihnachtsmann (sitzend, Wurzel auf dem Boden), Blick −X
WM_ROT = -90.0
SCHOSS = (THRON[0] - 0.36, THRON[1] + 0.18)      # du auf seinem Schoß (sitzend)
SCHOSS_Z = 0.27
VOR_THRON = (VX + 0.55, QY)                     # da stehst du, wenn du dran bist
ZETTEL = {"Kind1": "wunschzettel_3.png", "Kind2": "wunschzettel_2.png", "Kind3": "wunschzettel_1.png",
          "Kind4": "wunschzettel_2.png", "Kind5": "wunschzettel_3.png", "Kind6": "wunschzettel_1.png"}
LOLLI_FARBE = ("#e23a48", "#3a7be2", "#2fae5e", "#f0a020")
LOLLI_ROT = (0, -90, 0)                          # Stiel-Ausrichtung in der Hand: Scheibe über der Faust
LOLLI_ROT_L = (0, 90, 0)                         # … in der linken (gespiegelten) Hand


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


def bekreuzigen(f, t0, seite_="r", dt=0.24):
    for k, pose in enumerate(("kreuz_stirn", "kreuz_brust", "kreuz_gegen", "kreuz_selbst")):
        f.arm(t0 + k * dt, seite_, pose, dt * 0.8)
    f.arm(t0 + 4 * dt + 0.1, seite_, "stehen", 0.35)


def refrain_schlag(c, g, t_h):
    g.eyes(t_h - 0.05, "riesig", 0.08)
    g.mund(t_h - 0.05, "grinsen", 0.1)
    c.pov.stoss(t_h, 0.012, 0.5)


def markt(c, vorhang=1.0):
    """Lichter blinken, Kelle wackelt, Blitz aus; Vorhang zu (1) oder offen (≈0,12)."""
    set_blinken(c, "lichter_rot", "lichter_gruen")
    c.wackel("s_topf_kelle_stiel", 2, c.t0, c.t1 + 0.3, 6.0, 0.7)
    c.skal("blitz", [(c.t0, 0.0)])
    for nm in ("vorhang_n", "vorhang_s"):
        c.skal(nm, [(c.t0, (1.0, vorhang, 1.0))])


def blitz(c, t):
    c.skal("blitz", [(c.t0, 0.0), (t - 0.01, 0.0), (t, 1.0), (t + 0.1, 1.0), (t + 0.11, 0.0)], ease="linear")


def vorhang_auf(c, t, dauer=0.45):
    for nm in ("vorhang_n", "vorhang_s"):
        c.skal(nm, [(c.t0, (1.0, 1.0, 1.0)), (t, (1.0, 1.0, 1.0)), (t + dauer, (1.0, 0.13, 1.0))], ease="inout")


def dackel(c, pos=DACKEL, rot=R):
    c.schieb("dackel", [(c.t0, (pos[0], pos[1], 0.0))])
    c.dreh("dackel", 2, [(c.t0, rot)])
    c.wackel("dackel_schwanz", 2, c.t0, c.t1 + 0.3, 30.0, 5.0)


def gamer(c, pos=GQ, rot=R, look=None, schwank=1.0, **kw):
    """Du im Outfit (Mütze, Geweih, Lichterkette)."""
    g = c.a["Gamer"]
    g.place((pos[0], pos[1], 0.0), rot)
    g.schwank = schwank
    g.look(c.t0, look, 0.01)
    outfit(c, **kw)
    return g


def schlange(c, ohne=(), look=None, zettel=True, idle=0.6):
    """Alle in der Schlange (Blick zur Hütte), Kinder mit Wunschzettel; gibt die Figuren zurück."""
    out = {}
    for nm, p in POS.items():
        if nm in ohne:
            continue
        lk = look.get(nm) if isinstance(look, dict) else look
        f = figur(c, nm, p, R, look=lk if lk is not None else (VX + 1.0, QY, 1.5))
        f.idle = idle
        if nm.startswith("Kind") and zettel and nm in ZETTEL:
            f.arm(c.t0, "r", "liste", 0.01)
        out[nm] = f
    if "Dackel" not in ohne and "Oma" not in ohne:
        dackel(c)
    else:
        c.schieb("dackel", [(c.t0, WEG)])
    return out


def wm(c, look="cam", augen="wach", mund=None, braue=None):
    f = figur(c, "WM_s", WM, WM_ROT, look=look, augen=augen, mund=mund, braue=braue)
    f.idle = 0.4
    f.arm(c.t0, "beide", "sitzen", 0.01)
    return f


def auf_schoss(c, look="cam", schwank=0.3):
    """Du sitzt (sitzend gebaut) auf seinem Schoß, Blick −X wie er."""
    g = c.a["Gamerk_s"]
    g.place((SCHOSS[0], SCHOSS[1], SCHOSS_Z), WM_ROT)
    g.schwank = schwank
    g.look(c.t0, look, 0.01)
    g.arm(c.t0, "beide", "sitzen", 0.01)
    outfit(c, nm="Gamerk_s")
    return g


def lolli(c, nm, seite="r", k=0, s=1.0, loc=(0.0, -0.04, -0.06), rot=LOLLI_ROT):
    if os.environ.get("LOLLI_ROT_" + seite.upper()):   # nur zum Ausprobieren
        rot = tuple(float(v) for v in os.environ["LOLLI_ROT_" + seite.upper()].split(","))
    c.halte(nm, seite, "lolli", loc=loc, rot=rot, s=s, farbe=LOLLI_FARBE[k % len(LOLLI_FARBE)])


def zettel_welt(c, nm, pos, ziel, tex, groesse=(0.15, 0.2), kipp=0.0):
    """Zettel frei im Raum (Bild zeigt zum Ziel, z. B. Kamera)."""
    c.halte(nm, "welt", "zettel", loc=tuple(pos), rot=(kipp, 0.0, heading(pos, ziel)), tex=tex, groesse=groesse)


def flach(c):
    c.pov.shake = 0.25


# ================================================================== Tag zwölf: in der Schlange
@shot("01a_refrain", "schlange", lambda T: 0.0)
def s01a(c):
    """Erstes Bild: Du ragst aus der Kinderschlange, rote Augen, Grinsen; auf „high“ reißt du die Augen auf."""
    markt(c)
    fs = schlange(c, look={"Kind3": kopf("Gamer", GQ), "Kind2": kopf("Gamer", GQ)})
    g = gamer(c, look="cam", schwank=1.6)
    g.eyes(c.t0, "leer", 0.01)
    g.arm(c.t0, "beide", "stehen", 0.01)
    t_h = c.W("p01", 4)
    refrain_schlag(c, g, t_h)
    g.bend(t_h - 0.05, (-5.0, 0.0), 0.12)
    c.pov.shake = 0.5
    k = kopf("Gamer", GQ)
    c.pov.at(c.t0, (GQ[0] + 0.62, GQ[1] + 1.45, 1.36), k + V((0.0, 0.0, -0.28)), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, (GQ[0] + 0.5, GQ[1] + 1.12, 1.42), k + V((0.0, 0.0, -0.14)), max(0.5, t_h - c.t0), lens=24)


@shot("01b_tag12", "schlange", lambda T: T.W("p01", 5))
def s01b(c):
    """„Tag zwölf ohne Schlaf.“ – nah: Augen, Lichterkette blinkt; ein Kind schaut zu dir hoch."""
    markt(c)
    schlange(c, look={"Kind3": kopf("Gamer", GQ)})
    g = gamer(c, look="cam", schwank=2.0)
    g.eyes(c.t0, "halb", 0.01)
    c.pov.shake = 0.4
    k = kopf("Gamer", GQ)
    c.pov.at(c.t0, (GQ[0] + 0.78, GQ[1] + 0.2, 1.66), k + V((0, 0, 0.0)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, (GQ[0] + 0.66, GQ[1] + 0.17, 1.66), None, max(0.8, c.t1 - c.t0), lens=30)


@shot("01c_schlange", "schlange", lambda T: T.W("p01", 9))
def s01c(c):
    """„Und du stehst in der längsten Schlange der Stadt.“ – von oben: die Schlange von der Hütte bis zum Torbogen,
    du mit Geweih mittendrin (Vorhang zu, NUR HEUTE!)."""
    markt(c)
    schlange(c)
    gamer(c, look=(VX, QY, 1.6), schwank=0.6)
    flach(c)
    c.pov.at(c.t0, (3.5, QY + 0.2, 6.0), (8.5, QY + 0.3, 0.0), 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, (3.1, QY + 0.2, 6.8), (8.6, QY + 0.3, 0.0), max(0.8, c.t1 - c.t0), lens=20)


@shot("02a_wofuer", "schlange", lambda T: T.S("p02"))
def s02a(c):
    """„Wofür? Keine Ahnung.“ – du zuckst mit den Schultern, leerer Blick."""
    markt(c)
    schlange(c)
    g = gamer(c, look="cam", schwank=0.8)
    g.eyes(c.t0, "leer", 0.01)
    t_a = c.W("p02", 1)
    g.arm(t_a - 0.1, "beide", "singen", 0.25)
    g.brow(t_a - 0.1, "sorge", 0.2)
    g.bend(t_a - 0.1, (0.0, 8.0), 0.3)
    c.pov.shake = 0.3
    k = kopf("Gamer", GQ)
    c.pov.at(c.t0, (GQ[0] + 0.85, GQ[1] + 0.95, 1.5), k + V((0, 0, -0.25)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, (GQ[0] + 0.78, GQ[1] + 0.86, 1.52), None, max(0.6, c.t1 - c.t0))


@shot("02b_konsole", "schlange", lambda T: T.W("p02", 3))
def s02b(c):
    """„Aber so lang ist eine Schlange nur, wenn es die neue Konsole gibt.“ – über deine Schulter zur Hütte:
    Vorhang zu, Schild NUR HEUTE!; Fahrt aufs Schild."""
    markt(c)
    schlange(c)
    g = gamer(c, look=(VX, QY, 2.6), schwank=0.4)
    g.eyes(c.t0, "wach", 0.01)
    flach(c)
    k = kopf("Gamer", GQ)
    c.pov.at(c.t0, k + V((-0.75, 0.42, 0.12)), (VX, QY, 2.2), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, k + V((-0.45, 0.32, 0.12)), (VX, QY, 2.45), max(0.8, c.t1 - c.t0), lens=30)


@shot("03a_kinder", "schlange", lambda T: T.S("p03"))
def s03a(c):
    """„Vor dir: nur Kinder.“ – aus deiner Höhe nach unten: Mützen, Zöpfe, Zettel; das Kind direkt vor dir dreht sich um
    und schaut hoch."""
    markt(c)
    fs = schlange(c)
    t_k = c.W("p03", 3)
    k3 = fs["Kind3"]
    k3.move(t_k - 0.3, t_k + 0.1, (POS["Kind3"][0], POS["Kind3"][1], 0.0), walk=False, rot=-90.0)
    k3.look(t_k - 0.25, (GQ[0] + 0.14, GQ[1] + 0.3, 1.8), 0.3)
    k3.eyes(t_k - 0.2, "auf", 0.1)
    k3.mund(t_k - 0.2, "schock", 0.1)
    gamer(c, look=(9.2, QY, 1.1), schwank=0.2)
    c.pov.shake = 0.3
    c.pov.at(c.t0, (GQ[0] + 0.12, GQ[1] + 0.34, 1.8), (GQ[0] + 1.0, QY + 0.04, 0.6), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, (GQ[0] + 0.16, GQ[1] + 0.32, 1.78), None, max(0.6, c.t1 - c.t0))


@shot("03b_konkurrenz", "schlange", lambda T: T.W("p03", 4))
def s03b(c):
    """„Die Konkurrenz wird jedes Jahr jünger.“ – Duell der Blicke: du schaust misstrauisch runter, das Kind hoch."""
    markt(c)
    fs = schlange(c, look={"Kind3": kopf("Gamer", GQ)})
    k3 = fs["Kind3"]
    k3.place((POS["Kind3"][0], POS["Kind3"][1], 0.0), -90.0)
    k3.brow(c.t0, "boese", 0.01)
    k3.eyes(c.t0, "schmal", 0.01)
    g = gamer(c, look=kopf("Kind3", POS["Kind3"]), schwank=0.2)
    g.eyes(c.t0, "schmal", 0.01)
    g.brow(c.t0, "boese", 0.01)
    g.bend(c.t0, (12.0, 0.0), 0.01)
    c.pov.shake = 0.25
    mid = (kopf("Gamer", GQ) + kopf("Kind3", POS["Kind3"])) / 2
    c.pov.at(c.t0, mid + V((0.3, 1.3, -0.05)), mid + V((0, 0, -0.04)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, mid + V((0.26, 1.15, -0.05)), None, max(0.6, c.t1 - c.t0))


@shot("04a_zettel", "schlange", lambda T: T.S("p04"))
def s04a(c):
    """„Alle haben einen Zettel mit ihren Wünschen.“ – Kinder halten ihre Wunschzettel hoch: „Lieber Weinachtsman!“."""
    markt(c)
    fs = schlange(c, zettel=False)
    cam = V(((POS["Kind3"][0] + POS["Kind2"][0]) / 2, QY + 1.25, 1.12))
    for nm in ("Kind3", "Kind2"):
        f = fs[nm]
        f.place((POS[nm][0], POS[nm][1], 0.0), 180.0)
        f.look(c.t0, cam, 0.01)
        f.arm(c.t0, "beide", "kalender", 0.01)
        f.mund(c.t0, "grinsen", 0.01)
        p = V((POS[nm][0], POS[nm][1] + 0.27, 0.95))
        zettel_welt(c, nm, p, cam, ZETTEL[nm], kipp=-6.0)
    gamer(c, look=(8.7, QY + 0.2, 1.0), schwank=0.3)
    c.pov.shake = 0.25
    ziel = V(((POS["Kind3"][0] + POS["Kind2"][0]) / 2, QY + 0.2, 1.05))
    c.pov.at(c.t0, cam, ziel, 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, cam + V((0.0, -0.12, 0.0)), ziel, max(0.6, c.t1 - c.t0), lens=24)


@shot("04b_vorbereitet", "schlange", lambda T: T.W("p04", 7))
def s04b(c):
    """„Vorbestellungen. Die sind so fucking vorbereitet.“ – dein Gesicht: Panik, Schweiß, Augen auf."""
    markt(c)
    schlange(c)
    g = gamer(c, look=(9.0, QY - 0.2, 1.0), schwank=0.5)
    g.eyes(c.t0, "auf", 0.01)
    g.brow(c.t0, "sorge", 0.01)
    g.mund(c.t0, "schock", 0.01)
    t_f = c.W("p04", 11)
    g.look(t_f - 0.1, "cam", 0.2)
    g.eyes(t_f, "riesig", 0.1)
    c.wackel("Gamer_kopf", 2, t_f, c.t1 + 0.3, 3.0, 8.0)
    c.pov.shake = 0.35
    k = kopf("Gamer", GQ)
    c.pov.at(c.t0, (GQ[0] + 0.9, GQ[1] - 0.25, 1.62), k + V((0, 0, -0.02)), 0.01, lens=28)
    c.pov.at(t_f - 0.1, (GQ[0] + 0.72, GQ[1] - 0.2, 1.64), None, 0.35, lens=32)
    c.pov.stoss(t_f, 0.008, 0.3)


@shot("05a_schreiben", "schlange", lambda T: T.S("p05"))
def s05a(c):
    """„Du schreibst auch einen.“ – du ziehst den Kassenbon aus der Tasche und schreibst mit Edding drauf."""
    markt(c)
    schlange(c)
    g = gamer(c, look=(GQ[0] + 0.5, GQ[1], 1.05), schwank=0.2)
    g.eyes(c.t0, "schmal", 0.01)
    g.brow(c.t0, "boese", 0.01)
    g.bend(c.t0, (14.0, 0.0), 0.01)
    g.arm(c.t0, "l", "kalender", 0.01)
    g.arm(c.t0, "r", "liste", 0.01)
    c.halte("Gamer", "r", "stift", loc=(0.0, -0.03, -0.08), rot=(70, 0, 0))
    zettel_welt(c, "Gamer", V((GQ[0] + 0.36, GQ[1] + 0.02, 1.15)), V((GQ[0] + 0.0, GQ[1] + 0.02, 1.6)),
                "zettel_gamer.png", groesse=(0.09, 0.225), kipp=-50.0)
    c.wackel("Gamer_schulter_r", 0, c.t0 + 0.2, c.t1, 4.0, 6.0)
    c.pov.shake = 0.3
    k = kopf("Gamer", GQ)
    c.pov.at(c.t0, (GQ[0] + 0.56, GQ[1] - 0.6, 0.98), V((GQ[0] + 0.14, GQ[1], 1.38)), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, (GQ[0] + 0.52, GQ[1] - 0.55, 1.0), None, max(0.6, c.t1 - c.t0))


@shot("05b_bon", "schlange", lambda T: T.W("p05", 4))
def s05b(c):
    """„Konsole. Zwei Controller. Und Schlaf.“ – nah auf den Kassenbon: KONSOLE / 2 CONTROLLER / SCHLAF."""
    markt(c)
    schlange(c)
    gamer(c, look=(GQ[0] + 0.5, GQ[1], 1.05), schwank=0.1)
    p = V((GQ[0] + 0.38, GQ[1] - 0.1, 1.22))
    cam = p + V((0.05, -0.36, 0.1))
    zettel_welt(c, "Gamer", p, cam, "zettel_gamer.png", groesse=(0.09, 0.225), kipp=-18.0)
    c.pov.shake = 0.15
    c.pov.at(c.t0, cam, p + V((0, 0, 0.02)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, cam + V((-0.04, 0.008, -0.01)), p + V((0, 0, -0.02)), max(0.8, c.t1 - c.t0), lens=30)


@shot("06a_muetter", "schlange", lambda T: T.S("p06"))
def s06a(c):
    """„Die Mütter gucken dich an.“ – die Mutter vor dir dreht sich um und mustert dich von oben bis unten."""
    markt(c)
    fs = schlange(c)
    m1 = fs["Mutter1"]
    m1.place((POS["Mutter1"][0], POS["Mutter1"][1], 0.0), -100.0)
    m1.look(c.t0, kopf("Gamer", GQ, -0.6), 0.01)
    m1.look(c.t0 + 0.5, kopf("Gamer", GQ), 0.5)
    m1.brow(c.t0, "skeptisch", 0.01)
    m1.eyes(c.t0, "schmal", 0.01)
    gamer(c, look=kopf("Mutter1", POS["Mutter1"]), schwank=0.6)
    c.pov.shake = 0.25
    k = kopf("Mutter1", POS["Mutter1"])
    c.pov.at(c.t0, k + V((-1.05, 0.62, 0.06)), k + V((0, 0, -0.1)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, k + V((-0.92, 0.55, 0.06)), None, max(0.6, c.t1 - c.t0))


@shot("06b_zwinkern", "schlange", lambda T: T.W("p06", 5))
def s06b(c):
    """„Du zwinkerst.“ – nah: Grinsen, ein Auge zu."""
    markt(c)
    schlange(c)
    g = gamer(c, look="cam", schwank=0.3)
    g.eyes(c.t0, "wach", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    t_z = c.W("p06", 6)
    g.zwinker.append((t_z - 0.05, t_z + 0.5, 0))
    g.brow(t_z - 0.05, "skeptisch", 0.1)
    c.pov.shake = 0.2
    k = kopf("Gamer", GQ)
    c.pov.at(c.t0, k + V((0.62, -0.42, -0.02)), k + V((0, 0, -0.02)), 0.01, lens=32)
    c.pov.at(c.t0 + 0.05, k + V((0.55, -0.38, -0.02)), None, max(0.5, c.t1 - c.t0))


@shot("06c_ziehen", "schlange", lambda T: T.W("p06", 7))
def s06c(c):
    """„Sie ziehen ihre Kinder ganz nah zu sich.“ – beide Mütter ziehen ihr Kind an sich, Schock im Gesicht."""
    markt(c)
    fs = schlange(c)
    t_z = c.W("p06", 8)
    for m, kind in (("Mutter1", "Kind2"), ("Mutter2", "Kind5")):
        f = fs[m]
        f.look(c.t0, kopf("Gamer", GQ), 0.01)
        f.eyes(c.t0, "auf", 0.01)
        f.mund(t_z, "schock", 0.1)
        f.arm(t_z - 0.1, "beide", "umarmen", 0.3)
        k_ = fs[kind]
        k_.look(c.t0, kopf("Gamer", GQ), 0.01)
        pm, pk = POS[m], POS[kind]
        ziel = (pk[0] + (pm[0] - pk[0]) * 0.55, pk[1] + (pm[1] - pk[1]) * 0.55, 0.0)
        k_.move(t_z, t_z + 0.35, ziel, walk=False)
    g = gamer(c, look="cam", schwank=0.5)
    g.mund(c.t0, "grinsen", 0.01)
    c.pov.shake = 0.3
    c.pov.at(c.t0, (GQ[0] + 0.35, QY - 2.05, 1.5), (GQ[0] + 0.2, QY, 1.2), 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, (GQ[0] + 0.35, QY - 1.9, 1.5), None, max(0.6, c.t1 - c.t0))


@shot("07a_oma", "schlange", lambda T: T.S("p07"))
def s07a(c):
    """„Eine Oma flüstert: Der ist doch viel zu alt dafür.“ – Oma hinter dir, Hand am Mund, schielt zu dir."""
    markt(c)
    fs = schlange(c)
    o = fs["Oma"]
    o.place((POS["Oma"][0], POS["Oma"][1], 0.0), -120.0)
    o.look(c.t0, kopf("Mutter2", POS["Mutter2"], -0.05), 0.01)
    o.arm(c.t0, "l", "fluestern", 0.2)
    o.eyes(c.t0, "schmal", 0.01)
    o.brow(c.t0, "skeptisch", 0.01)
    o.say(c.W("p07", 3), c.env_teil("p07", 3, 9)[int((c.W("p07", 3) - c.S("p07")) * 30):])
    fs["Mutter2"].look(c.t0, kopf("Oma", POS["Oma"]), 0.01)
    gamer(c, look=(VX, QY, 1.6), schwank=0.5)
    c.pov.shake = 0.25
    k = kopf("Oma", POS["Oma"])
    c.pov.at(c.t0, k + V((-0.85, 0.82, 0.02)), k + V((0.08, 0.0, -0.08)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, k + V((-0.74, 0.72, 0.02)), None, max(0.6, c.t1 - c.t0))


@shot("07b_nie_zu_alt", "schlange", lambda T: T.W("p07", 10))
def s07b(c):
    """„Du flüsterst zurück: Für Konsolen ist man nie zu alt.“ – du drehst dich um, ganz nah an der Oma, irrer Blick;
    auf „nie zu alt“ bekreuzigt sie sich."""
    markt(c)
    fs = schlange(c)
    o = fs["Oma"]
    cam = V((7.42, QY + 1.18, 1.6))
    o.place((POS["Oma"][0], POS["Oma"][1], 0.0), heading(POS["Oma"], cam))
    o.look(c.t0, "cam", 0.01)
    o.eyes(c.t0, "auf", 0.01)
    o.brow(c.t0, "schreck", 0.01)
    t_n = c.W("p07", 17)
    bekreuzigen(o, t_n - 0.1)
    gp = (7.72, QY - 0.04)
    g = gamer(c, gp, -140.0, look=(7.27, QY + 0.1, 1.6), schwank=0.2)
    g.kipp(c.t0, (6.0, 9.0), 0.01)
    g.arm(c.t0, "l", "fluestern", 0.2)
    g.eyes(c.t0, "riesig", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    g.say(c.W("p07", 13), c.env_teil("p07", 13, 19)[int((c.W("p07", 13) - c.S("p07")) * 30):])
    c.pov.shake = 0.25
    ziel = V((7.33, QY + 0.04, 1.42))
    c.pov.at(c.t0, cam, ziel, 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, cam + V((0.0, -0.1, 0.0)), ziel, max(0.6, c.t1 - c.t0))


@shot("07c_hohoho", "schlange", lambda T: T.S("k01"))
def s07c(c):
    """„Ho! Ho! Ho!“ – hinter dem Vorhang lacht einer (Vorhang wackelt), alle in der Schlange schauen nach vorn."""
    markt(c)
    schlange(c)
    g = gamer(c, look=(VX, QY, 1.6), schwank=0.3)
    g.eyes(c.t0, "auf", 0.01)
    for nm in ("vorhang_n", "vorhang_s"):
        c.wackel(nm, 2, c.S("k01"), c.E("k01") + 0.2, 2.0, 3.3)
    flach(c)
    c.pov.at(c.t0, (GQ[0] - 0.9, QY - 0.95, 1.95), (VX, QY, 1.55), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, (GQ[0] - 0.6, QY - 0.85, 1.92), (VX, QY, 1.6), max(0.6, c.t1 - c.t0), lens=30)


@shot("08a_laune", "schlange", lambda T: T.S("p08"))
def s08a(c):
    """„Der Verkäufer hat richtig gute Laune.“ – du nickst anerkennend, grinst."""
    markt(c)
    schlange(c)
    g = gamer(c, look="cam", schwank=0.3)
    g.eyes(c.t0, "wach", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    g.brow(c.t0, "skeptisch", 0.01)
    for k in range(3):
        g.bend(c.t0 + 0.15 + 0.32 * k, (10.0, 0.0), 0.14)
        g.bend(c.t0 + 0.31 + 0.32 * k, (0.0, 0.0), 0.14)
    c.pov.shake = 0.25
    k = kopf("Gamer", GQ)
    c.pov.at(c.t0, k + V((0.85, 0.35, -0.08)), k + V((0, 0, -0.06)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, k + V((0.76, 0.32, -0.08)), None, max(0.6, c.t1 - c.t0))


@shot("08b_lolli", "schlange", lambda T: T.W("p08", 6))
def s08b(c):
    """„Jedes Kind kommt mit einem Lolli zurück. Gratis.“ – zwei Kinder laufen außen an dir vorbei, Riesenlollis; dein
    Blick klebt an den Lollis."""
    markt(c)
    fs = schlange(c, ohne=("Kind1", "Kind2"))
    t0, t1 = c.t0, c.t1
    for k, (nm, dx) in enumerate((("Kind1", 0.0), ("Kind2", 0.75))):
        f = c.a[nm]
        p0 = (GQ[0] + 1.9 + dx, RUECK_Y)
        p1 = (GQ[0] - 1.6 + dx, RUECK_Y)
        f.place((p0[0], p0[1], 0.0), -90.0)
        f.move(t0, t1 + 0.3, (p1[0], p1[1], 0.0), walk=True)
        f.look(t0, "cam", 0.01)
        f.mund(t0, "grinsen", 0.01)
        f.arm(t0, "r", "hochhalten", 0.01)
        lolli(c, nm, "r", k, s=1.25, loc=(0.0, -0.04, -0.07), rot=LOLLI_ROT)
    g = gamer(c, look=(GQ[0] + 0.9, RUECK_Y, 1.25), schwank=0.2)
    g.look(c.W("p08", 13) - 0.4, (GQ[0] - 0.6, RUECK_Y, 1.25), 0.6)
    g.eyes(c.t0, "riesig", 0.01)
    g.mund(c.t0, "schock", 0.01)
    c.pov.shake = 0.25
    c.pov.at(c.t0, (GQ[0] + 0.15, QY + 1.95, 1.32), (GQ[0] + 0.15, QY + 0.45, 1.32), 0.01, lens=21)
    c.pov.at(c.t0 + 0.05, (GQ[0] + 0.15, QY + 1.85, 1.32), None, max(0.6, c.t1 - c.t0))


@shot("08c_refrain", "schlange", lambda T: T.W("p08", 14))
def s08c(c):
    """„Du bist so fucking high.“ – nah, Augen riesig auf „high“, Lichterkette blinkt, Kamera stößt."""
    markt(c)
    schlange(c, ohne=("Kind1", "Kind2"))
    g = gamer(c, look="cam", schwank=1.4)
    g.eyes(c.t0, "halb", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    t_h = c.W("p08", 18)
    refrain_schlag(c, g, t_h)
    c.pov.shake = 0.55
    k = kopf("Gamer", GQ)
    c.pov.at(c.t0, k + V((0.78, -0.2, -0.04)), k + V((0, 0, -0.03)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, k + V((0.6, -0.16, -0.03)), None, max(0.5, t_h - c.t0), lens=30)


# ================================================================== Du bist dran
@shot("09a_dran", "schlange", lambda T: T.S("p09"))
def s09a(c):
    """„Dann bist du dran.“ – der Vorhang geht auf, warmes Licht; du stehst davor, Augen auf."""
    markt(c)
    schlange(c, ohne=("Kind1", "Kind2", "Kind3", "Mutter1"))
    t_a = c.t1 - 0.3
    vorhang_auf(c, t_a, 0.5)
    g = gamer(c, (VX - 0.85, QY), R, look=(VX + 1.4, QY, 1.35), schwank=0.3)
    g.move(c.t0, c.t1 + 0.2, (VX - 0.55, QY, 0.0), walk=True)
    g.eyes(c.t0, "wach", 0.01)
    g.eyes(t_a + 0.3, "auf", 0.1)
    wm(c, look=kopf("Gamer", (VX - 0.6, QY)))
    flach(c)
    k = kopf("Gamer", (VX - 0.85, QY))
    c.pov.at(c.t0, k + V((-0.85, -0.55, 0.12)), V((VX + 0.4, QY, 1.45)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, k + V((-0.65, -0.45, 0.1)), V((VX + 0.4, QY, 1.42)), max(0.6, c.t1 - c.t0))


@shot("09b_reveal", "schlange", lambda T: T.W("p09", 4))
def s09b(c):
    """„Der Verkäufer: roter Mantel. Weißer Bart.“ – aus deinen Augen: Schwenk vom roten Mantel hoch zum weißen Bart.
    Er grinst. Hinter ihm: WEIHNACHTSMANN."""
    markt(c, vorhang=0.13)
    w = wm(c, look="cam", mund="grinsen")
    t_b = c.W("p09", 8)
    cam = V((VX + 0.45, QY + 0.08, 1.62))
    flach(c)
    kw_ = kopf("WM_s", WM)
    c.pov.at(c.t0, cam, kw_ + V((0.0, 0.0, -0.75)), 0.01, lens=26)
    c.pov.at(t_b - 0.35, cam, kw_ + V((0.0, 0.0, -0.75)), 0.01)
    c.pov.at(t_b - 0.3, cam + V((0.05, 0, -0.02)), kw_ + V((0.0, 0.0, 0.12)), 0.45, lens=26)


@shot("09c_knie", "schlange", lambda T: T.W("p09", 10))
def s09c(c):
    """„Er klopft auf sein Knie.“ – weißer Handschuh klopft zweimal aufs rote Knie."""
    markt(c, vorhang=0.13)
    w = wm(c, look="cam", mund="grinsen")
    t_k = c.W("p09", 11)
    w.arm(c.t0, "r", "kalender", 0.01)
    for k in range(2):
        w.arm(t_k + 0.28 * k, "r", "tisch", 0.12)
        w.arm(t_k + 0.28 * k + 0.14, "r", "kalender", 0.12)
    flach(c)
    knie = V((WM[0] - 0.42, WM[1] - 0.12, 0.62))
    c.pov.at(c.t0, knie + V((-0.85, -0.35, 0.42)), knie + V((0.08, 0.05, 0.15)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, knie + V((-0.75, -0.32, 0.4)), None, max(0.6, c.t1 - c.t0))


@shot("10a_kasse", "schlange", lambda T: T.S("p10"))
def s10a(c):
    """„Komische Kasse. Egal.“ – du vor dem Thron: Schulterzucken, leerer Blick."""
    markt(c, vorhang=0.13)
    wm(c, look=kopf("Gamer", VOR_THRON), mund="grinsen")
    g = gamer(c, VOR_THRON, R, look="cam", schwank=0.6)
    g.eyes(c.t0, "leer", 0.01)
    t_e = c.W("p10", 2)
    g.arm(t_e - 0.15, "beide", "singen", 0.2)
    g.bend(t_e - 0.15, (0.0, -8.0), 0.25)
    flach(c)
    k = kopf("Gamer", VOR_THRON)
    c.pov.at(c.t0, k + V((0.75, -0.3, -0.06)), k + V((0, 0, -0.1)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, k + V((0.68, -0.27, -0.06)), None, max(0.5, c.t1 - c.t0))


@shot("10b_drauf", "schlange", lambda T: T.W("p10", 3))
def s10b(c):
    """„Du setzt dich drauf. Wie alle.“ – Totale in der Hütte: du auf dem Schoß des Weihnachtsmanns, Blitz; in der
    Öffnung starren Mutter und Kinder."""
    markt(c, vorhang=0.13)
    w = wm(c, look=kopf("Gamerk_s", SCHOSS, SCHOSS_Z), augen="auf")
    w.mund(c.t0, "schock", 0.01)
    w.arm(c.t0, "beide", "abwehr", 0.01)
    g = auf_schoss(c, look="cam")
    g.mund(c.t0, "grinsen", 0.01)
    g.eyes(c.t0, "wach", 0.01)
    t_b = c.W("p10", 6) + 0.1
    blitz(c, t_b)
    g.eyes(t_b - 0.02, "zu", 0.05)
    g.eyes(t_b + 0.2, "riesig", 0.1)
    c.schieb("dackel", [(c.t0, WEG)])
    flach(c)
    c.pov.at(c.t0, (VX + 0.2, QY - 0.2, 1.42), V((THRON[0] - 0.3, QY + 0.06, 1.12)), 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, (VX + 0.3, QY - 0.18, 1.42), None, max(0.6, c.t1 - c.t0))


@shot("11a_junge", "schlange", lambda T: T.S("k02"))
def s11a(c):
    """Weihnachtsmann: „Junge… was wünschst du dir denn?“ – nah, er schaut dich müde an (unter dem weißen Bart der
    schwarze Vollbart: der Kassierer)."""
    markt(c, vorhang=0.13)
    w = wm(c, look=kopf("Gamerk_s", SCHOSS, SCHOSS_Z), augen="halb")
    w.say(c.S("k02"), c.env("k02"))
    w.brow(c.t0, "sorge", 0.01)
    g = auf_schoss(c, look="cam")
    g.mund(c.t0, "grinsen", 0.01)
    g.eyes(c.t0, "wach", 0.01)
    flach(c)
    kw_ = kopf("WM_s", WM)
    kg = kopf("Gamerk_s", SCHOSS, SCHOSS_Z)
    mid = (kw_ + kg) / 2
    c.pov.at(c.t0, kw_ + V((-0.92, -0.52, 0.14)), kw_ + V((-0.06, 0.06, 0.08)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, kw_ + V((-0.82, -0.47, 0.14)), None, max(0.6, c.t1 - c.t0))


@shot("11b_bon_hoch", "schlange", lambda T: T.S("p11"))
def s11b(c):
    """„Du sagst: eine Konsole.“ – du hältst ihm den Kassenbon unter die Nase, Grinsen."""
    markt(c, vorhang=0.13)
    kw_ = kopf("WM_s", WM)
    cam = kw_ + V((-1.1, -0.32, 0.1))
    p = kw_ + V((-0.5, -0.1, -0.15))
    w = wm(c, look=p, augen="halb")
    w.brow(c.t0, "skeptisch", 0.01)
    g = auf_schoss(c, look="cam")
    g.mund(c.t0, "grinsen", 0.01)
    g.arm(c.t0, "l", "geben", 0.2)
    zettel_welt(c, "Gamerk_s", p, cam, "zettel_gamer.png", groesse=(0.12, 0.3), kipp=-6.0)
    flach(c)
    c.pov.at(c.t0, cam, kw_ + V((-0.24, 0.02, -0.06)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, cam + V((0.08, 0.0, 0)), None, max(0.6, c.t1 - c.t0))


@shot("11c_heiligabend", "schlange", lambda T: T.W("p11", 4))
def s11c(c):
    """„Er sagt, die bringt er dir an Heiligabend.“ – er zwinkert dir zu und drückt dir einen Lolli in die Hand."""
    markt(c, vorhang=0.13)
    w = wm(c, look="cam", augen="wach", mund="grinsen")
    t_h = c.W("p11", 11)
    w.zwinker.append((t_h - 0.1, t_h + 0.45, 1))
    w.arm(c.t0, "l", "hochhalten", 0.25)
    lolli(c, "WM_s", "l", 0, s=1.3, loc=(0.0, -0.04, -0.07), rot=LOLLI_ROT_L)
    kw_ = kopf("WM_s", WM)
    g = auf_schoss(c, look=kw_ + V((-0.45, 0.12, -0.2)))
    g.eyes(c.t0, "riesig", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    flach(c)
    kg = kopf("Gamerk_s", SCHOSS, SCHOSS_Z)
    mid = (kw_ + kg) / 2
    c.pov.at(c.t0, kw_ + V((-1.04, -0.18, 0.1)), kw_ + V((-0.2, -0.01, -0.01)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, kw_ + V((-0.94, -0.16, 0.1)), None, max(0.6, c.t1 - c.t0))


@shot("12a_lieferzeit", "schlange", lambda T: T.S("p12"))
def s12a(c):
    """„Zwölf Tage Lieferzeit. Frechheit.“ – du auf seinem Schoß, empört: böse Brauen, Mund auf, Lolli in der Faust."""
    markt(c, vorhang=0.13)
    wm(c, look=kopf("Gamerk_s", SCHOSS, SCHOSS_Z), augen="halb")
    g = auf_schoss(c, look="cam", schwank=0.2)
    g.eyes(c.t0, "riesig", 0.01)
    g.brow(c.t0, "boese", 0.01)
    g.mund(c.t0, "schock", 0.01)
    g.arm(c.t0, "r", "faust", 0.2)
    t_f = c.W("p12", 3)
    c.wackel("Gamerk_s_kopf", 2, t_f, c.t1 + 0.3, 4.0, 7.0)
    flach(c)
    k = kopf("Gamerk_s", SCHOSS, SCHOSS_Z)
    c.pov.at(c.t0, k + V((-0.95, -0.25, -0.1)), k + V((0, 0, -0.12)), 0.01, lens=26)
    c.pov.at(t_f - 0.1, k + V((-0.75, -0.2, -0.08)), None, 0.3, lens=28)
    c.pov.stoss(t_f, 0.01, 0.3)


@shot("12b_refrain", "schlange", lambda T: T.W("p12", 4))
def s12b(c):
    """„Du bist so fucking high.“ – draußen vor der Hütte, Lolli im Mund-Winkel, Augen riesig auf „high“; hinter dir
    starrt die ganze Schlange."""
    markt(c, vorhang=0.13)
    p = (VX - 0.75, QY + 0.12)
    blick = {nm: kopf("Gamer", p) for nm in POS}
    schlange(c, ohne=("Kind1", "Kind2", "Kind3", "Mutter1"), look=blick)
    g = gamer(c, p, R, look="cam", schwank=1.4)
    g.eyes(c.t0, "halb", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    g.arm(c.t0, "r", "liste", 0.01)
    lolli(c, "Gamer", "r", 0, s=1.2, loc=(0.0, -0.04, -0.06), rot=(90, 0, 0))   # in „liste“: Stiel nach oben
    t_h = c.W("p12", 8)
    refrain_schlag(c, g, t_h)
    c.pov.shake = 0.55
    k = kopf("Gamer", p)
    c.pov.at(c.t0, k + V((0.85, 0.32, -0.05)), k + V((0, -0.1, -0.1)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, k + V((0.7, 0.27, -0.05)), None, max(0.5, t_h - c.t0), lens=28)
