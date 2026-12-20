"""Einstellungen für SO HIGH · „In dieser Stadt schläft keiner“ (schnelle Schnitte, etwa ein Bild je Satz).

Format „In dieser Stadt …“ (Trend): eine ganze Stadt darf nicht schlafen, solange du online bist. Jede Figur hat
Augenringe. Montage der übermüdeten Stadt, dann will die Stadt dich offline zwingen (Stecker, Internet aus, Schlaflied),
du hast immer eine Antwort. Um fünf gehst du offline, die Stadt schläft Licht für Licht ein, nur du liegst wach.
- Erstes Bild = stärkstes Bild: die ganze Stadt steht nachts im Schlafanzug-Look vor deinem Fenster und starrt dich an
  (Ich-Sicht aus deinem Fenster), hinten jedes Fenster erleuchtet.
- Sets: Straße bei Nacht (alle Fenster einzeln abschaltbar: fl_*, dein Fenster fl_du lila), dein Zimmer nachts
  (Monitore abschaltbar: moni_aus_k), Kiosk, Bus, Praxis, Omas Wohnzimmer (Strickzeug, Schalberg, Dackel mit Ringen).
- Keine Marken, keine Flaschen. Oma (Aufruf) bewegt die Lippen: `lippen()`.
Augenhöhe (geschätzt wie in den Folgen davor): stehend du 1,67, Oma 1,60, Kassierer 1,71, Kontrolleur 1,72,
Tierarzt 1,76, Bürgermeister 1,77, Gabi 1,64, Bernd 1,74, Mutter 1,64, Kinder 1,27; sitzend du 1,29, Oma 1,24.
"""
import json
import math
import os

import numpy as np
from mathutils import Vector

import anim as AN
import set_eltern as EL
import set_kiosk as K
import set_praxis as PX
import set_strasse as ST
import set_zimmer as Z

SHOTS = []
V = Vector
HERE = os.path.dirname(os.path.abspath(__file__))
_TL = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
SPRECHER = {"oma": ("Oma_s",)}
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


KZ = {"Gamer": 1.67, "Gamer_s": 1.29, "Oma": 1.60, "Oma_s": 1.24, "Kassierer": 1.71, "Kontrolleur": 1.72,
      "Tierarzt": 1.76, "Buerger": 1.77, "Gabi": 1.64, "Bernd": 1.74, "Mutter": 1.64, "Kind1": 1.27, "Kind2": 1.27,
      "Kind3": 1.27}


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


def flach(c):
    c.pov.shake = 0.25


def brabbeln(f, t0, t1, silbe=0.19, seed=1):
    """Mund auf und zu wie beim Reden (ohne eigene Tonspur: der Erzähler spricht drüber)."""
    n = int((t1 - t0) * AN.FPS) + 2
    t = np.arange(n) / AN.FPS
    rng = np.random.default_rng(seed)
    phase = rng.uniform(0, 3)
    e = 0.25 + 0.75 * np.abs(np.sin(np.pi * t / silbe + phase)) * (0.6 + 0.4 * np.abs(np.sin(t * 1.7 + phase)))
    f.say(t0, e)


def singt(f, t0, t1, silbe=0.42, seed=1):
    """Langsames Schlaflied: Mund weit auf, lange Silben."""
    n = int((t1 - t0) * AN.FPS) + 2
    t = np.arange(n) / AN.FPS
    ph = np.random.default_rng(seed).uniform(0, 1)
    f.say(t0, 0.45 + 0.55 * np.abs(np.sin(np.pi * (t / silbe + ph))))


def schnarcht(f, t0, t1, periode=1.6):
    """Mund geht beim Schnarchen langsam auf und zu."""
    n = int((t1 - t0) * AN.FPS) + 2
    t = np.arange(n) / AN.FPS
    f.say(t0, 0.25 + 0.75 * (0.5 + 0.5 * np.sin(2 * np.pi * t / periode)) ** 2)


# ================================================================== Straße bei Nacht
FL_DU = V((-2.4, -0.06, 1.75))           # dein Fenster (Erdgeschoss links, lila Licht)
FENSTER = [f"fl_{k:02d}" for k in range(1, 45)]
MENGE = {"Buerger": (-2.25, -2.75), "Oma": (-3.15, -3.0), "Kassierer": (-1.3, -3.15), "Kontrolleur": (-4.0, -3.55),
         "Tierarzt": (-0.55, -3.6), "Gabi": (-2.7, -3.9), "Bernd": (-1.7, -4.2), "Mutter": (-4.55, -4.3),
         "Kind1": (-3.55, -2.45), "Kind2": (-1.05, -2.5), "Kind3": (-0.3, -2.85)}
AUGEN_MENGE = {"Buerger": "halb", "Oma": "halb", "Kassierer": "leer", "Kontrolleur": "schmal", "Tierarzt": "halb",
               "Gabi": "halb", "Bernd": "leer", "Mutter": "halb", "Kind1": "halb", "Kind2": "leer", "Kind3": "halb"}


def menge(c, look=None, ohne=(), augen=None, braue=None):
    """Die ganze Stadt steht vor deinem Haus (Blick zu deinem Fenster bzw. look)."""
    out = {}
    for nm, pos in MENGE.items():
        if nm in ohne:
            continue
        lk = FL_DU + V((0.0, 0.0, 0.1)) if look is None else (look.get(nm, "cam") if isinstance(look, dict) else look)
        f = figur(c, nm, pos, heading(pos, (FL_DU.x, FL_DU.y)), look=lk,
                  augen=(augen or AUGEN_MENGE[nm]), braue=braue)
        f.schwank = 0.5 + 0.1 * (len(nm) % 4)
        f.idle = 0.3
        out[nm] = f
    bm = out.get("Buerger")
    if bm is not None:
        bm.arm(c.t0, "beide", "bauch", 0.01)
    return out


def licht_aus(c, name, t):
    """Fenster geht schlagartig aus (beweglicher Leuchtkasten wird winzig, dahinter das dunkle Glas)."""
    c.skal(name, [(c.t0 - 1.0, 1.0), (t - 0.002, 1.0), (t, 0.001)], ease="linear")


def alle_aus(c):
    for nm in FENSTER + ["fl_du"]:
        c.skal(nm, [(c.t0 - 1.0, 0.001)], ease="linear")


# ------------------------------------------------------------------ Hook
@shot("01a_menge", "stadt", lambda T: 0.0, hq=True)
def s01a(c):
    """Erstes Bild, Ich-Sicht aus deinem Fenster: die ganze Stadt steht nachts vor deinem Haus und starrt dich an
    (Augenringe, Bürgermeister im Bademantel mit Amtskette), dahinter jedes Fenster erleuchtet. Langsame Fahrt ran."""
    menge(c, look="cam")
    c.pov.shake = 0.3
    c.pov.at(c.t0, (-2.3, -0.45, 2.05), (-2.3, -5.6, 1.25), 0.01, lens=19)
    c.pov.at(c.t0 + 0.05, (-2.3, -0.85, 1.98), (-2.3, -5.6, 1.28), max(0.8, c.t1 - c.t0), lens=20)


@shot("01b_fenster", "stadt", lambda T: T.W("p01", 6))
def s01b(c):
    """„… solange noch einer online ist.“ – Gegenschuss hinter der Menge: dein lila Fenster leuchtet, Fahrt drauf zu."""
    menge(c)
    c.pov.shake = 0.3
    c.pov.at(c.t0, (-1.85, -6.8, 2.75), FL_DU + V((0.0, 0.0, 0.05)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, (-2.05, -5.3, 2.6), FL_DU + V((0.0, 0.0, 0.1)), max(0.8, c.t1 - c.t0), lens=30)


# ================================================================== dein Zimmer nachts
G_SITZ = (Z.SITZ[0], Z.SITZ[1])
K_G = kopf("Gamer_s", G_SITZ, 180.0)    # deine Augen am Schreibtisch
MONI_MITTE = V((0.0, 1.80, 1.13))
BETT = (-1.5, 0.12, 0.64)                # Wurzel des liegenden Gamers (Füße), Kopf nach −Y auf dem Kissen
KOPF_BETT = V((BETT[0], BETT[1] - 1.65, BETT[2] + 0.02))
OMA_Z = (0.78, 0.86)                     # Oma steht rechts neben dir am Schreibtisch
OMA_Z_ROT = -12.0                        # fast frontal: die hochgereckte Faust mit Stecker steht neben dem Kopf
HANDY_ZEIG = dict(rot=(83.6, -19.0, -33.5), loc=(-0.012, -0.039, -0.037))   # Pose „hinhalten“: Bildschirm zur Kamera
POWER_ZEIG = dict(rot=(65.9, -33.5, 14.9), loc=(0.026, -0.039, -0.02))      # Pose „kalender“ links: LEDs zur Kamera
CAM_VORN = V((0.0, 1.72, 1.3))           # Kamera vorn zwischen den Monitoren (vor der Monitorebene y = 1,78)


def zimmer(c, monitore="an", t_aus=None):
    """Monitore an, aus (schwarze Abdeckung) oder gehen bei t_aus aus."""
    for k in range(2):
        if monitore == "aus":
            c.skal(f"moni_aus_{k}", [(c.t0 - 1.0, 1.0)], ease="linear")
        elif t_aus is not None:
            c.skal(f"moni_aus_{k}", [(c.t0 - 1.0, 0.001), (t_aus - 0.002, 0.001), (t_aus, 1.0)], ease="linear")


def gamer_sitz(c, look=MONI_MITTE, schwank=0.8, augen="halb", arme="tisch"):
    g = figur(c, "Gamer_s", G_SITZ, 180.0, look=look, augen=augen)
    g.schwank = schwank
    g.arm(c.t0, "beide", arme, 0.01)
    return g


@shot("02a_online", "zimmernacht", lambda T: T.S("p02"))
def s02a(c):
    """„Und du bist immer online.“ – vom Monitor aus: du am Rechner, Headset, rote Augen, Gesicht im Bildschirmlicht."""
    zimmer(c)
    gamer_sitz(c, look=MONI_MITTE + V((0.1, 0, 0.05)), schwank=1.0, augen="halb")
    c.pov.shake = 0.35
    c.pov.at(c.t0, K_G + V((0.32, 0.72, 0.1)), K_G + V((0.0, 0.0, -0.12)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, K_G + V((0.26, 0.62, 0.08)), None, max(0.8, c.t1 - c.t0), lens=25)


@shot("02b_refrain", "zimmernacht", lambda T: T.W("p02", 5))
def s02b(c):
    """„Du bist so fucking high.“ – nah: du schaust in die Kamera; auf „high“ reißt du die Augen auf."""
    zimmer(c)
    g = gamer_sitz(c, look="cam", schwank=1.3, augen="leer")
    refrain_schlag(c, g, c.W("p02", 9))
    c.pov.shake = 0.45
    c.pov.at(c.t0, K_G + V((-0.1, 0.62, 0.02)), K_G + V((0.0, 0.0, -0.06)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, K_G + V((-0.08, 0.5, 0.02)), None, max(0.5, c.W("p02", 9) - c.t0), lens=30)


# ================================================================== Montage: die übermüdete Stadt
KASS = K.KASSIERER
KASSE = V((K.THEKE[0] + 0.75, K.THEKE[1] + 0.05, 1.25))     # Kasse auf der Theke (Oberkante)


def kiosk(c):
    c.schieb("k_draussen", [(c.t0 - 1.0, WEG)])     # draußen ist Nacht (Hintergrund)


@shot("03_kiosk", "kiosknacht", lambda T: T.S("p03"))
def s03(c):
    """„Der Kioskmann schnarcht im Stehen.“ – er steht hinter der Theke, Augen zu, Mund offen, Kopf nickt weg."""
    kiosk(c)
    k = figur(c, "Kassierer", KASS, 0.0, look=None, augen="zu")
    k.blink_off = True
    k.schwank = 1.6
    k.idle = 0.2
    k.arm(c.t0, "beide", "stehen", 0.01)
    k.bend(c.t0, (3.0, 0.0), 0.01)
    k.look(c.t0, kopf("Kassierer", KASS) + V((0.0, -0.6, -0.28)), 0.01)
    schnarcht(k, c.t0, c.t1 + 0.5)
    t_n = c.t0 + 0.9 * (c.t1 - c.t0)
    k.bend(t_n - 0.7, (16.0, 0.0), 0.7)      # nickt weg …
    k.bend(t_n, (1.0, 0.0), 0.12)            # … und schreckt hoch
    c.pov.shake = 0.3
    kk = kopf("Kassierer", KASS)
    c.pov.at(c.t0, kk + V((-0.22, -1.35, -0.1)), kk + V((0.0, 0.0, -0.2)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, kk + V((-0.18, -1.2, -0.08)), None, max(0.8, c.t1 - c.t0), lens=31)


K_GANG = (-0.6, 0.0)                      # Kontrolleur im Gang (Blick −X, zur Kamera)
KARTE_HOCH = dict(rot=(180, 0, 0), loc=(0.0, 0.025, -0.08))   # vor den Fingern, Bild vom Halter weg (zur Kamera)


def bus(c):
    c.schieb("bus_draussen", [(c.t0 - 1.0, WEG)])   # draußen nur Nacht
    c.schieb("bus_aussen", [(c.t0 - 1.0, WEG)])
    c.pov.shake = max(c.pov.shake, 0.4)


def kontrollen(c, k, zeiten):
    """Er hält den Fahrschein hoch und beugt sich zum Prüfen ran (je Zeitpunkt einmal)."""
    for t in zeiten:
        k.bend(t - 0.12, (16.0, 0.0), 0.12)
        k.eyes(t - 0.12, "schmal", 0.08)
        k.bend(t + 0.18, (2.0, 0.0), 0.16)
        k.eyes(t + 0.2, "halb", 0.1)


def kontrolle_zeiten(c):
    return [c.W("p04", 2) + 0.15, c.WE("p04", 5) + 0.05, c.W("p04", 6) + 0.45]


@shot("04_ticket", "busnacht", lambda T: T.S("p04"), fx=["piep3"])
def s04(c):
    """„Der Kontrolleur kontrolliert sein eigenes Ticket. Dreimal.“ – im leeren Nachtbus hält er seinen eigenen
    Fahrschein hoch, beugt sich ran, prüft … und prüft nochmal (Piep, Piep, Piep)."""
    bus(c)
    k = figur(c, "Kontrolleur", K_GANG, -90.0, look=None, augen="halb", braue="skeptisch")
    k.idle = 0.3
    k.arm(c.t0, "r", "stehen", 0.01)
    k.arm(c.t0, "l", "hochhalten", 0.01)
    c.halte("Kontrolleur", "l", "zettel", tex="fahrschein_oma.png", groesse=(0.09, 0.12), **KARTE_HOCH)
    c.halte("Kontrolleur", "torso", "zettel", tex="dienstausweis.png", groesse=(0.085, 0.056),
            loc=(0.07, -0.135, 0.17), rot=(0, 0, 0))
    kk = kopf("Kontrolleur", K_GANG, -90.0)
    k.look(c.t0, V((-1.05, -0.12, 1.66)), 0.01)            # Blick auf den Fahrschein in seiner linken Hand
    kontrollen(c, k, kontrolle_zeiten(c))
    for t in kontrolle_zeiten(c):
        c.pov.stoss(t + 0.02, 0.008, 0.3)
    c.pov.at(c.t0, kk + V((-1.25, -0.75, -0.04)), kk + V((-0.22, -0.06, -0.12)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, kk + V((-1.1, -0.66, -0.04)), None, max(0.8, c.t1 - c.t0), lens=29)


T_POS = (PX.TISCH[0] - 0.05, PX.TISCH[1] + 0.58)   # Tierarzt hinter dem Behandlungstisch (Blick −Y)
TEDDY_BRUST = V((PX.TISCH[0] - 0.15, PX.TISCH[1] - 0.12, PX.TISCH_Z + 0.2))


@shot("05_teddy", "praxisnacht", lambda T: T.S("p05"))
def s05(c):
    """„Der Tierarzt hört ein Kuscheltier ab.“ – er beugt sich mit dem Stethoskop über einen Teddy auf dem
    Behandlungstisch, ernst, Augen halb zu, nickt."""
    t = figur(c, "Tierarzt", T_POS, 0.0, look=TEDDY_BRUST, augen="halb", braue="sorge")
    t.idle = 0.25
    t.schwank = 0.4
    t.bend(c.t0, (24.0, 0.0), 0.01)
    t.arm(c.t0, "r", "geben", 0.01)
    t.arm(c.t0, "l", "stehen", 0.01)
    c.halte("Tierarzt", "r", "bruststueck", loc=(0.044, -0.023, -0.03), rot=(-8.6, 65.8, -111.8))
    t.eyes(c.t0 + 0.8, "schmal", 0.15)       # lauscht konzentriert
    t.bend(c.t0 + 1.1, (27.0, 0.0), 0.25)    # nickt ernst
    t.bend(c.t0 + 1.4, (24.0, 0.0), 0.25)
    c.dreh("teddy", 2, [(c.t0 - 1.0, -28.0)])   # Teddy dreht die Brust zur Hand mit dem Stethoskop
    c.pov.shake = 0.25
    c.pov.at(c.t0, V((19.72, -0.5, 1.28)), V((20.1, 0.55, 1.34)), 0.01, lens=27)
    c.pov.at(c.t0 + 0.05, V((19.76, -0.38, 1.28)), None, max(0.8, c.t1 - c.t0), lens=28)


OMA_S = EL.OMA_STRICK                    # Oma auf dem Sofa (Blick −Y)
K_OMA = kopf("Oma_s", OMA_S, 0.0)
STRICK = dict(loc=(0.037, -0.035, -0.093), rot=(110.0, 41.1, -10.7), streifen=5, breite=0.11, hoehe=0.045)


def wohnzimmer(c, dackel=None):
    """Omas Wohnzimmer um vier Uhr nachts: Kerzen flackern, Dackel ((x, y), rot) oder am gebauten Platz."""
    for k in range(4):
        c.wackel(f"adventskranz_flamme_{k}", 1, c.t0, c.t1 + 1.0, 7.0, 3.1 + k)
    if dackel is not None:
        (x, y), rot = dackel
        c.schieb("dackel", [(c.t0 - 1.0, (x, y, 0.0))])
        c.dreh("dackel", 2, [(c.t0 - 1.0, rot)])


def oma_sofa(c, augen="halb", strickt=True, look="cam"):
    o = figur(c, "Oma_s", OMA_S, 0.0, look=look, augen=augen)
    o.idle = 0.25
    o.arm(c.t0, "beide", "kalender", 0.01)
    c.halte("Oma_s", "r", "strickzeug", **STRICK)
    if strickt:
        c.wackel("handstrick_Oma_s_r", 0, c.t0, c.t1 + 0.5, 9.0, 4.5)
        c.wackel("handstrick_Oma_s_r", 2, c.t0, c.t1 + 0.5, 6.0, 3.1)
    return o


DACKEL_POS = ((0.45, 4.2), 0.0)          # vor dem Couchtisch, Blick zur Kamera (−Y)


@shot("06_oma", "omanacht", lambda T: T.S("p06"))
def s06(c):
    """„Oma strickt um vier Uhr morgens den vierzigsten Schal.“ – Oma auf dem Sofa, strickt wie eine Maschine,
    neben ihr ein Berg fertiger Schals, Wollkorb, Augenringe."""
    wohnzimmer(c, dackel=DACKEL_POS)
    o = oma_sofa(c, augen="leer", look=K_OMA + V((0.0, -0.5, -0.45)))
    o.schwank = 0.4
    c.pov.shake = 0.3
    c.pov.at(c.t0, K_OMA + V((-0.35, -1.45, -0.12)), K_OMA + V((-0.25, 0.0, -0.32)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, K_OMA + V((-0.3, -1.25, -0.1)), None, max(0.8, c.t1 - c.t0), lens=27)


@shot("07_dackel", "omanacht", lambda T: T.S("p07"))
def s07(c):
    """„Sogar der Dackel hat Augenringe.“ – ganz nah: der Dackel schaut in die Kamera, dicke Augenringe, Lider halb
    zu, der Kopf sackt langsam weg. Hinten strickt Oma weiter."""
    wohnzimmer(c, dackel=DACKEL_POS)
    oma_sofa(c, augen="leer", look=K_OMA + V((0.0, -0.5, -0.45)))
    c.dreh("dackel_kopf", 0, [(c.t0, 0.0), (c.t0 + 0.9 * (c.t1 - c.t0), 16.0)])
    (x, y), _r = DACKEL_POS
    kd = V((x, y - 0.32, 0.31))
    c.pov.shake = 0.2
    c.pov.at(c.t0, kd + V((0.06, -0.62, 0.08)), kd + V((0.0, 0.0, 0.02)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, kd + V((0.05, -0.52, 0.07)), None, max(0.8, c.t1 - c.t0), lens=31)


B_PULT = (ST.PULT[0], ST.PULT[1] + 0.5)  # Bürgermeister hinter dem Rednerpult (Blick −Y)
ZUHOERER = {"Gabi": (-9.15, -3.15), "Bernd": (-7.15, -3.35), "Kind1": (-8.85, -2.75)}


def buergermeister(c, augen="halb", arme="schieben"):
    b = figur(c, "Buerger", B_PULT, 0.0, look="cam", augen=augen, braue="boese")
    b.idle = 0.35
    b.schwank = 0.5
    b.arm(c.t0, "beide", arme, 0.01)
    return b


@shot("08_rede", "stadt", lambda T: T.S("p08"))
def s08(c):
    """„Und der Bürgermeister hält seine Rede im Bademantel.“ – am Rednerpult mit Stadtwappen: Bademantel,
    Amtskette, Augenringe; er redet energisch ins Mikro, vorn schlafen die Zuhörer fast im Stehen."""
    b = buergermeister(c)
    brabbeln(b, c.t0, c.t1 + 0.3, seed=4)
    t_g = c.t0 + 0.45 * (c.t1 - c.t0)
    b.arm(t_g, "r", "faust", 0.25)            # Faust hoch: „Meine Damen und Herren!“
    b.arm(t_g + 0.7, "r", "schieben", 0.3)
    c.pov.shake = 0.3
    kb = kopf("Buerger", B_PULT)
    c.pov.at(c.t0, kb + V((0.6, -2.7, -0.08)), kb + V((0.0, 0.0, -0.42)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, kb + V((0.52, -2.35, -0.08)), None, max(0.8, c.t1 - c.t0), lens=31)


@shot("09_beschluss", "stadt", lambda T: T.S("p09"))
def s09(c):
    """„Die ganze Stadt beschließt: Du musst offline.“ – wieder Ich-Sicht aus deinem Fenster, näher: alle
    schauen böse hoch, auf „Du“ zeigt der Bürgermeister auf dich, Oma droht mit der Faust."""
    fs = menge(c, look="cam", braue="boese")
    t_du = c.W("p09", 4)
    fs["Buerger"].arm(t_du - 0.2, "r", "zeigen", 0.25)
    fs["Oma"].arm(t_du - 0.1, "l", "faust", 0.25)
    for nm in ("Kassierer", "Tierarzt", "Bernd"):
        fs[nm].eyes(t_du - 0.1, "schmal", 0.15)
    c.pov.shake = 0.35
    c.pov.stoss(c.W("p09", 6), 0.012, 0.4)
    c.pov.at(c.t0, (-2.25, -0.9, 1.9), (-2.25, -4.2, 1.35), 0.01, lens=23)
    c.pov.at(c.t0 + 0.05, (-2.25, -1.15, 1.88), None, max(0.8, c.t1 - c.t0), lens=24)


# ================================================================== Die Stadt gegen dich
@shot("10a_stecker", "zimmernacht", lambda T: T.S("p10"), fx=["strom_aus"])
def s10a(c):
    """„Oma zieht den Stecker.“ – Oma steht an deinem Schreibtisch und reißt den Stecker raus: beide Monitore
    werden schwarz; sie hält den Stecker triumphierend hoch."""
    t_s = c.W("p10", 3) + 0.05
    zimmer(c, t_aus=t_s)
    g = gamer_sitz(c, look=MONI_MITTE, schwank=0.8, augen="halb")
    g.eyes(t_s + 0.05, "riesig", 0.08)
    g.look(t_s + 0.2, kopf("Oma", OMA_Z), 0.3)
    o = figur(c, "Oma", OMA_Z, OMA_Z_ROT, look=K_G, augen="schmal", braue="boese")
    o.idle = 0.3
    o.arm(c.t0, "r", "stehen", 0.01)
    o.arm(t_s - 0.15, "r", "hinhalten", 0.2)   # reißt den Stecker raus und hält ihn dir triumphierend hin
    o.mund(t_s + 0.1, "grinsen", 0.12)
    o.look(t_s + 0.15, "cam", 0.2)
    c.halte("Oma", "r", "stecker", loc=(-0.021, -0.042, -0.018), rot=(-111.1, -11.2, 157.5))   # „hinhalten“: Stifte nach oben
    c.skal("handstecker_Oma_r", [(c.t0 - 1.0, 0.001), (t_s - 0.12, 0.001), (t_s - 0.1, 1.0)], ease="linear")
    c.pov.shake = 0.35
    c.pov.stoss(t_s, 0.014, 0.4)
    c.pov.at(c.t0, (0.3, -0.25, 1.62), (0.6, 0.95, 1.42), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, (0.32, -0.15, 1.6), None, max(0.8, c.t1 - c.t0), lens=25)


def handy_hoch(c, g, bild, t=None, power=True):
    """Du hältst das Handy nach vorn (Bildschirm zur Kamera), links die Powerbank."""
    g.arm(c.t0 if t is None else t, "r", "hinhalten", 0.01 if t is None else 0.25)
    c.halte("Gamer_s", "r", "handy", bild=bild, **HANDY_ZEIG)
    if power:
        g.arm(c.t0 if t is None else t, "l", "kalender", 0.01 if t is None else 0.25)
        c.halte("Gamer_s", "l", "powerbank", **POWER_ZEIG)


@shot("10b_powerbank", "zimmernacht", lambda T: T.W("p10", 4))
def s10b(c):
    """„Du hast eine Powerbank.“ – nah: du grinst und hältst das Handy hoch (Spiel läuft weiter, POWERBANK),
    in der anderen Hand die Powerbank."""
    zimmer(c, monitore="aus")
    g = gamer_sitz(c, look="cam", schwank=1.0, augen="halb")
    g.mund(c.t0, "grinsen", 0.01)
    handy_hoch(c, g, "handy_powerbank.png")
    c.pov.shake = 0.35
    c.pov.at(c.t0, CAM_VORN, K_G + V((0.16, 0.05, -0.2)), 0.01, lens=18)
    c.pov.at(c.t0 + 0.05, CAM_VORN + V((0.0, -0.04, 0.0)), None, max(0.8, c.t1 - c.t0), lens=19)


@shot("11a_knopf", "stadt", lambda T: T.S("p11"), fx=["internet_aus"])
def s11a(c):
    """„Der Bürgermeister schaltet das Internet ab.“ – nah am Pult: er holt aus und haut auf den roten Knopf
    (INTERNET: AUS)."""
    b = buergermeister(c, augen="schmal")
    t_k = c.W("p11", 4)
    b.arm(c.t0, "l", "hand_hoch", 0.01)
    b.arm(t_k - 0.12, "l", "klingeln", 0.12)
    b.bend(t_k - 0.12, (12.0, 0.0), 0.12)
    b.mund(t_k, "grinsen", 0.1)
    b.look(c.t0, "cam", 0.01)
    c.pov.shake = 0.35
    c.pov.stoss(t_k, 0.02, 0.45)
    kn = V(ST.KNOPF)
    c.pov.at(c.t0, kn + V((0.55, -1.55, 0.45)), kn + V((-0.2, 0.2, 0.32)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, kn + V((0.5, -1.4, 0.42)), None, max(0.8, c.t1 - c.t0), lens=25)


@shot("11b_hotspot", "zimmernacht", lambda T: T.W("p11", 6), fx=["hotspot"])
def s11b(c):
    """„Du machst einen Hotspot.“ – du hältst grinsend das Handy hoch: HOTSPOT AN."""
    zimmer(c, monitore="aus")
    g = gamer_sitz(c, look="cam", schwank=0.9, augen="halb")
    g.mund(c.t0, "grinsen", 0.01)
    g.brow(c.t0, "skeptisch", 0.01)
    handy_hoch(c, g, "handy_hotspot.png")
    c.pov.shake = 0.35
    c.pov.at(c.t0, CAM_VORN + V((-0.06, 0.0, -0.02)), K_G + V((0.2, 0.12, -0.15)), 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, CAM_VORN + V((-0.06, -0.05, -0.02)), None, max(0.8, c.t1 - c.t0), lens=21)


@shot("11c_refrain", "zimmernacht", lambda T: T.W("p11", 10))
def s11c(c):
    """„Du bist so fucking high.“ – nah, das Handy noch in der Hand; auf „high“ Augen auf."""
    zimmer(c, monitore="aus")
    g = gamer_sitz(c, look="cam", schwank=1.4, augen="leer")
    handy_hoch(c, g, "handy_hotspot.png", power=False)
    refrain_schlag(c, g, c.W("p11", 14))
    c.pov.shake = 0.45
    c.pov.at(c.t0, K_G + V((0.12, 0.6, 0.0)), K_G + V((0.0, 0.0, -0.06)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, K_G + V((0.1, 0.5, 0.0)), None, max(0.5, c.W("p11", 14) - c.t0), lens=30)


SAENGER = {"Gabi": (-3.2, -1.3), "Bernd": (-2.35, -1.6), "Mutter": (-1.5, -1.3), "Kind1": (-2.8, -0.85),
           "Kind3": (-1.9, -0.85)}
KERZE = dict(loc=(0.058, 0.019, -0.075), rot=(110.0, 41.1, -10.7))   # Pose „kalender“: Kerze aufrecht zwischen den Händen


@shot("12a_schlaflied", "stadt", lambda T: T.S("p12"), fx=["chor"])
def s12a(c):
    """„Die Nachbarn singen unter deinem Fenster ein Schlaflied.“ – Ich-Sicht von oben aus deinem Fenster: die
    Nachbarn stehen mit Kerzen unten und singen hoch zu dir."""
    for k, (nm, pos) in enumerate(SAENGER.items()):
        f = figur(c, nm, pos, heading(pos, (FL_DU.x, FL_DU.y)), look="cam", augen="halb")
        f.schwank = 0.5
        f.idle = 0.25
        f.arm(c.t0, "beide", "kalender", 0.01)
        c.halte(nm, "r", "kerze", **KERZE)
        c.wackel(f"handkerze_{nm}_r", 1, c.t0, c.t1 + 1.0, 4.0, 2.7 + 0.4 * k)
        singt(f, c.t0 + 0.1, c.t1 + 0.5, silbe=0.42, seed=k + 3)
    c.pov.shake = 0.25
    c.pov.at(c.t0, (-2.4, -0.25, 2.25), (-2.4, -1.55, 1.05), 0.01, lens=21)
    c.pov.at(c.t0 + 0.05, (-2.4, -0.3, 2.2), None, max(0.8, c.t1 - c.t0), lens=22)


@shot("12b_lauter", "zimmernacht", lambda T: T.W("p12", 8), fx=["lauter"])
def s12b(c):
    """„Du drehst lauter.“ – du drückst grinsend das Headset an die Ohren, Augen zu, wippst mit."""
    zimmer(c, monitore="aus")
    g = gamer_sitz(c, look="cam", schwank=0.6, augen="zu", arme="headset")
    g.blink_off = True
    g.mund(c.t0, "grinsen", 0.01)
    for k in range(4):
        t = c.t0 + 0.15 + 0.32 * k
        g.bend(t, (8.0, 0.0), 0.14)
        g.bend(t + 0.16, (-3.0, 0.0), 0.14)
    c.pov.shake = 0.4
    c.pov.at(c.t0, K_G + V((0.3, 0.75, -0.05)), K_G + V((0.0, 0.0, -0.1)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, K_G + V((0.26, 0.62, -0.05)), None, max(0.8, c.t1 - c.t0), lens=27)


# ================================================================== Fünf Uhr: offline, die Stadt schläft ein
@shot("13_offline", "zimmernacht", lambda T: T.S("p13"), fx=["handy_aus"])
def s13(c):
    """„Um fünf Uhr morgens gehst du endlich offline.“ – du legst das Handy weg, der Bildschirm geht aus, du
    lehnst dich zurück."""
    zimmer(c, monitore="aus")
    t_o = c.W("p13", 7)
    g = gamer_sitz(c, look="cam", schwank=0.8, augen="halb")
    handy_hoch(c, g, "handy_hotspot.png", power=False)
    c.skal("handhandy_Gamer_s_r_bild", [(c.t0 - 1.0, 1.0), (t_o - 0.002, 1.0), (t_o, 0.001)], ease="linear")
    g.arm(t_o + 0.1, "r", "tisch", 0.45)
    g.bend(t_o + 0.15, (-10.0, 0.0), 0.5)
    g.eyes(t_o + 0.2, "leer", 0.2)
    c.pov.shake = 0.3
    c.pov.at(c.t0, K_G + V((0.32, 0.64, -0.03)), K_G + V((0.0, 0.0, -0.22)), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, K_G + V((0.28, 0.6, -0.03)), None, max(0.8, c.t1 - c.t0), lens=23)


def kaskade(c, t_du, t0, t1, seed=7):
    """Dein Fenster geht bei t_du aus, danach Licht für Licht der Rest (zuerst die nahen Fenster) bis t1."""
    licht_aus(c, "fl_du", t_du)
    rng = np.random.default_rng(seed)
    import bpy
    lage = {nm: V(bpy.data.objects[nm].location) for nm in FENSTER if nm in bpy.data.objects}
    ordnung = sorted(lage, key=lambda nm: (lage[nm] - FL_DU).length + rng.uniform(0, 2.5))
    n = len(ordnung)
    for k, nm in enumerate(ordnung):
        u = (k + 0.5) / n
        licht_aus(c, nm, t0 + (t1 - t0) * u ** 0.85)


def kaskade_zeiten(T):
    return T.W("p14", 3), T.W("p14", 4), T.WE("p14", 11)


@shot("14a_sekunde", "stadt", lambda T: T.S("p14"), fx=["licht_klick"])
def s14a(c):
    """„Und in derselben Sekunde …“ – dein Haus von der Straße: dein lila Fenster geht aus, sofort die daneben."""
    kaskade(c, *kaskade_zeiten(c))
    c.pov.shake = 0.2
    c.pov.at(c.t0, (-0.6, -9.2, 2.2), (-1.6, -0.1, 2.9), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, (-0.7, -8.7, 2.25), None, max(0.8, c.t1 - c.t0), lens=24)


@shot("14b_stadt", "stadt", lambda T: T.W("p14", 4), fx=["licht_klick"])
def s14b(c):
    """„… schläft die ganze Stadt ein. Licht für Licht.“ – weit die Straße entlang: ein Fenster nach dem anderen
    geht aus, bis nur noch die Laternen brennen."""
    kaskade(c, *kaskade_zeiten(c))
    c.pov.shake = 0.15
    c.pov.at(c.t0, (-14.0, -2.0, 2.6), (5.0, -12.2, 3.6), 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, (-13.3, -2.1, 2.7), None, max(0.8, c.t1 - c.t0), lens=20)


@shot("15a_kasse", "kiosknacht", lambda T: T.S("p15"))
def s15a(c):
    """„Der Kioskmann auf der Kasse.“ – er schläft vornübergebeugt, das Gesicht auf der Kasse, schnarcht."""
    kiosk(c)
    pos = (KASSE.x, KASS[1])
    k = figur(c, "Kassierer", pos, 0.0, look=V((pos[0] - 1.2, pos[1], 1.45)), augen="zu", mund="schock")   # Wange auf der Kasse
    k.blink_off = True
    k.idle = 0.15
    k.bend(c.t0, (62.0, 0.0, 0.0), 0.01)
    augen_zu(k, c.t0 - 1.0, c.t1 + 1.0)
    schnarcht(k, c.t0, c.t1 + 0.5, periode=1.3)
    k.arm(c.t0, "beide", "schieben", 0.01)
    c.pov.shake = 0.15
    c.pov.at(c.t0, KASSE + V((-1.3, -0.14, 0.32)), KASSE + V((0.0, 0.02, 0.1)), 0.01, lens=27)
    c.pov.at(c.t0 + 0.05, KASSE + V((-1.2, -0.13, 0.3)), None, max(0.8, c.t1 - c.t0), lens=28)


K_LIEGT = (0.45, 0.0, 0.14)               # Kontrolleur liegt im Gang (Füße), Kopf nach −X


@shot("15b_gang", "busnacht", lambda T: T.W("p15", 5))
def s15b(c):
    """„Der Kontrolleur im Gang.“ – er liegt auf dem Rücken im Gang des Nachtbusses, Fahrschein auf der Brust."""
    bus(c)
    k = c.a["Kontrolleur"]
    k.place(K_LIEGT, 90.0)
    k.kipp(c.t0, (-90.0, 0.0), 0.01)
    k.look(c.t0, None, 0.01)
    k.eyes(c.t0, "zu", 0.01)
    augen_zu(k, c.t0 - 1.0, c.t1 + 1.0)
    k.mund(c.t0, "schock", 0.01)
    k.blink_off = True
    k.idle = 0.15
    k.arm(c.t0, "beide", "bauch", 0.01)
    c.halte("Kontrolleur", "torso", "zettel", tex="fahrschein_oma.png", groesse=(0.09, 0.12),
            loc=(0.0, -0.16, 0.05), rot=(0, 0, 0))
    kh = V((K_LIEGT[0] - 1.62, 0.0, 0.3))
    c.pov.shake = 0.35
    c.pov.at(c.t0, V((K_LIEGT[0] - 0.45, 0.04, 1.4)), kh + V((0.25, 0.0, -0.02)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, V((K_LIEGT[0] - 0.55, 0.04, 1.33)), None, max(0.8, c.t1 - c.t0), lens=25)


def oma_schlaeft(c, o, t=None):
    """Oma sackt zur Seite in den Schalberg (Augen zu, Mund offen)."""
    t = c.t0 if t is None else t
    d = 0.01 if t == c.t0 else 0.5
    o.eyes(t, "zu", d)
    augen_zu(o, t, t + 99.0)
    o.bend(t, (8.0, 0.0, -22.0), d)
    o.look(t, K_OMA + V((-0.6, -0.4, -0.45)), d)
    o.mund(t, "schock", d)
    o.blink_off = True


@shot("15c_wolle", "omanacht", lambda T: T.W("p15", 9))
def s15c(c):
    """„Oma in der Wolle.“ – Oma ist seitlich in ihren Schalberg gekippt, schläft mit offenem Mund, das Strickzeug
    im Schoß; der Dackel schläft davor."""
    wohnzimmer(c, dackel=DACKEL_POS)
    o = oma_sofa(c, augen="zu", strickt=False)
    oma_schlaeft(c, o)
    schnarcht(o, c.t0, c.t1 + 0.5, periode=1.4)
    c.pov.shake = 0.15
    c.pov.at(c.t0, K_OMA + V((0.25, -1.55, -0.05)), K_OMA + V((-0.35, 0.0, -0.4)), 0.01, lens=25)
    c.pov.at(c.t0 + 0.05, K_OMA + V((0.2, -1.4, -0.05)), None, max(0.8, c.t1 - c.t0), lens=26)


def liegt(c, augen="riesig"):
    """Du liegst auf dem Rücken im Bett, Kopf auf dem Kissen, hellwach."""
    g = c.a["Gamer"]
    g.place(BETT, 180.0)
    g.kipp(c.t0, (-90.0, 0.0), 0.01)
    g.look(c.t0, None, 0.01)
    g.eyes(c.t0, augen, 0.01)
    g.idle = 0.2
    return g


@shot("16a_wach", "zimmernacht", lambda T: T.S("p16"))
def s16a(c):
    """„Nur einer liegt noch wach.“ – von oben: du liegst im dunklen Zimmer im Bett, Augen weit offen."""
    zimmer(c, monitore="aus")
    liegt(c, augen="leer")
    c.pov.shake = 0.15
    c.pov.at(c.t0, KOPF_BETT + V((0.05, 0.8, 1.7)), KOPF_BETT + V((0.0, 0.45, 0.0)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, KOPF_BETT + V((0.05, 0.7, 1.5)), None, max(0.8, c.t1 - c.t0), lens=25)


@shot("16b_refrain", "zimmernacht", lambda T: T.W("p16", 5))
def s16b(c):
    """„Du. Du bist so fucking high.“ – ganz nah von oben: dein Gesicht auf dem Kissen; auf „high“ Augen auf."""
    zimmer(c, monitore="aus")
    g = liegt(c, augen="halb")
    refrain_schlag(c, g, c.W("p16", 10))
    c.pov.shake = 0.3
    c.pov.at(c.t0, KOPF_BETT + V((0.0, 0.3, 0.75)), KOPF_BETT + V((0.0, 0.0, 0.08)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, KOPF_BETT + V((0.0, 0.22, 0.6)), None, max(0.5, c.W("p16", 10) - c.t0), lens=30)


# ================================================================== Aufruf
@shot("17a_oma", "omanacht", lambda T: T.S("o01"))
def s17a(c):
    """Oma: „Und du? Wie lange warst du am längsten wach?“ – Oma schreckt im Schalberg hoch, richtet sich auf und
    schaut in die Kamera."""
    wohnzimmer(c, dackel=DACKEL_POS)
    o = oma_sofa(c, augen="zu", strickt=False)
    oma_schlaeft(c, o)
    t_a = c.t0 + 0.05
    o.zwinker = [(z0, t_a + 0.04, kk) for z0, _z1, kk in o.zwinker]   # wacht auf: Augen gehen auf
    o.eyes(t_a, "riesig", 0.08)
    o.bend(t_a, (0.0, 0.0, 0.0), 0.3)
    o.look(t_a, "cam", 0.25)
    o.mund(t_a, "normal", 0.1)
    o.eyes(t_a + 0.5, "wach", 0.2)
    o.brow(t_a + 0.5, "skeptisch", 0.2)
    o.blink_off = False
    c.pov.shake = 0.3
    c.pov.at(c.t0, K_OMA + V((0.12, -1.25, -0.13)), K_OMA + V((0.0, 0.0, -0.34)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, K_OMA + V((0.1, -1.12, -0.12)), None, max(0.8, c.t1 - c.t0), lens=26)


@shot("17b_folgen", "omanacht", lambda T: T.W("o01", 9))
def s17b(c):
    """„Und folg ihm, sonst muss die ganze Stadt wieder wach bleiben.“ – Oma zeigt zur Seite (zum Folgen-Knopf),
    bei „ganze Stadt“ strickt sie mit bösem Grinsen drohend weiter."""
    wohnzimmer(c, dackel=DACKEL_POS)
    o = oma_sofa(c, augen="wach", strickt=False)
    t_f, t_g = c.W("o01", 10), c.W("o01", 15)
    o.arm(c.t0, "l", "stehen", 0.01)
    o.arm(t_f - 0.25, "l", "zeigen_seite", 0.3)
    o.arm(t_g - 0.45, "l", "kalender", 0.35)
    o.brow(t_g - 0.35, "boese", 0.2)
    o.eyes(t_g - 0.35, "schmal", 0.2)
    o.mund(t_g + 0.2, "grinsen", 0.2)
    c.wackel("handstrick_Oma_s_r", 0, t_g - 0.05, c.t1 + 0.3, 12.0, 6.0)   # strickt drohend weiter
    c.wackel("handstrick_Oma_s_r", 2, t_g - 0.05, c.t1 + 0.3, 7.0, 4.3)
    c.pov.shake = 0.3
    c.pov.at(c.t0, K_OMA + V((0.04, -1.15, -0.18)), K_OMA + V((0.0, 0.0, -0.36)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, K_OMA + V((0.035, -1.08, -0.18)), None, max(0.5, t_g - 0.55 - c.t0), lens=26)
    c.pov.at(t_g - 0.5, K_OMA + V((0.04, -1.4, -0.15)), K_OMA + V((0.0, 0.0, -0.34)), 0.45, lens=26)
