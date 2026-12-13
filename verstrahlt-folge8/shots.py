"""Einstellungen für SO HIGH · Folge 8 „Der dritte Advent“ (schnelle Schnitte, etwa ein Bild je Satz, viele Gesichter).

Regeln aus der Auswertung von Folge 3–7:
- Erstes Bild = stärkstes Bild: du mit roten Augen, Mütze, Geweih und Lichterkette am Kopfende einer fremden
  Kaffeetafel, drei Stück Torte auf dem Teller, alle starren dich an; vorn brennen drei Kerzen am Adventskranz.
- Faire Hinweise: Mamas SMS „Hausnummer 31!“, an der Tür hängt groß die 13, die Frau erstarrt, neue Gesichter,
  „Wer sind Sie denn?“, auf den Familienfotos bist du nicht, der Dackel knurrt, Tante Gabi telefoniert heimlich.
- Auflösung mit Mamas Anruf („Schatz… Oma sitzt neben mir.“), danach Blaulicht vor dem Fenster und noch ein Stück
  Kuchen für den Weg.
- Rückgriff auf frühere Folgen nur als Bonus: Die fremde Oma mit dem Dackel ist die Oma, die sich immer bekreuzigt
  (sie kommt erst mit dem Kaffee herein).
Kopfmitten: Gamer 1,65, Gabi 1,64, Oma 1,58; sitzend (Wurzel auf dem Boden, Stuhlmitte) Gamer 1,29, Bernd 1,37,
Kinder 1,0. Die Tafel steht längs in X; du sitzt am Kopfende West (Blick +X), hinter dir Fenster und Fotowand.
"""
import math
import os

from mathutils import Vector

import set_eltern as EL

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


# ------------------------------------------------------------------ Positionen
EX, EY = EL.ESSTISCH                     # Mitte der Kaffeetafel
TZ = EL.TAFEL_Z
PL = EL.PLATZ
SITZ = {"Gamer_s": "west", "Kind1_s": "sw", "Bernd_s": "so", "Kind2_s": "nw", "Kind3_s": "no"}
KZ = {"Gamer": 1.65, "Gamer_s": 1.29, "Gabi": 1.64, "Bernd_s": 1.37, "Oma": 1.58, "Kind1_s": 1.0, "Kind2_s": 1.0,
      "Kind3_s": 1.0}
G_SITZ = PL["west"][0]
KRANZ = V(EL.KRANZ8)
G_TUER = (0.0, -0.78)                    # vor der Haustür (Blick +Y: rot 180)
G_KL = (0.62, -0.62)                     # an der Klingel (rechte Hand)
G_WEG = (0.55, -2.6)                     # auf dem Gartenweg
GABI_TUER = (0.0, 0.55)                  # in der Tür (Blick −Y)
G_HUG, GABI_HUG = (-0.06, 0.2), (0.16, 0.58)  # Umarmung in der Tür (Köpfe versetzt: ihr Gesicht neben deinem)
KUECHE = EL.KUECHE                       # in der Küchentür (Ostwand)
OMA_STOP = (2.3, 2.3)                    # da bleibt Oma mit der Kanne stehen
DACKEL_RUHE = ((EX + 1.25, EY - 0.42), 120.0)
_DK = (G_SITZ[0] - 0.05, G_SITZ[1] - 0.68)    # rechts neben deinem Stuhl (nicht unter der Tischdecke)
DACKEL_KNURR = (_DK, math.degrees(math.atan2(G_SITZ[0] + 0.1 - _DK[0], -(G_SITZ[1] - _DK[1]))))   # schaut zu dir hoch


def kopf(nm, pos=None, z=0.0):
    if pos is None:
        pos = PL[SITZ[nm]][0]
    return V((pos[0], pos[1], KZ[nm] + z))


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


def bekreuzigen(f, t0, seite_="r", dt=0.24, ende="stehen"):
    for k, pose in enumerate(("kreuz_stirn", "kreuz_brust", "kreuz_gegen", "kreuz_selbst")):
        f.arm(t0 + k * dt, seite_, pose, dt * 0.8)
    f.arm(t0 + 4 * dt + 0.1, seite_, ende, 0.35)


def refrain_schlag(c, g, t_h):
    g.eyes(t_h - 0.05, "riesig", 0.08)
    g.mund(t_h - 0.05, "grinsen", 0.1)
    c.pov.stoss(t_h, 0.012, 0.5)


def flach(c):
    c.pov.shake = 0.25


def blaulicht_keys(c, t_an, takt=0.25):
    keys = [(c.t0, 0.0), (t_an - 0.01, 0.0)]
    t, an = t_an, True
    while t < c.t1 + 0.5:
        v = 1.0 if an else 0.0
        keys += [(t, v), (t + takt - 0.01, v)]
        t += takt
        an = not an
    return keys


def raum(c, tuer=0.0, blau=None, dackel=DACKEL_RUHE, knurr=None):
    """Haustür (Grad, 100 = offen), Kerzen flackern, Blaulicht ab Zeit `blau`, Dackel ((x, y), rot) oder None."""
    c.dreh("elterntuer", 2, [(c.t0, tuer)])
    for k in range(3):
        c.wackel(f"adventskranz_flamme_{k}", 1, c.t0, c.t1 + 1.0, 7.0, 3.1 + k)
    c.skal("blaulicht", blaulicht_keys(c, blau) if blau is not None else [(c.t0, 0.0)], ease="linear")
    if dackel is None:
        c.schieb("dackel", [(c.t0, WEG)])
    else:
        (x, y), rot = dackel
        c.schieb("dackel", [(c.t0, (x, y, 0.0))])
        c.dreh("dackel", 2, [(c.t0, rot)])
        if knurr is None:
            c.wackel("dackel_schwanz", 2, c.t0, c.t1 + 0.3, 30.0, 5.0)
        else:   # knurren: Kopf runter, zittert
            # negativ = Schnauze hoch: er schaut zu dir hoch, beim Knurren senkt er den Kopf etwas (drohend)
            c.dreh("dackel_kopf", 0, [(c.t0, -34.0), (knurr, -34.0), (knurr + 0.15, -22.0)])
            c.wackel("dackel_kopf", 2, knurr, c.t1 + 0.3, 3.0, 13.0)


def tafel(c, look=None, ohne=(), augen="auf", mund=None, braue=None):
    """Die Familie am Tisch (alle starren dich an, wenn look None); gibt die Figuren zurück."""
    out = {}
    for nm, platz in SITZ.items():
        if nm == "Gamer_s" or nm in ohne:
            continue
        pos, rot = PL[platz]
        lk = look.get(nm) if isinstance(look, dict) else look
        f = figur(c, nm, pos, rot, look=lk if lk is not None else kopf("Gamer_s"), augen=augen, mund=mund,
                  braue=braue)
        f.idle = 0.3
        f.arm(c.t0, "beide", "tisch", 0.01)
        out[nm] = f
    if "Bernd_s" in out:
        out["Bernd_s"].brow(c.t0, "skeptisch", 0.01)
        out["Bernd_s"].arm(c.t0, "beide", "verschraenkt", 0.01)
    return out


def gamer_sitz(c, look=None, schwank=0.6, kuchen=False):
    """Du am Kopfende (sitzend gebaut), im Outfit; mit kuchen=True ein Stück Torte in der rechten Hand vor dem Mund."""
    g = c.a["Gamer_s"]
    pos, rot = PL["west"]
    g.place((pos[0], pos[1], 0.0), rot)
    g.schwank = schwank
    g.look(c.t0, look, 0.01)
    g.arm(c.t0, "beide", "tisch", 0.01)
    outfit(c, nm="Gamer_s")
    if kuchen:
        g.arm(c.t0, "r", "essen", 0.01)
        kuchen_hand(c, "Gamer_s")
    return g


KUCHEN_ROT = (0, 90, 0)
KUCHEN_LOC = (0.0, -0.05, -0.07)


def kuchen_hand(c, nm, seite="r"):
    rot = KUCHEN_ROT
    if os.environ.get("KUCHEN_ROT"):   # nur zum Ausprobieren
        rot = tuple(float(v) for v in os.environ["KUCHEN_ROT"].split(","))
    c.halte(nm, seite, "kuchen", loc=KUCHEN_LOC, rot=rot)


KANNE_ROT = (0, 0, 0)


def kanne_hand(c, nm, seite="l"):
    rot = KANNE_ROT
    if os.environ.get("KANNE_ROT"):
        rot = tuple(float(v) for v in os.environ["KANNE_ROT"].split(","))
    c.halte(nm, seite, "kanne", loc=(0.0, -0.03, -0.05), rot=rot)


def gamer(c, pos, rot, look=None, schwank=1.0, **kw):
    """Du stehend (draußen, an der Tür), im Outfit."""
    g = c.a["Gamer"]
    g.place((pos[0], pos[1], 0.0), rot)
    g.schwank = schwank
    g.look(c.t0, look, 0.01)
    outfit(c, nm="Gamer", **kw)
    return g


def gabi(c, pos=GABI_TUER, rot=0.0, look="cam", augen=None, mund=None, braue=None):
    f = figur(c, "Gabi", pos, rot, look=look, augen=augen, mund=mund, braue=braue)
    f.idle = 0.4
    return f


def oma(c, pos=OMA_STOP, rot=None, look=None, augen="wach", mund=None, braue=None):
    rot = heading(pos, G_SITZ) if rot is None else rot
    f = figur(c, "Oma", pos, rot, look=look if look is not None else kopf("Gamer_s"), augen=augen, mund=mund,
              braue=braue)
    f.idle = 0.4
    return f


# ================================================================== Tag dreizehn: Kaffee und Kuchen
@shot("01a_refrain", "nachbarn", lambda T: 0.0)
def s01a(c):
    """Erstes Bild: du am Kopfende der fremden Kaffeetafel, drei Stück Torte auf dem Teller, ein Stück vor dem Mund;
    alle starren dich an. Vorn der Adventskranz mit drei Flammen. Auf „high“ reißt du die Augen auf."""
    raum(c)
    tafel(c)
    g = gamer_sitz(c, look="cam", schwank=1.4, kuchen=True)
    g.eyes(c.t0, "leer", 0.01)
    t_h = c.W("p01", 4)
    refrain_schlag(c, g, t_h)
    c.pov.shake = 0.45
    k = kopf("Gamer_s")
    c.pov.at(c.t0, (EX + 1.3, EY + 0.06, 1.26), k + V((0.0, 0.0, -0.24)), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, (EX + 0.95, EY + 0.05, 1.28), k + V((0.0, 0.0, -0.16)), max(0.5, t_h - c.t0), lens=24)


@shot("01b_tag13", "nachbarn", lambda T: T.W("p01", 5))
def s01b(c):
    """„Tag dreizehn ohne Schlaf.“ – nah: rote Augen, Lichterkette blinkt, du kaust."""
    raum(c)
    tafel(c)
    g = gamer_sitz(c, look="cam", schwank=1.8, kuchen=True)
    g.eyes(c.t0, "halb", 0.01)
    c.pov.shake = 0.4
    k = kopf("Gamer_s")
    c.pov.at(c.t0, k + V((0.78, -0.24, 0.03)), k + V((0, 0, -0.02)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, k + V((0.68, -0.21, 0.03)), None, max(0.8, c.t1 - c.t0), lens=30)


@shot("01c_advent", "nachbarn", lambda T: T.W("p01", 9))
def s01c(c):
    """„Dritter Advent: Kaffee und Kuchen bei Oma.“ – von oben auf die Tafel: Kranz mit drei Flammen, Kirschtorte,
    dein Teller mit drei Stück, alle Köpfe zu dir gedreht."""
    raum(c)
    tafel(c)
    g = gamer_sitz(c, look=V((EX, EY, TZ)), schwank=0.8, kuchen=True)
    g.eyes(c.t0, "halb", 0.01)
    flach(c)
    c.pov.at(c.t0, (EX + 0.42, EY - 0.05, 2.32), (EX - 0.1, EY - 0.02, TZ), 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, (EX + 0.36, EY - 0.05, 2.22), (EX - 0.14, EY - 0.02, TZ), max(0.8, c.t1 - c.t0), lens=20)


@shot("02a_sms", "nachbarn", lambda T: T.S("p02"))
def s02a(c):
    """„Mama hat geschrieben: 15 Uhr, Hausnummer 31.“ – draußen im Schnee, über die Schulter aufs Handy."""
    raum(c, dackel=None)
    g = gamer(c, G_WEG, 180.0, look=None, schwank=0.4, lichter=False)   # Lichterkette hinge sonst groß im Bild
    g.eyes(c.t0, "halb", 0.01)
    g.arm(c.t0, "r", "handy_schauen", 0.01)
    # Display zur Kamera über der Schulter (aus der gemessenen Handlage berechnet; die Standardhaltung zeigt nach unten)
    c.halte("Gamer", "r", "handy", bild="handy_sms.png", loc=(0.0, -0.05, -0.08), rot=(-161.6, 3.4, 152.1))
    k = kopf("Gamer", G_WEG)
    g.look(c.t0, k + V((0.12, 0.38, -0.5)), 0.01)
    flach(c)
    hy = V((G_WEG[0] + 0.05, G_WEG[1] + 0.28, 1.29))      # Handy (gemessen: 0.6, -2.32, 1.30)
    # seitlich über die rechte Schulter (vor dem Gesicht ist kein Platz: großer Kopf)
    c.pov.at(c.t0, k + V((0.253, 0.132, -0.125)), hy + V((0, 0.01, -0.01)), 0.01, lens=34)
    c.pov.at(c.t0 + 0.05, k + V((0.24, 0.14, -0.135)), None, max(0.8, c.t1 - c.t0), lens=41)


@shot("02b_klingel", "nachbarn", lambda T: T.W("p02", 7))
def s02b(c):
    """„Du bist pünktlich. Zum ersten Mal.“ – an der Haustür, Finger auf der Klingel, stolz; daneben groß die 13."""
    raum(c, dackel=None)
    g = gamer(c, G_KL, 180.0, look="cam", schwank=0.6)
    g.eyes(c.t0, "halb", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    g.arm(c.t0, "r", "klingeln", 0.01)
    k = kopf("Gamer", G_KL)
    c.pov.shake = 0.3
    c.pov.at(c.t0, (1.75, -1.55, 1.62), (0.95, -0.2, 1.58), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, (1.62, -1.42, 1.62), None, max(0.8, c.t1 - c.t0), lens=27)


@shot("03a_frau", "nachbarn", lambda T: T.S("p03"))
def s03a(c):
    """„Eine Frau macht auf.“ – über deine Schulter: Die Tür schwingt auf, eine Frau im roten Pulli lächelt erst
    höflich, dann fällt ihr das Gesicht runter."""
    raum(c, dackel=None)
    c.dreh("elterntuer", 2, [(c.t0, 0.0), (c.t0 + 0.06, 0.0), (c.t0 + 0.5, 100.0)], ease="out")
    f = gabi(c, GABI_TUER, 0.0, look=kopf("Gamer", G_TUER), augen="wach", mund="grinsen")
    t_s = c.W("p03", 3)
    f.mund(t_s - 0.1, "schock", 0.12)
    f.eyes(t_s - 0.1, "riesig", 0.1)
    f.brow(t_s - 0.1, "schreck", 0.15)
    g = gamer(c, G_TUER, 180.0, look=kopf("Gabi", GABI_TUER), schwank=0.5)
    g.mund(c.t0, "grinsen", 0.01)
    c.pov.shake = 0.3
    c.pov.at(c.t0, (0.42, -1.55, 1.78), kopf("Gabi", GABI_TUER) + V((0, 0, -0.18)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, (0.36, -1.38, 1.76), None, max(0.8, c.t1 - c.t0), lens=27)


@shot("03b_kein_wort", "nachbarn", lambda T: T.W("p03", 6))
def s03b(c):
    """„Sie freut sich so, sie kriegt kein Wort raus.“ – nah: Gabi erstarrt in der Tür, Mund offen, Hand am Türblatt."""
    raum(c, tuer=100.0, dackel=None)
    f = gabi(c, GABI_TUER, 0.0, look=kopf("Gamer", G_TUER), augen="riesig", mund="schock", braue="schreck")
    f.arm(c.t0, "l", "greifen", 0.01)
    f.idle = 0.1
    gamer(c, G_TUER, 180.0, look=kopf("Gabi", GABI_TUER), schwank=0.5)
    c.pov.shake = 0.3
    k = kopf("Gabi", GABI_TUER)
    c.pov.at(c.t0, k + V((0.32, -0.88, -0.06)), k + V((0, 0, -0.06)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, k + V((0.27, -0.74, -0.05)), None, max(0.8, c.t1 - c.t0))


@shot("04a_umarmung", "nachbarn", lambda T: T.S("p04"))
def s04a(c):
    """„Du drückst sie ganz fest. Sie wird ganz steif. Gerührt.“ – in der Tür: du drückst sie, über deine Schulter ihr
    erstarrtes Gesicht, ihre Arme stehen steif ab."""
    raum(c, tuer=100.0, dackel=None)
    f = gabi(c, GABI_HUG, 0.0, look=None, augen="riesig", mund="schock", braue="schreck")
    f.idle = 0.05
    t_s = c.W("p04", 5)
    f.arm(t_s - 0.2, "beide", "steif", 0.25)
    g = gamer(c, G_HUG, 180.0, look=None, schwank=0.0)
    g.eyes(c.t0, "zu", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    t_a = c.S("p04") + 0.05
    g.arm(t_a, "beide", "umarmen", 0.25)
    g.bend(t_a + 0.1, (8.0, 0.0), 0.25)
    for k in range(4):
        g.bend(t_a + 0.4 + 0.3 * k, (8.0, 4.0 if k % 2 == 0 else -4.0), 0.15)
    c.pov.shake = 0.3
    k = kopf("Gabi", GABI_HUG)
    # weit genug seitlich, damit ihr Gesicht neben deinem Kopf zu sehen ist
    c.pov.at(c.t0, k + V((0.3, -1.18, 0.07)), k + V((0.02, 0.0, -0.12)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, k + V((0.27, -1.06, 0.06)), None, max(0.8, c.t1 - c.t0))


@shot("05a_kleinen", "nachbarn", lambda T: T.S("p05"))
def s05a(c):
    """„Am Tisch: die Kleinen. Echt gewachsen.“ – aus deiner Sicht die Tafel entlang: drei Kinder starren dich an,
    Onkel Bernd mit verschränkten Armen."""
    raum(c)
    fs = tafel(c, look="cam")
    fs["Bernd_s"].look(c.t0, "cam", 0.01)
    c.pov.shake = 0.35
    # Schwenk aus deiner Sicht: erst die zwei Kinder links (Nordseite), bei „Echt gewachsen“ rüber zum Kind rechts
    nord = V(((PL["nw"][0][0] + PL["no"][0][0]) / 2, PL["nw"][0][1], 0.95))
    sued = V((PL["sw"][0][0] + 0.15, PL["sw"][0][1], 0.95))
    auge = V((G_SITZ[0] + 0.15, G_SITZ[1], 1.36))
    t_s = c.W("p05", 4)
    c.pov.at(c.t0, auge, nord, 0.01, lens=18)
    c.pov.at(c.t0 + 0.05, auge + V((0.04, 0.0, 0.0)), nord + V((0.1, -0.1, 0)), max(0.3, t_s - c.t0 - 0.1), lens=18)
    c.pov.at(t_s - 0.05, auge + V((0.06, 0.0, 0.0)), sued, 0.7, lens=18)


@shot("05b_gesichter", "nachbarn", lambda T: T.W("p05", 6))
def s05b(c):
    """„Und irgendwie neue Gesichter.“ – du beugst dich ganz nah zum Kind neben dir und kneifst die Augen zusammen,
    das Kind lehnt sich weg."""
    raum(c)
    fs = tafel(c)
    k2 = fs["Kind2_s"]
    k2.bend(c.t0, (-10.0, 0.0), 0.01)
    k2.mund(c.t0, "schock", 0.01)
    g = gamer_sitz(c, look=kopf("Kind2_s"), schwank=0.4)
    g.eyes(c.t0, "schmal", 0.01)
    g.brow(c.t0, "skeptisch", 0.01)
    g.bend(c.t0, (0.0, 0.0), 0.01)
    g.bend(c.t0 + 0.1, (24.0, -26.0), 0.5)
    c.pov.shake = 0.3
    m = (kopf("Gamer_s") + kopf("Kind2_s")) * 0.5
    c.pov.at(c.t0, m + V((0.55, -0.95, 0.12)), m + V((0, 0, -0.08)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, m + V((0.48, -0.82, 0.1)), None, max(0.8, c.t1 - c.t0))


@shot("06a_bernd", "nachbarn", lambda T: T.S("p06"))
def s06a(c):
    """„Onkel Bernd fragt: Wer sind Sie denn?“ – Bernd mit verschränkten Armen und Schnurrbart, er sagt den Satz."""
    raum(c)
    fs = tafel(c)
    b = fs["Bernd_s"]
    b.say(c.W("p06", 3), c.env_teil("p06", 3, 6)[int((c.W("p06", 3) - c.S("p06")) * 30):])
    b.brow(c.t0, "boese", 0.01)
    b.eyes(c.t0, "schmal", 0.01)
    gamer_sitz(c, look=kopf("Bernd_s"))
    c.pov.shake = 0.3
    k = kopf("Bernd_s")
    c.pov.at(c.t0, k + V((-0.25, 0.95, 0.05)), k + V((0, 0, -0.12)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, k + V((-0.21, 0.82, 0.04)), None, max(0.8, c.t1 - c.t0))


@shot("06b_lachen", "nachbarn", lambda T: T.W("p06", 7))
def s06b(c):
    """„Jedes Jahr derselbe Witz. Du lachst. Er nicht.“ – du lachst mit offenem Mund und Kopf im Nacken, Bernd
    verzieht keine Miene."""
    raum(c)
    fs = tafel(c)
    b = fs["Bernd_s"]
    b.brow(c.t0, "boese", 0.01)
    b.eyes(c.t0, "schmal", 0.01)
    g = gamer_sitz(c, look=kopf("Bernd_s"), schwank=0.3)
    g.mund(c.t0, "grinsen", 0.01)
    g.eyes(c.t0, "zu", 0.01)
    t_l = c.W("p06", 11)
    g.mund(t_l - 0.1, "schock", 0.1)
    g.look(t_l - 0.1, None, 0.2)
    for k in range(5):
        g.bend(t_l + 0.25 * k, (-12.0 if k % 2 == 0 else -4.0, 0.0), 0.12)
    c.pov.shake = 0.3
    # Kamera über der Tafel: erst du (lachend), bei „Er nicht.“ Reißschwenk auf Bernds versteinerte Miene
    kam = V((EX + 0.02, EY - 0.12, 1.14))
    t_e = c.W("p06", 13)
    c.pov.at(c.t0, kam, kopf("Gamer_s") + V((0, 0, -0.05)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, kam + V((-0.06, 0.0, 0.0)), None, max(0.3, t_e - c.t0 - 0.2), lens=28)
    c.pov.at(t_e - 0.16, None, kopf("Bernd_s") + V((0, 0, -0.06)), 0.3, lens=30)


@shot("07a_fotos", "nachbarn", lambda T: T.S("p07"))
def s07a(c):
    """„An der Wand: Familienfotos.“ – Fahrt an der Fotowand entlang: die Familie, die Kinder, Oma mit Dackel."""
    raum(c)
    tafel(c)
    gamer_sitz(c, look=None)
    flach(c)
    x = EL.FOTOWAND_X
    c.pov.at(c.t0, (x + 1.15, 1.3, 1.62), (x, 1.55, 1.62), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, (x + 1.15, 2.05, 1.62), (x, 2.25, 1.62), max(0.8, c.t1 - c.t0), lens=26)


@shot("07b_enterbt", "nachbarn", lambda T: T.W("p07", 4))
def s07b(c):
    """„Du bist auf keinem mehr drauf. Enterbt.“ – du drehst dich zur Fotowand um, Hundeblick, Hand aufs Herz."""
    raum(c)
    tafel(c)
    g = gamer_sitz(c, look="cam", schwank=0.2)
    g.eyes(c.t0, "hundeblick", 0.01)
    g.brow(c.t0, "sorge", 0.01)
    g.arm(c.t0, "r", "bauch", 0.01)
    g.bend(c.t0, (0.0, 18.0), 0.01)
    c.pov.shake = 0.3
    k = kopf("Gamer_s")
    c.pov.at(c.t0, k + V((-0.28, -1.05, 0.25)), k + V((0, 0, -0.05)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, k + V((-0.26, -0.9, 0.22)), None, max(0.8, c.t1 - c.t0))


@shot("07c_refrain", "nachbarn", lambda T: T.W("p07", 11))
def s07c(c):
    """„Du bist so fucking high.“ – Totale von oben aus der Ecke: die ganze Tafel starrt, du stopfst Torte; Baum,
    Fenster, Fotowand."""
    raum(c)
    tafel(c)
    g = gamer_sitz(c, look="cam", schwank=1.5, kuchen=True)
    t_h = c.W("p07", 15)
    refrain_schlag(c, g, t_h)
    c.pov.shake = 0.4
    c.pov.at(c.t0, (EX + 1.9, EY - 1.9, 2.25), (EX - 0.4, EY + 0.1, 0.9), 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, (EX + 1.65, EY - 1.65, 2.15), (EX - 0.5, EY + 0.1, 0.95), max(0.5, t_h - c.t0), lens=21)


@shot("08a_dackel", "nachbarn", lambda T: T.S("p08"))
def s08a(c):
    """„Oma hat sich einen Dackel geholt. Der knurrt dich an.“ – aus deiner Sicht nach unten: der Dackel neben deinem
    Stuhl knurrt hoch zu dir."""
    raum(c, dackel=DACKEL_KNURR, knurr=c.W("p08", 6))
    tafel(c)
    c.pov.shake = 0.35
    (dx, dy), _r = DACKEL_KNURR
    k = kopf("Gamer_s")
    c.pov.at(c.t0, k + V((0.1, -0.1, 0.0)), V((dx, dy + 0.16, 0.26)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, k + V((0.1, -0.16, -0.08)), V((dx, dy + 0.2, 0.28)), max(0.8, c.t1 - c.t0), lens=34)


@shot("09a_gabi_telefon", "nachbarn", lambda T: T.S("p09"))
def s09a(c):
    """„Tante Gabi telefoniert ganz leise und guckt dich an.“ – Gabi in der Küchentür, Handy am Ohr, die andere Hand
    vor dem Mund, sie lässt dich nicht aus den Augen."""
    raum(c)
    tafel(c)
    gamer_sitz(c, look=None)
    f = gabi(c, KUECHE, -90.0, look=kopf("Gamer_s"), augen="auf", braue="sorge")
    f.arm(c.t0, "r", "telefon", 0.01)
    f.arm(c.t0, "l", "fluestern", 0.01)
    c.halte("Gabi", "r", "handy", loc=(0.0, -0.03, -0.06), rot=(0, 0, 90))
    f.say(c.S("p09"), c.env_teil("p09", 0, 8) * 0.3)
    c.pov.shake = 0.3
    k = kopf("Gabi", KUECHE)
    c.pov.at(c.t0, k + V((-1.9, 0.55, -0.08)), k + V((0, 0, -0.15)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, k + V((-1.6, 0.45, -0.06)), None, max(0.8, c.t1 - c.t0))


@shot("09b_winken", "nachbarn", lambda T: T.W("p09", 9))
def s09b(c):
    """„Bestimmt mit Mama.“ – du winkst ihr fröhlich mit dem Kuchen zu."""
    raum(c)
    tafel(c)
    g = gamer_sitz(c, look=kopf("Gabi", KUECHE), schwank=0.6)
    g.mund(c.t0, "grinsen", 0.01)
    g.eyes(c.t0, "halb", 0.01)
    g.arm(c.t0, "l", "winken", 0.01)
    c.wackel("Gamer_s_hand_l", 1, c.t0, c.t1, 22.0, 3.2)
    g.arm(c.t0, "r", "essen", 0.01)
    kuchen_hand(c, "Gamer_s")
    c.pov.shake = 0.3
    k = kopf("Gamer_s")
    c.pov.at(c.t0, k + V((1.05, 0.38, 0.05)), k + V((0, 0, -0.1)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, k + V((0.92, 0.33, 0.05)), None, max(0.8, c.t1 - c.t0))


@shot("09c_handy", "nachbarn", lambda T: T.W("p09", 12))
def s09c(c):
    """„Dann klingelt dein Handy: Mama.“ – dein Handy neben dem Teller vibriert: Mama ruft an …"""
    raum(c)
    tafel(c)
    # rechte Hand isst Kuchen (lag sonst genau auf dem Handy)
    gamer_sitz(c, look=V((G_SITZ[0] + 0.42, G_SITZ[1] - 0.22, TZ)), kuchen=True)
    p = V((G_SITZ[0] + 0.42, G_SITZ[1] - 0.22, TZ + 0.008))
    c.halte("Gamer_s", "welt", "handy", bild="handy_anruf.png", loc=tuple(p), rot=(-90, 0, 90))
    c.wackel("handhandy_Gamer_s_welt", 2, c.W("p09", 13) - 0.05, c.t1 + 0.3, 4.0, 17.0)
    flach(c)
    c.pov.at(c.t0, p + V((0.2, -0.05, 0.42)), p + V((0.01, 0, 0)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, p + V((0.16, -0.04, 0.35)), None, max(0.8, c.t1 - c.t0))


# ================================================================== Mama ruft an
@shot("10a_schatz", "nachbarn", lambda T: T.S("k01"))
def s10a(c):
    """Mama: „Schatz… wo bleibst du denn? Wir sitzen alle bei Oma.“ – Handy am Ohr, Kuchen im Mund, du verstehst
    nicht ganz; hinter dir das Fenster."""
    raum(c)
    tafel(c)
    g = gamer_sitz(c, look=None, schwank=0.8)
    g.eyes(c.t0, "halb", 0.01)
    g.arm(c.t0, "r", "telefon", 0.01)
    c.halte("Gamer_s", "r", "handy", loc=(0.0, -0.03, -0.06), rot=(0, 0, 90))
    g.brow(c.W("k01", 5), "sorge", 0.3)
    c.pov.shake = 0.3
    k = kopf("Gamer_s")
    c.pov.at(c.t0, k + V((0.95, -0.3, 0.02)), k + V((0, 0, -0.1)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, k + V((0.82, -0.26, 0.02)), None, max(0.8, c.t1 - c.t0))


@shot("10b_sitz_doch", "nachbarn", lambda T: T.S("p10"))
def s10b(c):
    """„Du sagst: Ich sitz doch bei Oma.“ – du sprichst ins Handy und zeigst mit dem Daumen zur Küche."""
    raum(c)
    tafel(c)
    g = gamer_sitz(c, look="cam", schwank=0.6)
    g.eyes(c.t0, "halb", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    g.arm(c.t0, "r", "telefon", 0.01)
    c.halte("Gamer_s", "r", "handy", loc=(0.0, -0.03, -0.06), rot=(0, 0, 90))
    g.arm(c.W("p10", 4), "l", "zeigen", 0.3)
    g.mund(c.W("p10", 2) - 0.05, "normal", 0.05)
    g.say(c.W("p10", 2), c.env_teil("p10", 2, 6)[int((c.W("p10", 2) - c.S("p10")) * 30):])
    c.pov.shake = 0.3
    k = kopf("Gamer_s")
    c.pov.at(c.t0, k + V((1.0, 0.42, 0.06)), k + V((0, 0, -0.12)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, k + V((0.88, 0.37, 0.05)), None, max(0.8, c.t1 - c.t0))


@shot("10c_oma_kommt", "nachbarn", lambda T: T.W("p10", 7))
def s10c(c):
    """„Sie bringt gerade den Kaffee.“ – aus der Küche kommt eine Oma mit der Kaffeekanne, der Dackel läuft ihr
    entgegen. (Wer die Serie kennt: DIE Oma.)"""
    raum(c, dackel=((OMA_STOP[0] - 0.55, OMA_STOP[1] + 0.25), -70.0))
    tafel(c, look=V((KUECHE[0], KUECHE[1], 1.5)))
    gamer_sitz(c, look=None)
    f = oma(c, KUECHE, -90.0, look=None, augen="wach")
    f.move(c.t0, c.t0 + 1.6, (OMA_STOP[0], OMA_STOP[1], 0.0), walk=True)
    f.arm(c.t0, "r", "tuete", 0.01)
    kanne_hand(c, "Oma", "r")
    f.mund(c.t0, "grinsen", 0.01)
    c.pov.shake = 0.3
    c.pov.at(c.t0, (0.35, 1.75, 1.48), V((KUECHE[0] - 0.4, KUECHE[1], 1.25)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, (0.55, 1.8, 1.47), V((OMA_STOP[0], OMA_STOP[1], 1.2)), max(0.8, c.t1 - c.t0))


@shot("11a_oma_kreuz", "nachbarn", lambda T: T.S("k02"))
def s11a(c):
    """Mama: „Schatz… Oma sitzt neben mir.“ – nah: Oma sieht dich, erstarrt und bekreuzigt sich, die Kanne in der
    anderen Hand."""
    raum(c, dackel=((OMA_STOP[0] - 0.4, OMA_STOP[1] - 0.3), -110.0))
    tafel(c, look=kopf("Oma", OMA_STOP))
    gamer_sitz(c, look=None)
    f = oma(c, OMA_STOP, augen="riesig", mund="schock", braue="schreck")
    f.arm(c.t0, "l", "tuete", 0.01)
    kanne_hand(c, "Oma", "l")
    bekreuzigen(f, c.t0 + 0.15, "r", dt=0.22)
    c.pov.shake = 0.3
    k = kopf("Oma", OMA_STOP)
    d = richtung(heading(OMA_STOP, G_SITZ))
    c.pov.at(c.t0, k + d * 1.0 + V((0, -0.25, -0.02)), k + V((0, 0, -0.14)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, k + d * 0.86 + V((0, -0.22, -0.02)), None, max(0.8, c.t1 - c.t0))


@shot("11b_erkenntnis", "nachbarn", lambda T: T.W("k02", 3))
def s11b(c):
    """„… neben mir.“ – du, Handy am Ohr: die Augen gehen auf, der Mund bleibt offen."""
    raum(c)
    tafel(c)
    g = gamer_sitz(c, look="cam", schwank=0.0)
    g.arm(c.t0, "r", "telefon", 0.01)
    c.halte("Gamer_s", "r", "handy", loc=(0.0, -0.03, -0.06), rot=(0, 0, 90))
    g.eyes(c.t0, "halb", 0.01)
    g.eyes(c.t0 + 0.25, "riesig", 0.12)
    g.mund(c.t0 + 0.25, "schock", 0.12)
    c.pov.stoss(c.t0 + 0.25, 0.01, 0.5)
    c.pov.shake = 0.2
    k = kopf("Gamer_s")
    c.pov.at(c.t0, k + V((0.72, 0.1, 0.02)), k + V((0, 0, -0.04)), 0.01, lens=32)
    c.pov.at(c.t0 + 0.05, k + V((0.58, 0.08, 0.02)), None, max(0.8, c.t1 - c.t0))


@shot("12a_nummer", "nachbarn", lambda T: T.S("p11"))
def s12a(c):
    """„Oma wohnt in der 31. Du bist in der 13.“ – draußen: Fahrt auf das Schild 13 neben der Tür."""
    raum(c, dackel=None)
    flach(c)
    c.pov.at(c.t0, (1.75, -1.6, 1.62), (0.99, -0.03, 1.84), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, (1.32, -0.82, 1.78), (0.99, -0.03, 1.84), max(0.8, c.t1 - c.t0), lens=34)


@shot("12b_blaulicht", "nachbarn", lambda T: T.W("p11", 10))
def s12b(c):
    """„Und Tante Gabi hat nicht mit Mama telefoniert.“ – wie im ersten Bild: hinter dir blinkt das Fenster blau, alle
    drehen sich zum Fenster, du erstarrst mit dem Handy am Ohr."""
    t_b = c.t0 + 0.05
    raum(c, blau=t_b)
    tafel(c, look=V((EL.RAUM[0], 3.8, 1.5)), augen="riesig")
    g = gamer_sitz(c, look="cam", schwank=0.2)
    g.eyes(c.t0, "riesig", 0.01)
    g.mund(c.t0, "schock", 0.01)
    g.arm(c.t0, "r", "telefon", 0.01)
    c.halte("Gamer_s", "r", "handy", loc=(0.0, -0.03, -0.06), rot=(0, 0, 90))
    c.pov.shake = 0.4
    k = kopf("Gamer_s")
    c.pov.at(c.t0, (EX + 1.3, EY + 0.06, 1.3), k + V((0.0, 0.15, -0.1)), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, (EX + 1.0, EY + 0.06, 1.32), k + V((0.0, 0.15, -0.06)), max(0.8, c.t1 - c.t0), lens=23)


@shot("12c_gabi", "nachbarn", lambda T: T.W("p11", 13))
def s12c(c):
    """„… hat nicht mit Mama telefoniert.“ – Gabi in der Küchentür, Arme verschränkt, zufrieden; blaues Licht."""
    t_b = c.t0 - 0.3
    raum(c, blau=t_b)
    tafel(c)
    gamer_sitz(c, look=None)
    f = gabi(c, KUECHE, -90.0, look="cam", augen="schmal", mund="grinsen", braue="boese")
    f.arm(c.t0, "beide", "verschraenkt", 0.01)
    c.pov.shake = 0.3
    k = kopf("Gabi", KUECHE)
    c.pov.at(c.t0, k + V((-1.35, 0.3, -0.05)), k + V((0, 0, -0.18)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, k + V((-1.15, 0.26, -0.04)), None, max(0.8, c.t1 - c.t0))


@shot("13a_stueck", "nachbarn", lambda T: T.S("p12"))
def s13a(c):
    """„Du nimmst noch ein Stück. Für den Weg.“ – du nimmst dir seelenruhig noch ein Stück vom Teller und steckst es in
    die Hoodie-Tasche; Blaulicht."""
    raum(c, blau=c.t0 - 0.2)
    tafel(c)
    g = gamer_sitz(c, look=V((G_SITZ[0] + 0.55, G_SITZ[1], TZ)), schwank=0.6)
    g.eyes(c.t0, "halb", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    g.arm(c.t0, "r", "tisch", 0.01)
    kuchen_hand(c, "Gamer_s")
    t_w = c.W("p12", 5)
    g.arm(t_w - 0.2, "r", "bauch", 0.35)
    g.look(t_w - 0.2, "cam", 0.3)
    c.pov.shake = 0.3
    k = kopf("Gamer_s")
    c.pov.at(c.t0, k + V((0.95, -0.45, 0.0)), k + V((0.1, 0, -0.3)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, k + V((0.82, -0.4, 0.0)), k + V((0.05, 0, -0.22)), max(0.8, c.t1 - c.t0))


@shot("13b_refrain", "nachbarn", lambda T: T.W("p12", 8))
def s13b(c):
    """„Du bist so fucking high.“ – draußen vor der Tür im Schnee, Kuchen in der Hand, Blaulicht; hinter dir Gabi
    in der Tür. Auf „high“ Augen riesig, Grinsen."""
    raum(c, tuer=100.0, blau=c.t0 - 0.1, dackel=None)
    f = gabi(c, GABI_TUER, 0.0, look=kopf("Gamer", G_TUER), augen="schmal", braue="boese")
    f.arm(c.t0, "beide", "verschraenkt", 0.01)
    g = gamer(c, (0.15, -1.15), 180.0 + 160.0, look="cam", schwank=1.4)
    g.eyes(c.t0, "halb", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    g.arm(c.t0, "r", "essen", 0.01)
    kuchen_hand(c, "Gamer")
    t_h = c.W("p12", 12)
    refrain_schlag(c, g, t_h)
    c.pov.shake = 0.5
    k = kopf("Gamer", (0.15, -1.15))
    c.pov.at(c.t0, k + V((0.35, -1.0, 0.0)), k + V((0, 0, -0.1)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, k + V((0.3, -0.85, 0.0)), None, max(0.5, t_h - c.t0), lens=27)


# ================================================================== Familienfotos für die Fotowand (nur mit FOTOS=1)
# EGL_PLATFORM=surfaceless FOTOS=1 bl/bin/python render_shot.py standbild foto_1:0.5 build build/foto_1.png
# (danach mitte zuschneiden: python3 fotos_schneiden.py); die Fotos zeigen nur die Familie aus Nummer 13, nie dich.
SOFA_Y = EL.SOFA[1] - 0.12
if os.environ.get("FOTOS"):
    def _foto_licht(c):
        raum(c, dackel=None)
        flach(c)
        c.pov.shake = 0.0

    def _sofa(c, wer, augen="wach"):
        out = {}
        for nm, x in wer:
            f = figur(c, nm, (x, SOFA_Y), 0.0, look="cam", mund="grinsen", augen=augen)
            f.idle = 0.0
            f.arm(c.t0, "beide", "sitzen", 0.01)
            out[nm] = f
        return out

    @shot("foto_1", "nachbarn", lambda T: 100.0)
    def f1(c):
        """Familienfoto auf dem Sofa: Bernd mit den drei Kindern, Gabi und Oma stehen dahinter."""
        _foto_licht(c)
        _sofa(c, (("Kind1_s", 0.05), ("Bernd_s", 0.62), ("Kind2_s", 1.18), ("Kind3_s", 1.62)))
        for nm, p in (("Gabi", (0.35, 6.42)), ("Oma", (1.35, 6.42))):
            f = figur(c, nm, p, 0.0, look="cam", mund="grinsen", augen="wach")
            f.idle = 0.0
        c.pov.at(c.t0, (0.82, 3.55, 1.25), (0.82, 6.0, 1.05), 0.01, lens=21)

    @shot("foto_2", "nachbarn", lambda T: 101.0)
    def f2(c):
        """Oma mit Dackel (hochkant)."""
        raum(c, dackel=((-0.95, 5.45), -25.0))      # neben dem Sofa, ohne Couchtisch davor
        flach(c)
        c.pov.shake = 0.0
        f = figur(c, "Oma", (-1.3, 5.7), 0.0, look="cam", mund="grinsen", augen="wach")
        f.idle = 0.0
        c.pov.at(c.t0, (-1.15, 3.5, 1.0), (-1.15, 5.6, 0.92), 0.01, lens=25)

    @shot("foto_3", "nachbarn", lambda T: 102.0)
    def f3(c):
        """Gabi und Bernd (sie steht neben ihm, er sitzt)."""
        _foto_licht(c)
        _sofa(c, (("Bernd_s", 0.95),))
        f = figur(c, "Gabi", (0.42, 6.38), 0.0, look="cam", mund="grinsen", augen="wach")
        f.idle = 0.0
        c.pov.at(c.t0, (0.75, 4.25, 1.35), (0.75, 6.1, 1.3), 0.01, lens=32)

    @shot("foto_4", "nachbarn", lambda T: 103.0)
    def f4(c):
        """Die drei Kinder auf dem Sofa."""
        _foto_licht(c)
        _sofa(c, (("Kind1_s", 0.3), ("Kind2_s", 0.82), ("Kind3_s", 1.34)))
        c.pov.at(c.t0, (0.82, 4.4, 0.98), (0.82, 6.0, 0.92), 0.01, lens=22)

    @shot("foto_5", "nachbarn", lambda T: 104.0)
    def f5(c):
        """Alle vor der Haustür mit der 13 (Winter)."""
        raum(c, dackel=((0.75, -0.75), 0.0))
        flach(c)
        c.pov.shake = 0.0
        for nm, p in (("Gabi", (-0.55, -0.5)), ("Oma", (0.4, -0.55))):
            f = figur(c, nm, p, 0.0, look="cam", mund="grinsen", augen="wach")
            f.idle = 0.0
        c.pov.at(c.t0, (0.15, -4.2, 1.2), (0.15, -0.3, 1.05), 0.01, lens=24)
