"""Einstellungen für SO HIGH · „Das Last-Minute-Geschenk“ (schnelle Schnitte, etwa ein Bild je Satz).

Geschichte: 23.12., kurz vor Mitternacht, nur die Tankstelle hat noch offen. Du kaufst dort alle Geschenke
(Scheibenwischwasser, Duftbaum, Starthilfekabel, Bockwurst, Nackenkissen), an der Kasse steht die halbe Stadt, und du
wickelst alles in Klebeband. An Heiligabend schenkt dir die Familie genau dasselbe zurück: Alle waren an der Tankstelle,
und keiner hat ein Auto. Nur der Dackel freut sich über die leere Klebebandrolle.
- Erstes Bild = stärkstes Bild: du stehst nachts vor der hell erleuchteten Tankstelle (rote Augen, Headset), hinter dir
  reicht die Schlange bis auf den Vorplatz.
- Sets: Tankstelle (tanke: innen hell, außen Nacht), dein Zimmer nachts (zimmerpack), Omas Wohnzimmer an Heiligabend
  (bescherung: alle Geschenke unter dem Baum in Panzertape gewickelt).
- Rückblick-Ostereier: In der Schlange (08) stehen Mama mit Duftbaum, Papa mit Starthilfekabel und Oma mit
  Scheibenwischwasser schon da, bevor sie es dir schenken.
- Keine Marken, keine Flaschen. Oma (Aufruf) bewegt die Lippen: `lippen()`.
Augenhöhe (geschätzt wie in den Folgen davor): stehend du 1,67, Oma 1,60, Mama 1,64, Papa 1,73, Kassierer 1,71,
Bürgermeister 1,77, Kontrolleur 1,72, Tierarzt 1,76, Gabi 1,64, Bernd 1,74, Mutter 1,64, Kind 1,27; sitzend du 1,29,
Opa 1,37. Die Augen liegen 0,12 m vor der Wurzel.
"""
import json
import math
import os

import numpy as np
from mathutils import Vector

import anim as AN
import set_eltern as EL
import set_tanke as TK
import set_zimmer as Z

SHOTS = []
V = Vector
HERE = os.path.dirname(os.path.abspath(__file__))
_TL = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
SPRECHER = {"oma": ("Oma",)}
WEG = (0.0, -80.0, -40.0)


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


KZ = {"Gamer": 1.67, "Gamer_s": 1.29, "Oma": 1.60, "Mama": 1.64, "Papa": 1.73, "Kassierer": 1.71, "Buerger": 1.77,
      "Kontrolleur": 1.72, "Tierarzt": 1.76, "Gabi": 1.64, "Bernd": 1.74, "Mutter": 1.64, "Kind1": 1.27, "Opa_s": 1.37}


def kopf(nm, pos, rot=None, z=0.0):
    """Augenmitte; mit rot 0,12 m nach vorn (Augen liegen vor der Wurzel)."""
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


def augen_zu(f, t0, t1):
    """Beide Augen ganz zu (schläft): Augen und Pupillen flach, über die Zwinker-Liste."""
    f.zwinker += [(t0, t1, 0), (t0, t1, 1)]


def refrain_schlag(c, g, t_h):
    g.eyes(t_h - 0.05, "riesig", 0.08)
    g.mund(t_h - 0.05, "grinsen", 0.1)
    c.pov.stoss(t_h, 0.012, 0.5)


def schnarcht(f, t0, t1, periode=1.6):
    """Mund geht beim Schnarchen langsam auf und zu."""
    n = int((t1 - t0) * AN.FPS) + 2
    t = np.arange(n) / AN.FPS
    f.say(t0, 0.25 + 0.75 * (0.5 + 0.5 * np.sin(2 * np.pi * t / periode)) ** 2)


def muetze(c, nm, auf=True):
    """Weihnachtsmütze auf (Stacheln darunter weg) bzw. ab (Stachelhaare wie immer)."""
    c.skal(f"{nm}_muetze", [(c.t0 - 1.0, 1.0 if auf else 0.0)], ease="linear")
    c.skal(f"{nm}_stacheln", [(c.t0 - 1.0, 0.0 if auf else 1.0)], ease="linear")


def kissen(c, nm):
    """Orangefarbenes Nackenkissen um den Hals (ab „Und für dich ein Nackenkissen“)."""
    c.halte(nm, "hals", "nackenkissen", **KISSEN)


def blinken(c, name, t0, t1, takt=0.32, gruppen=("rot", "gruen")):
    """Lichterkette blinkt: zwei Gruppen abwechselnd (Skalierung 1 / 0)."""
    ka, kb = [], []
    t, k = t0 - 0.02, 0
    while t < t1 + takt:
        a = 1.0 if k % 2 == 0 else 0.0
        ka += [(t, a), (t + takt - 0.01, a)]
        kb += [(t, 1.0 - a), (t + takt - 0.01, 1.0 - a)]
        t += takt
        k += 1
    c.skal(f"{name}_{gruppen[0]}", ka, ease="linear")
    c.skal(f"{name}_{gruppen[1]}", kb, ease="linear")


# ------------------------------------------------------------------ Requisiten in der Hand
# Ausrichtung zur Laufzeit (render_shot.ausrichten): oben bleibt oben, die Vorderseite zeigt zur Kamera, der Griffpunkt
# der Requisite (lokal) sitzt in der Faust.
def welt(griff=(0.0, 0.0, 0.0), vorn="kamera", t=None, hand=(0.05, 0.025), oben=(0.0, 0.0, 1.0)):
    w = dict(griff=griff, vorn=vorn, hand=hand, oben=oben)
    if t is not None:
        w["t"] = t
    return w


KISSEN = dict(loc=(0.0, 0.02, 0.03), rot=(-6, 0, 0))
KAN_GRIFF = (0.035, 0.015, 0.31)          # Kanister: am Griff oben (hängt darunter)
KAN_MITTE = (0.0, 0.0, 0.13)              # Kanister: mit beiden Händen vor dem Bauch
KABEL_GRIFF = (0.0, 0.0, 0.09)            # Kabelbündel: oben gefasst, Zangen baumeln
DUFT_S = 2.4                              # Duftbaum: an der Schlaufe (Ursprung), Baum hängt darunter
WURST_S = 1.45
KAL_GRIFF = (-0.08, 0.0, -0.1)            # Adventskalender: rechte Hand unten links (von vorn gesehen)
PAKET_GRIFF = (-0.09, 0.0, 0.1)           # Tape-Paket: rechte Hand an der linken Seite (von vorn gesehen)
MUENZEN_HAND = dict(loc=(0.0, -0.035, -0.06), rot=(0, 0, 0))      # Kleingeld flach auf der Handfläche


def swap(c, a, b, t):
    """Requisite a verschwindet, b erscheint zur Zeit t (beim Posenwechsel)."""
    c.skal(a, [(c.t0 - 1.0, 1.0), (t - 0.01, 1.0), (t, 0.0)], ease="linear")
    c.skal(b, [(c.t0 - 1.0, 0.0), (t - 0.01, 0.0), (t, 1.0)], ease="linear")


# ================================================================== Tankstelle
TZ_T = TK.THEKE_Z                                   # Oberkante der Theke
KASS = TK.KASSIERER                                 # Kassierer hinter der Kasse (Blick −Y)
KASSE = V((TK.KASSE[0], TK.KASSE[1], TZ_T))
# Die Schlange im Shop: von der Kasse in einem Bogen bis in die Tür (Blick jeweils zum Vordermann)
REIHE = ["Oma", "Buerger", "Kontrolleur", "Tierarzt", "Gabi", "Mama", "Bernd", "Papa", "Mutter", "Kind1", "Gamer"]
PLATZ = [(1.62, 0.92), (1.5, 0.35), (1.25, -0.2), (0.88, -0.7), (0.42, -1.12), (-0.1, -1.5), (-0.62, -1.98),
         (-1.18, -2.12), (-1.72, -2.2), (-2.15, -2.25), (-2.1, -2.85)]
AUGEN_REIHE = {"Oma": "wach", "Buerger": "halb", "Kontrolleur": "schmal", "Tierarzt": "halb", "Gabi": "halb",
               "Mama": "halb", "Bernd": "leer", "Papa": "halb", "Mutter": "halb", "Kind1": "leer", "Gamer": "zu"}
AUSSEN = ["Kontrolleur", "Tierarzt", "Gabi", "Bernd", "Mutter", "Kind1"]   # im ersten Bild: Schlange auf dem Vorplatz


def platz(nm):
    return PLATZ[REIHE.index(nm)]


def rot_reihe(nm):
    i = REIHE.index(nm)
    ziel = (TK.KASSE[0] + 0.05, TK.KASSE[1]) if i == 0 else PLATZ[i - 1]
    return heading(PLATZ[i], ziel)


def tanke(c, muenzen=0, lichter=True):
    """Grundzustand: Lichterkette über der Theke blinkt, Omas Münzen auf der Theke liegen (die ersten n) oder fehlen."""
    for k in range(8):
        c.skal(f"muenze_{k}", [(c.t0 - 1.0, 1.0 if k < muenzen else 0.0)], ease="linear")
    if lichter:
        blinken(c, "tlichter", c.t0, c.t1)


def kassierer(c, look=None, augen="halb"):
    k = figur(c, "Kassierer", KASS, 0.0, look=look, augen=augen)
    k.idle = 0.25
    k.schwank = 0.4
    k.arm(c.t0, "beide", "stehen", 0.01)
    return k


def gamer(c, pos, rot, look="cam", schwank=1.0, augen="halb", mit_kissen=False):
    """Du stehend: Hoodie, Headset, Stachelhaare (an Heiligabend mit Mütze: muetze() danach)."""
    g = figur(c, "Gamer", pos, rot, look=look, augen=augen)
    g.schwank = schwank
    g.idle = 0.3
    muetze(c, "Gamer", auf=False)
    if mit_kissen:
        kissen(c, "Gamer")
    return g


def schlange(c, ohne=(), look=None, mit_waren=True, gamer_schlaeft=True):
    """Die halbe Stadt steht im Shop an (müde, Blick nach vorn zur Kasse). Mama hält ihren Duftbaum, Papa sein
    Starthilfekabel, Oma ihr Scheibenwischwasser (Ostereier für die Bescherung), der Bürgermeister seinen Kalender."""
    out = {}
    for nm in REIHE:
        if nm in ohne:
            continue
        pos, rot = platz(nm), rot_reihe(nm)
        lk = look.get(nm) if isinstance(look, dict) else look
        if lk is None:
            lk = KASSE + V((0.0, 0.0, 0.55))
        f = figur(c, nm, pos, rot, look=lk, augen=AUGEN_REIHE[nm])
        f.idle = 0.3
        f.schwank = 0.4 + 0.12 * (len(nm) % 4)
        f.arm(c.t0, "beide", "stehen", 0.01)
        out[nm] = f
    if "Gamer" in out:
        g = out["Gamer"]
        muetze(c, "Gamer", auf=False)
        kissen(c, "Gamer")
        if gamer_schlaeft:   # schläft im Stehen, Kopf im Kissen
            g.blink_off = True
            augen_zu(g, c.t0 - 1.0, c.t1 + 1.0)
            g.bend(c.t0, (6.0, 0.0, 14.0), 0.01)
            g.look(c.t0, None, 0.01)
    if mit_waren:
        if "Mama" in out:
            out["Mama"].arm(c.t0, "r", "geben", 0.01)
            c.halte("Mama", "r", "duftbaum", s=DUFT_S, welt=welt())
        if "Papa" in out:
            c.halte("Papa", "r", "kabel", welt=welt(KABEL_GRIFF))
        if "Oma" in out:
            c.halte("Oma", "l", "kanister", welt=welt(KAN_GRIFF))
        if "Buerger" in out:
            out["Buerger"].arm(c.t0, "beide", "kalender", 0.01)
            c.halte("Buerger", "r", "kalender", s=0.9, welt=welt(KAL_GRIFF))
    return out


def schlange_aussen(c):
    """Erstes Bild: die Schlange reicht aus der Tür bis auf den Vorplatz (Blick zur Tür)."""
    out = {}
    pts = TK.SCHLANGE_AUSSEN
    for i, nm in enumerate(AUSSEN):
        pos = pts[i]
        ziel = (TK.TUER_X[0] * 0.5 + TK.TUER_X[1] * 0.5, TK.Y0 + 0.4) if i == 0 else pts[i - 1]
        f = figur(c, nm, pos, heading(pos, ziel), look=None, augen=AUGEN_REIHE[nm])
        f.idle = 0.3
        f.schwank = 0.5 + 0.1 * (i % 3)
        f.arm(c.t0, "beide", "stehen", 0.01)
        out[nm] = f
    return out


# ------------------------------------------------------------------ Hook
G_HOOK = (-1.0, -4.5)                      # du auf dem Vorplatz vor der Tankstelle (Blick zur Kamera)
CAM_HOOK = V((-0.05, -6.55, 1.5))


@shot("01a_hook", "tanke", lambda T: 0.0, hq=True)
def s01a(c):
    """Erstes Bild: du stehst nachts vor der hell erleuchteten Tankstelle, rote Augen, Headset, starrst in die Kamera;
    hinter dir steht die Schlange aus der Tür bis auf den Vorplatz. Langsame Fahrt ran."""
    tanke(c)
    kassierer(c)
    schlange_aussen(c)
    rot = heading(G_HOOK, (CAM_HOOK.x, CAM_HOOK.y))
    gamer(c, G_HOOK, rot, look="cam", schwank=1.3, augen="leer")
    k = kopf("Gamer", G_HOOK, rot)
    c.pov.shake = 0.35
    c.pov.at(c.t0, CAM_HOOK, k + V((-0.6, 1.6, 0.18)), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, CAM_HOOK + V((-0.12, 0.45, 0.02)), None, max(0.8, c.t1 - c.t0), lens=24)


@shot("01b_tanke", "tanke", lambda T: T.W("p01", 5))
def s01b(c):
    """„Nur noch die Tankstelle hat offen.“ – weit vom anderen Ende des Vorplatzes: Tankdach, Zapfsäulen, der helle
    Shop, die Schlange vor der Tür; du schlurfst von vorn ins Bild auf die Tür zu."""
    tanke(c)
    kassierer(c)
    schlange_aussen(c)
    p0, p1 = (0.6, -9.6), (-0.9, -4.6)
    g = gamer(c, p0, heading(p0, p1), look=None, schwank=1.2, augen="halb")
    g.arm(c.t0, "beide", "stehen", 0.01)
    g.move(c.t0, c.t1 + 1.2, (p1[0], p1[1], 0.0), walk=True)
    c.pov.shake = 0.25
    c.pov.at(c.t0, (1.0, -14.8, 1.75), (-1.0, -4.2, 1.9), 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, (0.9, -14.2, 1.75), None, max(0.8, c.t1 - c.t0), lens=21)


# ------------------------------------------------------------------ drei Tage wach, kein Geschenk
G_GANG = (-2.15, -1.05)                    # du im Gang zwischen Wandregal und Mittelregal
CAM_GANG = V((-2.15, 1.05, 1.68))


@shot("02a_wach", "tanke", lambda T: T.S("p02"))
def s02a(c):
    """„Du bist seit drei Tagen wach. Und hast noch kein einziges Geschenk.“ – du schlurfst durch die Tür in den Gang,
    bleibst stehen und schaust mit leerem Blick links und rechts in die Regale."""
    tanke(c)
    p0 = (-2.05, -3.0)
    g = gamer(c, p0, 180.0, look=None, schwank=1.4, augen="halb")
    g.arm(c.t0, "beide", "stehen", 0.01)
    t_da = c.W("p02", 5)
    g.move(c.t0, t_da, (G_GANG[0], G_GANG[1], 0.0), walk=True)
    t_l, t_r = c.W("p02", 7), c.W("p02", 10)
    g.look(t_da, "cam", 0.3)
    g.look(t_l, kopf("Gamer", G_GANG) + V((-1.2, 0.4, -0.25)), 0.3)    # links ins Wandregal
    g.look(t_r, kopf("Gamer", G_GANG) + V((1.2, 0.5, -0.3)), 0.3)      # rechts ins Mittelregal
    g.eyes(t_l, "leer", 0.15)
    c.pov.shake = 0.3
    c.pov.at(c.t0, CAM_GANG, V((-2.1, -2.6, 1.4)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, CAM_GANG + V((0.0, -0.35, 0.0)), V((-2.15, -1.4, 1.5)), max(0.8, c.t1 - c.t0), lens=27)


@shot("02b_refrain", "tanke", lambda T: T.W("p02", 12))
def s02b(c):
    """„Du bist so fucking high.“ – nah im Gang: du schaust in die Kamera; auf „high“ reißt du die Augen auf."""
    tanke(c)
    g = gamer(c, G_GANG, 180.0, look="cam", schwank=1.5, augen="leer")
    g.arm(c.t0, "beide", "stehen", 0.01)
    refrain_schlag(c, g, c.W("p02", 16))
    k = kopf("Gamer", G_GANG, 180.0)
    c.pov.shake = 0.45
    c.pov.at(c.t0, k + V((0.12, 0.78, 0.03)), k + V((0.0, 0.0, -0.06)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, k + V((0.1, 0.62, 0.03)), None, max(0.5, c.W("p02", 16) - c.t0), lens=30)


# ------------------------------------------------------------------ Einkauf
G_REGAL = (-2.72, -0.15)                   # vor dem Wandregal mit Scheibenwischwasser
ROT_REGAL = 58.0                           # halb zur Kamera gedreht, das Regal im Rücken


@shot("03_wischwasser", "tanke", lambda T: T.S("p03"))
def s03(c):
    """„Für Oma nimmst du Scheibenwischwasser. Damit sie endlich wieder klar sieht.“ – vor dem Wandregal hältst du
    stolz einen blauen Kanister hoch; bei „klar sieht“ grinst du und zwinkerst."""
    tanke(c)
    g = gamer(c, G_REGAL, ROT_REGAL, look="cam", schwank=1.0, augen="halb")
    g.arm(c.t0, "l", "stehen", 0.01)
    g.arm(c.t0, "r", "pokal", 0.01)
    c.halte("Gamer", "r", "kanister", welt=welt(KAN_GRIFF))
    t_k = c.W("p03", 9)
    g.mund(t_k - 0.1, "grinsen", 0.15)
    g.zwinker.append((t_k + 0.1, t_k + 0.45, 1))
    g.brow(t_k - 0.1, "skeptisch", 0.15)
    k = kopf("Gamer", G_REGAL, ROT_REGAL)
    c.pov.shake = 0.3
    c.pov.at(c.t0, k + vorn(ROT_REGAL) * 1.45 + V((0.15, 0.0, -0.12)), k + V((0.0, 0.0, -0.2)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, k + vorn(ROT_REGAL) * 1.25 + V((0.12, 0.0, -0.1)), None, max(0.8, c.t1 - c.t0), lens=25)


G_THEKE_DUFT = (-0.22, 0.76)               # vor der Theke, den Duftbaum-Ständer im Rücken (Blick zur Kamera, −Y)


@shot("04_duftbaum", "tanke", lambda T: T.S("p04"))
def s04(c):
    """„Für Mama einen Duftbaum. Ein Weihnachtsbaum, der nicht nadelt.“ – an der Theke riechst du verzückt an einem
    grünen Duftbaum; bei „der nicht nadelt“ hältst du ihn stolz hoch."""
    tanke(c)
    g = gamer(c, G_THEKE_DUFT, 0.0, look="cam", schwank=1.0, augen="halb")
    g.arm(c.t0, "l", "stehen", 0.01)
    g.arm(c.t0, "r", "essen", 0.01)
    t_h = c.W("p04", 4)
    c.halte("Gamer", "r", "duftbaum", name="duft_nase", s=DUFT_S, welt=welt((0.0, 0.0, -0.13)))
    c.halte("Gamer", "r", "duftbaum", name="duft_hoch", s=DUFT_S, welt=welt(t=t_h + 0.2))
    swap(c, "duft_nase", "duft_hoch", t_h - 0.05)
    g.eyes(c.t0 + 0.25, "zu", 0.3)              # schnuppert genüsslich
    g.mund(c.t0 + 0.25, "grinsen", 0.3)
    g.arm(t_h - 0.2, "r", "pokal", 0.3)
    g.eyes(t_h, "wach", 0.15)
    k = kopf("Gamer", G_THEKE_DUFT, 0.0)
    c.pov.shake = 0.3
    c.pov.at(c.t0, k + V((0.12, -1.2, -0.06)), k + V((0.02, 0.0, -0.12)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, k + V((0.1, -1.05, -0.05)), None, max(0.8, c.t1 - c.t0), lens=27)


G_KABEL = (-2.6, 0.75)                     # vor dem Wandregal, weiter hinten (Kabel oben im Regal)
ROT_KABEL = 70.0


@shot("05_kabel", "tanke", lambda T: T.S("p05"))
def s05(c):
    """„Für Papa ein Starthilfekabel. Damit er morgens endlich anspringt.“ – du hältst ein Bündel Starthilfekabel mit
    baumelnden Polzangen hoch; bei „anspringt“ zuckst du zusammen (Funken im Ton) und reißt die Augen auf."""
    tanke(c)
    g = gamer(c, G_KABEL, ROT_KABEL, look="cam", schwank=1.0, augen="halb")
    g.arm(c.t0, "l", "stehen", 0.01)
    g.arm(c.t0, "r", "hinhalten", 0.01)
    c.halte("Gamer", "r", "kabel", welt=welt(KABEL_GRIFF))
    c.wackel("handkabel_Gamer_r", 1, c.t0, c.t1, 6.0, 1.3)       # Bündel pendelt
    t_a = c.W("p05", 8)
    g.eyes(t_a, "riesig", 0.06)
    g.mund(t_a, "schock", 0.06)
    g.bend(t_a, (-6.0, 0.0), 0.08)
    c.wackel("handkabel_Gamer_r", 0, t_a, t_a + 0.5, 14.0, 9.0)   # Zangen zucken
    c.pov.stoss(t_a, 0.02, 0.4)
    k = kopf("Gamer", G_KABEL, ROT_KABEL)
    c.pov.shake = 0.3
    c.pov.at(c.t0, k + vorn(ROT_KABEL) * 1.35 + V((0.0, -0.1, -0.12)), k + V((0.0, 0.0, -0.18)), 0.01, lens=25)
    c.pov.at(c.t0 + 0.05, k + vorn(ROT_KABEL) * 1.18 + V((0.0, -0.08, -0.1)), None, max(0.8, c.t1 - c.t0), lens=26)


G_GRILL = (TK.GRILL[0] + 0.05, 0.72)       # vor dem Würstchengrill (Blick zur Theke)


@shot("06_wurst", "tanke", lambda T: T.S("p06"))
def s06(c):
    """„Für den Dackel eine Bockwurst. Die isst du auf dem Heimweg.“ – am Grill hältst du eine Bockwurst hoch (für den
    Dackel!), bei „Die isst du“ beißt du die halbe Wurst ab und kaust mit vollen Backen."""
    tanke(c)
    g = gamer(c, G_GRILL, 180.0, look="cam", schwank=1.0, augen="halb")
    g.arm(c.t0, "l", "stehen", 0.01)
    g.arm(c.t0, "r", "geben", 0.01)
    t_b = c.W("p06", 5)
    c.halte("Gamer", "r", "wurst", name="wurst_hin", s=WURST_S, welt=welt((0.0, 0.0, 0.03)))
    c.halte("Gamer", "r", "wurst", name="wurst_mund", s=WURST_S, welt=welt((0.0, 0.0, 0.06), t=t_b))
    swap(c, "wurst_hin", "wurst_mund", t_b - 0.2)
    g.arm(t_b - 0.35, "r", "essen", 0.3)
    c.skal("wurst_mund_s_vorne", [(c.t0 - 1.0, 1.0), (t_b + 0.02, 1.0), (t_b + 0.08, 0.0)], ease="linear")
    g.mund(t_b + 0.05, "grinsen", 0.1)
    g.eyes(t_b + 0.05, "zu", 0.1)
    g.eyes(t_b + 0.7, "halb", 0.2)
    k = kopf("Gamer", G_GRILL, 180.0)
    c.pov.shake = 0.3
    c.pov.at(c.t0, k + V((0.08, 1.2, -0.1)), k + V((0.12, 0.0, -0.2)), 0.01, lens=25)
    c.pov.at(c.t0 + 0.05, k + V((0.07, 1.05, -0.09)), None, max(0.8, c.t1 - c.t0), lens=26)


G_HAKEN = (-0.4, -1.85)                   # neben dem Haken mit Nackenkissen, hinter dir das Fenster zum Vorplatz
ROT_HAKEN = heading(G_HAKEN, (0.35, -0.75))


@shot("07_kissen", "tanke", lambda T: T.S("p07"))
def s07(c):
    """„Und für dich ein Nackenkissen. Für die Schlange.“ – du hast dir das orange Nackenkissen schon umgelegt,
    lächelst selig, bei „Für die Schlange“ sinkt der Kopf ins Kissen und die Augen fallen zu."""
    tanke(c)
    g = gamer(c, G_HAKEN, ROT_HAKEN, look="cam", schwank=0.9, augen="halb", mit_kissen=True)
    g.arm(c.t0, "beide", "stehen", 0.01)
    g.mund(c.t0 + 0.3, "grinsen", 0.25)
    t_s = c.W("p07", 5)
    g.bend(t_s, (5.0, 0.0, 16.0), 0.45)
    g.look(t_s, None, 0.45)
    g.eyes(t_s + 0.1, "zu", 0.35)
    augen_zu(g, t_s + 0.45, c.t1 + 1.0)
    k = kopf("Gamer", G_HAKEN, ROT_HAKEN)
    c.pov.shake = 0.3
    c.pov.at(c.t0, k + vorn(ROT_HAKEN) * 1.1 + V((0.0, 0.0, -0.08)), k + V((0.0, 0.0, -0.14)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, k + vorn(ROT_HAKEN) * 0.95 + V((0.0, 0.0, -0.06)), None, max(0.8, c.t1 - c.t0), lens=27)


# ------------------------------------------------------------------ die halbe Stadt an der Kasse
CAM_KASSE = V((0.95, 2.05, 2.35))          # hinter der Theke zwischen Grill und Kasse, von oben (vor dem Rückregal)


@shot("08_schlange", "tanke", lambda T: T.S("p08"))
def s08(c):
    """„Denn an der Kasse steht die halbe Stadt.“ – weit von hinter der Theke: die Schlange windet sich durch den ganzen
    Shop bis in die Tür (Oma vorn, Bürgermeister im Bademantel, Kontrolleur, Tierarzt …), ganz hinten du, im Stehen
    eingeschlafen im Nackenkissen."""
    tanke(c)
    kassierer(c, look=kopf("Oma", platz("Oma")) + V((0.0, 0.0, 0.05)), augen="leer")
    schlange(c)
    c.pov.shake = 0.25
    c.pov.at(c.t0, CAM_KASSE, V((0.1, -1.3, 1.05)), 0.01, lens=17)
    c.pov.at(c.t0 + 0.05, CAM_KASSE + V((-0.05, -0.08, -0.04)), None, max(0.8, c.t1 - c.t0), lens=18)


@shot("09_kalender", "tanke", lambda T: T.S("p09"))
def s09(c):
    """„Der Bürgermeister kauft einen Adventskalender. Am dreiundzwanzigsten.“ – der Bürgermeister (Bademantel,
    Amtskette) dreht sich mit seinem Adventskalender stolz zur Kamera; bei „Am dreiundzwanzigsten“ schaut er auf den
    Kalender und begreift (große Augen)."""
    tanke(c)
    kassierer(c, look=kopf("Oma", platz("Oma")), augen="leer")
    schlange(c, ohne=("Gamer", "Bernd", "Papa", "Mutter", "Kind1"))
    pos = platz("Buerger")
    rot = heading(pos, (2.6, -0.6))
    b = figur(c, "Buerger", pos, rot, look="cam", augen="wach", mund="grinsen")
    b.idle = 0.3
    t_k = c.W("p09", 5)
    b.look(t_k - 0.1, kopf("Buerger", pos, rot) + vorn(rot) * 0.4 + V((0.0, 0.0, -0.6)), 0.25)
    b.eyes(t_k + 0.15, "riesig", 0.1)
    b.mund(t_k + 0.15, "schock", 0.1)
    b.brow(t_k + 0.15, "schreck", 0.1)
    b.look(t_k + 0.9, "cam", 0.3)
    k = kopf("Buerger", pos, rot)
    c.pov.shake = 0.3
    c.pov.at(c.t0, k + vorn(rot) * 1.3 + V((0.1, 0.0, -0.15)), k + V((0.0, 0.0, -0.25)), 0.01, lens=25)
    c.pov.at(c.t0 + 0.05, k + vorn(rot) * 1.12 + V((0.08, 0.0, -0.13)), None, max(0.8, c.t1 - c.t0), lens=26)


def muenzen_zaehlen(c, t0, t1, n=8):
    """Omas Kleingeld: Münze für Münze erscheint auf der Theke (gleichmäßig zwischen t0 und t1)."""
    for k in range(8):
        tk = t0 + (t1 - t0) * k / max(1, n - 1)
        c.skal(f"muenze_{k}", [(c.t0 - 1.0, 0.0), (tk - 0.01, 0.0), (tk + 0.06, 1.6)], ease="linear")   # etwas größer


def oma_zahlt(c):
    o = figur(c, "Oma", platz("Oma"), rot_reihe("Oma"), look=kopf("Kassierer", KASS, 0.0), augen="wach")
    o.idle = 0.25
    o.arm(c.t0, "l", "stehen", 0.01)
    o.arm(c.t0, "r", "geben", 0.01)
    c.halte("Oma", "r", "muenzen", **MUENZEN_HAND)
    c.halte("Oma", "l", "kanister", welt=welt(KAN_GRIFF))
    return o


@shot("10a_oma", "tanke", lambda T: T.S("p10"), fx=["klimper"])
def s10a(c):
    """„Und ganz vorne zahlt Oma.“ – über die Schulter des Kassierers: Oma legt Münze für Münze auf die Theke."""
    tanke(c)
    kassierer(c, look=KASSE + V((-0.3, -0.3, 0.0)), augen="halb")
    oma_zahlt(c)
    muenzen_zaehlen(c, c.t0 + 0.3, c.t0 + 0.3 + 3.2 * 1.0)
    ko = kopf("Oma", platz("Oma"), rot_reihe("Oma"))
    c.pov.shake = 0.25
    c.pov.at(c.t0, V((2.27, 2.02, 1.74)), ko + V((0.0, 0.0, -0.27)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, V((2.22, 1.98, 1.72)), None, max(0.8, c.t1 - c.t0), lens=25)


@shot("10b_kleingeld", "tanke", lambda T: T.W("p10", 5), fx=["klimper"])
def s10b(c):
    """„Alles in Kleingeld.“ – der Kassierer starrt auf den wachsenden Münzhaufen, die Augen fallen ihm zu, der Kopf
    sackt weg."""
    tanke(c)
    t0p = c.S("p10") + 0.3
    k = kassierer(c, look=KASSE + V((-0.35, -0.28, 0.0)), augen="halb")
    oma_zahlt(c)
    muenzen_zaehlen(c, t0p, t0p + 3.2)
    k.blink_off = True
    t_z = c.t0 + 0.6 * (c.t1 - c.t0)
    k.eyes(t_z - 0.5, "zu", 0.5)
    k.bend(t_z - 0.5, (14.0, 0.0), 0.6)
    schnarcht(k, t_z, c.t1 + 0.6, periode=1.2)
    kk = kopf("Kassierer", KASS, 0.0)
    c.pov.shake = 0.25
    c.pov.at(c.t0, V((0.85, 0.45, 1.32)), V((1.45, 1.35, 1.05)), 0.01, lens=25)
    c.pov.at(c.t0 + 0.05, V((0.88, 0.52, 1.31)), None, max(0.8, c.t1 - c.t0), lens=26)


# ================================================================== dein Zimmer: alles in Klebeband
G_SITZ = (Z.SITZ[0], Z.SITZ[1])
K_G = kopf("Gamer_s", G_SITZ, 180.0)       # deine Augen am Schreibtisch
TISCH_Z = 0.775                            # Oberkante des Schreibtischs
WAREN = [  # (Name, Art, Lage, Drehung, Paketgröße) auf dem Schreibtisch
    ("w_kanister", "kanister", (-0.34, 1.4, TISCH_Z), (0, 0, 170), (0.25, 0.16, 0.34)),
    ("w_kabel", "kabel", (0.36, 1.44, TISCH_Z + 0.13), (0, 0, 185), (0.26, 0.14, 0.2)),
    ("w_duft", "duftbaum", (0.03, 1.33, TISCH_Z + 0.25), (0, 0, 180), (0.14, 0.09, 0.2)),
]


def zimmer_waren(c, t_pack=None):
    """Die Einkäufe auf dem Schreibtisch; ab den Zeiten t_pack[k] wird jedes Teil schlagartig zum Klebeband-Klumpen."""
    for k, (nm, art, loc, rot, gr) in enumerate(WAREN):
        kw = dict(name=nm, loc=loc, rot=rot)
        if art == "duftbaum":
            kw["s"] = DUFT_S
        c.halte("Gamer_s", "welt", art, **kw)
        pk = f"{nm}_paket"
        c.halte("Gamer_s", "welt", "tapepaket", name=pk, loc=(loc[0], loc[1], TISCH_Z), rot=rot, groesse=gr, seed=k + 1)
        if t_pack is None:
            c.skal(pk, [(c.t0 - 1.0, 0.0)], ease="linear")
        else:
            tp = t_pack[k]
            c.skal(nm, [(c.t0 - 1.0, 1.0), (tp - 0.01, 1.0), (tp + 0.04, 0.0)], ease="linear")
            c.skal(pk, [(c.t0 - 1.0, 0.0), (tp - 0.01, 0.0), (tp + 0.06, 1.12), (tp + 0.16, 1.0)], ease="linear")


def gamer_sitz(c, look="cam", schwank=0.8, augen="halb"):
    g = figur(c, "Gamer_s", G_SITZ, 180.0, look=look, augen=augen)
    g.schwank = schwank
    g.idle = 0.3
    muetze(c, "Gamer_s", auf=False)
    kissen(c, "Gamer_s")
    return g


@shot("11a_klebeband", "zimmerpack", lambda T: T.S("p11"), fx=["tape"])
def s11a(c):
    """„Geschenkpapier gibt es nicht. Also wickelst du alles in Klebeband.“ – nachts am Schreibtisch (Nackenkissen um):
    du schaust ratlos auf Kanister, Kabel und Duftbaum, dann wird mit jedem Ratsch ein Teil zum silbernen Klumpen."""
    g = gamer_sitz(c, look=V((0.0, 1.45, 0.95)), schwank=1.1, augen="halb")
    g.brow(c.t0, "sorge", 0.01)
    g.arm(c.t0, "l", "tisch", 0.01)
    g.arm(c.t0, "r", "geben", 0.01)
    c.halte("Gamer_s", "r", "klebeband", welt=welt())
    t_p = [c.W("p11", 5) + 0.05, c.W("p11", 7) + 0.05, c.W("p11", 9) + 0.05]
    zimmer_waren(c, t_pack=t_p)
    g.look(c.W("p11", 1), V((-0.34, 1.4, 0.95)), 0.25)
    g.look(c.W("p11", 3), V((0.36, 1.44, 0.95)), 0.25)
    g.look(c.W("p11", 4), "cam", 0.25)
    g.brow(c.W("p11", 4), "boese", 0.2)
    g.mund(c.W("p11", 4), "grinsen", 0.2)
    for k, tp in enumerate(t_p):
        g.look(tp - 0.12, V(WAREN[k][2]) + V((0.0, 0.0, 0.1)), 0.1)
        c.pov.stoss(tp, 0.01, 0.25)
    c.pov.shake = 0.3
    c.pov.at(c.t0, V((0.0, 1.9, 1.55)), V((0.0, 1.08, 0.95)), 0.01, lens=19)
    c.pov.at(c.t0 + 0.05, V((0.0, 1.86, 1.52)), None, max(0.8, c.t1 - c.t0), lens=20)


@shot("11b_refrain", "zimmerpack", lambda T: T.W("p11", 10))
def s11b(c):
    """„Du bist so fucking high.“ – nah: du mit Klebebandrolle und Nackenkissen; auf „high“ reißt du die Augen auf."""
    zimmer_waren(c, t_pack=[c.t0 - 2.0] * 3)
    g = gamer_sitz(c, look="cam", schwank=1.4, augen="leer")
    g.arm(c.t0, "l", "tisch", 0.01)
    g.arm(c.t0, "r", "geben", 0.01)
    c.halte("Gamer_s", "r", "klebeband", welt=welt())
    refrain_schlag(c, g, c.W("p11", 14))
    c.pov.shake = 0.45
    c.pov.at(c.t0, K_G + V((-0.1, 0.62, 0.02)), K_G + V((0.0, 0.0, -0.08)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, K_G + V((-0.08, 0.5, 0.02)), None, max(0.5, c.W("p11", 14) - c.t0), lens=30)


# ================================================================== Heiligabend: Bescherung
G_BAUM = (-1.55, 4.55)                     # du vor dem Baum (Blick −Y)
OMA_BAUM = (-2.25, 4.45)
MAMA_BAUM = (-0.85, 4.6)
PAPA_BAUM = (-2.85, 4.75)
G_SOFA = (-0.15, 5.92)                     # du auf dem Sofa (sitzend)
OPA_SOFA = (1.0, 5.92)
DACKEL = ((0.25, 4.2), 0.0)               # vor dem Baum, Blick zur Kamera (−Y)
STECKER_DRIN = (EL.STECKDOSE[0], EL.STECKDOSE[1] - 0.032, EL.STECKDOSE[2])
TELLER_W = V((EL.ESSTISCH[0] + EL.TELLER["west"][0], EL.ESSTISCH[1], EL.TAFEL_Z + 0.015))


def raum(c, dackel=DACKEL):
    """Heiligabend: Kerzen flackern, Lichterkette am Stecker, Teller gedeckt, kein Salat-Spritzer; Dackel vor dem Baum."""
    for k in range(4):
        c.wackel(f"adventskranz_flamme_{k}", 1, c.t0, c.t1 + 1.0, 7.0, 3.1 + k)
    c.dreh("elterntuer", 2, [(c.t0, 0.0)])
    c.schieb("stecker", [(c.t0 - 1.0, STECKER_DRIN)])
    c.schieb("tellerstapel", [(c.t0 - 1.0, WEG)])
    c.schieb("teller_west", [(c.t0 - 1.0, tuple(TELLER_W))])
    c.skal("spritzer", [(c.t0 - 1.0, 0.0)])
    (x, y), rot = dackel
    c.schieb("dackel", [(c.t0 - 1.0, (x, y, 0.0))])
    c.dreh("dackel", 2, [(c.t0 - 1.0, rot)])
    c.wackel("dackel_schwanz", 2, c.t0, c.t1 + 0.3, 30.0, 5.0)


def familie(c, wer=("Oma", "Mama", "Papa", "Gamer"), look=None, augen="wach", pakete=True):
    """Alle stehen vor dem Baum, jeder hält einen silbernen Klebeband-Klumpen vor dem Bauch."""
    pos = {"Oma": OMA_BAUM, "Mama": MAMA_BAUM, "Papa": PAPA_BAUM, "Gamer": G_BAUM}
    out = {}
    for k, nm in enumerate(wer):
        p = pos[nm]
        lk = look.get(nm, "cam") if isinstance(look, dict) else (look or "cam")
        f = figur(c, nm, p, heading(p, (-1.4, 2.4)), look=lk, augen=augen if nm != "Gamer" else "halb")
        f.idle = 0.35
        if pakete:
            f.arm(c.t0, "beide", "kalender", 0.01)
            c.halte(nm, "r", "tapepaket", groesse=(0.22, 0.14, 0.26), seed=11 + k, welt=welt(PAKET_GRIFF))
        out[nm] = f
    if "Gamer" in out:
        out["Gamer"].schwank = 1.2
        muetze(c, "Gamer")
        kissen(c, "Gamer")
    if "Papa" in out:
        blinken(c, "Papa_lichter", c.t0, c.t1, 0.3, gruppen=("a", "b"))
    return out


@shot("12_bescherung", "bescherung", lambda T: T.S("p12"), fx=["ratsch"])
def s12(c):
    """„Heiligabend. Alle packen aus.“ – weit: Omas Wohnzimmer, Baum mit Lichtern, darunter nur silberne
    Klebeband-Klumpen; die Familie steht davor, jeder mit einem Klumpen in der Hand. Opa schläft schon auf dem Sofa."""
    raum(c)
    familie(c)
    o = figur(c, "Opa_s", OPA_SOFA, 0.0, look=None, augen="zu")
    o.blink_off = True
    o.arm(c.t0, "beide", "bauch", 0.01)
    c.pov.shake = 0.25
    c.pov.at(c.t0, (-0.4, 2.45, 1.8), (-1.75, 4.65, 1.15), 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, (-0.5, 2.62, 1.78), None, max(0.8, c.t1 - c.t0), lens=21)


@shot("13a_oma", "bescherung", lambda T: T.S("p13"))
def s13a(c):
    """„Oma kriegt Scheibenwischwasser.“ – Oma hält deinen Kanister (Klebebandfetzen dran) hoch und strahlt."""
    raum(c)
    rot = heading(OMA_BAUM, (-1.4, 2.4))
    o = figur(c, "Oma", OMA_BAUM, rot, look="cam", augen="wach", mund="grinsen")
    o.idle = 0.35
    o.arm(c.t0, "l", "stehen", 0.01)
    o.arm(c.t0, "r", "pokal", 0.01)
    c.halte("Oma", "r", "kanister", welt=welt(KAN_GRIFF))
    k = kopf("Oma", OMA_BAUM, rot)
    c.pov.shake = 0.3
    c.pov.at(c.t0, k + vorn(rot) * 1.3 + V((0.12, 0.0, -0.1)), k + V((0.0, 0.0, -0.2)), 0.01, lens=25)
    c.pov.at(c.t0 + 0.05, k + vorn(rot) * 1.12 + V((0.1, 0.0, -0.09)), None, max(0.8, c.t1 - c.t0), lens=26)


@shot("13b_zurueck", "bescherung", lambda T: T.W("p13", 3))
def s13b(c):
    """„Und schenkt dir: Scheibenwischwasser.“ – du (Mütze, Nackenkissen) hältst denselben blauen Kanister, starrst
    leer in die Kamera; neben dir nickt Oma zufrieden."""
    raum(c)
    rot = heading(G_BAUM, (-1.2, 2.4))
    g = gamer(c, G_BAUM, rot, look="cam", schwank=1.3, augen="leer", mit_kissen=True)
    muetze(c, "Gamer")
    g.arm(c.t0, "l", "stehen", 0.01)
    g.arm(c.t0, "r", "pokal", 0.01)
    c.halte("Gamer", "r", "kanister", welt=welt(KAN_GRIFF))
    po = (G_BAUM[0] + 0.5, G_BAUM[1] + 0.12)
    ro = heading(po, (-1.3, 2.4))
    o = figur(c, "Oma", po, ro, look="cam", augen="wach", mund="grinsen")
    o.arm(c.t0, "beide", "bauch", 0.01)
    t_w = c.W("p13", 6)
    g.eyes(t_w, "riesig", 0.08)
    c.pov.stoss(t_w, 0.01, 0.4)
    k = kopf("Gamer", G_BAUM, rot)
    c.pov.shake = 0.35
    c.pov.at(c.t0, k + vorn(rot) * 1.3 + V((0.12, 0.0, -0.1)), k + V((0.12, 0.0, -0.17)), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, k + vorn(rot) * 1.15 + V((0.11, 0.0, -0.09)), None, max(0.8, c.t1 - c.t0), lens=23)


@shot("14a_mama", "bescherung", lambda T: T.S("p14"))
def s14a(c):
    """„Mama schenkt dir einen Duftbaum.“ – Mama hält dir lächelnd einen Duftbaum an der Schlaufe hin (Ich-Sicht)."""
    raum(c)
    rot = heading(MAMA_BAUM, (-1.1, 2.6))
    m = figur(c, "Mama", MAMA_BAUM, rot, look="cam", augen="wach", mund="grinsen")
    m.idle = 0.35
    m.arm(c.t0, "l", "stehen", 0.01)
    m.arm(c.t0, "r", "hinhalten", 0.01)
    c.halte("Mama", "r", "duftbaum", s=DUFT_S, welt=welt())
    c.wackel("handduftbaum_Mama_r", 1, c.t0, c.t1, 9.0, 1.4)
    k = kopf("Mama", MAMA_BAUM, rot)
    c.pov.shake = 0.3
    c.pov.at(c.t0, k + vorn(rot) * 1.15 + V((0.0, 0.0, -0.1)), k + V((0.0, 0.0, -0.2)), 0.01, lens=25)
    c.pov.at(c.t0 + 0.05, k + vorn(rot) * 1.0 + V((0.0, 0.0, -0.09)), None, max(0.8, c.t1 - c.t0), lens=26)


@shot("14b_papa", "bescherung", lambda T: T.W("p14", 5))
def s14b(c):
    """„Papa ein Starthilfekabel.“ – Papa (Lichterkette um den Hals) stemmt stolz ein Starthilfekabel hoch."""
    raum(c)
    rot = heading(PAPA_BAUM, (-1.6, 2.4))
    p = figur(c, "Papa", PAPA_BAUM, rot, look="cam", augen="wach", mund="grinsen")
    p.idle = 0.35
    p.arm(c.t0, "l", "stehen", 0.01)
    p.arm(c.t0, "r", "hinhalten", 0.01)
    c.halte("Papa", "r", "kabel", welt=welt(KABEL_GRIFF))
    c.wackel("handkabel_Papa_r", 1, c.t0, c.t1, 7.0, 1.2)
    blinken(c, "Papa_lichter", c.t0, c.t1, 0.3, gruppen=("a", "b"))
    k = kopf("Papa", PAPA_BAUM, rot)
    c.pov.shake = 0.3
    c.pov.at(c.t0, k + vorn(rot) * 1.3 + V((0.12, 0.0, -0.12)), k + V((0.0, 0.0, -0.22)), 0.01, lens=25)
    c.pov.at(c.t0 + 0.05, k + vorn(rot) * 1.12 + V((0.1, 0.0, -0.1)), None, max(0.8, c.t1 - c.t0), lens=26)


@shot("15a_rueckblick", "tanke", lambda T: T.S("p15"), rueckblick=True)
def s15a(c):
    """„Die ganze Familie war auch an der Tankstelle.“ – Rückblick in die Schlange: die Kamera fährt an Mama mit dem
    Duftbaum und Papa mit dem Starthilfekabel vorbei; ganz vorn Oma mit dem Scheibenwischwasser."""
    tanke(c)
    kassierer(c, look=kopf("Oma", platz("Oma")), augen="leer")
    fs = schlange(c, ohne=("Bernd",))
    for nm in ("Mama", "Papa"):
        fs[nm].look(c.t0 + 0.4, "cam", 0.35)     # ertappt: schauen in die Kamera
        fs[nm].eyes(c.t0 + 0.4, "auf", 0.12)
    km, kp = kopf("Mama", platz("Mama")), kopf("Papa", platz("Papa"))
    mitte = (km + kp) * 0.5
    c.pov.shake = 0.25
    c.pov.at(c.t0, V((1.25, -2.35, 1.72)), V((-0.64, -1.81, 1.4)), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, V((1.12, -2.3, 1.7)), None, max(0.8, c.t1 - c.t0), lens=23)


FAM_WEG = {"Oma": ((-1.6, -5.7), (-0.95, -9.7)), "Mama": ((-1.0, -5.45), (-0.3, -9.45)),
           "Papa": ((-2.25, -5.6), (-1.55, -9.55)), "Gamer": ((-0.4, -5.85), (0.3, -9.9))}


@shot("15b_autos", "tanke", lambda T: T.W("p15", 8))
def s15b(c):
    """„Und keiner von euch hat ein Auto.“ – draußen: die ganze Familie stapft zu Fuß über den leeren Vorplatz an den
    Zapfsäulen vorbei, jeder mit seiner Autoware im Arm (AUTOS: 0)."""
    tanke(c)
    kassierer(c)
    t1 = c.t1 + 2.5
    for nm, (p0, p1) in FAM_WEG.items():
        f = figur(c, nm, p0, heading(p0, p1), look=None, augen="halb" if nm != "Gamer" else "zu")
        f.idle = 0.3
        f.arm(c.t0, "beide", "stehen", 0.01)
        f.move(c.t0 - 0.6, t1, (p1[0], p1[1], 0.0), walk=True)
    muetze(c, "Gamer", auf=False)
    kissen(c, "Gamer")
    c.halte("Oma", "r", "kanister", welt=welt(KAN_GRIFF))
    c.halte("Gamer", "r", "kanister", welt=welt(KAN_GRIFF))
    c.halte("Papa", "r", "kabel", welt=welt(KABEL_GRIFF))
    c.halte("Mama", "r", "duftbaum", s=DUFT_S, welt=welt())
    c.a["Mama"].arm(c.t0, "r", "geben", 0.01)
    c.a["Gamer"].blink_off = True
    augen_zu(c.a["Gamer"], c.t0 - 1.0, c.t1 + 1.0)
    c.pov.shake = 0.25
    c.pov.at(c.t0, (0.35, -11.2, 1.55), (-0.75, -7.0, 1.25), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, (0.33, -10.9, 1.55), None, max(0.8, c.t1 - c.t0), lens=26)


@shot("16_dackel", "bescherung", lambda T: T.S("p16"))
def s16(c):
    """„Nur der Dackel freut sich. Über die leere Klebebandrolle.“ – tief unten: der Dackel trägt den leeren Papkern
    der Klebebandrolle um die Schnauze und wedelt wie verrückt; hinten die Familie mit ihren doppelten Geschenken."""
    raum(c)
    c.wackel("dackel_schwanz", 2, c.t0, c.t1 + 0.3, 42.0, 7.5)
    c.wackel("dackel_kopf", 0, c.t0, c.t1 + 0.3, 6.0, 2.2)
    c.halte("Gamer", "obj:dackel_kopf", "klebeband", name="dackel_rolle", loc=(0.0, -0.14, -0.005), rot=(0, 0, 0),
            s=1.15, voll=False)
    fs = familie(c, wer=("Oma", "Mama", "Papa"), look=V((DACKEL[0][0], DACKEL[0][1], 0.3)), pakete=False)
    for f in fs.values():
        f.arm(c.t0, "beide", "stehen", 0.01)
    (x, y), _r = DACKEL
    c.pov.shake = 0.2
    c.pov.at(c.t0, (x + 0.1, y - 1.0, 0.4), (x, y, 0.36), 0.01, lens=25)
    c.pov.at(c.t0 + 0.05, (x + 0.08, y - 0.85, 0.4), None, max(0.8, c.t1 - c.t0), lens=26)


@shot("17a_schlaeft", "bescherung", lambda T: T.S("p17"), fx=["schnarch"])
def s17a(c):
    """„Und du schläfst schon. Im Nackenkissen.“ – auf dem Sofa: du schläfst im Sitzen, Kopf im Nackenkissen, Mund
    offen, die Mütze verrutscht; neben dir schnarcht Opa."""
    raum(c)
    g = figur(c, "Gamer_s", G_SOFA, 0.0, look=None, augen="zu", mund="schock")
    muetze(c, "Gamer_s")
    kissen(c, "Gamer_s")
    g.blink_off = True
    g.idle = 0.15
    g.arm(c.t0, "beide", "bauch", 0.01)
    g.bend(c.t0, (-6.0, 0.0, 18.0), 0.01)
    augen_zu(g, c.t0 - 1.0, c.t1 + 1.0)
    schnarcht(g, c.t0, c.t1 + 0.6, periode=1.5)
    o = figur(c, "Opa_s", OPA_SOFA, 0.0, look=None, augen="zu", mund="schock")
    o.blink_off = True
    o.arm(c.t0, "beide", "bauch", 0.01)
    o.bend(c.t0, (-12.0, 0.0), 0.01)
    augen_zu(o, c.t0 - 1.0, c.t1 + 1.0)
    schnarcht(o, c.t0 + 0.7, c.t1 + 0.6, periode=1.3)
    k = kopf("Gamer_s", G_SOFA, 0.0)
    c.pov.shake = 0.2
    c.pov.at(c.t0, k + V((0.45, -1.6, -0.05)), k + V((0.45, 0.0, -0.25)), 0.01, lens=23)
    c.pov.at(c.t0 + 0.05, k + V((0.38, -1.4, -0.05)), None, max(0.8, c.t1 - c.t0), lens=24)


@shot("17b_refrain", "bescherung", lambda T: T.W("p17", 6))
def s17b(c):
    """„Du bist so fucking high.“ – ganz nah: dein schlafendes Gesicht im Kissen; auf „high“ reißt du die Augen auf."""
    raum(c)
    g = figur(c, "Gamer_s", G_SOFA, 0.0, look=None, augen="zu", mund="schock")
    muetze(c, "Gamer_s")
    kissen(c, "Gamer_s")
    g.idle = 0.15
    g.arm(c.t0, "beide", "bauch", 0.01)
    g.bend(c.t0, (-6.0, 0.0, 18.0), 0.01)
    t_h = c.W("p17", 10)
    g.blink_off = True
    augen_zu(g, c.t0 - 1.0, t_h - 0.06)
    g.bend(t_h - 0.05, (0.0, 0.0, 0.0), 0.12)
    g.look(t_h - 0.05, "cam", 0.12)
    refrain_schlag(c, g, t_h)
    k = kopf("Gamer_s", G_SOFA, 0.0)
    c.pov.shake = 0.35
    c.pov.at(c.t0, k + V((0.05, -0.85, -0.02)), k + V((0.04, 0.0, -0.08)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, k + V((0.04, -0.68, -0.02)), None, max(0.5, t_h - c.t0), lens=30)


# ================================================================== Aufruf
O_CTA = (-1.95, 4.35)
ROT_CTA = heading(O_CTA, (-1.6, 2.4))


def oma_cta(c):
    o = figur(c, "Oma", O_CTA, ROT_CTA, look="cam", augen="wach")
    o.idle = 0.4
    o.arm(c.t0, "l", "stehen", 0.01)
    o.arm(c.t0, "r", "kalender", 0.01)
    c.halte("Oma", "r", "kanister", name="kan_bauch", welt=welt(KAN_MITTE))
    return o


@shot("18a_oma", "bescherung", lambda T: T.S("o01"))
def s18a(c):
    """Oma: „Und du? Was war dein schlimmstes Geschenk in letzter Minute?“ – nah: Oma mit dem Kanister vor dem Bauch,
    fragt neugierig in die Kamera."""
    raum(c)
    o = oma_cta(c)
    o.brow(c.t0 + 0.2, "skeptisch", 0.2)
    k = kopf("Oma", O_CTA, ROT_CTA)
    c.pov.shake = 0.3
    c.pov.at(c.t0, k + vorn(ROT_CTA) * 1.2 + V((0.05, 0.0, -0.12)), k + V((0.0, 0.0, -0.3)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, k + vorn(ROT_CTA) * 1.08 + V((0.04, 0.0, -0.11)), None, max(0.8, c.t1 - c.t0), lens=26)


@shot("18b_folgen", "bescherung", lambda T: T.W("o01", 10))
def s18b(c):
    """„Und folg ihm, sonst kriegst du nächstes Jahr wieder Scheibenwischwasser.“ – Oma zeigt zur Seite (zum
    Folgen-Knopf), bei „Scheibenwischwasser“ hebt sie drohend den Kanister und grinst böse."""
    raum(c)
    o = oma_cta(c)
    t_f, t_s = c.W("o01", 11), c.W("o01", 19)
    o.arm(t_f - 0.25, "l", "zeigen_seite", 0.3)
    o.arm(t_s - 0.45, "l", "stehen", 0.35)
    o.arm(t_s - 0.45, "r", "pokal", 0.35)
    c.halte("Oma", "r", "kanister", name="kan_pokal", welt=welt(KAN_GRIFF, t=t_s + 0.1))
    swap(c, "kan_bauch", "kan_pokal", t_s - 0.28)
    o.brow(t_s - 0.35, "boese", 0.2)
    o.eyes(t_s - 0.35, "schmal", 0.2)
    o.mund(t_s + 0.2, "grinsen", 0.2)
    k = kopf("Oma", O_CTA, ROT_CTA)
    c.pov.shake = 0.3
    c.pov.at(c.t0, k + vorn(ROT_CTA) * 1.25 + V((0.0, 0.0, -0.16)), k + V((0.0, 0.0, -0.34)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, k + vorn(ROT_CTA) * 1.15 + V((0.0, 0.0, -0.15)), None, max(0.5, t_s - 0.55 - c.t0),
             lens=26)
    c.pov.at(t_s - 0.5, k + vorn(ROT_CTA) * 1.0 + V((0.0, 0.0, -0.12)), k + V((0.0, 0.0, -0.28)), 0.45, lens=27)
