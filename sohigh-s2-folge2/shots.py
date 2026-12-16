"""Einstellungen für SO HIGH · Staffel 2, Folge 2 „Der Follower“ (schnelle Schnitte, etwa ein Bild je Satz).

Rezept („Die Hose“, „Der Tierarzt“): Der Witz geht auf dich, alle anderen haben es längst verstanden.
- Erstes Bild = stärkstes Bild: du ganz nah mit roten Augen im Bus, das Handy leuchtet dir ins Gesicht.
- Faire Hinweise: Er zeigt einen Dienstausweis (PRÜFDIENST), die Oma hält sofort ihren Fahrschein hoch, an der Tür
  klebt „Ohne gültigen Fahrschein: 60 €“, er hat ein Prüfgerät.
- Pointe: „Junge… ich bin Kontrolleur.“, dann „Der Bus ist gefahren.“ (hinter euch fährt der Bus vorbei), abends sitzt
  er bei dir auf dem Bett und schaut deinen Stream. Zum Schluss schaut er in die Kamera: „Folgen Sie ihm schon?“
Kopfmitten (geschätzt wie Folge 1): stehend du 1,65, er 1,72; sitzend du 1,29, Oma 1,24.
"""
import math

from mathutils import Vector

import set_bus as B
import set_zimmer as Z

SHOTS = []
V = Vector
WEG = B.VERSTECK
HANDY_DREH = 229.0   # Handybild in der Ebene drehen (Blick aus deinen Augen)


def shot(sid, set_, start, **kw):
    def deco(fn):
        SHOTS.append(dict(id=sid, set=set_, start=start, fn=fn, **kw))
        return fn
    return deco


def heading(frm, to):
    dx, dy = to[0] - frm[0], to[1] - frm[1]
    return math.degrees(math.atan2(dx, -dy))


KZ = {"Gamer": 1.65, "Gamer_s": 1.29, "Oma_s": 1.24, "Kontrolleur": 1.72, "Kontrolleur_s": 1.34, "Typ_s": 1.31,
      "Mutter_s": 1.26}
G_SITZ = B.GAMER_SITZ
OMA = B.OMA_SITZ
K_GANG = (-0.72, 0.02)                     # er steht im Gang vor eurem Viererplatz
K_START = (2.6, -0.05)                     # von hier kommt er durch den Gang
AX, AY = B.AUSSEN
G_HALT = (AX - 4.4, AY - 1.25)             # du an der Haltestelle (Blick +X zu ihm)
K_HALT = (AX - 3.45, AY - 1.25)            # er (Blick −X zu dir)
TUER_A = ((B.TUER_AUSSEN_X[0] + B.TUER_AUSSEN_X[1]) / 2, B.BUS_AUSSEN[1] - B.BUS_BREITE / 2)
Z_G = (Z.SITZ[0], Z.SITZ[1])               # du am Schreibtisch (Blick +Y)
Z_K = (-1.12, -0.62)                       # er auf der Bettkante (Blick zu dir)
Z_KZ = 0.06                                # Bett etwas höher als ein Stuhl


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


def refrain_schlag(c, g, t_h):
    g.eyes(t_h - 0.05, "riesig", 0.08)
    g.mund(t_h - 0.05, "grinsen", 0.1)
    c.pov.stoss(t_h, 0.012, 0.5)


def flach(c):
    c.pov.shake = 0.25


KARTE = dict(hinhalten=dict(rot=(90, 0, 0), loc=(0.0, -0.055, -0.07)),     # steht auf der Hand, Bild nach vorn
             hochhalten=dict(rot=(180, 0, 0), loc=(0.0, 0.025, -0.08)))    # vor den Fingern, Bild vom Halter weg


def karte(c, nm, seite, pose, tex, groesse=(0.16, 0.105), t=None, dur=0.3):
    """Karte/Ausweis/Fahrschein so in der Hand, dass das Bild zum Gegenüber zeigt."""
    c.a[nm].arm(c.t0 if t is None else t, seite, pose, 0.01 if t is None else dur)
    c.halte(nm, seite, "zettel", tex=tex, groesse=groesse, **KARTE[pose])


def weg_aus_hand(c, nm, art):
    c.haende = [h for h in c.haende if not (h[0] == nm and h[2] == art)]


GERAET = dict(lesen=(-50.0, 0.0, 0.0),          # Gerät steht in der Hand, Bildschirm zu seinem Gesicht
              zeigen=(58.5, -40.5, -0.8))       # Gerät liegt flach vor ihm, Bildschirm schräg zu dir (zum Unterschreiben)


def geraet(c, nm, tex, art="lesen", seite="l"):
    c.a[nm].arm(c.t0, seite, "handy_schauen", 0.01)
    c.halte(nm, seite, "geraet", tex=tex, rot=GERAET[art], gegenueber=(art == "zeigen"))


def achse(a):
    """Euler (Grad) für ein Objekt, dessen lokale Z-Achse in Richtung a zeigen soll."""
    e = V(a).normalized().to_track_quat("Z", "Y").to_euler("XYZ")
    return tuple(math.degrees(x) for x in e)


# ------------------------------------------------------------------ Bausteine je Ort
def fahrt(c, v=7.0):
    """Draußen ziehen die Häuser vorbei (der Bus fährt in +X, die Welt in −X)."""
    x0 = -v * (c.t0 % 9.0)
    c.schieb("bus_draussen", [(c.t0 - 0.05, (x0, 0, 0)), (c.t1 + 0.6, (x0 - v * (c.t1 + 0.65 - c.t0), 0, 0))],
             ease="lin")
    c.pov.shake = max(c.pov.shake, 0.45)


def bus_aussen_weg(c):
    c.schieb("bus_aussen", [(c.t0, WEG)])


def viererplatz(c, look_g="cam", look_o=None, oma_ticket=False):
    """Du am Fenster, die Oma am Gang (beide Blick +X), hinten und vorn weitere Fahrgäste."""
    fahrt(c)
    bus_aussen_weg(c)
    g = figur(c, "Gamer_s", G_SITZ, 90.0, look=look_g)
    g.schwank = 1.3
    g.arm(c.t0, "beide", "sitzen", 0.01)
    o = figur(c, "Oma_s", OMA, 90.0, look=look_o if look_o is not None else kopf("Gamer_s", G_SITZ) + V((0.2, 0, 0)),
              augen="schmal", braue="skeptisch")
    o.idle = 0.4
    o.arm(c.t0, "beide", "sitzen", 0.01)
    t = figur(c, "Typ_s", (-3.35, -0.86), 90.0, look=None)
    t.arm(c.t0, "beide", "sitzen", 0.01)
    t.idle = 0.5
    m = figur(c, "Mutter_s", (3.1, 0.42), 90.0, look=None)
    m.arm(c.t0, "beide", "sitzen", 0.01)
    m.idle = 0.5
    return g, o


def kontrolleur(c, pos, rot, look=None, karte_brust=True):
    k = figur(c, "Kontrolleur", pos, rot, look=look, augen="schmal", braue="neutral")
    k.idle = 0.35
    k.arm(c.t0, "beide", "stehen", 0.01)
    if karte_brust:
        c.halte("Kontrolleur", "torso", "zettel", tex="dienstausweis.png", groesse=(0.085, 0.056),
                loc=(0.07, -0.135, 0.17), rot=(0, 0, 0))
    return k


def haltestelle(c, bus=False, tueren_offen=False):
    if bus:
        c.schieb("bus_aussen", [(c.t0, (B.BUS_AUSSEN[0], B.BUS_AUSSEN[1], 0.0))])
        c.skal("bus_tueren", [(c.t0, 0.001 if tueren_offen else 1.0)])
    else:
        bus_aussen_weg(c)
    c.schieb("bus_draussen", [(c.t0, WEG)])


def zimmer(c):
    c.schieb("stiefel", [(c.t0, WEG)])
    c.skal("zimmerbaum", [(c.t0, 0.001)])
    c.skal("zimmerbaum_deko", [(c.t0, 0.001)])
    g = figur(c, "Gamer_s", Z_G, 180.0, look=V((0.36, 1.8, 1.13)), augen="halb")
    g.arm(c.t0, "beide", "tisch", 0.01)
    g.schwank = 1.0
    k = figur(c, "Kontrolleur_s", Z_K, heading(Z_K, Z_G), look=V((0.1, 0.3, 1.0)), augen="halb", z=Z_KZ)
    k.arm(c.t0, "beide", "sitzen", 0.01)
    k.arm(c.t0, "r", "handy_schauen", 0.01)
    c.halte("Kontrolleur_s", "r", "handy", bild="handy_stream8.png")
    c.halte("Kontrolleur_s", "torso", "zettel", tex="dienstausweis.png", groesse=(0.085, 0.056),
            loc=(0.07, -0.135, 0.17), rot=(0, 0, 0))
    k.idle = 0.3
    return g, k


# ================================================================== Tag sechzehn: im Bus
@shot("01a_refrain", "bus", lambda T: 0.0, hq=True)
def s01a(c):
    """Erstes Bild: du ganz nah im Bus, rote Augen, das Handy leuchtet dir ins Gesicht. Auf „high“ reißt du die Augen
    auf, die Kamera fährt an dich heran."""
    g, o = viererplatz(c)
    g.eyes(c.t0, "leer", 0.01)
    g.arm(c.t0, "r", "handy_schauen", 0.01)
    c.halte("Gamer_s", "r", "handy", bild="handy_stream7.png")
    t_h = c.W("p01", 4)
    refrain_schlag(c, g, t_h)
    k = kopf("Gamer_s", G_SITZ)
    c.pov.at(c.t0, k + V((1.05, -0.12, -0.02)), k + V((0, 0, -0.2)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, k + V((0.62, -0.06, 0.0)), k + V((0, 0, -0.1)), max(0.5, t_h - c.t0), lens=27)


@shot("01b_bus", "bus", lambda T: T.W("p01", 5))
def s01b(c):
    """„Tag sechzehn ohne Schlaf.“ – du am Fenster, die Oma neben dir, draußen zieht die Stadt vorbei."""
    g, o = viererplatz(c, look_g=V((-0.4, 1.3, 1.1)))
    g.eyes(c.t0, "halb", 0.01)
    g.arm(c.t0, "r", "handy_schauen", 0.01)
    c.halte("Gamer_s", "r", "handy", bild="handy_stream7.png")
    c.pov.at(c.t0, (-0.15, -0.25, 1.55), (-1.4, 0.68, 1.08), 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, (-0.25, -0.2, 1.5), None, max(0.8, c.t1 - c.t0), lens=21)


@shot("01c_handy", "bus", lambda T: T.W("p01", 9))
def s01c(c):
    """„Du streamst seit drei Jahren. Sieben Zuschauer. Einer davon ist Mama.“ – aus deinen Augen aufs Handy:
    LIVE, 7 Zuschauer, im Chat schreibt Mama."""
    g, o = viererplatz(c, look_g=V((-1.11, 0.82, 0.93)))
    g.eyes(c.t0, "halb", 0.01)
    g.arm(c.t0, "r", "handy_schauen", 0.01)
    c.halte("Gamer_s", "r", "handy", bild="handy_stream7.png", rot=(0, HANDY_DREH, 0))
    c.pov.shake = 0.5
    c.pov.at(c.t0, (-1.2, 0.832, 1.04), (-1.141, 0.824, 0.904), 0.01, lens=13.5)   # Handy oben, Chat über dem Untertitel
    c.pov.at(c.t0 + 0.05, (-1.19, 0.831, 1.03), None, max(0.8, c.t1 - c.t0), lens=14.5)


@shot("02a_mann", "bus", lambda T: T.S("p02"))
def s02a(c):
    """„Heute im Bus kommt ein Mann direkt auf dich zu.“ – Blick durch den Gang: Er steht auf und kommt auf dich zu."""
    g, o = viererplatz(c, look_g=V((2.5, 0.0, 1.6)))
    g.eyes(c.t0, "halb", 0.01)
    k = kontrolleur(c, K_START, -90.0, look=kopf("Gamer_s", G_SITZ))
    k.move(c.t0 + 0.1, c.t1 + 0.4, (K_GANG[0] + 0.5, K_GANG[1], 0.0), walk=True, rot=-90.0)
    c.pov.at(c.t0, (-1.15, 0.62, 1.38), (2.2, -0.05, 1.45), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, (-1.1, 0.6, 1.36), None, max(0.8, c.t1 - c.t0), lens=27)


@shot("03a_karte", "bus", lambda T: T.S("p03"))
def s03a(c):
    """„Er zeigt dir seinen Fanausweis.“ – er hält dir den Dienstausweis hin (PRÜFDIENST), aus deiner Sicht."""
    g, o = viererplatz(c, look_g=kopf("Kontrolleur", K_GANG))
    k = kontrolleur(c, K_GANG, heading(K_GANG, G_SITZ), look=kopf("Gamer_s", G_SITZ), karte_brust=False)
    karte(c, "Kontrolleur", "r", "hinhalten", "dienstausweis.png", t=c.t0 + 0.05, dur=0.35)
    c.pov.at(c.t0, (-1.25, 0.74, 1.3), (-0.84, 0.34, 1.55), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, (-1.22, 0.72, 1.31), None, max(0.8, c.t1 - c.t0), lens=24)


@shot("04a_oma", "bus", lambda T: T.S("p04"))
def s04a(c):
    """„Die Oma neben dir hält ihm einen Zettel hin. Auch ein Fan.“ – die Oma hält stolz ihren Fahrschein hoch, du
    schaust sie mitleidig an, er beachtet sie nicht."""
    kk = kopf("Kontrolleur", K_GANG)
    g, o = viererplatz(c, look_g=kk, look_o=kk)
    o.eyes(c.t0, "wach", 0.01)
    o.brow(c.t0, "neutral", 0.01)
    t_z = c.W("p04", 4)
    karte(c, "Oma_s", "r", "hochhalten", "fahrschein_oma.png", groesse=(0.09, 0.12), t=t_z - 0.1, dur=0.35)
    g.look(c.W("p04", 9), kopf("Oma_s", OMA), 0.3)
    g.brow(c.W("p04", 9), "sorge", 0.3)
    k = kontrolleur(c, K_GANG, heading(K_GANG, G_SITZ), look=kopf("Gamer_s", G_SITZ))
    c.pov.at(c.t0, (-0.2, 0.42, 1.3), (-1.3, 0.55, 1.2), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, (-0.25, 0.43, 1.29), None, max(0.8, c.t1 - c.t0), lens=25)


@shot("04b_nurdich", "bus", lambda T: T.W("p04", 12))
def s04b(c):
    """„Er will aber nur dich.“ – er starrt dich von oben an, ganz ruhig."""
    g, o = viererplatz(c, look_g=kopf("Kontrolleur", K_GANG))
    k = kontrolleur(c, K_GANG, heading(K_GANG, G_SITZ), look=kopf("Gamer_s", G_SITZ))
    k.eyes(c.t0, "schmal", 0.01)
    kk = kopf("Kontrolleur", K_GANG)
    c.pov.at(c.t0, (-1.18, 0.55, 1.25), kk + V((0, 0, -0.05)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, (-1.1, 0.5, 1.28), None, max(0.8, c.t1 - c.t0), lens=34)


@shot("05a_vorzeigen", "bus", lambda T: T.S("k01"))
def s05a(c):
    """„Haben Sie was zum Vorzeigen?“ – er, das Prüfgerät in der Hand, aus deiner Sicht von unten."""
    g, o = viererplatz(c, look_g=kopf("Kontrolleur", K_GANG))
    k = kontrolleur(c, K_GANG, heading(K_GANG, G_SITZ), look=kopf("Gamer_s", G_SITZ))
    geraet(c, "Kontrolleur", "geraet_name.png")
    kk = kopf("Kontrolleur", K_GANG)
    c.pov.at(c.t0, (-1.25, 0.74, 1.28), kk + V((0, 0, -0.2)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, (-1.22, 0.72, 1.29), None, max(0.8, c.t1 - c.t0), lens=26)


@shot("05b_stream", "bus", lambda T: T.S("p05"))
def s05b(c):
    """„Du zeigst ihm deinen Stream.“ – über seine Schulter: Du hältst ihm stolz dein Handy hin."""
    kk = kopf("Kontrolleur", K_GANG)
    g, o = viererplatz(c, look_g=kk)
    g.arm(c.t0 + 0.05, "r", "hinhalten", 0.3)
    c.halte("Gamer_s", "r", "handy", bild="handy_stream7.png", rot=(90, 0, 0), loc=(0.0, -0.08, -0.05))
    g.mund(c.t0 + 0.2, "grinsen", 0.2)
    g.eyes(c.t0, "wach", 0.01)
    k = kontrolleur(c, K_GANG, heading(K_GANG, G_SITZ), look=V((-0.93, 0.6, 1.2)))
    c.pov.at(c.t0, (0.05, -0.12, 1.72), (-0.95, 0.62, 1.22), 0.01, lens=32)
    c.pov.at(c.t0 + 0.05, (0.02, -0.1, 1.71), None, max(0.8, c.t1 - c.t0), lens=34)


@shot("05c_sprachlos", "bus", lambda T: T.W("p05", 5))
def s05c(c):
    """„Er ist sprachlos.“ – sein Gesicht, ganz leer."""
    g, o = viererplatz(c, look_g=kopf("Kontrolleur", K_GANG))
    k = kontrolleur(c, K_GANG, heading(K_GANG, G_SITZ), look=kopf("Gamer_s", G_SITZ))
    k.eyes(c.t0, "leer", 0.01)
    geraet(c, "Kontrolleur", "geraet_name.png")
    kk = kopf("Kontrolleur", K_GANG)
    c.pov.at(c.t0, (-1.12, 0.45, 1.4), kk, 0.01, lens=34)
    c.pov.at(c.t0 + 0.05, (-1.05, 0.4, 1.45), None, max(0.8, c.t1 - c.t0), lens=38)


@shot("06a_aussteigen", "bus", lambda T: T.S("k02"))
def s06a(c):
    """„Sie steigen jetzt mit mir aus.“ – er zeigt zur Tür, hinter ihm der Aufkleber „Ohne gültigen Fahrschein: 60 €“."""
    g, o = viererplatz(c, look_g=kopf("Kontrolleur", K_GANG))
    k = kontrolleur(c, K_GANG, heading(K_GANG, G_SITZ), look=kopf("Gamer_s", G_SITZ))
    k.arm(c.t0 + 0.15, "r", "zeigen", 0.3)
    k.look(c.t0 + 0.15, V((1.3, -1.25, 1.5)), 0.3)
    k.look(c.t0 + 0.8, kopf("Gamer_s", G_SITZ), 0.3)
    c.pov.at(c.t0, (-1.25, 0.72, 1.3), (0.4, -0.55, 1.5), 0.01, lens=20)
    c.pov.at(c.t0 + 0.05, (-1.2, 0.7, 1.3), None, max(0.8, c.t1 - c.t0), lens=21)


# ================================================================== an der Haltestelle
@shot("06b_privat", "bus", lambda T: T.S("p06"))
def s06b(c):
    """„Er will dich privat treffen.“ – draußen: Ihr steigt aus, du zuerst, er direkt hinter dir. Auf „high“ fährt die
    Kamera an dein Grinsen heran."""
    haltestelle(c, bus=True, tueren_offen=True)
    tx, ty = TUER_A
    g = figur(c, "Gamer", (tx - 0.1, ty + 0.25), 0.0, look="cam", augen="wach")
    g.move(c.t0 + 0.05, c.t0 + 1.2, (tx - 0.4, ty - 1.2, 0.0), walk=True, rot=-20.0)
    g.mund(c.t0 + 0.3, "grinsen", 0.2)
    k = kontrolleur(c, (tx + 0.3, ty + 0.5), 0.0, look=kopf("Gamer", (tx - 0.4, ty - 1.2)))
    k.move(c.t0 + 0.4, c.t0 + 1.6, (tx + 0.35, ty - 0.75, 0.0), walk=True, rot=-20.0)
    t_h = c.W("p06", 9)
    refrain_schlag(c, g, t_h)
    c.pov.at(c.t0, (tx + 1.3, ty - 3.6, 1.55), (tx - 0.1, ty - 0.6, 1.4), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, (tx + 0.9, ty - 3.2, 1.55), (tx - 0.3, ty - 1.1, 1.5), max(0.8, t_h - 0.3 - c.t0), lens=26)
    c.pov.at(t_h - 0.25, (tx - 0.2, ty - 2.3, 1.6), kopf("Gamer", (tx - 0.4, ty - 1.2)), 0.45, lens=30)


@shot("07a_follower", "bus", lambda T: T.S("p07"))
def s07a(c):
    """„Er geht hinter dir her. Überallhin. Dein erster echter Follower.“ – du gehst stolz voran, er direkt hinter dir,
    die Kamera fährt rückwärts vor euch her."""
    haltestelle(c)
    y = AY - 1.25
    g = figur(c, "Gamer", (AX + 2.4, y), -90.0, look="cam", augen="wach", mund="grinsen")
    g.arm(c.t0, "beide", "posen", 0.01)
    g.move(c.t0, c.t1 + 0.4, (AX - 1.6, y, 0.0), walk=True, rot=-90.0)
    k = kontrolleur(c, (AX + 3.3, y + 0.05), -90.0, look=kopf("Gamer", (AX + 1.0, y)))
    geraet(c, "Kontrolleur", "geraet_name.png")
    k.move(c.t0, c.t1 + 0.4, (AX - 0.7, y + 0.05, 0.0), walk=True, rot=-90.0)
    flach(c)
    d = c.t1 + 0.4 - c.t0
    c.pov.at(c.t0, (AX + 0.4, y - 0.9, 1.5), (AX + 2.6, y + 0.05, 1.35), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, (AX + 0.4 - 4.0 * (c.t1 - c.t0) / d, y - 0.9, 1.5),
             (AX + 2.6 - 4.0 * (c.t1 - c.t0) / d, y + 0.05, 1.35), max(0.8, c.t1 - c.t0), lens=24)


def halt_paar(c, g_look=None, k_look=None):
    haltestelle(c)
    g = figur(c, "Gamer", G_HALT, 90.0, look=g_look if g_look is not None else kopf("Kontrolleur", K_HALT),
              augen="wach")
    g.schwank = 1.0
    k = kontrolleur(c, K_HALT, -90.0, look=k_look if k_look is not None else kopf("Gamer", G_HALT))
    return g, k


@shot("08a_ausweis", "bus", lambda T: T.S("k03"))
def s08a(c):
    """„Ausweis, bitte.“ – er hält die Hand auf."""
    g, k = halt_paar(c)
    k.arm(c.t0 + 0.05, "r", "hinhalten", 0.3)
    geraet(c, "Kontrolleur", "geraet_name.png")
    kk = kopf("Kontrolleur", K_HALT)
    c.pov.at(c.t0, (G_HALT[0] - 0.05, G_HALT[1] - 0.62, 1.5), kk + V((0, 0, -0.2)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, (G_HALT[0], G_HALT[1] - 0.6, 1.5), None, max(0.8, c.t1 - c.t0), lens=28)


@shot("08b_wirklich", "bus", lambda T: T.S("p08"))
def s08b(c):
    """„Er will sichergehen, dass du es wirklich bist.“ – du hältst den Ausweis neben dein Gesicht: dieselben roten
    Augen, „Augenfarbe: rot“."""
    g, k = halt_paar(c, g_look="cam")
    g.arm(c.t0, "r", "telefon", 0.01)
    cam = V((G_HALT[0] + 0.7, G_HALT[1] - 0.62, 1.63))
    kp = V((G_HALT[0] + 0.1, G_HALT[1] - 0.3, 1.66))
    c.halte("Gamer", "welt", "zettel", tex="ausweis_gamer.png", groesse=(0.16, 0.105), loc=tuple(kp),
            rot=(0.0, 0.0, heading(kp, cam)))
    g.mund(c.t0 + 0.3, "grinsen", 0.2)
    gk = kopf("Gamer", G_HALT)
    c.pov.at(c.t0, cam, gk + V((0, -0.14, -0.04)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, cam + V((-0.06, 0.05, 0)), None, max(0.8, c.t1 - c.t0), lens=32)


@shot("09a_name", "bus", lambda T: T.S("k04"))
def s09a(c):
    """„Name?“ – er tippt ins Gerät, schaut kurz hoch."""
    g, k = halt_paar(c)
    geraet(c, "Kontrolleur", "geraet_name.png")
    k.arm(c.t0, "r", "handy_schauen", 0.01)
    k.look(c.t0, V((K_HALT[0] - 0.25, K_HALT[1] - 0.05, 1.47)), 0.01)
    k.look(c.t0 + 0.15, kopf("Gamer", G_HALT), 0.2)
    kk = kopf("Kontrolleur", K_HALT)
    c.pov.at(c.t0, (G_HALT[0] + 0.05, G_HALT[1] - 0.55, 1.5), kk + V((0, 0, -0.18)), 0.01, lens=30)


@shot("09b_nachtfalke", "bus", lambda T: T.S("p09"))
def s09b(c):
    """„Nachtfalke 77.“ – du, stolz, Hände in die Hüften."""
    g, k = halt_paar(c, g_look="cam")
    g.arm(c.t0 + 0.05, "beide", "posen", 0.3)
    g.mund(c.t0 + 0.1, "grinsen", 0.2)
    gk = kopf("Gamer", G_HALT)
    c.pov.at(c.t0, gk + V((0.95, -0.7, -0.15)), gk + V((0, 0, -0.25)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, gk + V((0.85, -0.62, -0.12)), None, max(0.8, c.t1 - c.t0), lens=27)


@shot("09c_mitschreiben", "bus", lambda T: T.W("p09", 2))
def s09c(c):
    """„Er schreibt mit. Großer Fan.“ – über seine Schulter aufs Gerät: NACHTFALKE77."""
    g, k = halt_paar(c)
    geraet(c, "Kontrolleur", "geraet_name.png")
    k.arm(c.t0, "r", "handy_schauen", 0.01)
    k.look(c.t0, V((K_HALT[0] - 0.25, K_HALT[1] - 0.05, 1.47)), 0.01)
    kx, ky = K_HALT
    c.pov.at(c.t0, (kx + 0.12, ky - 0.33, 1.67), (kx - 0.25, ky - 0.06, 1.47), 0.01, lens=42)
    c.pov.at(c.t0 + 0.05, (kx + 0.09, ky - 0.31, 1.65), None, max(0.8, c.t1 - c.t0), lens=46)


@shot("10a_adresse", "bus", lambda T: T.S("k05"))
def s10a(c):
    """„Adresse?“ – er schaut hoch."""
    g, k = halt_paar(c)
    geraet(c, "Kontrolleur", "geraet_name.png")
    kk = kopf("Kontrolleur", K_HALT)
    c.pov.at(c.t0, (G_HALT[0] + 0.1, G_HALT[1] - 0.5, 1.52), kk + V((0, 0, -0.1)), 0.01, lens=34)


@shot("10b_familie", "bus", lambda T: T.S("p10"))
def s10b(c):
    """„Er will dich besuchen. Fans sind Familie.“ – du stellst dich neben ihn und legst ihm den Arm um die Schulter,
    er steht steif da. Auf „high“ fährt die Kamera an dich heran."""
    haltestelle(c)
    y = AY - 1.25
    gp, kp = (AX - 4.15, y + 0.05), (AX - 3.6, y)
    g = figur(c, "Gamer", gp, 0.0, look="cam", augen="wach", mund="grinsen")
    g.arm(c.t0 + 0.1, "l", "tippen", 0.35)
    k = kontrolleur(c, kp, 0.0, look="cam")
    geraet(c, "Kontrolleur", "geraet_name.png")
    k.eyes(c.t0, "leer", 0.01)
    t_h = c.W("p10", 11)
    refrain_schlag(c, g, t_h)
    mx = (gp[0] + kp[0]) / 2
    c.pov.at(c.t0, (mx + 0.1, y - 2.5, 1.45), (mx, y, 1.35), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, (mx + 0.08, y - 2.3, 1.45), None, max(0.8, t_h - 0.3 - c.t0), lens=25)
    c.pov.at(t_h - 0.25, (gp[0] + 0.05, y - 1.2, 1.6), kopf("Gamer", gp), 0.45, lens=30)


@shot("11a_unterschreiben", "bus", lambda T: T.S("k06"))
def s11a(c):
    """„Hier unterschreiben.“ – er hält dir das Gerät flach hin."""
    g, k = halt_paar(c)
    geraet(c, "Kontrolleur", "geraet_name.png", art="zeigen")
    kk = kopf("Kontrolleur", K_HALT)
    c.pov.at(c.t0, (G_HALT[0] - 0.05, G_HALT[1] - 0.6, 1.55), kk + V((-0.25, 0, -0.3)), 0.01, lens=24)


@shot("11b_autogramm", "bus", lambda T: T.S("p11"))
def s11b(c):
    """„Dein erstes Autogramm. Mit Herzchen.“ – ganz nah: Du unterschreibst auf seinem Gerät, mit Herz."""
    g, k = halt_paar(c)
    geraet(c, "Kontrolleur", "geraet_herz.png", art="zeigen")
    bild = V((K_HALT[0] - 0.40, K_HALT[1] - 0.09, 1.324))      # Bildschirmmitte des flach gehaltenen Geräts
    k.look(c.t0, bild, 0.01)
    g.arm(c.t0, "r", "autogramm", 0.01)
    g.mund(c.t0, "grinsen", 0.01)
    g.look(c.t0, bild, 0.01)
    hand = V((G_HALT[0] + 0.494, G_HALT[1] - 0.185, 1.502))    # deine Hand in der Pose „autogramm“
    a = (hand - bild).normalized()
    c.halte("Gamer", "welt", "stift", loc=tuple(bild + a * 0.088), rot=achse(a))
    c.pov.at(c.t0, bild + V((-0.24, 0.06, 0.3)), bild, 0.01, lens=40)            # aus deinen Augen
    c.pov.at(c.t0 + 0.05, bild + V((-0.22, 0.06, 0.28)), None, max(0.8, c.t1 - c.t0), lens=42)


@shot("12a_sechzig", "bus", lambda T: T.S("k07"))
def s12a(c):
    """„Das macht sechzig Euro.“ – er, trocken."""
    g, k = halt_paar(c)
    geraet(c, "Kontrolleur", "geraet_herz.png")
    k.eyes(c.t0, "schmal", 0.01)
    kk = kopf("Kontrolleur", K_HALT)
    c.pov.at(c.t0, (G_HALT[0] + 0.05, G_HALT[1] - 0.52, 1.52), kk + V((0, 0, -0.08)), 0.01, lens=34)
    c.pov.at(c.t0 + 0.05, (G_HALT[0] + 0.1, G_HALT[1] - 0.5, 1.54), None, max(0.8, c.t1 - c.t0), lens=37)


@shot("12b_gratis", "bus", lambda T: T.S("p12"))
def s12b(c):
    """„Er will dir sechzig Euro schenken. Nein. Für Fans ist alles gratis.“ – du winkst großzügig ab."""
    g, k = halt_paar(c)
    t_n = c.W("p12", 6)
    g.arm(t_n - 0.15, "beide", "abwehr", 0.25)
    g.mund(c.t0, "grinsen", 0.01)
    g.look(t_n - 0.2, "cam", 0.25)
    geraet(c, "Kontrolleur", "geraet_herz.png")
    gk = kopf("Gamer", G_HALT)
    c.pov.at(c.t0, gk + V((1.0, -0.75, -0.1)), gk + V((0, 0, -0.22)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, gk + V((0.9, -0.68, -0.08)), None, max(0.8, c.t1 - c.t0), lens=25)


@shot("13a_kontrolleur", "bus", lambda T: T.S("k08"))
def s13a(c):
    """„Junge… ich bin Kontrolleur. Du bist schwarzgefahren.“ – über deine Schulter: Er hält dir den Dienstausweis
    vors Gesicht."""
    g, k = halt_paar(c)
    weg = [h for h in c.haende if h[0] == "Kontrolleur" and h[1] == "torso"]
    c.haende = [h for h in c.haende if h not in weg]
    karte(c, "Kontrolleur", "r", "hinhalten", "dienstausweis.png", t=c.t0 + 0.1, dur=0.3)
    geraet(c, "Kontrolleur", "geraet_herz.png")
    k.eyes(c.t0, "schmal", 0.01)
    k.brow(c.t0, "boese", 0.01)
    c.pov.at(c.t0, (G_HALT[0] - 0.45, G_HALT[1] + 0.4, 1.8), (K_HALT[0] - 0.3, K_HALT[1] + 0.1, 1.55), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, (G_HALT[0] - 0.4, G_HALT[1] + 0.38, 1.79), None, max(0.8, c.t1 - c.t0), lens=33)


@shot("13b_bus", "bus", lambda T: T.S("p13"))
def s13b(c):
    """„Du bist doch gar nicht gefahren. Der Bus ist gefahren.“ – ihr beide von der Seite, hinter euch fährt auf
    „Der Bus ist gefahren“ der Bus vorbei; du zeigst drauf."""
    g, k = halt_paar(c)
    t_b = c.W("p13", 6)
    bx, by = B.BUS_AUSSEN
    c.schieb("bus_aussen", [(c.t0, (bx - 30.0, by, 0.0)), (t_b - 0.6, (bx - 30.0, by, 0.0)),
                            (t_b + 2.6, (bx + 30.0, by, 0.0))], ease="lin")
    c.skal("bus_tueren", [(c.t0, 1.0)])
    g.arm(t_b - 0.1, "r", "zeigen_hinten", 0.3)
    g.look(t_b - 0.1, V((G_HALT[0], G_HALT[1] + 3.0, 1.6)), 0.3)
    g.brow(c.t0, "skeptisch", 0.01)
    k.eyes(c.t0, "leer", 0.01)
    geraet(c, "Kontrolleur", "geraet_herz.png")
    mx = (G_HALT[0] + K_HALT[0]) / 2
    flach(c)
    c.pov.at(c.t0, (mx + 0.1, G_HALT[1] - 3.1, 1.45), (mx, G_HALT[1] + 0.6, 1.45), 0.01, lens=22)
    c.pov.at(c.t0 + 0.05, (mx + 0.1, G_HALT[1] - 2.9, 1.45), None, max(0.8, c.t1 - c.t0), lens=23)


# ================================================================== abends im Zimmer
@shot("14a_abends", "zimmer2", lambda T: T.S("p14"))
def s14a(c):
    """„Abends im Stream: acht Zuschauer.“ – über deine Schulter auf den Monitor: LIVE, 8 Zuschauer."""
    g, k = zimmer(c)
    c.pov.at(c.t0, (0.42, 0.5, 1.42), (0.36, 1.8, 1.12), 0.01, lens=34)
    c.pov.at(c.t0 + 0.05, (0.41, 0.62, 1.4), None, max(0.8, c.t1 - c.t0), lens=36)


@shot("14b_geblieben", "zimmer2", lambda T: T.W("p14", 6))
def s14b(c):
    """„Er ist geblieben.“ – er sitzt hinter dir auf dem Bett, schaut deinen Stream am Handy und lächelt."""
    g, k = zimmer(c)
    k.mund(c.t0 + 0.2, "grinsen", 0.3)
    c.pov.at(c.t0, (0.75, -1.65, 1.6), (-0.75, -0.05, 0.95), 0.01, lens=18)
    c.pov.at(c.t0 + 0.05, (0.7, -1.58, 1.58), None, max(0.8, c.t1 - c.t0), lens=19)


@shot("14c_refrain", "zimmer2", lambda T: T.W("p14", 9))
def s14c(c):
    """„Du bist so fucking high.“ – du, vom Monitor angeleuchtet, grinst; hinter dir er auf dem Bett."""
    g, k = zimmer(c)
    g.look(c.t0, "cam", 0.01)
    t_h = c.W("p14", 13)
    refrain_schlag(c, g, t_h)
    gk = kopf("Gamer_s", Z_G)
    c.pov.at(c.t0, gk + V((0.35, 0.75, 0.0)), gk + V((0.0, 0, -0.1)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, gk + V((0.25, 0.55, 0.0)), gk + V((0, 0, -0.05)), max(0.5, t_h - c.t0), lens=27)


@shot("15a_folgen", "zimmer2", lambda T: T.S("k09"), hq=True)
def s15a(c):
    """„Und Sie? Folgen Sie ihm schon? Ich kontrolliere das.“ – er schaut in die Kamera und hält dir seinen Ausweis
    hin. Im Schnitt erscheint daneben der FOLGEN-Pfeil zum Profilbild."""
    g, k = zimmer(c)
    k.look(c.t0, "cam", 0.01)
    k.eyes(c.t0, "schmal", 0.01)
    weg_aus_hand(c, "Kontrolleur_s", "handy")
    k.arm(c.t0, "r", "sitzen", 0.01)
    karte(c, "Kontrolleur_s", "r", "hinhalten", "dienstausweis.png", t=c.t0 + 0.2, dur=0.3)
    kk = kopf("Kontrolleur_s", Z_K, Z_KZ)
    rad = math.radians(heading(Z_K, Z_G))
    vorn = V((math.sin(rad), -math.cos(rad), 0.0))
    c.pov.at(c.t0, kk + vorn * 1.3 + V((0, 0, 0.05)), kk + V((0, 0, -0.18)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, kk + vorn * 1.1 + V((0, 0, 0.05)), None, max(0.8, c.t1 - c.t0), lens=28)
