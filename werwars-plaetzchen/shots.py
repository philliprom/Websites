"""Einstellungen für WER WAR'S? „Wer hat Omas Plätzchen gegessen?“ (schnelle Schnitte, etwa ein Bild je Satz).

Ein Krimi zum Mitraten, ohne Vorwissen verständlich:
- Erstes Bild: Oma hält dir die leere Dose hin („Meine Plätzchen!“), dann die Gegenüberstellung: vier Verdächtige vor
  der Messlatte an der Südwand (Bernd mit Mütze und Schal, Gabi mit Handy, Lena mit Schokomund, der Nachbar mit roten
  Augen und Energydose).
- Faire Fakten: Durchs Westfenster sieht man den Schnee fallen; auf der Fensterbank steht der Karton mit der
  Lichterkette (schon im Schnee-Bild zu sehen). Vor zehn Minuten stand die volle Dose auf dem Couchtisch.
- Je Verdächtigem: Fahndungsfoto vor der Messlatte (Name), dann die Aussage an „seinem“ Ort: Bernd am Fenster (hinter
  ihm schneit es, auf seiner Mütze keine Flocke), Gabi in der Küchentür, Lena am Tisch mit ihrem Bild (darauf: PAPA
  mit der blauen Dose), der Nachbar auf dem Sofa (zuckendes Auge, Dosen am Boden).
- Countdown, Auflösung (alle drehen sich zu Bernd), Rückspulen zu Mütze und Karton (roter Kreis im Schnitt),
  Bernds Geständnis, Lenas Stanniol, Gabi am Telefon, der Dackel mit dem letzten Plätzchen.
- Umbau mit SO-HIGH-Refrain: Der vierte Verdächtige ist DU (die Figur heißt intern weiter „Nachbar“): „Und einer
  davon bist du.“ (01b fährt auf dich), deine Aussage auf dem Sofa (08b), Refrain ganz nah (08c), zum Schluss hältst
  du den Zimtstern hoch, den du dem Dackel abgenommen hast, und der Dackel knurrt (16b, Refrain).
Kopfmitten werden im Test gemessen (ORTE=…): stehend Bernd ≈ 1,74, Gabi 1,64, Oma 1,58, Nachbar 1,65, Lena 1,2;
sitzend Nachbar 1,29, Lena 1,0.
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


# ------------------------------------------------------------------ Positionen
EX, EY = EL.ESSTISCH
TZ = EL.TAFEL_Z
PL = EL.PLATZ
X0 = EL.RAUM[0]
REIHE_Y = 0.8                                    # Gegenüberstellung vor der Messlatte (Blick nach +Y: rot 180)
REIHE = {"Bernd": (2.95, REIHE_Y), "Gabi": (2.32, REIHE_Y), "Lena": (1.74, REIHE_Y), "Nachbar": (1.14, REIHE_Y)}
KZ = {"Bernd": 1.74, "Gabi": 1.64, "Oma": 1.58, "Nachbar": 1.65, "Lena": 1.2, "Nachbar_s": 1.29, "Lena_s": 1.0}
B_FENSTER = (X0 + 0.62, EL.FENSTER_Y + 0.3)      # Bernd vor dem Westfenster (Schnee hinter ihm)
G_KUECHE = (EL.KUECHE[0] - 0.05, EL.KUECHE[1])   # Gabi in der Küchentür
L_SITZ = PL["sw"]                                # Lena am Tisch (Wurzel, rot 180: Blick zum Tisch)
L_HOCH = 0.17                                    # Lena kniet auf dem Stuhl (sonst reicht sie kaum über die Tischkante)
N_SOFA = (1.35, EL.SOFA[1] - 0.12)               # Nachbar auf dem Sofa (rot 0: Blick nach −Y)
OMA_DOSE = (1.0, 4.35)                           # Oma vor dem Couchtisch mit der leeren Dose
OMA_REIHE = (2.05, 2.55)                         # Oma vor der Gegenüberstellung (von hinten)
DACKEL_ENDE = ((EL.TISCH[0] + 0.1, EL.TISCH[1] - 0.02), 20.0)    # unter dem Couchtisch, Blick zur Kamera (−Y)
OMA_13 = (3.4, 0.95)                             # Oma neben Bernd (Profil, Blick zu ihm)
DACKEL_16B = (N_SOFA[0] - 0.6, N_SOFA[1] + 0.04, EL.SITZ_Z)   # 16b: neben dir auf dem Sofa, Blick zu dir hoch
SCHILD_PUNKTE = {"Bernd": ("Bernd_kopf", (0.0, 0.0, 0.55)), "Gabi": ("Gabi_kopf", (0.0, 0.0, 0.45)),
                 "Lena": ("Lena_kopf", (0.0, 0.0, 0.48)), "Nachbar": ("Nachbar_kopf", (0.0, 0.0, 0.47))}
SCHNEE_V = 0.55                                  # Fallgeschwindigkeit m/s


def kopf(nm, pos=None, z=0.0):
    if pos is None:
        pos = REIHE[nm]
    return V((pos[0], pos[1], KZ[nm] + z))


# ------------------------------------------------------------------ Helfer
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


def flach(c):
    c.pov.shake = 0.25


def schnee(c):
    """Schneefall hinter dem Westfenster: Drehpunkt sinkt gleichmäßig um SCHNEE_P und springt zurück (Muster periodisch).
    Hängt nur an der Zeit, daher über Schnitte hinweg stetig."""
    P = EL.SCHNEE_P
    T_ = P / SCHNEE_V
    x, y, z = X0 - 0.42, EL.FENSTER_Y, EL.FENSTER_Z - EL.FENSTER_H / 2 - 0.2
    keys = []
    for k in range(int(math.floor((c.t0 - 0.2) / T_)), int(math.ceil((c.t1 + 0.2) / T_)) + 1):
        ta = k * T_
        keys += [(ta, (x, y, z)), (ta + T_ - 0.0005, (x, y, z - P))]
    c.schieb("schneefall", keys, ease="linear")


def raum(c, dackel=None, dose=False, dackel_vor=None):
    """Kerzen flackern, Schnee fällt, Blaulicht aus; Dackel ((x, y), rot) oder versteckt; volle Dose nur in der
    Rückblende auf dem Couchtisch. dackel_vor=(t, dy): Dackel steht erst dy weiter hinten (unterm Tisch versteckt)
    und kommt ab t nach vorn."""
    c.dreh("elterntuer", 2, [(c.t0, 0.0)])
    for k in range(3):
        c.wackel(f"adventskranz_flamme_{k}", 1, c.t0, c.t1 + 1.0, 7.0, 3.1 + k)
    c.skal("blaulicht", [(c.t0, 0.0)])
    schnee(c)
    if not dose:
        c.schieb("dose_voll", [(c.t0, WEG)])
    if dackel is None:
        c.schieb("dackel", [(c.t0, WEG)])
    else:
        pos, rot = dackel                          # pos: (x, y) am Boden oder (x, y, z), z. B. auf dem Sofa
        x, y = pos[0], pos[1]
        z = pos[2] if len(pos) > 2 else 0.0
        if dackel_vor is None:
            c.schieb("dackel", [(c.t0, (x, y, z))])
        else:
            tv, dy = dackel_vor
            c.schieb("dackel", [(c.t0, (x, y + dy, z)), (tv, (x, y + dy, z)), (tv + 0.45, (x, y, z))])
        c.dreh("dackel", 2, [(c.t0, rot)])
        c.wackel("dackel_schwanz", 2, c.t0, c.t1 + 0.3, 30.0, 5.0)


def bernd(c, pos=None, rot=180.0, look="cam", augen="wach", mund=None, braue=None):
    pos = pos or REIHE["Bernd"]
    f = figur(c, "Bernd", pos, rot, look=look, augen=augen, mund=mund, braue=braue)
    f.idle = 0.35
    return f


def gabi(c, pos=None, rot=180.0, look="cam", augen="wach", mund=None, braue=None, handy=True):
    pos = pos or REIHE["Gabi"]
    f = figur(c, "Gabi", pos, rot, look=look, augen=augen, mund=mund, braue=braue)
    f.idle = 0.4
    if handy:
        f.arm(c.t0, "r", "handy_schauen", 0.01)
        c.halte("Gabi", "r", "handy")
    return f


def lena(c, pos=None, rot=180.0, look="cam", augen="wach", mund=None, braue=None):
    pos = pos or REIHE["Lena"]
    f = figur(c, "Lena", pos, rot, look=look, augen=augen, mund=mund, braue=braue)
    f.idle = 0.5
    f.arm(c.t0, "r", "greifen", 0.01)
    c.halte("Lena", "r", "folie")
    return f


def nachbar(c, pos=None, rot=180.0, look="cam", augen="halb", mund=None, braue=None):
    pos = pos or REIHE["Nachbar"]
    f = figur(c, "Nachbar", pos, rot, look=look, augen=augen, mund=mund, braue=braue)
    f.idle = 0.3
    f.schwank = 1.2
    f.arm(c.t0, "r", "dose", 0.01)
    c.halte("Nachbar", "r", "energy")
    return f


def reihe(c, look=None, ohne=()):
    """Alle vier vor der Messlatte (Blick zur Kamera, wenn look None)."""
    out = {}
    lk = (lambda nm: look.get(nm, "cam")) if isinstance(look, dict) else (lambda nm: look or "cam")
    if "Bernd" not in ohne:
        out["Bernd"] = bernd(c, look=lk("Bernd"), braue="skeptisch")
        out["Bernd"].arm(c.t0, "beide", "verschraenkt", 0.01)
    if "Gabi" not in ohne:
        out["Gabi"] = gabi(c, look=lk("Gabi"))
    if "Lena" not in ohne:
        out["Lena"] = lena(c, look=lk("Lena"), mund="grinsen")
    if "Nachbar" not in ohne:
        out["Nachbar"] = nachbar(c, look=lk("Nachbar"))
    return out


def oma_dose(c, pos, rot, look="cam", mund="schock", augen="riesig"):
    f = figur(c, "Oma", pos, rot, look=look, mund=mund, augen=augen, braue="boese")
    f.idle = 0.4
    f.arm(c.t0, "r", "geben", 0.01)
    f.arm(c.t0, "l", "geben", 0.01)
    c.halte("Oma", "r", "keksdose", loc=(0.2, -0.06, -0.05), rot=(122, 0, 0))   # mittig zwischen beiden Händen
    return f


def zucken(f, t0, t1, takt=0.55):
    """Zuckendes Auge: kurz zusammenkneifen, wieder halb auf."""
    t = t0
    while t < t1:
        f.eyes(t, "schmal", 0.04)
        f.eyes(t + 0.09, "halb", 0.05)
        t += takt


# ================================================================== Haken: die leere Dose, die Gegenüberstellung
@shot("01a_dose", "krimi", lambda T: 0.0)
def s01a(c):
    """Erstes Bild: Oma hält dir die leere Dose hin (nur Krümel und Papierförmchen), empört: „Meine Plätzchen!“"""
    raum(c)
    o = oma_dose(c, OMA_DOSE, 0.0)
    o.say(c.S("o01"), c.env("o01"))
    c.pov.shake = 0.5
    k = V((OMA_DOSE[0], OMA_DOSE[1], KZ["Oma"]))
    c.pov.at(c.t0, k + V((0.0, -1.6, -0.08)), k + V((0.0, 0.0, -0.4)), 0.01, lens=35)
    c.pov.at(c.t0 + 0.05, k + V((0.0, -1.45, -0.08)), None, max(0.6, c.t1 - c.t0), lens=35)
    c.pov.stoss(c.W("o01", 1), 0.02, 0.4)


@shot("01b_reihe", "krimi", lambda T: T.S("p01"))
def s01b(c):
    """„Alle weg. Einer von diesen vier hat sie gegessen. Und einer davon bist du.“ – die Gegenüberstellung vor der
    Messlatte, langsam ran; auf „Und einer davon“ schnell rüber zu dir (ganz rechts), auf „du“ ein Stoß, dein Auge
    zuckt."""
    raum(c)
    r = reihe(c)
    flach(c)
    t_u, t_du = c.W("p01", 9), c.W("p01", 13)
    c.pov.at(c.t0, (2.05, 3.85, 1.42), (2.05, REIHE_Y, 1.12), 0.01, lens=21)
    c.pov.at(c.t0 + 0.05, (2.05, 3.5, 1.4), None, max(0.8, t_u - c.t0 - 0.1), lens=21)
    k = kopf("Nachbar")
    c.pov.at(t_u - 0.05, k + V((0.0, 1.2, -0.06)), k + V((0.0, 0.0, -0.1)), max(0.3, t_du - t_u - 0.05), lens=30)
    c.pov.stoss(t_du, 0.02, 0.35)
    r["Nachbar"].eyes(t_du, "riesig", 0.08)
    zucken(r["Nachbar"], t_du + 0.45, c.t1, 0.45)


@shot("02a_pass_auf", "krimi", lambda T: T.S("p02"))
def s02a(c):
    """„Pass genau auf. Die Lösung ist im Bild versteckt.“ – langsame Seitwärtsfahrt an den vieren vorbei (näher als
    01b); die Verdächtigen gucken sich gegenseitig misstrauisch an, auf „Lösung“ wieder in die Kamera."""
    raum(c)
    r = reihe(c, look={"Bernd": kopf("Gabi"), "Gabi": kopf("Bernd"), "Lena": kopf("Nachbar"),
                       "Nachbar": kopf("Lena")})
    t_m = c.W("p02", 3)
    for nm in r:
        r[nm].look(t_m, "cam", 0.3)
    r["Gabi"].brow(c.t0, "skeptisch", 0.01)
    flach(c)
    cam = (2.05, 2.55, 1.45)                     # Schwenk von Bernd (links) bis zum Nachbarn (rechts)
    c.pov.at(c.t0, cam, (2.85, REIHE_Y, 1.36), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, cam, (1.3, REIHE_Y, 1.3), max(0.8, c.t1 - c.t0 - 0.1), lens=30)


# ================================================================== Fakten: Schnee, volle Dose
@shot("03a_schnee", "krimi", lambda T: T.S("p03"))
def s03a(c):
    """„Draußen schneit es seit Stunden.“ – Blick aufs Westfenster: dicke Flocken, Schnee auf der Fensterbank draußen;
    innen auf der Fensterbank (links) der Karton mit der Lichterkette."""
    raum(c)
    flach(c)
    fz = EL.FENSTER_Z
    c.pov.at(c.t0, (X0 + 2.05, EL.FENSTER_Y + 0.35, fz - 0.05), (X0, EL.FENSTER_Y - 0.05, fz - 0.12), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, (X0 + 1.8, EL.FENSTER_Y + 0.3, fz - 0.06), None, max(0.8, c.t1 - c.t0), lens=26)


# ================================================================== Die vier Verdächtigen
def fahndungsfoto(c, wer, lens=34, weit=1.25):
    """Nahaufnahme vor der Messlatte (Fahndungsfoto), die anderen stehen außerhalb."""
    raum(c)
    r = reihe(c)
    k = kopf(wer)
    flach(c)
    c.pov.at(c.t0, k + V((0.0, weit + 0.12, -0.08)), k + V((0.0, 0.0, -0.12)), 0.01, lens=lens)
    c.pov.at(c.t0 + 0.05, k + V((0.0, weit, -0.08)), None, max(0.8, c.t1 - c.t0), lens=lens)
    return r


@shot("05a_bernd", "krimi", lambda T: T.S("p05"))
def s05a(c):
    """„Verdächtiger Nummer eins: Bernd, Omas Schwiegersohn.“ – Fahndungsfoto: Mütze, Schal, Arme verschränkt."""
    r = fahndungsfoto(c, "Bernd", lens=32, weit=1.45)
    r["Bernd"].brow(c.W("p05", 3), "skeptisch", 0.2)


@shot("05b_bernd_aussage", "krimi", lambda T: T.S("b01"))
def s05b(c):
    """Bernd am Westfenster: „Ich war die ganze Zeit draußen. Lichterkette aufhängen.“ Hinter ihm fällt dicker Schnee,
    auf seiner Mütze liegt nichts; links auf der Fensterbank der Karton mit der Lichterkette."""
    raum(c)
    cam = V((X0 + 2.5, EL.FENSTER_Y + 0.12, 1.5))
    b = bernd(c, B_FENSTER, heading(B_FENSTER, cam), look="cam", augen="wach")
    b.say(c.S("b01"), c.env("b01"))
    b.arm(c.t0, "r", "zeigen_hinten", 0.01)
    b.arm(c.W("b01", 5), "r", "stehen", 0.4)
    c.pov.shake = 0.3
    c.pov.at(c.t0, cam, (X0 + 0.25, EL.FENSTER_Y + 0.08, 1.38), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, cam + V((-0.2, 0.0, 0.0)), None, max(0.8, c.t1 - c.t0), lens=24)


@shot("06a_gabi", "krimi", lambda T: T.S("p06"))
def s06a(c):
    """„Nummer zwei: Gabi, ihre Tochter.“ – Fahndungsfoto: Gabi mit dem Handy."""
    fahndungsfoto(c, "Gabi", lens=32, weit=1.35)


@shot("06b_gabi_aussage", "krimi", lambda T: T.S("g01"))
def s06b(c):
    """Gabi in der Küchentür, Handy am Ohr: „Ich hab in der Küche telefoniert. Mit Tante Inge.“"""
    raum(c)
    cam = V((G_KUECHE[0] - 1.6, G_KUECHE[1] + 0.45, 1.55))
    f = figur(c, "Gabi", G_KUECHE, heading(G_KUECHE, cam), look="cam", augen="wach", braue="sorge")
    f.idle = 0.4
    f.arm(c.t0, "r", "telefon", 0.01)
    c.halte("Gabi", "r", "handy", loc=(0.0, -0.03, -0.07), rot=(0, 0, 90))
    f.say(c.S("g01"), c.env("g01"))
    c.pov.shake = 0.3
    k = V((G_KUECHE[0], G_KUECHE[1], KZ["Gabi"]))
    c.pov.at(c.t0, cam, k + V((0, 0, -0.18)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, cam + V((0.15, -0.04, 0.0)), None, max(0.8, c.t1 - c.t0), lens=30)


@shot("07a_lena", "krimi", lambda T: T.S("p07"))
def s07a(c):
    """„Nummer drei: Lena, acht Jahre. Schokolade im Gesicht.“ – Fahndungsfoto, auf „Schokolade“ ganz nah."""
    r = fahndungsfoto(c, "Lena", lens=30, weit=1.05)
    k = kopf("Lena")
    t_s = c.W("p07", 6)
    c.pov.at(t_s - 0.1, k + V((0.0, 0.55, -0.04)), k + V((0.0, 0.0, -0.08)), 0.3, lens=32)
    r["Lena"].mund(t_s, "grinsen", 0.1)


@shot("07b_lena_aussage", "krimi", lambda T: T.S("l01"))
def s07b(c):
    """Lena am Tisch über ihrem Bild (PAPA mit der blauen Dose), in der Hand das Stanniol: „Ich hab nur gemalt!“"""
    raum(c)
    (x, y), rot = L_SITZ
    f = figur(c, "Lena_s", (x, y), rot, look="cam", augen="wach", mund="grinsen", z=L_HOCH)
    f.idle = 0.4
    f.arm(c.t0, "l", "tisch", 0.01)
    f.arm(c.t0, "r", "handy_schauen", 0.01)     # Hand mit dem Stanniol über der Tischkante
    c.halte("Lena_s", "r", "folie")
    f.say(c.S("l01"), c.env("l01"))
    c.pov.shake = 0.3
    k = V((x, y, KZ["Lena_s"] + L_HOCH))
    c.pov.at(c.t0, k + V((-0.48, 0.95, 0.4)), k + V((-0.02, 0.24, -0.14)), 0.01, lens=26)
    c.pov.at(c.t0 + 0.05, k + V((-0.43, 0.86, 0.36)), None, max(0.6, c.t1 - c.t0), lens=26)


@shot("08a_nachbar", "krimi", lambda T: T.S("p08"))
def s08a(c):
    """„Und Nummer vier: du.“ – Fahndungsfoto: rote Augen, Augenringe, Headset, Energydose."""
    r = fahndungsfoto(c, "Nachbar", lens=32, weit=1.35)
    zucken(r["Nachbar"], c.t0 + 0.3, c.t1, 0.7)


@shot("08b_nachbar_aussage", "krimi", lambda T: T.S("p08b"))
def s08b(c):
    """„Du sagst: Ich hab geschlafen. Ganz tief.“ – du auf dem Sofa, Dose in der Hand, ein Auge zuckt; der Mund geht
    beim Zitat mit (Hüllkurve des Erzählers ab „Ich“)."""
    raum(c)
    f = figur(c, "Nachbar_s", N_SOFA, 0.0, look="cam", augen="halb")
    f.idle = 0.2
    f.schwank = 1.0
    f.arm(c.t0, "l", "sitzen", 0.01)
    f.arm(c.t0, "r", "dose", 0.01)
    c.halte("Nachbar_s", "r", "energy")
    t_z = c.W("p08b", 2)
    f.say(t_z, c.env_teil("p08b", 2, 6)[int((t_z - c.S("p08b")) * 30):])
    zucken(f, c.t0 + 0.25, c.t1, 0.5)
    c.pov.shake = 0.3
    k = V((N_SOFA[0], N_SOFA[1], KZ["Nachbar_s"]))
    c.pov.at(c.t0, k + V((0.25, -1.35, -0.12)), k + V((0.05, 0.0, -0.2)), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, k + V((0.22, -1.2, -0.12)), None, max(0.6, c.t1 - c.t0), lens=28)


@shot("08c_refrain", "krimi", lambda T: T.S("p08c") - 0.05)
def s08c(c):
    """„Drei Tage durchgezockt. Null Schlaf. Du bist so fucking high.“ – ganz nah auf dem Sofa: rote Augen, Augenringe,
    Headset; auf „Null Schlaf“ ein Schluck aus der Dose, auf „Du bist“ Dose runter, Augen auf, Grinsen (Refrain:
    Ranzoom und großes HIGH im Schnitt)."""
    raum(c)
    f = figur(c, "Nachbar_s", N_SOFA, 0.0, look="cam", augen="halb")
    f.idle = 0.2
    f.schwank = 1.3
    f.arm(c.t0, "l", "sitzen", 0.01)
    f.arm(c.t0, "r", "sitzen", 0.01)
    c.halte("Nachbar_s", "r", "energy")
    t_n, t_du = c.W("p08c", 3), c.W("p08c", 5)
    f.arm(t_n - 0.1, "r", "dose", 0.3)
    f.arm(t_du - 0.25, "r", "sitzen", 0.25)
    zucken(f, c.t0 + 0.15, t_n - 0.1, 0.4)
    f.eyes(t_du, "riesig", 0.08)
    f.mund(t_du + 0.05, "grinsen", 0.12)
    c.pov.shake = 0.4
    k = V((N_SOFA[0], N_SOFA[1], KZ["Nachbar_s"]))
    c.pov.at(c.t0, k + V((0.12, -0.86, -0.06)), k + V((0.0, 0.0, -0.2)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, k + V((0.1, -0.74, -0.06)), None, max(0.6, t_du - c.t0), lens=30)
    c.pov.stoss(t_n, 0.015, 0.3)


# ================================================================== Countdown und Auflösung
@shot("09a_na", "krimi", lambda T: T.S("p09"))
def s09a(c):
    """„Na? Wer war's? Schreib's in die Kommentare.“ – alle vier, Kamera zittert leicht und fährt langsam ran
    (Zeit zum Mitraten)."""
    raum(c)
    reihe(c)
    c.punkte.update(SCHILD_PUNKTE)
    c.pov.shake = 0.5
    c.pov.at(c.t0, (1.95, 3.42, 1.42), (1.95, REIHE_Y, 1.15), 0.01, lens=18)
    c.pov.at(c.t0 + 0.05, (1.95, 3.3, 1.4), None, max(0.6, c.t1 - c.t0), lens=18)


def zoom_auf(c, wer, augen=None, mund=None):
    raum(c)
    r = reihe(c)
    if augen:
        r[wer].eyes(c.t0, augen, 0.05)
    if mund:
        r[wer].mund(c.t0, mund, 0.05)
    k = kopf(wer)
    c.pov.shake = 0.6
    c.pov.at(c.t0, k + V((0.0, 1.3, -0.06)), k + V((0, 0, -0.1)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.02, k + V((0.0, 0.85, -0.05)), None, 0.22, lens=32)
    return r


@shot("09b_drei", "krimi", lambda T: T.W("p09", 7))
def s09b(c):
    """„Drei.“ – Zoom auf den Nachbarn (Auge zuckt)."""
    r = zoom_auf(c, "Nachbar")
    zucken(r["Nachbar"], c.t0 + 0.1, c.t1, 0.3)


@shot("09c_zwei", "krimi", lambda T: T.W("p09", 8))
def s09c(c):
    """„Zwei.“ – Zoom auf Lena (grinst mit Schokomund)."""
    zoom_auf(c, "Lena", mund="grinsen")


@shot("09d_eins", "krimi", lambda T: T.W("p09", 9))
def s09d(c):
    """„Eins.“ – Zoom auf Gabi (erschrocken)."""
    zoom_auf(c, "Gabi", augen="riesig", mund="schock")


@shot("10a_bernd", "krimi", lambda T: T.S("p10") - 0.15)
def s10a(c):
    """„Es war Bernd.“ – alle drehen sich zu Bernd, der reißt die Augen auf; Kamera fährt auf ihn zu."""
    raum(c)
    r = reihe(c)
    t_b = c.W("p10", 2)
    for nm in ("Gabi", "Lena", "Nachbar"):
        r[nm].look(t_b - 0.05, kopf("Bernd"), 0.2)
    r["Gabi"].mund(t_b, "schock", 0.1)
    r["Bernd"].eyes(t_b, "riesig", 0.08)
    r["Bernd"].mund(t_b, "schock", 0.08)
    r["Bernd"].arm(t_b, "beide", "abwehr", 0.25)
    k = kopf("Bernd")
    c.pov.shake = 0.4
    c.pov.at(c.t0, (2.35, 3.1, 1.4), (2.6, REIHE_Y, 1.3), 0.01, lens=24)
    c.pov.at(t_b - 0.1, k + V((-0.05, 1.05, -0.05)), k + V((0, 0, -0.1)), max(0.3, c.t1 - t_b + 0.1), lens=30)
    c.pov.stoss(t_b, 0.025, 0.4)


@shot("11a_muetze", "krimi", lambda T: T.S("p11") - 0.1)
def s11a(c):
    """Rückspulen (im Schnitt) zu Bernd am Fenster: „Die ganze Zeit im Schnee? Auf seiner Mütze liegt keine einzige
    Flocke.“ – nah: Mütze, dahinter fällt der Schnee (roter Kreis im Schnitt)."""
    raum(c)
    cam0 = V((X0 + 2.5, EL.FENSTER_Y + 0.12, 1.5))
    b = bernd(c, B_FENSTER, heading(B_FENSTER, cam0), look="cam", augen="wach")
    b.arm(c.t0, "r", "stehen", 0.01)
    c.punkte["kreis"] = ("Bernd_kopf", (0.0, 0.0, 0.32))      # Mitte der Wollmütze
    c.pov.shake = 0.15
    k = V((B_FENSTER[0], B_FENSTER[1], KZ["Bernd"]))
    c.pov.at(c.t0, k + V((1.25, -0.28, 0.05)), k + V((0.0, -0.12, 0.08)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, k + V((1.0, -0.24, 0.06)), None, max(0.8, c.t1 - c.t0), lens=32)


@shot("12a_karton", "krimi", lambda T: T.S("p12"))
def s12a(c):
    """„Und die Lichterkette liegt noch im Karton.“ – nah auf den Karton auf der Fensterbank (roter Kreis im Schnitt)."""
    raum(c)
    c.pov.shake = 0.15
    kx, ky = EL.KARTON
    p = V((kx + 0.02, ky, EL.FENSTERBANK_Z + 0.1))
    c.punkte["kreis"] = ("welt", tuple(p))
    c.pov.at(c.t0, p + V((0.95, 0.42, 0.2)), p + V((0, 0.03, 0.0)), 0.01, lens=30)
    c.pov.at(c.t0 + 0.05, p + V((0.8, 0.35, 0.16)), None, max(0.8, c.t1 - c.t0), lens=30)


@shot("13a_lecker", "krimi", lambda T: T.S("b02") - 0.1)
def s13a(c):
    """Bernd vor der Messlatte, ertappt, grinst schief: „Die waren halt so lecker.“ Oma (mit Dose) schaut böse rein."""
    raum(c)
    r = reihe(c, ohne=("Gabi", "Lena", "Nachbar"))
    b = r["Bernd"]
    b.mund(c.t0, "grinsen", 0.01)
    b.brow(c.t0, "sorge", 0.01)
    b.arm(c.t0, "beide", "stehen", 0.01)
    b.say(c.S("b02"), c.env("b02"))
    o = figur(c, "Oma", OMA_13, heading(OMA_13, REIHE["Bernd"]), look=kopf("Bernd"), mund="normal", augen="schmal",
              braue="boese")
    o.arm(c.t0, "r", "kalender", 0.01)
    c.halte("Oma", "r", "keksdose", loc=(0.06, -0.1, -0.06), rot=(-10, 0, 0))
    c.pov.shake = 0.3
    c.pov.at(c.t0, (2.9, 2.75, 1.62), (3.12, 0.85, 1.46), 0.01, lens=28)
    c.pov.at(c.t0 + 0.05, (2.92, 2.55, 1.6), None, max(0.6, c.t1 - c.t0), lens=28)


@shot("14a_lena_folie", "krimi", lambda T: T.S("p13"))
def s14a(c):
    """„Und Lena? Die Schokolade ist vom Nikolaus. Das Papier hat sie noch in der Hand.“ – Lena am Tisch, nah auf
    Hand und Stanniol (roter Kreis im Schnitt), dann auf ihr Grinsen."""
    raum(c)
    (x, y), rot = L_SITZ
    f = figur(c, "Lena_s", (x, y), rot, look="cam", augen="wach", mund="grinsen", z=L_HOCH)
    f.idle = 0.4
    f.arm(c.t0, "l", "tisch", 0.01)
    f.arm(c.t0, "r", "handy_schauen", 0.01)     # Hand mit dem Stanniol über der Tischkante
    c.halte("Lena_s", "r", "folie")
    c.punkte["kreis"] = "handfolie_Lena_s_r"
    c.pov.shake = 0.15
    k = V((x, y, KZ["Lena_s"] + L_HOCH))
    c.pov.at(c.t0, k + V((-0.42, 0.85, 0.22)), k + V((0.0, 0.12, -0.05)), 0.01, lens=30)
    t_h = c.W("p13", 7)
    ziel = V((-2.565, 2.6, 0.86)) + V((0.0, -0.06, 0.12))   # Stanniol (gemessen) und darüber ihr Gesicht
    c.pov.at(t_h - 0.15, ziel + V((-0.32, 0.55, 0.22)), ziel, 0.45, lens=30)


@shot("14b_gabi", "krimi", lambda T: T.S("p13b") - 0.1)
def s14b(c):
    """„Und Gabi? Telefoniert immer noch mit Tante Inge.“ – Gabi in der Küchentür, Handy am Ohr, redet ohne Pause
    (Mund nach der Hüllkurve ihrer eigenen Aussage, ohne Ton) und verdreht die Augen."""
    raum(c)
    cam = V((G_KUECHE[0] - 1.4, G_KUECHE[1] - 0.4, 1.5))
    f = figur(c, "Gabi", G_KUECHE, heading(G_KUECHE, cam), look="cam", augen="wach")
    f.idle = 0.5
    f.arm(c.t0, "r", "telefon", 0.01)
    c.halte("Gabi", "r", "handy", loc=(0.0, -0.03, -0.07), rot=(0, 0, 90))
    f.say(c.t0 + 0.12, c.env("g01"))
    k = V((G_KUECHE[0], G_KUECHE[1], KZ["Gabi"]))
    f.look(c.t0 + 0.8, k + V((-0.5, -0.3, 0.9)), 0.25)    # Augen verdrehen (Blick nach oben)
    f.brow(c.t0 + 0.8, "sorge", 0.2)
    f.look(c.t0 + 1.9, "cam", 0.3)
    c.pov.shake = 0.25
    c.pov.at(c.t0, cam, k + V((0, 0, -0.16)), 0.01, lens=32)
    c.pov.at(c.t0 + 0.05, cam + V((0.18, 0.06, 0.0)), None, max(0.8, c.t1 - c.t0), lens=32)


@shot("16a_dackel", "krimi", lambda T: T.S("p15") - 0.1)
def s16a(c):
    """„Und das allerletzte Plätzchen? Das hat der Dackel.“ – erst der leere Couchtisch, auf „Das hat“ runter auf
    Augenhöhe des Dackels: Er schaut mit dem Zimtstern im Maul unter dem Tisch hervor (Schwanz wedelt)."""
    t_d = c.W("p15", 4)
    raum(c, dackel=DACKEL_ENDE, dackel_vor=(t_d - 0.2, 0.24))
    c.wackel("dackel_kopf", 0, c.t0, c.t1 + 0.5, 6.0, 4.0)
    c.pov.shake = 0.2
    (x, y), _ = DACKEL_ENDE
    c.pov.at(c.t0, (x + 0.1, y - 0.78, 1.25), (x - 0.05, y - 0.05, 0.42), 0.01, lens=28)   # steil auf die leere Platte
    c.pov.at(t_d - 0.15, (x + 0.12, y - 1.25, 0.3), (x - 0.05, y - 0.28, 0.27), 0.5, lens=28)
    c.pov.at(t_d + 0.4, (x + 0.1, y - 1.05, 0.29), None, max(0.6, c.t1 - t_d - 0.4), lens=30)


@shot("16b_hatte", "krimi", lambda T: T.S("p16") - 0.08)
def s16b(c):
    """„Hatte. Du bist so fucking high.“ – du sitzt auf dem Sofa und hältst den Zimtstern hoch, den du dem Dackel
    abgenommen hast; der Dackel (ohne Plätzchen) steht vor dir, guckt hoch und knurrt (GRRR). Auf „Du bist“ guckst du
    in die Kamera und grinst (Refrain: Ranzoom und großes HIGH im Schnitt)."""
    raum(c, dackel=(DACKEL_16B, heading(DACKEL_16B, N_SOFA)))
    c.dreh("dackel_kopf", 0, [(c.t0, float(os.environ.get("DK_KIPP", "-40")))])     # Kopf hoch zum Plätzchen
    c.skal("dackel_keks", [(c.t0, 0.0)])
    c.skal("dackel_keks_guss", [(c.t0, 0.0)])
    f = figur(c, "Nachbar_s", N_SOFA, 0.0, look=kopf("Nachbar_s", N_SOFA) + V((-0.3, -0.3, 0.22)), augen="halb",
              mund="grinsen")
    f.idle = 0.2
    f.schwank = 1.2
    f.arm(c.t0, "l", "sitzen", 0.01)
    f.arm(c.t0, "r", os.environ.get("KEKS_ARM", "pokal"), 0.01)      # wie einen Pokal neben dem Kopf hochstemmen
    c.halte("Nachbar_s", "r", "keks", s=2.0, loc=(0.0, -0.03, -0.14),
            rot=tuple(float(v) for v in os.environ.get("KEKS_ROT", "0,0,0").split(",")))
    t_du = c.W("p16", 1)
    f.look(t_du - 0.1, "cam", 0.15)
    f.eyes(t_du, "riesig", 0.08)
    c.pov.shake = 0.3
    k = V((N_SOFA[0], N_SOFA[1], KZ["Nachbar_s"]))
    c.pov.at(c.t0, k + V((-0.08, -1.6, -0.08)), k + V((-0.16, 0.0, -0.3)), 0.01, lens=24)
    c.pov.at(c.t0 + 0.05, k + V((-0.09, -1.45, -0.09)), None, max(0.6, c.t1 - c.t0), lens=24)
