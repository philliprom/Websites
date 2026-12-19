"""Einstellungen für SO HIGH · Weihnachts-Special „Heiligabend-Bingo“ (schnelle Schnitte, etwa ein Bild je Satz).

Format: Bingo-Karte mit neun Heiligabend-Klischees (Karte und Stempel kommen im Schnitt dazu). Die Zuschauer spielen mit,
du erlebst jedes Feld, das letzte Feld bist du selbst: Du schläfst ein, mit dem Gesicht im Kartoffelsalat.
- Erstes Bild = stärkstes Bild: du am gedeckten Festtisch, Weihnachtsmütze, rote Augen, alle starren dich an; oben
  groß die Bingo-Karte.
- Omas Wohnzimmer (Grundriss wie Folge 8, abends): Festessen mit Kartoffelsalat und Würstchen, Baum mit Geschenken,
  Sofa mit Couchtisch und Brettspiel, Steckdose an der Nordwand.
- Keine Flaschen, keine Marken (Brettspiel, Controller und Ketchup ohne Logo).
Augenhöhe (geschätzt wie in Folge 8 und S2F4): stehend du 1,67, Oma 1,60, Mama 1,64, Papa 1,73; sitzend du 1,29,
Opa und Bernd 1,37, Gabi 1,28. Die Augen liegen 0,12 m vor der Wurzel. Wer spricht (Oma, Mama, Papa), bewegt die
Lippen: `lippen()`.
"""
import json
import math
import os

from mathutils import Vector

import set_eltern as EL

SHOTS = []
V = Vector
HERE = os.path.dirname(os.path.abspath(__file__))
_TL = json.load(open(os.path.join(HERE, "timeline.json"), encoding="utf-8"))
SPRECHER = {"oma": ("Oma",), "mama": ("Mama",), "papa": ("Papa",)}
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


# ------------------------------------------------------------------ Positionen
EX, EY = EL.ESSTISCH                     # Mitte der Festtafel
TZ = EL.TAFEL_Z
PL = EL.PLATZ
G_SITZ = PL["west"][0]                   # dein Platz am Kopfende (Blick +X)
SITZ = {"Opa_s": "nw", "Bernd_s": "so", "Gabi_s": "no"}   # sw und ost bleiben frei (Mama und Papa stehen)
KZ = {"Gamer": 1.67, "Gamer_s": 1.29, "Oma": 1.60, "Mama": 1.64, "Papa": 1.73, "Opa_s": 1.37, "Bernd_s": 1.37,
      "Gabi_s": 1.28}
SCH = V(EL.SCHUESSEL)                    # große Salatschüssel vor dir
TELLER_W = V((EX + EL.TELLER["west"][0], EY, TZ + 0.015))
STAPEL = TELLER_W + V((0.05, -0.27, 0.0))   # Tellerstapel rechts vor dir (am freien Platz sw)
OMA_TISCH = (G_SITZ[0] + 0.12, G_SITZ[1] + 0.62)   # Oma steht schräg links neben dir (Nordseite, Blick zu dir)
PAPA_BAUM = (-2.2, 5.15)                 # Papa vor dem Baum (Blick −Y)
SOFA_Y = 5.92                            # Wurzel der Sitzenden auf dem Sofa
OPA_SOFA = (1.72, SOFA_Y)
BERND_SOFA = (0.45, SOFA_Y)
G_SOFA = (-0.15, SOFA_Y)
GABI_HOCKER = EL.HOCKER
MAMA_STREIT = (-2.62, 1.92)              # Mama und Papa streiten vor der Tafel (Südseite), Blick zueinander
PAPA_STREIT = (-1.78, 1.92)
G_BAUM = (-1.75, 4.75)                   # du bei der Bescherung (vor dem Baum, Blick −Y)
MAMA_BAUM = (-2.35, 4.6)
MAMA_N, PAPA_N = (-2.22, 4.32), (-1.48, 4.28)   # in den Weitwinkeln stehen Mama und Papa hinter der Tafel
STECKER_DRIN = (EL.STECKDOSE[0], EL.STECKDOSE[1] - 0.032, EL.STECKDOSE[2])
STECKER_RAUS = (EL.STECKDOSE[0] + 0.02, EL.STECKDOSE[1] - 0.2, EL.STECKDOSE[2])
BRETT = V(EL.BRETT)


def kopf(nm, pos=None, rot=None, z=0.0):
    """Augenmitte; ohne pos der Tischplatz (Sitzende) bzw. dein Platz. Mit rot 0,12 m nach vorn (Augen)."""
    if pos is None:
        if nm == "Gamer_s":
            pos, rot = G_SITZ, (PL["west"][1] if rot is None else rot)
        else:
            pos, r0 = PL[SITZ[nm]]
            rot = r0 if rot is None else rot
    p = V((pos[0], pos[1], KZ[nm] + z))
    if rot is not None:
        p = p + vorn(rot) * 0.12
    return p


# ------------------------------------------------------------------ Helfer
def blinken(c, name, t0, t1, takt=0.3):
    """Lichterkette blinkt: Gruppe a und b abwechselnd (Skalierung 1 / 0)."""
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


def aus(c, name):
    c.skal(f"{name}_a", [(c.t0 - 1.0, 0.0)], ease="linear")
    c.skal(f"{name}_b", [(c.t0 - 1.0, 0.0)], ease="linear")


def refrain_schlag(c, g, t_h):
    g.eyes(t_h - 0.05, "riesig", 0.08)
    g.mund(t_h - 0.05, "grinsen", 0.1)
    c.pov.stoss(t_h, 0.012, 0.5)


def flach(c):
    c.pov.shake = 0.25


def raum(c, stecker=True, stapel=False, berg=1.0, teller=True, dackel=None):
    """Grundzustand: Kerzen flackern, Stecker steckt (ab dem Einstecken), Tellerstapel (ab „vier Teller“) statt deines
    Tellers, Spritzer aus, Dackel ((x, y), rot) oder am gebauten Platz."""
    for k in range(4):
        c.wackel(f"adventskranz_flamme_{k}", 1, c.t0, c.t1 + 1.0, 7.0, 3.1 + k)
    c.dreh("elterntuer", 2, [(c.t0, 0.0)])
    c.schieb("stecker", [(c.t0 - 1.0, STECKER_DRIN if stecker else STECKER_RAUS)])
    c.schieb("tellerstapel", [(c.t0 - 1.0, tuple(STAPEL) if stapel else WEG)])
    c.schieb("teller_west", [(c.t0 - 1.0, tuple(TELLER_W) if (teller and not stapel) else WEG)])
    c.skal("teller_west_berg", [(c.t0 - 1.0, berg)])
    c.skal("spritzer", [(c.t0 - 1.0, 0.0)])
    if dackel is not None:
        (x, y), rot = dackel
        c.schieb("dackel", [(c.t0 - 1.0, (x, y, 0.0))])
        c.dreh("dackel", 2, [(c.t0 - 1.0, rot)])
    c.wackel("dackel_schwanz", 2, c.t0, c.t1 + 0.3, 30.0, 5.0)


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


def muetze(c, nm):
    """Weihnachtsmütze auf, Stachelhaare darunter weg."""
    c.skal(f"{nm}_muetze", [(c.t0 - 1.0, 1.0)])
    c.skal(f"{nm}_stacheln", [(c.t0 - 1.0, 0.0)])


def gamer_sitz(c, look="cam", schwank=0.8, augen="halb", arme="tisch"):
    """Du am Kopfende der Tafel (sitzend gebaut)."""
    g = c.a["Gamer_s"]
    pos, rot = PL["west"]
    g.place((pos[0], pos[1], 0.0), rot)
    g.schwank = schwank
    g.look(c.t0, look, 0.01)
    g.eyes(c.t0, augen, 0.01)
    g.arm(c.t0, "beide", arme, 0.01)
    muetze(c, "Gamer_s")
    return g


def gamer(c, pos, rot, look="cam", schwank=1.0, augen="halb"):
    """Du stehend."""
    g = figur(c, "Gamer", pos, rot, look=look, augen=augen)
    g.schwank = schwank
    muetze(c, "Gamer")
    return g


def tafel(c, look=None, ohne=(), augen="wach", mund=None, braue=None):
    """Opa, Bernd und Gabi am Tisch (schauen zu dir, wenn look None); gibt die Figuren zurück."""
    out = {}
    for nm, platz in SITZ.items():
        if nm in ohne:
            continue
        pos, rot = PL[platz]
        lk = look.get(nm) if isinstance(look, dict) else look
        f = figur(c, nm, pos, rot, look=lk if lk is not None else kopf("Gamer_s"), augen=augen, mund=mund, braue=braue)
        f.idle = 0.35
        f.arm(c.t0, "beide", "tisch", 0.01)
        out[nm] = f
    return out


LOEFFEL_ROT, LOEFFEL_LOC = (63.7, -13.9, 14.9), (0.0, -0.02, -0.04)   # aus der gemessenen Handlage: Kelle schräg nach unten
SOCKE_R = dict(loc=(0.007, 0.013, -0.042), rot=(150.3, -66.3, -84.5))    # Socke hängt aus der vorgestreckten Faust
SOCKE_L = dict(loc=(-0.007, 0.012, -0.041), rot=(159.6, 68.2, 94.7))      # (Pose „hinhalten“, gemessen)
SOCKE_OMA = dict(loc=(0.007, 0.013, -0.04), rot=(153.4, -66.3, -88.2))
SOCKE_HOCH = dict(loc=(-0.007, 0.057, -0.033), rot=(176.0, -5.1, -89.6))                 # Pose „pokal“ (Hand hoch neben dem Kopf)


def oma(c, pos=OMA_TISCH, rot=None, look=None, augen="wach", mund=None, braue=None, loeffel=False):
    rot = heading(pos, G_SITZ) if rot is None else rot
    f = figur(c, "Oma", pos, rot, look=look if look is not None else kopf("Gamer_s"), augen=augen, mund=mund,
              braue=braue)
    f.idle = 0.4
    if loeffel:
        f.arm(c.t0, "l", "geben", 0.01)
        c.halte("Oma", "l", "loeffel", loc=LOEFFEL_LOC, rot=LOEFFEL_ROT)
    return f


def papa(c, pos, rot, look="cam", lichter=True, knaeuel=False, augen="wach", braue=None):
    """Papa im roten Pulli, die Lichterkette um den Hals (lichter: blinkt; sonst dunkel)."""
    f = figur(c, "Papa", pos, rot, look=look, augen=augen, braue=braue)
    f.idle = 0.4
    c.halte("Papa", "torso", "umwickelt")
    for nm in ("Papa_lichter", "handumwickelt_Papa"):
        if lichter:
            blinken(c, nm, c.t0, c.t1, 0.28)
        else:
            aus(c, nm)
    if knaeuel:
        f.arm(c.t0, "beide", "kalender", 0.01)
        c.halte("Papa", "r", "knaeuel", loc=(0.0, -0.16, -0.08), s=1.5)
        if lichter:
            blinken(c, "handknaeuel_Papa_r", c.t0, c.t1, 0.28)
        else:
            aus(c, "handknaeuel_Papa_r")
    return f


def mama(c, pos, rot, look="cam", augen="wach", mund=None, braue=None):
    f = figur(c, "Mama", pos, rot, look=look, augen=augen, mund=mund, braue=braue)
    f.idle = 0.4
    return f


def opa_schlaeft(c, t_zu=None, pos=OPA_SOFA):
    """Opa auf dem Sofa: Augen fallen zu, Kopf kippt nach hinten, Mund offen (schnarcht)."""
    f = figur(c, "Opa_s", pos, 0.0, look=None, augen="halb")
    f.blink_off = True
    f.idle = 0.15
    f.arm(c.t0, "beide", "bauch", 0.01)
    oben = kopf("Opa_s", pos, 0.0) + V((0.0, -0.4, 0.55))
    if t_zu is None:
        f.eyes(c.t0, "zu", 0.01)
        f.bend(c.t0, (-14.0, 0.0), 0.01)
        f.look(c.t0, oben, 0.01)
        f.mund(c.t0, "schock", 0.01)
    else:
        f.eyes(t_zu - 0.6, "halb", 0.4)
        f.eyes(t_zu, "zu", 0.35)
        f.bend(t_zu, (-14.0, 0.0), 0.5)
        f.look(t_zu, oben, 0.5)
        f.mund(t_zu + 0.3, "schock", 0.2)
    return f


# ================================================================== Hook: Heiligabend bei Oma
@shot("01a_refrain", "heiligabend", lambda T: 0.0, hq=True)
def s01a(c):
    """Erstes Bild: du am Kopfende der Festtafel, Weihnachtsmütze, rote Augen; Opa, Bernd und Gabi starren dich an,
    Oma steht mit dem Löffel daneben. Vorn der Adventskranz mit vier Flammen. Auf „high“ reißt du die Augen auf."""
    raum(c, stecker=False)
    tafel(c)
    oma(c, augen="wach", loeffel=True)
    g = gamer_sitz(c, look="cam", schwank=1.4, augen="leer")
    refrain_schlag(c, g, c.W("p01", 4))
    c.pov.shake = 0.45
    k = kopf("Gamer_s")
    c.pov.at(c.t0, k + V((1.3, -0.1, 0.14)), k + V((0.0, 0.0, -0.08)), 0.01, lens=23)
    c.pov.at(c.t0 + 0.05, k + V((1.06, -0.08, 0.11)), k + V((0.0, 0.0, -0.06)), max(0.5, c.W("p01", 4) - c.t0), lens=25)


@shot("01b_tag24", "heiligabend", lambda T: T.W("p01", 5))
def s01b(c):
    """„Tag vierundzwanzig ohne Schlaf.“ – nah: rote Augen unter der Mütze, du schwankst (daneben die Uhr 576 STUNDEN)."""
    raum(c, stecker=False)
    tafel(c)
    gamer_sitz(c, look="cam", schwank=1.8, augen="halb")
    c.pov.shake = 0.4
    k = kopf("Gamer_s")
    c.pov.at(c.t0, k + V((0.8, -0.22, 0.02)), k + V((0, 0, -0.04)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, k + V((0.7, -0.19, 0.02)), None, max(0.8, c.t1 - c.t0), lens=30)


@shot("01c_oma", "heiligabend", lambda T: T.W("p01", 9))
def s01c(c):
    """„Heiligabend bei Oma.“ – weit: das ganze Wohnzimmer am Abend, Baum mit Lichtern und Geschenken, die Tafel, Schnee
    vor dem Fenster."""
    raum(c, stecker=False)
    tafel(c)
    oma(c, loeffel=True)
    gamer_sitz(c, look=None, schwank=1.0)
    flach(c)
    c.pov.at(c.t0, (-0.1, 1.0, 1.72), (-2.45, 4.1, 1.05), 0.01, lens=18)
    c.pov.at(c.t0 + 0.05, (-0.25, 1.12, 1.7), None, max(0.8, c.t1 - c.t0), lens=18)


@shot("01d_bingo", "heiligabend", lambda T: T.W("p01", 12))
def s01d(c):
    """„Und heute spielst du Bingo.“ – du hältst grinsend den dicken Stift hoch (zum Abstempeln)."""
    raum(c, stecker=False)
    tafel(c)
    g = gamer_sitz(c, look="cam", schwank=0.9, augen="halb")
    g.mund(c.t0, "grinsen", 0.01)
    g.arm(c.t0, "r", "hochhalten", 0.01)
    c.halte("Gamer_s", "r", "stift", loc=(0.0, -0.03, -0.06), rot=(180, 0, 0))
    c.pov.shake = 0.35
    k = kopf("Gamer_s")
    c.pov.at(c.t0, k + V((1.0, 0.3, -0.04)), k + V((0.0, 0.02, -0.1)), 0.01, lens=27)
    c.pov.at(c.t0 + 0.05, k + V((0.86, 0.26, -0.04)), None, max(0.8, c.t1 - c.t0), lens=27)


@shot("02a_felder", "heiligabend", lambda T: T.S("p02"))
def s02a(c):
    """„Neun Felder. Spiel mit.“ – von oben auf die Tafel: Kartoffelsalat, Würstchen, Kranz, dein Teller."""
    raum(c, stecker=False)
    tafel(c)
    gamer_sitz(c, look=V((EX, EY, TZ)), schwank=0.6)
    flach(c)
    c.pov.at(c.t0, (EX + 0.1, EY - 0.1, 2.5), (EX - 0.15, EY, TZ), 0.01, lens=19)
    c.pov.at(c.t0 + 0.05, (EX + 0.05, EY - 0.1, 2.38), (EX - 0.2, EY, TZ), max(0.8, c.t1 - c.t0), lens=19)


# ================================================================== Feld 1: Freundin?
@shot("03a_freundin", "heiligabend", lambda T: T.S("o01"))
def s03a(c):
    """Oma: „Und, Junge? Hast du endlich eine Freundin?“ – Oma beugt sich mit dem Löffel zu dir, neugierig."""
    raum(c, stecker=False)
    tafel(c, look=kopf("Gamer_s"))
    o = oma(c, augen="wach", braue="sorge", loeffel=True)
    o.bend(c.t0, (10.0, 0.0), 0.01)
    gamer_sitz(c, look=kopf("Oma", OMA_TISCH, heading(OMA_TISCH, G_SITZ)), schwank=0.8)
    c.pov.shake = 0.3
    mitte = (kopf("Oma", OMA_TISCH) + kopf("Gamer_s")) * 0.5
    c.pov.at(c.t0, mitte + V((1.38, -0.72, -0.02)), mitte + V((0, -0.24, -0.12)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, mitte + V((1.26, -0.66, -0.02)), None, max(0.8, c.t1 - c.t0), lens=24)


@shot("04a_konsole", "heiligabend", lambda T: T.S("p03"))
def s04a(c):
    """„Klar. Sie heißt Konsole.“ – nah: du ganz ruhig, den Controller liebevoll in beiden Händen."""
    raum(c, stecker=False)
    tafel(c)
    g = gamer_sitz(c, look="cam", schwank=0.5, augen="halb", arme="kalender")
    c.halte("Gamer_s", "r", "controller", loc=(0.055, -0.042, -0.071), rot=(140.8, 39.4, -11.9))
    g.mund(c.W("p03", 3), "grinsen", 0.2)
    c.pov.shake = 0.3
    k = kopf("Gamer_s")
    c.pov.at(c.t0, k + V((0.82, -0.2, -0.12)), k + V((0, 0, -0.26)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, k + V((0.74, -0.18, -0.12)), None, max(0.8, c.t1 - c.t0), lens=26)


@shot("05a_name", "heiligabend", lambda T: T.S("o02"))
def s05a(c):
    """Oma: „Ach, was für ein schöner Name!“ – Oma strahlt, Hände vor der Brust gefaltet, Hundeblick."""
    raum(c, stecker=False)
    tafel(c)
    o = oma(c, augen="hundeblick", mund="grinsen", braue="sorge")
    o.arm(c.t0, "beide", "umarmen", 0.01)
    gamer_sitz(c, look=kopf("Oma", OMA_TISCH, heading(OMA_TISCH, G_SITZ)), schwank=0.6)
    c.pov.shake = 0.3
    rot_o = heading(OMA_TISCH, G_SITZ)
    k = kopf("Oma", OMA_TISCH, rot_o)
    c.pov.at(c.t0, k + V((0.62, -0.78, -0.08)), k + V((0, 0, -0.12)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, k + V((0.55, -0.69, -0.08)), None, max(0.8, c.t1 - c.t0), lens=28)


# ================================================================== Feld 2: Iss was!
@shot("06a_iss", "heiligabend", lambda T: T.S("o03"))
def s06a(c):
    """Oma: „Nimm dir noch was! Du bist so dünn!“ – Oma schaufelt dir Salat auf den Teller, der Berg wächst und wächst."""
    t_a, t_b = c.W("o03", 0), c.W("o03", 4)
    raum(c, stecker=False)
    c.skal("teller_west_berg", [(c.t0 - 1.0, 1.0), (t_a + 0.2, 1.0), (t_a + 0.45, 1.7), (t_b + 0.1, 1.7),
                                (t_b + 0.35, 2.5), (c.t1 + 0.2, 2.6)])
    tafel(c)
    o = oma(c, augen="wach", braue="boese")
    o.arm(c.t0, "l", "geben", 0.01)
    for k_, t_ in enumerate((t_a + 0.05, t_a + 0.35, t_b - 0.05, t_b + 0.25)):
        o.arm(t_, "l", "greifen" if k_ % 2 == 0 else "geben", 0.18)
    c.halte("Oma", "l", "loeffel", loc=LOEFFEL_LOC, rot=LOEFFEL_ROT)
    g = gamer_sitz(c, look=TELLER_W + V((0, 0, 0.05)), schwank=0.5, augen="halb")
    g.eyes(t_b + 0.3, "riesig", 0.15)
    c.pov.shake = 0.3
    c.pov.at(c.t0, TELLER_W + V((0.76, -0.7, 0.7)), TELLER_W + V((-0.12, 0.28, 0.2)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, TELLER_W + V((0.7, -0.64, 0.66)), None, max(0.8, c.t1 - c.t0), lens=24)


@shot("07a_teller", "heiligabend", lambda T: T.S("p04"))
def s07a(c):
    """„Du isst vier Teller. Plus hundert Leben.“ – vier leere Teller gestapelt, du lehnst satt zurück, Hand auf dem
    Bauch, zufrieden (daneben +100 HP)."""
    raum(c, stecker=False, stapel=True)
    tafel(c)
    g = gamer_sitz(c, look="cam", schwank=0.4, augen="halb", arme="bauch")
    g.bend(c.t0, (-10.0, 0.0), 0.01)
    g.mund(c.W("p04", 4), "grinsen", 0.2)
    c.pov.shake = 0.3
    k = kopf("Gamer_s")
    c.pov.at(c.t0, k + V((1.05, -0.32, -0.25)), k + V((0.2, 0, -0.32)), 0.01, lens=25)
    c.pov.at(c.t0 + 0.05, k + V((0.95, -0.28, -0.24)), None, max(0.8, c.t1 - c.t0), lens=25)


# ================================================================== Feld 3: Lichterkette
@shot("08a_papa", "heiligabend", lambda T: T.S("p05"))
def s08a(c):
    """„Papa kämpft mit der Lichterkette.“ – Papa vor dem Baum, ein riesiges Knäuel in den Händen, die Kette schon um
    den Hals gewickelt, alles dunkel, er zerrt."""
    raum(c, stecker=False, stapel=True)
    p = papa(c, PAPA_BAUM, 0.0, look=V((PAPA_BAUM[0], PAPA_BAUM[1] - 0.4, 1.2)), lichter=False, knaeuel=True,
             braue="boese")
    p.schwank = 1.6
    p.mund(c.t0, "schock", 0.01)
    for k_ in range(4):
        t_ = c.t0 + 0.2 + 0.4 * k_
        p.bend(t_, (6.0, 10.0 if k_ % 2 == 0 else -10.0), 0.25)
    c.pov.shake = 0.35
    k = kopf("Papa", PAPA_BAUM, 0.0)
    c.pov.at(c.t0, k + V((0.35, -1.55, -0.3)), k + V((0, 0, -0.38)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, k + V((0.3, -1.35, -0.3)), None, max(0.8, c.t1 - c.t0), lens=26)


@shot("08b_stecker", "heiligabend", lambda T: T.W("p05", 5))
def s08b(c):
    """„Du hilfst. Du steckst sie ein.“ – ganz nah an der Steckdose: der Stecker fährt rein (Klick)."""
    raum(c, stecker=False, stapel=True)
    t_in = c.WE("p05", 10)
    c.schieb("stecker", [(c.t0 - 1.0, STECKER_RAUS), (t_in - 0.3, STECKER_RAUS), (t_in, STECKER_DRIN)], ease="in")
    flach(c)
    d = V(STECKER_DRIN)
    z = d + V((-0.03, 0.0, -0.025))                    # Steckdose knapp rechts der Mitte: frei von Karte und TikTok-Knöpfen
    c.pov.at(c.t0, d + V((0.3, -0.42, 0.08)), z, 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, d + V((0.26, -0.36, 0.07)), None, max(0.8, c.t1 - c.t0), lens=30)


@shot("08c_leuchtet", "heiligabend", lambda T: T.W("p05", 11))
def s08c(c):
    """„Jetzt leuchtet Papa.“ – Papa blinkt bunt wie ein Baum, Arme steif vom Körper, er schaut ins Leere."""
    raum(c, stecker=True, stapel=True)
    p = papa(c, PAPA_BAUM, 0.0, look="cam", lichter=True, knaeuel=True, augen="leer")
    p.arm(c.t0, "beide", "steif", 0.01)
    p.idle = 0.05
    c.pov.shake = 0.3
    k = kopf("Papa", PAPA_BAUM, 0.0)
    c.pov.at(c.t0, k + V((0.25, -1.9, -0.45)), k + V((0, 0, -0.5)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, k + V((0.2, -1.6, -0.42)), None, max(0.8, c.t1 - c.t0), lens=24)


# ================================================================== Feld 4: Opa pennt
@shot("09a_opa", "heiligabend", lambda T: T.S("p06"))
def s09a(c):
    """„Opa schläft auf dem Sofa ein. In zehn Sekunden.“ – Opa auf dem Sofa, die Augen fallen zu, Kopf kippt nach
    hinten, Mund auf."""
    raum(c, stecker=True, stapel=True)
    opa_schlaeft(c, t_zu=c.W("p06", 5))
    c.pov.shake = 0.3
    k = kopf("Opa_s", OPA_SOFA, 0.0)
    c.pov.at(c.t0, k + V((-0.55, -1.25, -0.05)), k + V((0, 0, -0.22)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, k + V((-0.48, -1.08, -0.05)), None, max(0.8, c.t1 - c.t0), lens=26)


G_NEID = (OPA_SOFA[0] + 0.62, OPA_SOFA[1] - 0.72)


@shot("09b_neid", "heiligabend", lambda T: T.W("p06", 9))
def s09b(c):
    """„Das schaffst du seit vierundzwanzig Tagen nicht.“ – du stehst neben dem Sofa und starrst neidisch auf den
    schlafenden Opa."""
    raum(c, stecker=True, stapel=True)
    opa_schlaeft(c)
    g = gamer(c, G_NEID, heading(G_NEID, OPA_SOFA), look=kopf("Opa_s", OPA_SOFA, 0.0), schwank=1.4, augen="schmal")
    g.brow(c.t0, "boese", 0.01)
    c.pov.shake = 0.35
    k = kopf("Gamer", G_NEID)
    c.pov.at(c.t0, k + V((-0.78, 0.38, -0.42)), k + V((0, 0, -0.08)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, k + V((-0.7, 0.34, -0.4)), None, max(0.8, c.t1 - c.t0), lens=26)


@shot("09c_refrain", "heiligabend", lambda T: T.W("p06", 16))
def s09c(c):
    """„Du bist so fucking high.“ – nah: du, auf „high“ reißt du die Augen auf."""
    raum(c, stecker=True, stapel=True)
    rot_g = heading(G_NEID, OPA_SOFA)
    g = gamer(c, G_NEID, rot_g, look="cam", schwank=1.6, augen="schmal")
    refrain_schlag(c, g, c.W("p06", 20))
    c.pov.shake = 0.4
    k = kopf("Gamer", G_NEID, rot_g)
    c.pov.at(c.t0, k + vorn(rot_g) * 0.78 + V((0.08, 0.0, -0.04)), k + V((0, 0, -0.05)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, k + vorn(rot_g) * 0.67 + V((0.07, 0.0, -0.04)), None, max(0.8, c.t1 - c.t0), lens=30)


# ================================================================== Feld 5: Socken
@shot("10a_socken", "heiligabend", lambda T: T.S("p07"))
def s10a(c):
    """„Bescherung. Du packst aus: Socken.“ – vor dem Baum hältst du ein Paar weiße Socken hoch, Blick leer."""
    raum(c, stecker=True, stapel=True)
    g = gamer(c, G_BAUM, 0.0, look="cam", schwank=0.8, augen="leer")
    g.arm(c.t0, "beide", "hinhalten", 0.01)
    c.halte("Gamer", "r", "socke5", **SOCKE_R)
    c.halte("Gamer", "l", "socke5", **SOCKE_L)
    c.pov.shake = 0.3
    k = kopf("Gamer", G_BAUM, 0.0)
    c.pov.at(c.t0, k + V((0.3, -1.55, -0.22)), k + V((0, 0, -0.18)), 0.01, lens=25)
    c.pov.at(c.t0 + 0.05, k + V((0.26, -1.36, -0.2)), None, max(0.8, c.t1 - c.t0), lens=25)


@shot("10b_zocken", "heiligabend", lambda T: T.W("p07", 5))
def s10b(c):
    """„Endlich Handschuhe zum Zocken.“ – du auf dem Sofa, die Socken über die Hände gezogen, Controller drin, glücklich.
    Daneben schnarcht Opa."""
    raum(c, stecker=True, stapel=True)
    opa_schlaeft(c, pos=(0.85, SOFA_Y))
    g = figur(c, "Gamer_s", G_SOFA, 0.0, look="cam", augen="halb", mund="grinsen")
    g.schwank = 0.6
    muetze(c, "Gamer_s")
    g.arm(c.t0, "beide", "kalender", 0.01)
    c.halte("Gamer_s", "r", "controller", loc=(0.055, -0.041, -0.07), rot=(143.1, 45.3, -8.2))
    c.halte("Gamer_s", "r", "sockenhand")
    c.halte("Gamer_s", "l", "sockenhand")
    c.pov.shake = 0.3
    k = kopf("Gamer_s", G_SOFA, 0.0)
    c.pov.at(c.t0, k + V((0.5, -1.7, -0.08)), k + V((0.5, 0, -0.3)), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, k + V((0.46, -1.55, -0.08)), None, max(0.8, c.t1 - c.t0), lens=22)


# ================================================================== Feld 6: Spiele-Streit
def brett_flug(c, t_w, dauer=0.6):
    """Bernd wirft das Brett um: Brett kippt hoch und fliegt Richtung Gabi, Figuren und Würfel fliegen auseinander.
    dauer: bis das Brett aufschlägt (in 11a nach „um.“, damit der Krach nicht auf dem Wort liegt)."""
    q = dauer / 0.6
    c.schieb("brett", [(c.t0 - 3.0, tuple(BRETT)), (t_w, tuple(BRETT)),
                       (t_w + 0.25 * q, tuple(BRETT + V((0.0, -0.35, 0.45)))),
                       (t_w + 0.6 * q, tuple(BRETT + V((0.1, -0.95, -0.4))))], ease="linear")
    c.dreh("brett", 0, [(c.t0 - 3.0, 0.0), (t_w, 0.0), (t_w + 0.6 * q, -160.0)], ease="linear")
    for k, (px, py, _col) in enumerate(EL.SPIELFIGUREN):
        p0 = V((BRETT.x + px, BRETT.y + py, BRETT.z + 0.011))
        a = 0.6 + k * 0.78
        weit = V((math.cos(a) * 0.5, math.sin(a) * 0.4 - 0.35, 0.0))
        c.schieb(f"spielfigur_{k}", [(c.t0 - 3.0, tuple(p0)), (t_w, tuple(p0)),
                                      (t_w + 0.3 * q, tuple(p0 + weit * 0.5 + V((0, 0, 0.55 + 0.05 * (k % 3))))),
                                      (t_w + 0.65 * q, tuple(p0 + weit + V((0, 0, -0.42))))], ease="linear")
        c.dreh(f"spielfigur_{k}", 0, [(c.t0 - 3.0, 0.0), (t_w, 0.0), (t_w + 0.65 * q, 200.0 + 40 * k)], ease="linear")
    for k, (px, py) in enumerate(EL.WUERFEL):
        p0 = V((BRETT.x + px, BRETT.y + py, BRETT.z + 0.008))
        c.schieb(f"wuerfel_{k}", [(c.t0 - 3.0, tuple(p0)), (t_w, tuple(p0)),
                                   (t_w + 0.3 * q, tuple(p0 + V((0.25, -0.2, 0.5)))),
                                   (t_w + 0.6 * q, tuple(p0 + V((0.45, -0.5, -0.41))))], ease="linear")
        c.dreh(f"wuerfel_{k}", 1, [(c.t0 - 3.0, 0.0), (t_w, 0.0), (t_w + 0.6 * q, 380.0)], ease="linear")


@shot("11a_bernd", "heiligabend", lambda T: T.S("p08"))
def s11a(c):
    """„Onkel Bernd verliert beim Brettspiel und wirft alles um.“ – Bernd auf dem Sofa, Gabi auf dem Hocker; Bernd
    reißt die Arme hoch, das Brett fliegt, die Figuren regnen."""
    raum(c, stecker=True, stapel=True)
    t_w = c.W("p08", 6)
    b = figur(c, "Bernd_s", BERND_SOFA, 0.0, look=BRETT, augen="wach", braue="boese")
    b.arm(c.t0, "beide", "tisch", 0.01)
    b.arm(t_w - 0.12, "beide", "kopf_schutz", 0.15)
    b.mund(t_w - 0.1, "schock", 0.1)
    b.eyes(t_w - 0.1, "riesig", 0.1)
    b.bend(c.t0, (12.0, 0.0), 0.01)
    gb = figur(c, "Gabi_s", GABI_HOCKER, 180.0, look=BRETT, augen="wach", mund="grinsen")
    gb.arm(c.t0, "beide", "tisch", 0.01)
    gb.eyes(t_w + 0.05, "riesig", 0.1)
    gb.mund(t_w + 0.05, "schock", 0.1)
    gb.arm(t_w + 0.1, "beide", "abwehr", 0.15)
    brett_flug(c, t_w, c.WE("p08", 8) + 0.04 - t_w)      # schlägt nach „um.“ auf (sound.py)
    c.pov.shake = 0.35
    c.pov.stoss(t_w + 0.1, 0.02, 0.5)
    m = BRETT + V((0.0, 0.1, 0.35))
    c.pov.at(c.t0, m + V((1.75, -0.45, 0.42)), m + V((0, -0.15, 0.05)), 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, m + V((1.58, -0.4, 0.4)), None, max(0.8, c.t1 - c.t0), lens=20)


@shot("11b_versteht", "heiligabend", lambda T: T.W("p08", 9))
def s11b(c):
    """„Endlich einer, der dich versteht.“ – du stehst gerührt daneben, Hand aufs Herz, Hundeblick; hinten liegen die
    Figuren verstreut."""
    raum(c, stecker=True, stapel=True)
    brett_flug(c, c.t0 - 2.0)
    b = figur(c, "Bernd_s", BERND_SOFA, 0.0, look=None, augen="wach", braue="boese")
    b.arm(c.t0, "beide", "verschraenkt", 0.01)
    gp = (1.85, 4.35)
    g = gamer(c, gp, heading(gp, (0.6, 5.3)) - 20.0, look="cam", schwank=0.9, augen="hundeblick")
    g.brow(c.t0, "sorge", 0.01)
    g.arm(c.t0, "r", "kreuz_brust", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    for k_ in range(3):
        g.bend(c.t0 + 0.3 + 0.45 * k_, (8.0, 0.0), 0.2)
        g.bend(c.t0 + 0.52 + 0.45 * k_, (0.0, 0.0), 0.2)
    c.pov.shake = 0.3
    k = kopf("Gamer", gp)
    c.pov.at(c.t0, k + V((0.15, -1.25, -0.2)), k + V((-0.15, 0, -0.2)), 0.01, lens=25)
    c.pov.at(c.t0 + 0.05, k + V((0.13, -1.1, -0.19)), None, max(0.8, c.t1 - c.t0), lens=25)


# ================================================================== Feld 7: Mayo oder Essig?
def streit(c, wer="mama"):
    rm, rp = heading(MAMA_STREIT, PAPA_STREIT) - 18.0, heading(PAPA_STREIT, MAMA_STREIT) + 18.0
    m = mama(c, MAMA_STREIT, rm, look=kopf("Papa", PAPA_STREIT), braue="boese")
    p = papa(c, PAPA_STREIT, rp, look=kopf("Mama", MAMA_STREIT), lichter=True, braue="boese")
    m.arm(c.t0, "beide", "huefte", 0.01)
    p.arm(c.t0, "beide", "verschraenkt", 0.01)
    if wer == "mama":
        m.arm(c.t0, "r", "zeigen", 0.01)
        m.bend(c.t0, (12.0, 0.0), 0.01)
    else:
        p.arm(c.t0, "r", "zeigen", 0.01)
        p.bend(c.t0, (12.0, 0.0), 0.01)
        m.eyes(c.t0, "riesig", 0.01)
    return m, p


@shot("12a_essig", "heiligabend", lambda T: T.S("m01"))
def s12a(c):
    """Mama: „Kartoffelsalat mit Essig!“ – Mama und Papa vor der Tafel, Mama zeigt auf ihn."""
    raum(c, stecker=True, stapel=True)
    tafel(c, look=kopf("Mama", MAMA_STREIT))
    gamer_sitz(c, look=kopf("Mama", MAMA_STREIT), schwank=0.8)
    streit(c, "mama")
    c.pov.shake = 0.35
    kp, km = kopf("Papa", PAPA_STREIT), kopf("Mama", MAMA_STREIT)
    c.pov.at(c.t0, kp + V((0.42, -0.42, 0.0)), km + V((0, 0, -0.12)), 0.01, lens=26)   # über Papas Schulter auf Mama
    c.pov.at(c.t0 + 0.05, kp + V((0.36, -0.38, -0.01)), None, max(0.8, c.t1 - c.t0), lens=27)


@shot("12b_mayo", "heiligabend", lambda T: T.S("v01"))
def s12b(c):
    """Papa: „Nein! Mit Mayo!“ – näher an Papa (blinkend), er zeigt zurück."""
    raum(c, stecker=True, stapel=True)
    tafel(c, look=kopf("Papa", PAPA_STREIT))
    gamer_sitz(c, look=kopf("Papa", PAPA_STREIT), schwank=0.8)
    streit(c, "papa")
    c.pov.shake = 0.4
    kp, km = kopf("Papa", PAPA_STREIT), kopf("Mama", MAMA_STREIT)
    c.pov.at(c.t0, km + V((-0.42, -0.42, 0.02)), kp + V((0, 0, -0.2)), 0.01, lens=26)   # über Mamas Schulter auf Papa
    c.pov.at(c.t0 + 0.05, km + V((-0.36, -0.38, 0.01)), None, max(0.8, c.t1 - c.t0), lens=27)


def ketchup(c, g):
    g.mund(c.t0, "grinsen", 0.01)
    g.arm(c.t0, "r", "hochhalten", 0.01)
    c.halte("Gamer_s", "r", "ketchup", loc=(0.0, -0.04, -0.05), rot=(180, 0, 0))


@shot("13a_ketchup", "heiligabend", lambda T: T.S("p09"))
def s13a(c):
    """„Du sagst: mit Ketchup.“ – du hältst stolz die rote Flasche hoch und grinst."""
    raum(c, stecker=True, stapel=True)
    tafel(c)
    g = gamer_sitz(c, look="cam", schwank=0.8, augen="halb")
    ketchup(c, g)
    c.pov.shake = 0.3
    k = kopf("Gamer_s")
    c.pov.at(c.t0, k + V((0.95, 0.32, -0.06)), k + V((0.0, 0.05, -0.08)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, k + V((0.84, 0.28, -0.06)), None, max(0.8, c.t1 - c.t0), lens=26)


def alle_am_tisch(c, augen="riesig", mund=None):
    """Weit: Opa, Bernd, Gabi am Tisch, Mama und Papa davor, Oma hinter dir; alle schauen dich an."""
    fs = tafel(c, augen=augen, mund=mund)
    m = mama(c, MAMA_N, heading(MAMA_N, G_SITZ), look=kopf("Gamer_s"), augen=augen, mund=mund)
    p = papa(c, PAPA_N, heading(PAPA_N, G_SITZ), look=kopf("Gamer_s"), lichter=True, augen=augen)
    if mund:
        p.mund(c.t0, mund, 0.01)
    o = oma(c, (G_SITZ[0] + 0.15, G_SITZ[1] + 0.68), look=kopf("Gamer_s"), augen=augen, mund=mund)
    fs.update(Mama=m, Papa=p, Oma=o)
    return fs


WEIT_CAM = ((EX + 1.3, EY - 0.22, 1.78), (EX - 0.85, EY + 0.08, 1.02))


@shot("13b_stille", "heiligabend", lambda T: T.W("p09", 4))
def s13b(c):
    """„Stille.“ – weit: alle erstarrt, alle starren dich an; du mit der Flasche oben."""
    raum(c, stecker=True, stapel=True)
    fs = alle_am_tisch(c, augen="riesig")
    for f in fs.values():
        f.idle = 0.0
    fs["Oma"].arm(c.t0, "beide", "bauch", 0.01)
    g = gamer_sitz(c, look="cam", schwank=0.5, augen="halb")
    ketchup(c, g)
    c.pov.shake = 0.1
    c.pov.at(c.t0, WEIT_CAM[0], WEIT_CAM[1], 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, V(WEIT_CAM[0]) + V((-0.08, 0.0, -0.02)), None, max(0.8, c.t1 - c.t0), lens=20)


@shot("13c_refrain", "heiligabend", lambda T: T.W("p09", 5))
def s13c(c):
    """„Du bist so fucking high.“ – nah: du mit der Flasche, auf „high“ Augen auf."""
    raum(c, stecker=True, stapel=True)
    tafel(c, augen="riesig")
    g = gamer_sitz(c, look="cam", schwank=1.2, augen="halb")
    ketchup(c, g)
    refrain_schlag(c, g, c.W("p09", 9))
    c.pov.shake = 0.4
    k = kopf("Gamer_s")
    c.pov.at(c.t0, k + V((0.72, 0.22, -0.03)), k + V((0, 0, -0.06)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, k + V((0.63, 0.19, -0.03)), None, max(0.8, c.t1 - c.t0), lens=30)


# ================================================================== Feld 9: Nächstes Jahr nix!
@shot("14a_nichts", "heiligabend", lambda T: T.S("m02"))
def s14a(c):
    """Mama: „Nächstes Jahr schenken wir uns aber nichts!“ – Mama vor dem Baum, ein großes Geschenk im Arm, lächelt."""
    raum(c, stecker=True, stapel=True)
    m = mama(c, MAMA_BAUM, 0.0, look="cam", augen="wach", mund="grinsen")
    m.arm(c.t0, "beide", "kalender", 0.01)
    c.halte("Mama", "r", "geschenk", loc=(0.0, -0.14, -0.04), groesse=(0.34, 0.26, 0.24))
    c.pov.shake = 0.3
    k = kopf("Mama", MAMA_BAUM, 0.0)
    c.pov.at(c.t0, k + V((0.4, -1.5, -0.3)), k + V((0.05, 0, -0.3)), 0.01, lens=25)
    c.pov.at(c.t0 + 0.05, k + V((0.35, -1.32, -0.28)), None, max(0.8, c.t1 - c.t0), lens=25)


@shot("15a_angefangen", "heiligabend", lambda T: T.S("p10"))
def s15a(c):
    """„Du hast dieses Jahr schon damit angefangen.“ – du daneben mit leeren Händen, Schulterzucken, Unschuldsgrinsen;
    Mama mit dem Geschenk schaut dich an."""
    raum(c, stecker=True, stapel=True)
    gp = (MAMA_BAUM[0] + 0.72, MAMA_BAUM[1] - 0.05)
    m = mama(c, MAMA_BAUM, 22.0, look=kopf("Gamer", gp), augen="schmal", braue="boese")
    m.arm(c.t0, "beide", "kalender", 0.01)
    c.halte("Mama", "r", "geschenk", loc=(0.0, -0.14, -0.04), groesse=(0.34, 0.26, 0.24))
    g = gamer(c, gp, -10.0, look="cam", schwank=0.8, augen="halb")
    g.mund(c.t0, "grinsen", 0.01)
    g.arm(c.t0, "beide", "stehen", 0.01)
    g.arm(c.t0 + 0.25, "beide", "singen", 0.3)
    c.pov.shake = 0.3
    mid = (kopf("Mama", MAMA_BAUM) + kopf("Gamer", gp)) * 0.5
    c.pov.at(c.t0, mid + V((0.1, -1.9, -0.25)), mid + V((0.0, 0, -0.25)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, mid + V((0.09, -1.7, -0.24)), None, max(0.8, c.t1 - c.t0), lens=24)


# ================================================================== Letztes Feld: du
@shot("16a_feld", "heiligabend", lambda T: T.S("p11"))
def s16a(c):
    """„Fehlt nur noch ein Feld.“ – du am Tisch, die Lider hängen, du schwankst bedenklich."""
    raum(c, stecker=True, stapel=True)
    tafel(c)
    gamer_sitz(c, look="cam", schwank=2.2, augen="halb")
    c.pov.shake = 0.35
    k = kopf("Gamer_s")
    c.pov.at(c.t0, k + V((0.95, -0.35, -0.12)), k + V((0, 0, -0.14)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, k + V((0.84, -0.3, -0.12)), None, max(0.8, c.t1 - c.t0), lens=26)


FACEPLANT = (52.0, 0.0)


def faceplant(c, g, t_f):
    """Du kippst nach vorn mit dem Gesicht in die Salatschüssel; Spritzer fliegen hoch und verschwinden."""
    g.eyes(t_f - 0.9, "zu", 0.5)
    g.blink_off = True
    g.bend(t_f - 0.5, (14.0, 0.0), 0.4)
    g.bend(t_f - 0.08, FACEPLANT, 0.12)
    g.look(t_f - 0.3, SCH + V((0.0, 0.0, -0.4)), 0.2)
    g.arm(t_f - 0.1, "beide", "stehen", 0.15)
    c.skal("spritzer", [(c.t0 - 1.0, 0.0), (t_f, 0.0), (t_f + 0.08, 1.0), (t_f + 0.45, 1.15), (t_f + 0.62, 0.0)])
    c.schieb_rel("spritzer", [(t_f, (0, 0, -0.08)), (t_f + 0.2, (0, 0, 0.05)), (t_f + 0.6, (0, 0, -0.12))])
    c.pov.stoss(t_f + 0.03, 0.025, 0.5)


def im_salat(c, look_schuessel=True):
    """Du liegst mit dem Gesicht in der Schüssel (Augen zu)."""
    g = gamer_sitz(c, look=SCH + V((0.0, 0.0, -0.4)), schwank=0.0, augen="zu")
    g.blink_off = True
    g.bend(c.t0, FACEPLANT, 0.01)
    g.arm(c.t0, "beide", "stehen", 0.01)
    return g


@shot("16b_schlaf", "heiligabend", lambda T: T.W("p11", 5))
def s16b(c):
    """„Und dann passiert es: Du schläfst ein.“ – von der Seite: die Augen fallen zu … und klatsch, Gesicht in die
    Schüssel. Der Salat spritzt."""
    raum(c, stecker=True, stapel=True)
    tafel(c)
    g = gamer_sitz(c, look=None, schwank=1.6, augen="halb")
    faceplant(c, g, c.WE("p11", 11) + 0.06)
    c.pov.shake = 0.3
    k = kopf("Gamer_s")
    c.pov.at(c.t0, k + V((0.28, -1.5, 0.0)), k + V((0.2, 0, -0.3)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, k + V((0.26, -1.36, 0.0)), None, max(0.8, c.t1 - c.t0), lens=24)


@shot("16c_salat", "heiligabend", lambda T: T.W("p11", 12))
def s16c(c):
    """„Mit dem Gesicht im Kartoffelsalat.“ – nah: dein Kopf liegt in der Schüssel, die Mütze hängt drüber; hinten hält
    sich Gabi die Hände vors Gesicht."""
    raum(c, stecker=True, stapel=True)
    fs = tafel(c, augen="riesig", mund="schock")
    fs["Gabi_s"].arm(c.t0, "beide", "augen_schutz", 0.01)
    im_salat(c)
    flach(c)
    c.pov.at(c.t0, SCH + V((0.12, -0.78, 0.2)), SCH + V((-0.1, 0.0, 0.12)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, SCH + V((0.11, -0.68, 0.19)), None, max(0.8, c.t1 - c.t0), lens=26)


@shot("17a_bingo", "heiligabend", lambda T: T.S("p12"))
def s17a(c):
    """„Volle Karte. Bingo!“ – weit: alle jubeln um dich herum, du liegst mit dem Gesicht im Salat, Papa blinkt."""
    raum(c, stecker=True, stapel=True)
    t_b = c.W("p12", 2)
    fs = alle_am_tisch(c, augen="wach", mund="grinsen")
    for f in fs.values():
        f.arm(t_b - 0.1, "beide", "jubel", 0.2)
    im_salat(c)
    c.pov.shake = 0.2
    c.pov.stoss(t_b, 0.02, 0.5)
    c.pov.at(c.t0, WEIT_CAM[0], WEIT_CAM[1], 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, V(WEIT_CAM[0]) + V((-0.18, 0.0, -0.05)), None, max(0.8, c.t1 - c.t0), lens=20)


@shot("17b_refrain", "heiligabend", lambda T: T.W("p12", 3))
def s17b(c):
    """„Du bist so fucking high.“ – nah: du hebst den Kopf aus der Schüssel, Salat im Gesicht; auf „high“ Augen auf."""
    raum(c, stecker=True, stapel=True)
    t_h = c.W("p12", 7)
    g = gamer_sitz(c, look=SCH + V((0.0, 0.0, -0.4)), schwank=0.6, augen="zu")
    g.bend(c.t0, FACEPLANT, 0.01)
    g.bend(c.t0 + 0.25, (10.0, 0.0), 0.55)
    g.look(c.t0 + 0.25, "cam", 0.5)
    g.arm(c.t0, "beide", "stehen", 0.01)
    g.arm(c.t0 + 0.25, "beide", "tisch", 0.4)
    g.eyes(c.t0 + 0.6, "halb", 0.2)
    c.halte("Gamer_s", "kopf", "salatgesicht")
    refrain_schlag(c, g, t_h)
    c.pov.shake = 0.4
    k = kopf("Gamer_s")
    c.pov.at(c.t0, k + V((0.8, -0.14, -0.1)), k + V((0, 0, -0.14)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, k + V((0.7, -0.12, -0.08)), None, max(0.8, c.t1 - c.t0), lens=28)


# ================================================================== Aufruf
OMA_CTA = (-1.2, 4.55)


@shot("18a_oma", "heiligabend", lambda T: T.S("o04"))
def s18a(c):
    """Oma: „Und du? Wie viele Felder hattest du? Und folg ihm, sonst gibt's nächstes Jahr wieder Socken.“ – Oma schaut
    in die Kamera, bei „Socken“ hält sie drohend ein Paar Socken hoch."""
    raum(c, stecker=True, stapel=True)
    o = oma(c, OMA_CTA, 0.0, look="cam", augen="wach", mund="grinsen")
    o.arm(c.t0, "beide", "bauch", 0.01)
    o.brow(c.t0, "sorge", 0.01)
    c.pov.shake = 0.3
    k = kopf("Oma", OMA_CTA, 0.0)            # Gesicht oben im Bild: die FOLGEN-Pille (y 880) liegt dann auf der Brust
    c.pov.at(c.t0, k + V((0.12, -1.25, -0.15)), k + V((0.0, 0, -0.36)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, k + V((0.1, -1.1, -0.14)), None, max(0.8, c.t1 - c.t0), lens=26)


@shot("18b_folgen", "heiligabend", lambda T: T.W("o04", 7))
def s18b(c):
    """„Und folg ihm, sonst gibt's nächstes Jahr wieder Socken.“ – näher: bei „folg“ zeigt Oma mit links schräg zur
    Seite (im Bild nach rechts, zum Folgen-Knopf), bei „Socken“ schüttelt sie drohend eine Socke neben dem Kopf."""
    raum(c, stecker=True, stapel=True)
    o = oma(c, OMA_CTA, 0.0, look="cam", augen="wach", mund="grinsen")
    t_f, t_s = c.W("o04", 8), c.W("o04", 15)
    o.arm(c.t0, "beide", "stehen", 0.01)
    o.arm(t_f - 0.25, "l", "zeigen_seite", 0.3)
    o.arm(t_s - 0.5, "l", "stehen", 0.35)
    o.arm(t_s - 0.45, "r", "pokal", 0.3)
    o.brow(t_s - 0.45, "boese", 0.2)
    o.eyes(t_s - 0.45, "schmal", 0.2)
    c.halte("Oma", "r", "socke5", **SOCKE_HOCH)
    c.skal("handsocke5_Oma_r", [(c.t0 - 1.0, 0.0), (t_s - 0.3, 0.0), (t_s - 0.12, 1.0)])   # zieht sie hervor
    c.wackel("handsocke5_Oma_r", 0, t_s - 0.05, c.t1 + 0.2, 9.0, 7.0)                     # schüttelt sie
    c.pov.shake = 0.3
    k = kopf("Oma", OMA_CTA, 0.0)            # wie 18a: Gesicht oben, Pille und Zeigearm auf Brusthöhe
    c.pov.at(c.t0, k + V((0.04, -1.15, -0.2)), k + V((0.0, 0, -0.38)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, k + V((0.035, -1.08, -0.2)), None, max(0.5, t_s - 0.55 - c.t0), lens=26)
    # bei „Socken“ zieht die Kamera zurück: die hochgehaltene Socke bleibt unter dem oberen Rand (y ≥ 288)
    c.pov.at(t_s - 0.5, k + V((0.04, -1.4, -0.17)), k + V((0.0, 0, -0.36)), 0.45, lens=26)
