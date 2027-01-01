"""Besetzung: Aussehen aller Figuren, POV-Hände mit Handy."""
import math
import os

import toon as T
from figur import figur, _hash

BEN = dict(skin="#f3cfb1", hair="#8a5426", hair_style="stachel", head=1.12, top="#ec8a2f", top_style="hoodie", pants="#34415e",
           brow="#5e3818", shoes="#f4f4f4")
LINA = dict(skin="#a8704c", hair="#1c1716", hair_style="lang", head=1.12, shoulder=0.44, width=0.94, top="#2a9d8f", top_style="jacke", shirt="#f6f1e7",
            pants="#2b2d42", lashes=True, brow="#1c1716", band="#f2c230", shoes="#fafafa")
SANDER = dict(skin="#f2d7c6", hair="#3b1a14", hair_style="bob", head=1.04, top="#34373e", top_style="blazer", pants="#2a2c31",
              shoes="#151515", sole="#151515", h=1.1, glasses="#141414", lips="#a3434a", lashes=True, brow="#4a1f15",
              head_w=0.93, width=0.92, shoulder=0.44)
POHL = dict(skin="#e8b998", hair="#b9b5ad", hair_style="grau", head=1.06, top="#35618f", top_style="arbeit", pants="#2e4058",
            shoes="#4a3424", sole="#2a1e14", h=1.08, brow="#9c978e", brow_h=1.5, beard="#aaa59c", cap="#24344d",
            width=1.12, mouth="#5d2a24")

FAHRER = dict(skin="#e9c2a0", hair="#2a211c", hair_style="kurz", top="#2b2f36", top_style="jacke", shirt="#1f2226",
              pants="#23262c", shoes="#151515", sole="#151515", h=1.12, width=1.18, shoulder=0.56, head=1.05,
              brow="#2a211c", cap="#1c1d22", glasses="#111111", lenses="#14171c", vollbart="#3a2c22", mouth="#4a2422")

KIDS_SKIN = ["#f3d2b6", "#e8b48f", "#c68a62", "#8d5a3b", "#f6d9c4", "#d7a27c", "#5e3a28"]
KIDS_HAIR = ["#2a1d16", "#6b4423", "#d4a55a", "#151212", "#8c3b1f", "#3d2b20", "#b78a4c"]
KIDS_TOP = ["#d94f4f", "#4f7fd9", "#5bbf72", "#9b6bd1", "#f0c64a", "#e07ab5", "#4ab3c4", "#e8e8e8", "#545b66",
            "#c96a3a"]
KIDS_STYLE = ["kurz", "stachel", "lang", "zopf", "locken", "kurz", "lang"]


def kid_spec(i):
    def pick(lst, k):
        return lst[int(_hash(f"kid{i}", k) * len(lst)) % len(lst)]
    st = pick(KIDS_STYLE, 3)
    return dict(skin=pick(KIDS_SKIN, 1), hair=pick(KIDS_HAIR, 2), hair_style=st, top=pick(KIDS_TOP, 4),
                top_style="hoodie" if _hash(f"kid{i}", 5) < 0.5 else "jacke", pants=pick(["#2d3443", "#3b4a6b", "#2f2f2f",
                                                                                         "#5a5040"], 6),
                lashes=st in ("lang", "zopf"), brow=pick(KIDS_HAIR, 2), band=pick(KIDS_TOP, 7), head=1.1)


def _glied(name, p0, p1, r, mat, parent, line, r2=None):
    """Kapsel von p0 nach p1 (im Raum des Elternteils)."""
    from mathutils import Vector
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    e = T.empty(f"{name}_achse", tuple(p0), parent)
    e.rotation_mode = "QUATERNION"
    e.rotation_quaternion = d.normalized().to_track_quat("-Z", "Y")
    T.capsule(name, r, d.length, mat, parent=e, line=line, r2=r2, segs=16)
    return e


def pov_haende(cam, phone_tex=None, line=0.0022, sleeve="#27365c", skin="#efc4a2"):
    """Noahs rechte Hand hält das Handy (wie im Vorbild): Handfläche hinter dem Gerät, Daumen am rechten Rand,
    Fingerspitzen links um die Kante, Ärmel kommt von unten rechts ins Bild. Bildschirm bleibt frei.
    Kamera-Raum: -Z nach vorn, Y nach oben, X nach rechts."""
    R = {}
    rig = T.empty("pov_rig", (0, 0, 0), cam)
    sl = T.mat("Noah_aermel", sleeve)
    sk = T.mat("Noah_haut", skin)
    hp = T.empty("pov_handy", (0.0, -0.058, -0.25), rig, rot=(-6, 0, 0))
    R["handy"] = hp
    body = T.mat("Handy", "#17181c")
    T.box("handy_koerper", (0.074, 0.152, 0.009), body, parent=hp, line=line, bevel=0.006)
    scr = T.mat("Handy_bild", "#0d1117", tex=phone_tex)
    T.plane("handy_bild", (0.067, 0.145), scr, loc=(0, 0, 0.0047), rot=(0, 0, 0), parent=hp)
    R["bild"] = scr
    hd = T.empty("pov_hand_r", (0.0, 0.0, 0.0), hp)
    # Handfläche hinter dem Gerät (unten rechts), Ballen schaut rechts hervor
    T.ellipsoid("pov_handfl", (0.078, 0.10, 0.032), sk, loc=(0.016, -0.04, -0.021), parent=hd, line=line)
    T.ellipsoid("pov_ballen", (0.03, 0.05, 0.028), sk, loc=(0.042, -0.052, -0.006), parent=hd, line=line)
    # Daumen vorn am rechten Rand, nach oben-innen
    _glied("pov_daumen_grund", (0.046, -0.062, -0.002), (0.043, -0.03, 0.006), 0.0115, sk, hd, line)
    _glied("pov_daumen_spitze", (0.043, -0.03, 0.006), (0.034, -0.006, 0.008), 0.0105, sk, hd, line, r2=0.0095)
    # Fingerspitzen links um die Kante
    for k, y in enumerate((-0.058, -0.037, -0.016, 0.004)):
        ln = 0.011 if k in (1, 2) else 0.008
        _glied(f"pov_finger_{k}", (-0.045, y, -0.006), (-0.045 + ln, y + 0.002, 0.002), 0.0074, sk, hd, line,
               r2=0.0068)
        _glied(f"pov_fingerruecken_{k}", (-0.02, y - 0.003, -0.012), (-0.047, y, -0.006), 0.0085, sk, hd, line)
    # Handgelenk und Ärmel nach unten rechts aus dem Bild
    _glied("pov_gelenk", (0.028, -0.085, -0.024), (0.07, -0.16, -0.05), 0.026, sk, hd, line, r2=0.028)
    _glied("pov_aermel", (0.06, -0.14, -0.045), (0.16, -0.36, -0.1), 0.036, sl, hd, line, r2=0.042)
    R["hand_r"] = hd
    return R


# Teil 3: Gestalt hinter der Turnhalle (nur von hinten zu sehen, Kapuze auf)
GESTALT = dict(skin="#e2b893", hair="#2a2622", hair_style="kurz", top="#3a4135", top_style="hoodie", pants="#24272d",
               shoes="#141414", sole="#141414", h=1.13, width=1.15, shoulder=0.56, head=1.04, brow="#2a2622",
               kapuze_auf=True, vollbart="#3b3029", brow_h=1.4, mouth="#4a2422")   # Teil 4: Papa, Bart = erwachsener


# DER STROMAUSFALL (neue Serie): Mo (bester Freund), Sophie (sitzt vor ihnen), Herr Kramer (Lehrer),
# „Schatten“ (der 25. auf Jonas' Platz: Kapuze, schwarzes Gesicht, nur weiße Augen)
MO = dict(skin="#b97b55", hair="#171310", hair_style="locken", head=1.12, top="#3f8f57", top_style="hoodie",
          pants="#2b3140", brow="#171310", shoes="#f2f2f2")
SOPHIE = dict(skin="#f4d4bb", hair="#d6a95c", hair_style="zopf", head=1.12, shoulder=0.44, width=0.94, top="#b8477f",
              top_style="jacke", shirt="#f5efe4", pants="#2f3346", lashes=True, brow="#9c7442", band="#f2f2f2",
              shoes="#fafafa")
KRAMER = dict(skin="#e9c2a0", hair="#5b4330", hair_style="kurz", top="#5f6f52", top_style="jacke", shirt="#f2f2ee",
              pants="#3a3e47", shoes="#3a2a20", sole="#22180f", h=1.1, width=1.08, shoulder=0.52, head=1.04,
              brow="#5b4330", glasses="#2a2a2a", mouth="#5a2a24")
SCHATTEN = dict(skin="#101012", hair="#101012", hair_style="kurz", top="#1b1d22", top_style="hoodie", pants="#15171b",
                shoes="#111111", sole="#111111", head=1.1, brow="#101012", eyes="#f4f4f4", mouth="#101012",
                kapuze_auf=True)
EMIL = dict(BEN, hair="#3a2a1e", top="#d9822b")            # Vorahnung: Finns bester Freund (orange Hoodie)
LARA = dict(SOPHIE, hair="#5a3320", top="#2c7a7b")         # Vorahnung: Lara (petrol)
WOLFF = dict(KRAMER, hair="#9a9a9a", top="#3b4a6b")        # Vorahnung: Klassenlehrer Herr Wolff (grau, blaue Jacke)


EXTRA = {}                       # Figuren, die es nur in der laufenden Folge gibt (kulisse.py BESETZUNG)


def baue(name, which, pose="stehen", loc=(0, 0, 0), rot=0.0, detail=True, line=0.0065):
    spec = {"ben": BEN, "lina": LINA, "sander": SANDER, "pohl": POHL, "fahrer": FAHRER, "gestalt": GESTALT,
            "mo": MO, "sophie": SOPHIE, "kramer": KRAMER, "schatten": SCHATTEN, "emil": EMIL, "lara": LARA, "wolff": WOLFF,
            "gamer": GAMER, "muellmann": MUELLMANN, "kassierer": KASSIERER, "oma": OMA, "joggerin": JOGGERIN,
            "nikolaus": NIKOLAUS, "gamer3": GAMER3, "gamer3_s": GAMER3_S, "muellmann3": MUELLMANN3,
            "kassierer3": KASSIERER3, "oma3": OMA3, "kind1": KIND1, "kind2": KIND2, "mutter": MUTTER, "typ": TYP,
            "polizist": POLIZIST, "polizistin": POLIZISTIN, "gamer4": GAMER4, "gamer4_s": GAMER4_S, "mama": MAMA,
            "papa": PAPA, "kind1r": KIND1R, "kind2r": KIND2R, "kassierer4": KASSIERER3, "oma4": OMA3,
            "muellmann4": MUELLMANN3, "typ4": TYP4, "joggerin4": JOGGERIN4, "kind3": KIND3,
            "kind4": KIND4, "weihnachtsmann": WEIHNACHTSMANN, "mutter2": MUTTER2, "kind5": KIND5, "kind6": KIND6,
            "kind7": KIND7, "gabi": GABI, "bernd": BERND, "oma8": OMA8, "gamer_s2": GAMER_S2, "empfang": EMPFANG,
            "tierarzt": TIERARZT, "typ_s2": TYP_S2, "oma_s2": OMA_S2, "kontrolleur": KONTROLLEUR,
            "mutter_s2": MUTTER_S2, "maske": MASKE, "regisseur": REGISSEUR, "zombie1": ZOMBIE1, "zombie2": ZOMBIE2,
            "zombie3": ZOMBIE3, "zombie4": ZOMBIE4, "anzug": ANZUG, "techniker": TECHNIKER,
            "gamer_hl": GAMER_HL, "opa": OPA, "mama_hl": MAMA_HL, "papa_hl": PAPA_HL,
            "buergermeister": BUERGERMEISTER, "kassierer_m": KASSIERER_M, "kontrolleur_m": KONTROLLEUR_M,
            "tierarzt_m": TIERARZT_M, "oma_m": OMA_M, "gabi_m": GABI_M, "bernd_m": BERND_M, "mutter_m": MUTTER_M,
            "kind1_m": KIND1_M, "kind3_m": KIND3_M, "kind5_m": KIND5_M,
            "gamer_nj": GAMER_NJ, "nachb1": NACHB1, "nachb2": NACHB2, "nachb3": NACHB3, "nachb4": NACHB4,
            "nachb5": NACHB5, "oma_nj": OMA_NJ, "muellmann_nj": MUELLMANN_NJ, "mama_nj": MAMA_NJ, **EXTRA}.get(which)
    if spec is None:
        spec = kid_spec(int(which.replace("kid", "")))
    return figur(name, spec, pose=pose, loc=loc, rot=rot, detail=detail, line=line)


# SO HIGH (neue Serie): der Gamer (Hauptfigur, nie mit Namen), Müllmann, Kiosk-Kassierer, zwei Kundinnen
GAMER = dict(skin="#f0c6a6", hair="#3b2a20", hair_style="stachel", head=1.14, top="#6a45c2", top_style="hoodie",
             pants="#8d919b", shoes="#f6f6f2", socken=True, brow="#3b2a20", augenweiss="#f4b2aa", lider=True,
             augen_tex=os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "augen_rot.png"),
             augenringe="#a8788c", headset="#1c1e24", headset_akzent="#39f08a", mouth="#6b2a2a")
MUELLMANN = dict(skin="#e3b08c", hair="#7a6f66", hair_style="kurz", head=1.08, top="#2f4b6e", top_style="jacke",
                 shirt="#2f4b6e", pants="#2c3d58", shoes="#2a2420", sole="#1a1512", h=1.08, width=1.12, shoulder=0.54,
                 brow="#5a4a3e", beard="#5a4a3e", cap="#ff7a1a", weste="#ff7a1a", laecheln=True, mouth="#7a2a2a")
KASSIERER = dict(skin="#c98b62", hair="#1a1412", hair_style="kurz", head=1.08, top="#d23f3f", top_style="jacke",
                 shirt="#f4efe6", pants="#2b2f3a", shoes="#1d1d1d", sole="#111111", h=1.05, width=1.06,
                 brow="#1a1412", vollbart="#1f1714", laecheln=True, mouth="#7a2a2a")
OMA = dict(skin="#f2d3bd", hair="#d4d0ca", hair_style="dutt", head=1.06, shoulder=0.45, width=0.98, top="#7fb5a0",
           top_style="jacke", shirt="#f6efe2", pants="#5b5f6e", lashes=True, brow="#a9a49c", glasses="#7a4a2a",
           h=0.96, laecheln=True, shoes="#6b4a32", sole="#3a2a1e")
JOGGERIN = dict(skin="#8d5a3b", hair="#151212", hair_style="zopf", head=1.1, shoulder=0.44, width=0.94, top="#f0c64a",
                top_style="hoodie", pants="#2b2d42", lashes=True, brow="#151212", band="#e04848", laecheln=True,
                shoes="#fafafa")

# SO HIGH Folge 2: der Müllmann als Nikolaus (roter Mantel über der Warnweste, Zipfelmütze statt orangener Kappe,
# weißer Kostümbart über Schnurrbart und Grinsen, weiße Handschuhe, Jutesack). Arbeitshose und Stiefel bleiben.
NIKOLAUS = dict(MUELLMANN, top="#c4232e", top_style="nikolaus", cap=None, weste=None, mantel="#c4232e",
                warnweste="#ff7a1a", muetze="#c4232e", fakebart="#f6f4ef", sack="#9a7448", hand="#f4f1ea",
                shoes="#1d1b1e", sole="#111111")


# SO HIGH Folge 3: „Die Hose“. Der Gamer im Straßen-Outfit: Hoodie, Kapuze (klappt hoch), Sonnenbrille (rutscht), aber
# KEINE Hose: Herzchen-Boxershorts, nackte Beine, weiße Tennissocken mit Ringeln, dunkelblaue Badelatschen. Kein Headset.
# Am Schreibtisch (sitzend) mit Headset, ebenfalls in Boxershorts (Beine bleiben unter dem Tisch).
_F3 = dict(boxer="boxer_herzen.png", tennissocken="#f7f7f2", gesicht=True)
GAMER3_S = dict(GAMER, socken=False, **_F3)
GAMER3 = dict(GAMER, socken=False, headset=None, latschen="#22407a", kapuze_piv=True, sonnenbrille="#16191f", **_F3)
# Müllmann und Kassierer: Grinsen jetzt umschaltbar (lächeln sonst immer; diesmal einmal nicht)
MUELLMANN3 = dict(MUELLMANN, laecheln=False, gesicht=True)
KASSIERER3 = dict(KASSIERER, laecheln=False, gesicht=True)
OMA3 = dict(OMA, laecheln=False, gesicht=True, top="#a5394a", shirt="#f2e6d6", pants="#4a4e5c")   # Wintermantel weinrot
KIND1 = dict(skin="#f3d2b6", hair="#d4a55a", hair_style="zopf", head=1.22, h=0.72, width=0.84, shoulder=0.40,
             top="#e8483f", top_style="jacke", shirt="#f6f1e7", pants="#33405e", shoes="#f2f2f2", lashes=True,
             brow="#a8772f", band="#f0c64a", gesicht=True)
KIND2 = dict(skin="#c68a62", hair="#151212", hair_style="locken", head=1.22, h=0.72, width=0.84, shoulder=0.40,
             top="#2fa36b", top_style="jacke", shirt="#f6f1e7", pants="#3a3f4b", shoes="#e04848", sole="#ffffff",
             brow="#151212", gesicht=True, kritzel=True, stirn=38)
MUTTER = dict(skin="#f1cdb2", hair="#5a3320", hair_style="bob", head=1.06, shoulder=0.45, width=0.98, top="#c9a86a",
              top_style="jacke", shirt="#f4efe6", pants="#2b2f3a", lashes=True, brow="#4a2a1a", shoes="#3a2a20",
              sole="#22180f", lips="#b04a4a", gesicht=True)
TYP = dict(skin="#e2b893", hair="#2a2622", hair_style="kurz", head=1.08, top="#3f7d4e", top_style="jacke",
           shirt="#f2f2ee", pants="#2a2c31", shoes="#f2f2f2", cap="#262a33", brow="#2a2622", beard="#2a2622",
           gesicht=True)
POLIZIST = dict(skin="#e9c2a0", hair="#3a2a20", hair_style="kurz", head=1.08, top="#26314a", top_style="jacke",
                shirt="#26314a", pants="#1e2436", shoes="#131313", sole="#0b0b0b", h=1.06, width=1.1, shoulder=0.53,
                brow="#3a2a20", beard="#3a2a20", polizei=True, gesicht=True)
POLIZISTIN = dict(skin="#c98b62", hair="#1c1716", hair_style="zopf", head=1.08, shoulder=0.45, width=0.98,
                  top="#26314a", top_style="jacke", shirt="#26314a", pants="#1e2436", shoes="#131313", sole="#0b0b0b",
                  lashes=True, brow="#1c1716", band="#1c1716", polizei=True, gesicht=True)


# SO HIGH Folge 4: „Heiligabend“. Der Gamer im Weihnachts-Outfit: Hoodie, Weihnachtsmütze, Rentiergeweih, blinkende
# Lichterkette um den Hals und diesmal MIT Hose (Jeans, in die Tennissocken gesteckt, dazu wieder Badelatschen).
# Mütze, Geweih und Lichterkette hängen an eigenen Drehpunkten (werden im Zimmer nacheinander aufgesetzt).
GAMER4 = dict(GAMER, socken=False, headset=None, latschen="#22407a", tennissocken="#f7f7f2", gesicht=True,
              pants="#3f5f93", muetze="#c4232e", muetze_piv=True, geweih="#8a5a32", lichterkette=True)
GAMER4_S = dict(GAMER, gesicht=True)                     # am Schreibtisch (Headset, Jogginghose, Socken)
# Mama: Wellness-Abend. Rosa Bademantel, weißer Handtuch-Turban, grüne Gesichtsmaske, Gurkenscheiben auf den Augen,
# nackte Waden, flauschige Hausschuhe.
MAMA = dict(MUTTER, hair_style="glatze", top="#f2a2c0", top_style="bademantel", bademantel="#f2a2c0",
            turban="#fbfbf6", maske="#9fd07e", gurken=True, pants="#f1cdb2", shoes="#f7c9d9", sole="#eab0c4",
            lips=None)
# Papa: grauer Jogginganzug, Bauch, Schnurrbart, liegt mit Chips auf dem Sofa (sitzend gebaut, Beine auf dem Sofa)
PAPA = dict(skin="#e9c2a0", hair="#8a8178", hair_style="grau", head=1.08, top="#9a9ea6", top_style="jacke",
            shirt="#e8e4dc", pants="#8d919b", shoes="#6b5444", sole="#4a3a2e", h=1.08, width=1.22, shoulder=0.56,
            brow="#6e665e", beard="#7a7068", bauch=0.07, gesicht=True, mouth="#5d2a24")
# Kinder auf dem Schulweg (Folge-3-Kinder mit Schulranzen); Kind 2 trägt noch das Autogramm auf der Stirn
KIND1R = dict(KIND1, ranzen="#3a7bd5")
KIND2R = dict(KIND2, ranzen="#f0a020")
TYP4 = dict(TYP)
JOGGERIN4 = dict(JOGGERIN, laecheln=False, gesicht=True)


# SO HIGH Folge 6: zwei weitere Kinder für Kinderchor und Karussell-Schlange (Größe wie Kind 1 und 2)
KIND3 = dict(KIND1, skin="#8d5a3b", hair="#151212", hair_style="kurz", top="#4f7fd9", lashes=False, brow="#151212",
             band=None, pants="#2d3443", shoes="#f0c64a")
KIND4 = dict(KIND2, skin="#f6d9c4", hair="#d4a55a", hair_style="lang", top="#f0c64a", kritzel=False, lashes=True,
             brow="#a8772f", band="#e07ab5", shoes="#4f7fd9", sole="#ffffff")


# SO HIGH Folge 7: der Kassierer als Weihnachtsmann (roter Mantel mit Pelz, Zipfelmütze, weißer Kostümbart über
# seinem schwarzen Vollbart, weiße Handschuhe, rote Hose, schwarze Stiefel), eine zweite Mutter, drei weitere Kinder.
WEIHNACHTSMANN = dict(KASSIERER3, top="#c4232e", top_style="nikolaus", mantel="#c4232e", muetze="#c4232e",
                      fakebart="#f6f4ef", hand="#f4f1ea", pants="#b3202c", shoes="#1d1b1e", sole="#111111")
MUTTER2 = dict(MUTTER, skin="#c68a62", hair="#1c1716", hair_style="lang", top="#3f7d8c", shirt="#f2efe8",
               pants="#33363f", brow="#1c1716", lips="#9a3a40", shoes="#2a2a2e", sole="#151515")
KIND5 = dict(KIND1, skin="#e8b48f", hair="#8c3b1f", hair_style="locken", top="#9b6bd1", band=None, lashes=False,
             brow="#8c3b1f", shoes="#e8e8e8")
KIND6 = dict(KIND2, skin="#f3d2b6", hair="#3d2b20", hair_style="zopf", top="#e07ab5", kritzel=False, lashes=True,
             brow="#3d2b20", band="#4ab3c4", shoes="#5bbf72", sole="#ffffff")
KIND7 = dict(KIND1, skin="#5e3a28", hair="#151212", hair_style="stachel", top="#5bbf72", band=None, lashes=False,
             brow="#151212", pants="#3b4a6b", shoes="#d94f4f")
# SO HIGH Folge 8: die Nachbarsfamilie aus Nummer 13. „Tante Gabi“ (roter Pulli), „Onkel Bernd“ (grüner Pulli,
# Schnurrbart, kleiner Bauch), dazu die Oma mit dem Dackel – die, die sich immer bekreuzigt.
GABI = dict(MUTTER, hair="#a8642e", hair_style="bob", top="#b8323a", top_style="pulli", shirt="#f4efe6",
            pants="#2b2f3a", brow="#7a4420", lips="#b04a4a")
BERND = dict(PAPA, hair="#3a2a20", hair_style="kurz", top="#2f5d4a", top_style="pulli", beard="#3a2a20",
             brow="#3a2a20", bauch=0.05, pants="#3a3f4b", shoes="#3a2a20")
OMA8 = dict(OMA3)   # weinrote Strickjacke wie auf dem Markt: Wer die Serie kennt, erkennt sie sofort

# SO HIGH Staffel 2, Folge 1: „Der Tierarzt“. Du in Jogginghose, Tennissocken und Badelatschen (Headset bleibt auf),
# die Frau am Empfang (petrolfarbene Praxiskleidung), Dr. Krause (weißer Kittel, Brille, grauer Bart, Stethoskop),
# der Typ mit dem Dackel (heißt nicht Bello) und die Oma mit der Katzenbox (die, die sich immer bekreuzigt).
GAMER_S2 = dict(GAMER, socken=False, latschen="#22407a", tennissocken="#f7f7f2", gesicht=True)
EMPFANG = dict(skin="#e8b48f", hair="#3a2418", hair_style="zopf", head=1.08, shoulder=0.45, width=0.98,
               top="#2f9c94", top_style="pulli", pants="#2f9c94", shoes="#f4f4f2", sole="#d9d9d9", lashes=True,
               brow="#3a2418", band="#2f9c94", lips="#b04a4a", glasses="#6a2a4a", gesicht=True)
TIERARZT = dict(skin="#efc9a8", hair="#c9c5bd", hair_style="grau", head=1.08, top="#f7f7f4", top_style="kittel",
                shirt="#9cc3e6", krawatte="#2b4f86", stetho="#2a2c32", pants="#3a4150", shoes="#3a2a20",
                sole="#22180f", h=1.08, width=1.08, shoulder=0.52, brow="#9c978e", brow_h=1.4, vollbart="#b9b5ad",
                glasses="#2a2a2e", gesicht=True, mouth="#5d2a24")
TYP_S2 = dict(TYP)
OMA_S2 = dict(OMA3)

# SO HIGH Staffel 2, Folge 2: „Der Follower“. Der Kontrolleur in Zivil (unauffällig: anthrazit Jacke, Jeans,
# Schnurrbart, dunkle Mütze); den Dienstausweis trägt er an der Brust bzw. hält ihn hoch (Hand-Requisit).
KONTROLLEUR = dict(skin="#e8b998", hair="#4a3b30", hair_style="kurz", head=1.08, top="#59606b", top_style="jacke",
                   shirt="#d9d4c8", pants="#2f3b52", shoes="#1d1d1d", sole="#111111", h=1.06, width=1.1,
                   shoulder=0.53, brow="#3a2e26", beard="#4a3b30", cap="#2a2d33", gesicht=True, mouth="#6b2a2a")
MUTTER_S2 = dict(MUTTER2)   # Fahrgast hinten im Bus

# SO HIGH Staffel 2, Folge 3: „Das Casting“. Maskenbildnerin (schwarzes Oberteil, Dutt, Brille), Regisseur
# (Sonnenbrille drinnen, schwarzer Pulli, grauer Bart, Schiebermütze), vier Zombie-Komparsen in Maske (graugrüne Haut,
# dunkle Augenringe, gelbliches Augenweiß, Kleidung in schmutzigen Farben). Kein Blut.
MASKE = dict(skin="#c68a62", hair="#1c1716", hair_style="dutt", head=1.08, shoulder=0.45, width=0.98,
             top="#26262b", top_style="pulli", pants="#2b2d42", shoes="#151515", sole="#111111", lashes=True,
             brow="#1c1716", lips="#a3434a", glasses="#b0413e", gesicht=True)
REGISSEUR = dict(skin="#e9c2a0", hair="#9a948a", hair_style="grau", head=1.08, top="#1b1c20", top_style="pulli",
                 shirt="#1b1c20", pants="#c9b892", shoes="#3a2a20", sole="#22180f", h=1.08, width=1.08, shoulder=0.52,
                 brow="#7a746a", brow_h=1.4, vollbart="#9a948a", cap="#4a3b30", sonnenbrille="#16191f",
                 gesicht=True, mouth="#5d2a24")
_ZOMBIE = dict(augenringe="#4e3d55", augenweiss="#e9e2c4", mouth="#3a1f22", brow="#3a3530", gesicht=True,
               laecheln=False)
ZOMBIE1 = dict(_ZOMBIE, skin="#a3b394", hair="#3a2f26", hair_style="stachel", head=1.08, top="#6b5d4f",
               top_style="jacke", shirt="#8c8170", pants="#3d3a35", shoes="#2a2420", sole="#1a1512")
ZOMBIE2 = dict(_ZOMBIE, skin="#9fae9a", hair="#5a4a3a", hair_style="lang", head=1.08, shoulder=0.45, width=0.96,
               top="#7a4b4b", top_style="pulli", pants="#3a3d48", shoes="#2a2a2e", sole="#1a1a1e", lashes=True)
ZOMBIE3 = dict(_ZOMBIE, skin="#aab59b", hair="#26221e", hair_style="kurz", head=1.1, top="#55605a",
               top_style="hoodie", pants="#45403a", shoes="#3a3530", sole="#22201c", width=1.12, h=1.06)
ZOMBIE4 = dict(_ZOMBIE, skin="#98a890", hair="#b9b5ad", hair_style="grau", head=1.06, top="#5f5a6e",
               top_style="jacke", shirt="#9a9485", pants="#33363d", shoes="#2a2420", sole="#1a1512", beard="#9a958c")

# SO HIGH Staffel 2, Folge 4: „Der Aufzug“. Der Mann im Anzug (dunkelblauer Anzug, weißes Hemd, rote Krawatte, Brille,
# Rollkoffer) und der Aufzugtechniker: das Gesicht des Müllmanns aus Staffel 1 (gleiche Stimme: „Junge… deine Hose.“),
# diesmal im blauen Arbeitsanzug mit Kappe und Werkzeugkoffer.
ANZUG = dict(skin="#efc9a8", hair="#2a211c", hair_style="kurz", head=1.06, top="#2c3444", top_style="anzug",
             shirt="#f7f7f4", krawatte="#b8323a", pants="#2c3444", shoes="#151515", sole="#0b0b0b", h=1.08,
             width=1.06, shoulder=0.52, brow="#2a211c", glasses="#1c1c20", gesicht=True, mouth="#5d2a24")
TECHNIKER = dict(MUELLMANN3, top="#3a5f8f", top_style="jacke", shirt="#2f4b6e", pants="#3a5f8f", cap="#2a3a52",
                 weste=None)

# SO HIGH Weihnachts-Special „Heiligabend-Bingo“: Heiligabend bei Oma. Du im Hoodie mit Weihnachtsmütze (Headset bleibt
# auf), Opa (graue Haare, weißer Schnurrbart, Brille, beige Strickjacke, schläft auf dem Sofa ein), Mama im grünen
# Pulli (diesmal ohne Bademantel), Papa im roten Weihnachtspulli mit Bauch und Lichterkette um den Hals.
GAMER_HL = dict(GAMER_S2, muetze="#c4232e", muetze_piv=True)
OPA = dict(PAPA, hair="#dcd8d0", hair_style="grau", top="#c9b48e", top_style="pulli", shirt="#f2eee6",
           pants="#5a5448", shoes="#4a3a2e", brow="#d8d4cc", brow_h=1.3, beard="#f2f0ec", glasses="#3a3a3e",
           bauch=0.04, skin="#efcfb4")
MAMA_HL = dict(MUTTER, top="#2f7a52", top_style="pulli", shirt="#f4efe6", pants="#2b2f3a")
PAPA_HL = dict(PAPA, top="#c0303a", top_style="pulli", shirt="#f4efe6", pants="#3a3f4b", lichterkette=True)

# SO HIGH „In dieser Stadt schläft keiner“: Niemand in der Stadt schläft, alle haben Augenringe. Der Bürgermeister hält
# seine Rede im hellblauen Bademantel mit goldener Amtskette (Gesicht des Mannes im Anzug aus S2F4, graue Schläfen).
RINGE = "#8c7a98"
BUERGERMEISTER = dict(ANZUG, top="#8fb3dd", top_style="bademantel", bademantel="#8fb3dd", krawatte=None,
                      pants="#3b4f73", shoes="#2b2d33", hair="#6f675f", amtskette="#e3b341", augenringe=RINGE)
KASSIERER_M = dict(KASSIERER3, augenringe=RINGE)
KONTROLLEUR_M = dict(KONTROLLEUR, augenringe=RINGE)
TIERARZT_M = dict(TIERARZT, augenringe=RINGE)
OMA_M = dict(OMA8, augenringe=RINGE)
GABI_M = dict(GABI, augenringe=RINGE)
BERND_M = dict(BERND, augenringe=RINGE)
MUTTER_M = dict(MUTTER, augenringe=RINGE)
KIND1_M = dict(KIND1, augenringe=RINGE)
KIND3_M = dict(KIND3, augenringe=RINGE)
KIND5_M = dict(KIND5, augenringe=RINGE)

# SO HIGH „Neujahrsmorgen“: Du als letzter Mensch der Welt (Nudelsieb als Helm, Bettdecke als Umhang, Jogginghose,
# Tennissocken, Badelatschen). Fünf übernächtigte Nachbarn im (geschlossenen) Bademantel: blass, Augenringe, Partyhüte,
# Lockenwickler, Zipfelmütze zum Schlafen, Schlafmaske, Luftschlangen. Mama trägt dieselbe grüne Gesichtsmaske wie in
# „Heiligabend“. Oma und Müllmann wie immer.
GAMER_NJ = dict(GAMER_S2, headset=None, muetze_piv=True, sieb="#b7bfca", umhang="#2aa198")
_NB = dict(top_style="bademantel", augenringe="#8a6f96", lider=True, gesicht=True, laecheln=False, augenweiss="#f6e4de")
NACHB1 = dict(BERND, **_NB)
NACHB1.update(skin="#e9ddd5", top="#7fa8dc", bademantel="#7fa8dc", schlafanzug="#f4f1e6", pants="#f4f1e6", shoes="#7a5a42", sole="#4a3a2e",
              partyhut=("#e8483f", "#ffd23f", 16), luftschlange=("#ffd23f",))
NACHB2 = dict(GABI, **_NB)
NACHB2.update(skin="#ecdfd8", top="#b48be0", bademantel="#b48be0", schlafanzug="#ffe08a", pants="#ffe08a", shoes="#f29ac0", sole="#c96f98",
              lockenwickler="#ff7fb0", lips=None)
NACHB3 = dict(OPA, **_NB)
NACHB3.update(skin="#e8dcd2", top="#a9744f", bademantel="#a9744f", schlafanzug="#c9d3e3", pants="#c9d3e3", shoes="#5a4636", sole="#3a2e26",
              muetze="#5f86c4", pelz="#eef1f6")
NACHB4 = dict(TYP, **_NB)
NACHB4.update(skin="#e4d8cd", cap=None, hair_style="stachel", top="#8a9099", bademantel="#8a9099", schlafanzug="#5b6f94", pants="#5b6f94",
              shoes="#3f7d4e", sole="#2c5a38", partyhut=("#49b06a", "#ff8ad0", -18), luftschlange=("#ff5da2", "#49c7e8"))
NACHB5 = dict(MUTTER2, **_NB)
NACHB5.update(skin="#e2cdbd", hair_style="dutt", top="#8fd0b4", bademantel="#8fd0b4", schlafanzug="#ffc9b0", pants="#ffc9b0", shoes="#f4f1ea",
              sole="#cfc9bd", schlafmaske="#5b3aa8", lips=None)
OMA_NJ = dict(OMA8, dutt_oben="#b0303f", perlen="#fbf6ea")      # Dutt oben auf, Perlen: auch von vorn sofort eine Oma
MUELLMANN_NJ = dict(MUELLMANN3)
MAMA_NJ = dict(MAMA, schlafanzug="#fff1d6", luftschlange=("#ffd23f",))
