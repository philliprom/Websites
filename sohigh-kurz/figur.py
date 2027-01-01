"""Toon-Figuren aus einfachen Formen: großer Kopf, große Augen, Gelenk-Puppe (starre Teile an Drehpunkten).

figur(name, spec, pose) baut die Figur mit Blick nach -Y und gibt ein Dict mit allen Drehpunkten zurück,
die animiert werden (kopf, hals, torso, arme, beine, mund, augen, brauen).
"""
import math

import bmesh
from mathutils import Vector

import toon as T


def _hash(name, k):
    h = 2166136261
    for ch in f"{name}:{k}":
        h = (h ^ ord(ch)) * 16777619 & 0xFFFFFFFF
    return (h % 10000) / 10000.0


def smoothstep(a, b, x):
    t = max(0.0, min(1.0, (x - a) / (b - a)))
    return t * t * (3 - 2 * t)


SPEC_DEFAULT = dict(
    skin="#f1c7a5", hair="#4a3426", hair_style="kurz", top="#3b5ba5", top_style="hoodie", pants="#2d3443",
    shoes="#f2f2f2", h=1.0, head=1.0, brow="#3a2a20", eyes="#1b1b1b", glasses=None, beard=None, mouth="#6b2a2a",
    width=1.0, cap=None, lips=None, lashes=False, sole="#d9d9d9",
    # VERSTRAHLT: Schlafaugen (Lider), Augenringe, Headset, Socken statt Schuhe, Warnweste, Lächeln
    augenweiss="#fbfbf8", lider=False, augenringe=None, headset=None, headset_akzent="#39f08a", socken=False,
    weste=None, laecheln=False, augen_tex=None,
    # Folge 2: Nikolaus-Kostüm (Mantel mit Pelz, Zipfelmütze, abnehmbarer Bart, Sack), Handschuhe
    mantel=None, pelz="#f4f1ea", muetze=None, fakebart=None, sack=None, hand=None, warnweste=None,
    # Folge 3: Boxershorts (Textur, nackte Beine), Tennissocken, Badelatschen; umschaltbare Münder (Grinsen, Schock);
    # Kapuze und Sonnenbrille an eigenen Drehpunkten; Polizei-Uniform; Kritzel (Autogramm) auf der Stirn
    boxer=None, tennissocken=None, latschen=None, gesicht=False, kapuze_piv=False, sonnenbrille=None, polizei=False,
    kritzel=False, kind=False,
    # Folge 4: Weihnachts-Outfit (Mütze zum Aufsetzen, Rentiergeweih, blinkende Lichterkette um den Hals), Mamas
    # Wellness-Abend (Bademantel, Handtuch-Turban, grüne Gesichtsmaske, Gurkenscheiben), Schulranzen, Papas Bauch
    muetze_piv=False, geweih=None, lichterkette=False, bademantel=None, schlafanzug=None, turban=None, maske=None, gurken=False,
    ranzen=None, bauch=0.0,
    # Staffel 2, Folge 1: Arztkittel (weiß, bis zur Mitte der Oberschenkel), Hemd mit Krawatte, Stethoskop um den Hals
    krawatte=None, stetho=None,
    # „In dieser Stadt“: goldene Amtskette des Bürgermeisters (Farbe)
    amtskette=None,
    # „Neujahrsmorgen“: Partyhut (Farbe), Lockenwickler, Schlafmaske auf der Stirn, Luftschlange um den Hals,
    # Nudelsieb als Helm (Farbe; Drehpunkt <name>_muetze), Bettdecke als Umhang (Farbe; Drehpunkt <name>_umhang)
    partyhut=None, lockenwickler=None, schlafmaske=None, luftschlange=None, sieb=None, umhang=None,
)


def _uv_vorn(o, sx, sz, spiegeln=False):
    """Planare UV-Projektion von vorn (x/z) für Augen-Texturen: u = x/Breite + 0,5, v = z/Höhe + 0,5."""
    me = o.data
    uv = me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name="UVMap")
    for li, lo in enumerate(me.loops):
        co = me.vertices[lo.vertex_index].co
        u = co.x / sx + 0.5
        uv.data[li].uv = (1.0 - u if spiegeln else u, co.z / sz + 0.5)


def _uv_zyl(o, ru=3.0, sv=0.12, z0=0.0):
    """Zylinder-Projektion um die lokale Z-Achse (Muster rundum, wiederholt): u = Winkel × ru, v = (z − z0) / sv."""
    me = o.data
    uv = me.uv_layers[0] if me.uv_layers else me.uv_layers.new(name="UVMap")
    for li, lo in enumerate(me.loops):
        co = me.vertices[lo.vertex_index].co
        u = (math.atan2(co.x, -co.y) / (2 * math.pi) + 0.5) * ru
        uv.data[li].uv = (u, (co.z - z0) / sv)


def _uv_leer(root):
    """Allen Teilen ohne Texturkoordinaten eine leere UV-Ebene geben: beim Verbinden je Gelenk bleiben die UVs der
    gemusterten Teile (Boxershorts, Aufschrift) sonst nicht sicher erhalten."""
    for o in root.children_recursive:
        if o.type == "MESH" and not o.data.uv_layers:
            o.data.uv_layers.new(name="UVMap")


def _wiederholen(m):
    """Bildtextur eines Materials kacheln statt abschneiden (Muster)."""
    for n in m.node_tree.nodes:
        if n.type == "TEX_IMAGE":
            n.extension = "REPEAT"
    return m


def figur(name, spec=None, pose="stehen", loc=(0, 0, 0), rot=0.0, line=0.0065, detail=True):
    s = dict(SPEC_DEFAULT)
    s.update(spec or {})
    h = s["h"]
    W = s["width"]
    M = {k: T.mat(f"{name}_{k}", s[k]) for k in ("skin", "hair", "top", "pants", "shoes", "brow", "eyes", "mouth", "sole")}
    M["hand"] = T.mat(f"{name}_hand", s["hand"]) if s["hand"] else M["skin"]
    M["gesicht"] = T.mat(f"{name}_maske", s["maske"]) if s["maske"] else M["skin"]
    white = T.mat("Augenweiss", "#fbfbf8")
    eye_white = white if s["augenweiss"] == "#fbfbf8" else T.mat(f"{name}_augenweiss", s["augenweiss"],
                                                                 tex=s["augen_tex"])
    R = {}
    root = T.empty(f"{name}_root", loc)
    root.rotation_euler[2] = math.radians(rot)
    R["root"] = root
    sit = pose == "sitzen"
    hip_z = (0.50 if sit else 0.86) * h
    becken = T.empty(f"{name}_becken", (0, 0, hip_z), root)
    R["becken"] = becken

    # ---------------- Beine
    BX = None
    if s["boxer"]:   # Boxershorts: Herzchen-Muster (Bildtextur, gekachelt)
        import os
        BX = _wiederholen(T.mat(f"{name}_boxer", "#ffffff", tex=os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                                                             "assets", s["boxer"])))
    bein = M["skin"] if BX else M["pants"]
    for side, sx in (("l", 1), ("r", -1)):
        hj = T.empty(f"{name}_huefte_{side}", (sx * 0.095 * W, 0, -0.03), becken)
        T.capsule(f"{name}_ober_{side}", (0.072 if BX else 0.078) * W, 0.36 * h, bein, parent=hj, line=line)
        if BX:   # weites Hosenbein der Boxershorts bis zur Mitte des Oberschenkels
            o = T.cylinder(f"{name}_boxerbein_{side}", 0.11 * W, 0.17 * h, BX, loc=(sx * 0.008, 0, -0.085 * h), parent=hj,
                           line=line, segs=24, r2=0.099 * W, caps=False)
            _uv_zyl(o, ru=2.0, sv=0.16)
        knie = T.empty(f"{name}_knie_{side}", (0, 0, -0.40 * h), hj)
        T.capsule(f"{name}_unter_{side}", (0.062 if BX else 0.066) * W, 0.34 * h, bein, parent=knie, line=line,
                  r2=(0.056 if BX else 0.06) * W)
        fuss = T.empty(f"{name}_fuss_{side}", (0, 0, -0.39 * h), knie)
        if s["tennissocken"]:   # weiße Tennissocken bis über den Knöchel, zwei Ringel oben
            sm = T.mat(f"{name}_socke", s["tennissocken"])
            T.cylinder(f"{name}_sockenschaft_{side}", 0.064 * W, 0.16 * h, sm, loc=(0, 0, -0.30 * h), parent=knie,
                       line=line, segs=20, r2=0.06 * W)
            for k, (col, dz) in enumerate((("#d9343f", 0.0), ("#2f5fb8", -0.032))):
                T.cylinder(f"{name}_sockenring_{side}_{k}", 0.0655 * W, 0.016 * h, T.mat(f"Ringel_{col}", col),
                           loc=(0, 0, -0.235 * h + dz), parent=knie, line=0, segs=20)
            T.ellipsoid(f"{name}_schuh_{side}", (0.10, 0.215, 0.085), sm, loc=(0, -0.04, -0.012), parent=fuss, line=line)
            if s["latschen"]:   # Badelatschen: flache Sohle, breiter Riemen über dem Rist
                lm = T.mat(f"{name}_latschen", s["latschen"])
                T.box(f"{name}_sohle_{side}", (0.125, 0.28, 0.034), lm, loc=(0, -0.045, -0.068), parent=fuss,
                      line=line * 0.8, bevel=0.014)
                T.box(f"{name}_riemen_{side}", (0.13, 0.095, 0.052), lm, loc=(0, -0.075, -0.026), parent=fuss,
                      line=line * 0.8, bevel=0.018)
        elif s["socken"]:   # nur Socken: kleiner, ohne Sohle
            T.ellipsoid(f"{name}_schuh_{side}", (0.10, 0.215, 0.085), M["shoes"], loc=(0, -0.04, -0.035), parent=fuss,
                        line=line)
        else:
            T.ellipsoid(f"{name}_schuh_{side}", (0.115, 0.25, 0.10), M["shoes"], loc=(0, -0.05, -0.02), parent=fuss,
                        line=line)
        if detail and not s["socken"] and not s["tennissocken"]:
            T.ellipsoid(f"{name}_sohle_{side}", (0.12, 0.255, 0.04), M["sole"], loc=(0, -0.05, -0.055), parent=fuss,
                        line=line * 0.8)
        if sit:
            hj.rotation_euler[0] = math.radians(-88)
            knie.rotation_euler[0] = math.radians(88)
        R[f"huefte_{side}"] = hj
        R[f"knie_{side}"] = knie

    # ---------------- Rumpf
    if BX:
        o = T.ellipsoid(f"{name}_hose", (0.38 * W, 0.255, 0.25), BX, loc=(0, 0, 0.0), parent=becken, line=line)
        _uv_zyl(o, ru=4.0, sv=0.16)
    else:
        T.ellipsoid(f"{name}_hose", (0.36 * W, 0.24, 0.24), M["pants"], loc=(0, 0, 0.0), parent=becken, line=line)
    torso = T.empty(f"{name}_torso", (0, 0, 0.02), becken)
    R["torso"] = torso
    style = s["top_style"]
    T.ellipsoid(f"{name}_rumpf", (0.43 * W, 0.26, 0.64 * h), M["top"], loc=(0, 0, 0.27 * h), parent=torso, line=line,
                cut=None)
    if s["bauch"]:   # Folge 4: runder Bauch vorn (Papa)
        T.ellipsoid(f"{name}_bauch", (0.40 * W, 0.26 + 2 * s["bauch"], 0.44 * h), M["top"], loc=(0, -s["bauch"], 0.17 * h),
                    parent=torso, line=line)
    # Schultern runder
    T.ellipsoid(f"{name}_schultern", (s.get("shoulder", 0.50) * W, 0.25, 0.20), M["top"], loc=(0, 0, 0.47 * h), parent=torso, line=line)
    if style == "hoodie":
        if s["kapuze_piv"]:
            ku = T.empty(f"{name}_kapuze_unten", (0, 0.11, 0.57 * h), torso)
            T.ellipsoid(f"{name}_kapuze", (0.30, 0.16, 0.16), M["top"], parent=ku, line=line)
            R["kapuze_unten"] = ku
        else:
            T.ellipsoid(f"{name}_kapuze", (0.30, 0.16, 0.16), M["top"], loc=(0, 0.11, 0.57 * h), parent=torso, line=line)
        if detail:
            dark = T.mat(f"{name}_top_dunkel", _shade(s["top"], 0.82))
            T.box(f"{name}_tasche", (0.26 * W, 0.03, 0.12), dark, loc=(0, -0.122, 0.12 * h), parent=torso, line=line * 0.7,
                  bevel=0.01)
            band = T.mat("Kordel", "#f4f1ea")
            for sx in (1, -1):
                T.cylinder(f"{name}_kordel_{sx}", 0.006, 0.13, band, loc=(sx * 0.04, -0.128, 0.40 * h), parent=torso,
                           line=0.0, segs=8)
    elif style == "blazer":
        bl = T.mat("Bluse", "#f5f3ee")
        T.ellipsoid(f"{name}_bluse", (0.13, 0.06, 0.22), bl, loc=(0, -0.11, 0.47 * h), parent=torso, line=line * 0.8)
        lap = T.mat(f"{name}_revers", _shade(s["top"], 0.75))
        for sx in (1, -1):
            o = T.box(f"{name}_revers_{sx}", (0.07, 0.02, 0.22), lap, loc=(sx * 0.07, -0.125, 0.43 * h), parent=torso,
                      line=line * 0.7, bevel=0.008)
            o.rotation_euler[1] = math.radians(-sx * 18)
        btn = T.mat("Knopf", "#202020")
        for k in range(2):
            T.ellipsoid(f"{name}_knopf_{k}", (0.022, 0.012, 0.022), btn, loc=(0, -0.13, (0.25 - 0.1 * k) * h),
                        parent=torso, line=0)
    elif style == "anzug":   # S2F4: Sakko mit weißem Hemd, Krawatte, Revers und zwei Knöpfen
        hemd = T.mat(f"{name}_hemd", s.get("shirt", "#f7f7f4"))
        T.ellipsoid(f"{name}_hemd", (0.15, 0.06, 0.24), hemd, loc=(0, -0.112, 0.47 * h), parent=torso, line=line * 0.8)
        if s["krawatte"]:
            km = T.mat(f"{name}_krawatte", s["krawatte"])
            T.box(f"{name}_krawatte", (0.045, 0.02, 0.2), km, loc=(0, -0.142, 0.43 * h), parent=torso, line=line * 0.6,
                  bevel=0.006)
            T.box(f"{name}_krawattenknoten", (0.05, 0.024, 0.04), km, loc=(0, -0.136, 0.54 * h), parent=torso,
                  line=line * 0.6, bevel=0.008)
        lap = T.mat(f"{name}_revers", _shade(s["top"], 0.78))
        for sx in (1, -1):
            o = T.box(f"{name}_revers_{sx}", (0.075, 0.022, 0.26), lap, loc=(sx * 0.078, -0.127, 0.44 * h),
                      parent=torso, line=line * 0.8, bevel=0.008)
            o.rotation_euler[1] = math.radians(-sx * 16)
        btn = T.mat("Knopf", "#202020")
        for k in range(2):
            T.ellipsoid(f"{name}_knopf_{k}", (0.022, 0.012, 0.022), btn, loc=(0, -0.132, (0.25 - 0.1 * k) * h),
                        parent=torso, line=0)
        T.box(f"{name}_einstecktuch", (0.06, 0.016, 0.03), T.mat("Einstecktuch", "#f7f7f4"),
              loc=(0.1 * W, -0.13, 0.4 * h), parent=torso, line=line * 0.5)
    elif style == "jacke":
        inner = T.mat(f"{name}_shirt", s.get("shirt", "#f2efe8"))
        T.ellipsoid(f"{name}_kragen", (0.20, 0.17, 0.08), T.mat(f"{name}_kragenfarbe", _shade(s["top"], 0.88)),
                    loc=(0, 0.0, 0.565 * h), parent=torso, line=line * 0.8)
        zip_m = T.mat("Reissverschluss", "#d9d9d9")
        T.cylinder(f"{name}_zip", 0.0055, 0.46 * h, zip_m, loc=(0, -0.127, 0.29 * h), parent=torso, line=0, segs=6)
    elif style == "arbeit":
        stripe = T.mat("Reflex", "#d8d8c8")
        T.cylinder(f"{name}_reflex", 0.222 * W, 0.04, stripe, loc=(0, 0, 0.12 * h), parent=torso, line=line * 0.7, segs=32)
        pock = T.mat(f"{name}_tasche", _shade(s["top"], 0.85))
        for sx in (1, -1):
            T.box(f"{name}_brusttasche_{sx}", (0.10, 0.02, 0.09), pock, loc=(sx * 0.09, -0.125, 0.38 * h), parent=torso,
                  line=line * 0.7, bevel=0.008)
        pen = T.mat("Stift", "#e2b21c")
        T.cylinder(f"{name}_stift", 0.006, 0.07, pen, loc=(0.11, -0.13, 0.43 * h), parent=torso, line=0, segs=8)
        T.box(f"{name}_guertel", (0.37 * W, 0.25, 0.05), T.mat("Guertel", "#3a2a1e"), loc=(0, 0, 0.02), parent=becken,
              line=line * 0.7, bevel=0.01)

    elif style == "kittel":
        _kittel(name, s, torso, becken, h, W, line)

    if s["polizei"]:   # Uniform: Aufschrift POLIZEI vorn und hinten, Schulterklappen
        import os
        tm = T.mat("Polizei_aufschrift", "#ffffff", tex=os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets",
                                                                     "polizei_text.png"))
        T.plane(f"{name}_aufschrift", (0.30 * W, 0.075), tm, loc=(0, -0.134, 0.40 * h), parent=torso)
        o = T.plane(f"{name}_aufschrift_hinten", (0.36 * W, 0.09), tm, loc=(0, 0.134, 0.38 * h), rot=(90, 0, 180),
                    parent=torso)
        stern = T.mat("Polizeistern", "#e8c547")
        T.ellipsoid(f"{name}_stern", (0.05, 0.016, 0.055), stern, loc=(0.11 * W, -0.128, 0.30 * h), parent=torso,
                    line=line * 0.6)
    if s["weste"]:   # Warnweste über dem Oberteil, zwei Reflexstreifen
        wm = T.mat(f"{name}_weste", s["weste"])
        T.ellipsoid(f"{name}_westenform", (0.452 * W, 0.282, 0.52 * h), wm, loc=(0, 0, 0.30 * h), parent=torso, line=line,
                    cut=lambda v, h=h: v.z > 0.20 * h)
        T.ellipsoid(f"{name}_westenschulter", (0.36 * W, 0.262, 0.16), wm, loc=(0, 0.004, 0.47 * h), parent=torso,
                    line=line)
        rm = T.mat("Reflexsilber", "#dfe3e6")
        for k, z in enumerate((0.16, 0.30)):
            T.cylinder(f"{name}_westenreflex_{k}", 0.228 * W, 0.035, rm, loc=(0, 0, z * h), parent=torso,
                       line=line * 0.6, segs=32)

    if s["mantel"]:
        _mantel(name, s, torso, becken, h, W, line)
    if s["bademantel"]:
        _bademantel(name, s, M, torso, becken, h, W, line)
    if s["ranzen"]:
        _ranzen(name, s, torso, h, W, line)
    if s["lichterkette"]:
        R.update(_lichter_hals(name, s, torso, h, W, line))
    if s["amtskette"]:
        _amtskette(name, s, torso, h, W, line)

    # ---------------- Arme
    for side, sx in (("l", 1), ("r", -1)):
        sh = T.empty(f"{name}_schulter_{side}", (sx * 0.225 * W, 0, 0.47 * h), torso)
        T.capsule(f"{name}_oberarm_{side}", 0.062, 0.24 * h, M["top"], parent=sh, line=line)
        el = T.empty(f"{name}_ellbogen_{side}", (0, 0, -0.27 * h), sh)
        T.capsule(f"{name}_unterarm_{side}", 0.056, 0.20 * h, M["top"], parent=el, line=line, r2=0.05)
        hd = T.empty(f"{name}_hand_{side}", (0, 0, -0.25 * h), el)
        T.ellipsoid(f"{name}_handfl_{side}", (0.055, 0.085, 0.10), M["hand"], loc=(0, 0, -0.04), parent=hd, line=line)
        th = T.ellipsoid(f"{name}_daumen_{side}", (0.03, 0.03, 0.06), M["hand"], loc=(0, -0.04, -0.02), parent=hd,
                         line=line)
        if s["mantel"]:   # weiße Pelz-Manschette am Handgelenk
            T.cylinder(f"{name}_manschette_{side}", 0.066, 0.06, T.mat("Pelz", s["pelz"]), loc=(0, 0, 0.015), parent=hd,
                       line=line * 0.8, segs=16)
        if s["bademantel"]:   # weiter Ärmelsaum aus Frottee
            T.cylinder(f"{name}_aermelsaum_{side}", 0.074, 0.075, T.mat(f"{name}_frottee", _shade(s["bademantel"], 0.9)),
                       loc=(0, 0, 0.05), parent=hd, line=line * 0.8, segs=16, r2=0.068)
        th.rotation_euler[0] = math.radians(25)
        sh.rotation_euler[1] = math.radians(sx * 8)  # Arme leicht vom Körper weg
        sh.rotation_euler[0] = math.radians(-6)
        el.rotation_euler[0] = math.radians(-14)
        if sit:
            sh.rotation_euler[0] = math.radians(-30)
            el.rotation_euler[0] = math.radians(-55)
        R[f"schulter_{side}"] = sh
        R[f"ellbogen_{side}"] = el
        R[f"hand_{side}"] = hd

    # ---------------- Hals und Kopf
    hals = T.empty(f"{name}_hals", (0, 0.0, 0.55 * h), torso)
    R["hals"] = hals
    T.cylinder(f"{name}_halsform", 0.064, 0.11, M["skin"], loc=(0, 0.005, 0.03), parent=hals, line=line, segs=16)
    kopf = T.empty(f"{name}_kopf", (0, 0, 0.05), hals)
    R["kopf"] = kopf
    hs = s["head"]
    HW, HD, HH = 0.27 * hs * s.get("head_w", 1.0), 0.265 * hs, 0.31 * hs
    cz = 0.15 * hs
    T.ellipsoid(f"{name}_kopfform", (HW, HD, HH), M["gesicht"], loc=(0, 0, cz), parent=kopf, line=line * 1.1)
    # Kinn/Kiefer etwas schmaler: zweite Form unten
    T.ellipsoid(f"{name}_kiefer", (HW * 0.82, HD * 0.85, HH * 0.55), M["gesicht"], loc=(0, -0.01, cz - HH * 0.22),
                parent=kopf, line=line * 1.1)
    for sx in (1, -1):
        T.ellipsoid(f"{name}_ohr_{sx}", (0.035, 0.05, 0.075), M["skin"], loc=(sx * HW * 0.5, 0.0, cz - 0.005), parent=kopf,
                    line=line)
    # Augen
    R["augen"], R["pupillen"], R["brauen"] = [], [], []
    ey = -HD * 0.43
    for side, sx in (("l", 1), ("r", -1)):
        ep = T.empty(f"{name}_auge_{side}", (sx * 0.055 * hs, ey, cz + 0.018 * hs), kopf)
        ap = T.ellipsoid(f"{name}_augapfel_{side}", (0.066 * hs, 0.035, 0.084 * hs), eye_white, parent=ep,
                         line=line * 0.8)
        if s["augen_tex"]:   # rote Augen: Textur von vorn projiziert (rechtes Auge gespiegelt)
            _uv_vorn(ap, 0.066 * hs, 0.084 * hs, spiegeln=(side == "r"))
        if s["lider"]:   # Schlafaugen: Oberlid bis knapp unter die Mitte (Pupille halb verdeckt)
            lid_m = T.mat(f"{name}_lid", _shade(s["skin"], 0.9))
            lp = T.empty(f"{name}_lidpunkt_{side}", (0, 0, 0), ep)     # eigener Drehpunkt: Lider ein-/ausblendbar
            T.ellipsoid(f"{name}_lid_{side}", (0.066 * hs * 1.1, 0.046, 0.084 * hs * 1.06), lid_m,
                        loc=(0, -0.006, 0.0), parent=lp, line=line * 0.9, cut=lambda v, hs=hs: v.z < -0.011 * hs)
            R.setdefault("lider", []).append(lp)
        if s["augenringe"]:
            ring_m = T.mat(f"{name}_augenring", s["augenringe"])
            o = T.ellipsoid(f"{name}_augenring_{side}", (0.07 * hs, 0.02, 0.026 * hs), ring_m,
                            loc=(sx * 0.057 * hs, ey + 0.006, cz + 0.018 * hs - 0.05 * hs), parent=kopf, line=0)
            o.rotation_euler[1] = math.radians(sx * 8)
        pp = T.empty(f"{name}_pupille_{side}", (0, -0.016, -0.004), ep)
        T.ellipsoid(f"{name}_pupillenform_{side}", (0.034 * hs, 0.016, 0.044 * hs), M["eyes"], parent=pp, line=0)
        T.ellipsoid(f"{name}_glanz_{side}", (0.012, 0.008, 0.012), white, loc=(-0.008 * hs, -0.007, 0.011 * hs), parent=pp,
                    line=0, segs=10, rings=6)
        R["augen"].append(ep)
        R["pupillen"].append(pp)
        bp = T.empty(f"{name}_braue_{side}", (sx * 0.058 * hs, ey - 0.008, cz + 0.074 * hs), kopf)
        T.box(f"{name}_braueform_{side}", (0.07 * hs, 0.02, 0.021 * s.get("brow_h", 1.0)), M["brow"], parent=bp, line=0,
              bevel=0.008)
        R["brauen"].append(bp)
        if s["lashes"]:
            lash = T.box(f"{name}_wimper_{side}", (0.03, 0.012, 0.008), M["brow"], loc=(sx * 0.03 * hs, 0.0, 0.035 * hs),
                         parent=ep, line=0, bevel=0.003)
            lash.rotation_euler[1] = math.radians(-sx * 30)
    # Nase, Mund
    T.ellipsoid(f"{name}_nase", (0.036 * hs, 0.04, 0.046 * hs), M["gesicht"], loc=(0, -HD * 0.5, cz - 0.028 * hs), parent=kopf,
                line=line * 0.8)
    mund = T.empty(f"{name}_mund", (0, -HD * (0.5 if s.get("vollbart") else 0.455), cz - 0.078 * hs), kopf)
    if s["laecheln"]:   # breites Grinsen: D-Form (oben gerade), Zahnreihe oben
        T.ellipsoid(f"{name}_mundform", (0.10 * hs, 0.034, 0.075 * hs), M["mouth"], parent=mund, line=line * 0.6,
                    cut=lambda v: v.z > 0.004)
        T.box(f"{name}_zaehne", (0.075 * hs, 0.012, 0.014 * hs), T.mat("Zaehne", "#fbfbf6"), loc=(0, -0.012, -0.006 * hs),
              parent=mund, line=0)
        mund.scale = (1, 1, 1.0)
    else:
        T.ellipsoid(f"{name}_mundform", (0.074 * hs, 0.032, 0.03 * hs), M["mouth"], parent=mund, line=line * 0.6)
        mund.scale = (1, 1, 0.32)
    R["mund"] = mund
    if s["gesicht"]:   # Folge 3: Grinsen (breite D-Form, Zähne, Zunge) und Schock (großes O) an eigenen Drehpunkten
        zahn, zunge = T.mat("Zaehne", "#fbfbf6"), T.mat("Zunge", "#e0707a")
        g = T.empty(f"{name}_mund_grinsen", tuple(mund.location), kopf)
        T.ellipsoid(f"{name}_grinsform", (0.15 * hs, 0.04, 0.10 * hs), M["mouth"], parent=g, line=line * 0.7,
                    cut=lambda v: v.z > 0.004)
        T.box(f"{name}_grinszaehne", (0.118 * hs, 0.014, 0.02 * hs), zahn, loc=(0, -0.014, -0.008 * hs), parent=g, line=0)
        T.ellipsoid(f"{name}_grinszunge", (0.07 * hs, 0.014, 0.035 * hs), zunge, loc=(0, -0.012, -0.034 * hs), parent=g,
                    line=0)
        sch = T.empty(f"{name}_mund_schock", tuple(mund.location), kopf)
        T.ellipsoid(f"{name}_schockform", (0.068 * hs, 0.04, 0.10 * hs), M["mouth"], parent=sch, line=line * 0.7)
        T.ellipsoid(f"{name}_schockzunge", (0.045 * hs, 0.014, 0.026 * hs), zunge, loc=(0, -0.014, -0.028 * hs),
                    parent=sch, line=0)
        if not s["beard"]:                                  # unter dem Schnurrbart würden die Zähne oben herausschauen
            T.box(f"{name}_schockzaehne", (0.046 * hs, 0.014, 0.014 * hs), zahn, loc=(0, -0.016, 0.036 * hs), parent=sch,
                  line=0)
        for p_ in (g, sch):
            p_.scale = (0.001, 0.001, 0.001)
        R["mund_grinsen"], R["mund_schock"] = g, sch
    if s["kritzel"]:   # Autogramm auf der Stirn: dicke schwarze Krakel-Unterschrift, liegt auf der Stirnwölbung.
        # Eltern-Punkt im Kopfursprung (Skalierung 0,001 = unsichtbar); jedes Teilstück hat einen eigenen Drehpunkt
        # (Kind2_kritzel_s<k>), damit die Unterschrift im Bild Strich für Strich entstehen kann.
        kp = T.empty(f"{name}_kritzel", (0, 0, 0), kopf)
        km = T.mat("Edding", "#141418")
        rx, ry, rz = HW / 2, HD / 2, HH / 2
        zk = cz + 0.115 * hs

        def flaeche(x, z):
            q = 1 - (x / rx) ** 2 - ((z - cz) / rz) ** 2
            return (x, -ry * math.sqrt(max(q, 0.0)) - 0.004, z)
        pts = []
        for k in range(14):
            u = k / 13
            x = (-0.064 + 0.128 * u) * hs
            z = zk + (0.0095 * math.sin(u * 2 * math.pi * 3.2) * (1.15 - 0.5 * u) + (0.005 if k in (1, 5, 9) else 0)) * hs
            pts.append(flaeche(x, z))
        for k in range(13):
            sp = T.empty(f"{name}_kritzel_s{k}", pts[k], kp)
            d = tuple(b - a for a, b in zip(pts[k], pts[k + 1]))
            _stab(f"{name}_kritzel_{k}", (0, 0, 0), d, 0.0056 * hs, km, sp, 0)
        kp.scale = (0.001, 0.001, 0.001)
        R["kritzel"] = kp
    if s["lips"]:
        T.ellipsoid(f"{name}_lippen", (0.066 * hs, 0.024, 0.014 * hs), T.mat(f"{name}_lip", s["lips"]),
                    loc=(0, -HD * 0.46, cz - 0.07 * hs), parent=kopf, line=0)

    if s.get("perlen"):          # Perlenohrringe
        for sx in (1, -1):
            T.ellipsoid(f"{name}_perle_{sx}", (0.036, 0.036, 0.036), T.mat("Perle", s["perlen"]), loc=(sx * (HW * 0.5 + 0.016), -0.012, cz - 0.062),
                        parent=kopf, line=line * 0.7, segs=14, rings=8)

    # ---------------- Haare
    _hair(name, s, M, kopf, HW, HD, HH, cz, line)
    if s["headset"]:
        _headset(name, s, kopf, HW, HD, HH, cz, line)
    if s["kapuze_piv"]:   # Folge 3: Kapuze an eigenem Drehpunkt (Nacken), klappt im Schnitt hoch
        R["kapuze"] = _kapuze(name, s, M, kopf, HW, HD, HH, cz, line)
    if s["sonnenbrille"]:   # Folge 3: Sonnenbrille an eigenem Drehpunkt (kann auf die Nase rutschen)
        R["brille"] = _sonnenbrille(name, s, kopf, hs, ey, cz, line)
    if s["polizei"]:
        _polizeimuetze(name, s, kopf, HW, HD, HH, cz, hs, line)
    if s["glasses"]:
        gm = T.mat(f"{name}_brille", s["glasses"])
        for sx in (1, -1):
            ring = T.torus(f"{name}_glas_{sx}", 0.045 * hs, 0.0055, gm, loc=(sx * 0.058 * hs, ey - 0.032, cz + 0.016 * hs),
                           parent=kopf, line=0)
            ring.scale = (1, 1, 0.80)
            arm = T.box(f"{name}_buegel_{sx}", (0.006, 0.13, 0.006), gm, loc=(sx * 0.103 * hs, ey + 0.035, cz + 0.022 * hs),
                        parent=kopf, line=0)
        T.box(f"{name}_steg", (0.03, 0.007, 0.007), gm, loc=(0, ey - 0.036, cz + 0.024 * hs), parent=kopf, line=0)
        if s.get("lenses"):  # Sonnenbrille: dunkle Gläser verdecken die Augen
            lm = T.mat(f"{name}_glaeser", s["lenses"])
            for sx in (1, -1):
                g = T.ellipsoid(f"{name}_sonnenglas_{sx}", (0.094 * hs, 0.012, 0.074 * hs), lm,
                                loc=(sx * 0.058 * hs, ey - 0.031, cz + 0.016 * hs), parent=kopf, line=line * 0.5)
    if s.get("vollbart"):  # Vollbart um Kinn und Wangen, Mund liegt davor
        vb = T.mat(f"{name}_vollbart", s["vollbart"])
        T.ellipsoid(f"{name}_vollbartform", (HW * 0.9, HD * 0.86, HH * 0.5), vb, loc=(0, -0.012, cz - HH * 0.25),
                    parent=kopf, line=line, cut=lambda v: v.z > HH * 0.1)
        T.ellipsoid(f"{name}_oberlippenbart", (0.1 * hs, 0.035, 0.026 * hs), vb, loc=(0, -HD * 0.47, cz - 0.05 * hs),
                    parent=kopf, line=line * 0.7)
    if s["beard"]:
        bm_ = T.mat(f"{name}_bart", s["beard"])
        T.ellipsoid(f"{name}_schnurrbart", (0.11 * hs, 0.04, 0.03 * hs), bm_, loc=(0, -HD * 0.47, cz - 0.052 * hs),
                    parent=kopf, line=line * 0.7)
    if s["muetze"]:
        mp = _zipfelmuetze(name, s, kopf, HW, HD, HH, cz, line)
        if s["muetze_piv"]:
            R["muetze"] = mp
    if s.get("_stacheln") is not None:
        R["stacheln"] = s.pop("_stacheln")
    if s["geweih"]:
        R["geweih"] = _geweih(name, s, kopf, HW, HD, HH, cz, line)
    if s["turban"]:
        _turban(name, s, kopf, HW, HD, HH, cz, line)
    _neujahr(name, s, R, kopf, torso, HW, HD, HH, cz, h, W, line)
    if s["gurken"]:
        R["gurke_l"], R["gurke_r"] = _gurken(name, s, kopf, hs, ey, cz, line)
    if s["fakebart"]:
        R["bart"] = _fakebart(name, s, kopf, HW, HD, HH, cz, hs, line)
    if s["sack"]:
        R["sack"] = _sack(name, s, torso, h, W, line)
    _uv_leer(root)
    return R


def _stab(name, p0, p1, r, mat, parent, line):
    """Kapsel von p0 nach p1 im Raum des Elternteils (Headset-Bügel, Mikrofonarm)."""
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    e = T.empty(f"{name}_achse", tuple(p0), parent)
    e.rotation_mode = "QUATERNION"
    e.rotation_quaternion = d.normalized().to_track_quat("-Z", "Y")
    T.capsule(name, r, d.length, mat, parent=e, line=line, segs=12)
    return e


def _headset(name, s, kopf, HW, HD, HH, cz, line):
    """Gaming-Headset: Bügel über den Kopf, Ohrmuscheln mit Leuchtring, Mikrofonarm zum Mund."""
    hm = T.mat(f"{name}_headset", s["headset"])
    am = T.mat(f"{name}_headset_akzent", s["headset_akzent"])
    rx, rz = HW * 0.56, HH * 0.62
    pts = []
    for k in range(9):
        a = math.pi * k / 8
        pts.append((math.cos(a) * rx, 0.012, cz + 0.01 + math.sin(a) * rz))
    for k in range(8):
        _stab(f"{name}_buegel_{k}", pts[k], pts[k + 1], 0.016, hm, kopf, line * 0.8)
    for sx in (1, -1):
        T.ellipsoid(f"{name}_muschel_{sx}", (0.07, 0.11, 0.125), hm, loc=(sx * HW * 0.54, 0.01, cz - 0.005), parent=kopf,
                    line=line)
        T.torus(f"{name}_muschelring_{sx}", 0.042, 0.008, am, loc=(sx * HW * 0.585, 0.01, cz - 0.005), parent=kopf,
                line=0, axis="X", segs=20, rsegs=6)
    _stab(f"{name}_mikroarm", (HW * 0.53, -0.03, cz - 0.03), (0.075, -HD * 0.52, cz - 0.085), 0.008, hm, kopf, line * 0.6)
    T.ellipsoid(f"{name}_mikro", (0.03, 0.03, 0.03), am, loc=(0.068, -HD * 0.53, cz - 0.087), parent=kopf, line=line * 0.6)


def _shade(hexc, f):
    c = hexc.lstrip("#")
    r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02x%02x%02x" % (int(r * f), int(g * f), int(b * f))


def _hair(name, s, M, kopf, HW, HD, HH, cz, line):
    st = s["hair_style"]
    hm = M["hair"]
    if st == "glatze":
        return
    front = {"kurz": 0.42, "stachel": 0.40, "zopf": 0.34, "dutt": 0.40, "grau": 0.50, "lang": 0.34,
             "locken": 0.30, "bob": 0.36}.get(st, 0.4)
    back = {"lang": -0.95, "zopf": -0.55, "locken": -0.7, "grau": -0.45, "bob": -0.7}.get(st, -0.6)
    sx_, sy_, sz_ = HW * 1.05, HD * 1.07, HH * 1.07

    fdeg = {"kurz": 62, "stachel": 64, "zopf": 68, "dutt": 64, "grau": 58, "lang": 68, "locken": 72, "bob": 66}.get(st, 64)
    if s.get("stirn"):   # Folge 3: hohe Stirn (Platz fürs Autogramm), Haaransatz vorn höher
        fdeg = s["stirn"]
    bdeg = {"lang": 150, "zopf": 125, "locken": 132, "grau": 112, "bob": 132}.get(st, 122)

    def theta_max(phi):
        # phi=-90 vorn, 90 hinten, 0/180 Seiten; Schläfen etwas tiefer, Nacken tief
        t = (math.sin(math.radians(phi)) + 1) / 2          # 0 vorn … 1 hinten
        base = fdeg + (bdeg - fdeg) * smoothstep(0.15, 0.85, t)
        side = abs(math.cos(math.radians(phi)))
        return base + 14 * side * (1 - smoothstep(0.35, 0.75, t))
    T.cap(f"{name}_haarkappe", (sx_, sy_, sz_), hm, theta_max, loc=(0, 0.008, cz + 0.016), parent=kopf, line=line)
    if st == "stachel":
        # Folge 4: mit Mütze zum Aufsetzen hängen die Stacheln an eigenem Drehpunkt (verschwinden unter der Mütze)
        sp = T.empty(f"{name}_stacheln", (0, 0, cz + HH * 0.44), kopf) if s.get("muetze_piv") else None
        if sp is not None:
            s["_stacheln"] = sp
        for k in range(10):
            a = (k / 10) * 2 * math.pi + 0.3
            r = 0.05 + 0.04 * _hash(name, k)
            x, y = math.cos(a) * r, math.sin(a) * r * 0.9 + 0.015
            o = T.ellipsoid(f"{name}_straehne_{k}", (0.075, 0.075, 0.12 + 0.05 * _hash(name, k + 20)), hm,
                            loc=(x, y, 0.0) if sp else (x, y, cz + HH * 0.44), parent=sp or kopf, line=line, segs=12,
                            rings=8)
            o.rotation_euler = (math.radians(-y * 300 - 15), math.radians(x * 300), 0)
        for k, x in enumerate((-0.07, -0.02, 0.035, 0.08)):
            tief = 0.105 if s.get("sieb") else 0.0      # „Neujahrsmorgen“: Pony schaut unter dem Nudelsieb hervor
            o = T.ellipsoid(f"{name}_ponyspitze_{k}", (0.06, 0.05, 0.11 if not tief else 0.075), hm,
                            loc=(x * (0.9 if tief else 1.0), -HD * (0.40 + 0.35 * tief), cz + HH * (0.34 - tief)),
                            parent=kopf, line=line, segs=12, rings=8)
            o.rotation_euler = (math.radians(-35), math.radians(-20 + 12 * k), 0)
    elif st == "kurz" and not (s["cap"] or s.get("polizei")):   # unter einer Mütze kein Pony (stach durch)
        for k, (x, ang) in enumerate(((-0.06, 20), (0.0, 5), (0.06, -10))):
            o = T.ellipsoid(f"{name}_pony_{k}", (0.11, 0.06, 0.08), hm, loc=(x, -HD * 0.40, cz + HH * 0.36), parent=kopf,
                            line=line, segs=16, rings=8)
            o.rotation_euler = (math.radians(-20), math.radians(ang), 0)
    elif st == "locken":
        for k in range(16):
            a = (k / 16) * 2 * math.pi
            if s.get("stirn") and math.sin(a) < -0.55:   # vordere Locken weg: Stirn frei
                continue
            x = math.cos(a) * HW * 0.46
            y = math.sin(a) * HD * 0.46 + 0.02
            z = cz + HH * (0.28 + 0.12 * _hash(name, k))
            T.ellipsoid(f"{name}_locke_{k}", (0.095, 0.095, 0.095), hm, loc=(x, y, z), parent=kopf, line=line, segs=12,
                        rings=8)
        lt_y, lt_z = (0.05, cz + HH * 0.46 + 0.02) if s.get("stirn") else (0.01, cz + HH * 0.46)
        T.ellipsoid(f"{name}_lockentop", (HW * 0.9, HD * 0.9, 0.13), hm, loc=(0, lt_y, lt_z), parent=kopf,
                    line=line)
    elif st == "zopf":
        o = T.ellipsoid(f"{name}_pony", (HW * 0.70, 0.045, 0.085), hm, loc=(0.035, -HD * 0.395, cz + HH * 0.335),
                        parent=kopf, line=line)
        o.rotation_euler = (math.radians(-18), math.radians(-16), 0)
        band = T.mat("Haargummi", s.get("band", "#e04848"))
        piv = T.empty(f"{name}_zopfpunkt", (0, HD * 0.50, cz + HH * 0.28), kopf)
        T.ellipsoid(f"{name}_gummi", (0.055, 0.05, 0.05), band, parent=piv, line=line * 0.8)
        z1 = T.ellipsoid(f"{name}_zopf", (0.10, 0.11, 0.30), hm, loc=(0, 0.07, -0.12), parent=piv, line=line)
        z1.rotation_euler[0] = math.radians(22)
        T.ellipsoid(f"{name}_zopfspitze", (0.07, 0.07, 0.14), hm, loc=(0, 0.11, -0.27), parent=piv, line=line)
    elif st == "dutt" and s.get("dutt_oben"):
        # „Neujahrsmorgen“: Dutt oben auf dem Kopf und Mittelscheitel, damit die Oma auch von vorn sofort als Oma zu erkennen ist
        T.ellipsoid(f"{name}_dutt", (0.19, 0.18, 0.165), hm, loc=(0, HD * 0.10, cz + HH * 0.62), parent=kopf, line=line)
        T.ellipsoid(f"{name}_duttband", (0.135, 0.13, 0.035), T.mat("Oma_haarband", s["dutt_oben"]),
                    loc=(0, HD * 0.09, cz + HH * 0.53), parent=kopf, line=line * 0.8)
        for sx in (1, -1):
            T.ellipsoid(f"{name}_scheitel_{sx}", (HW * 0.62, HD * 0.62, 0.10), hm, loc=(sx * HW * 0.24, -HD * 0.20, cz + HH * 0.36),
                        parent=kopf, line=line * 0.7, rot=("Y", sx * 30))
    elif st == "dutt":
        T.ellipsoid(f"{name}_dutt", (0.14, 0.13, 0.13), hm, loc=(0, HD * 0.40, cz + HH * 0.36), parent=kopf, line=line)
        T.ellipsoid(f"{name}_seitenscheitel", (HW * 0.55, HD * 0.55, 0.06), hm, loc=(0.05, -HD * 0.22, cz + HH * 0.42),
                    parent=kopf, line=line * 0.7, rot=("Y", -14))
    elif st == "lang":
        T.ellipsoid(f"{name}_langhaar", (HW * 1.14, HD * 0.72, HH * 1.30), hm, loc=(0, HD * 0.26, cz - HH * 0.34),
                    parent=kopf, line=line)
        o = T.ellipsoid(f"{name}_pony", (HW * 0.70, 0.045, 0.085), hm, loc=(-0.03, -HD * 0.395, cz + HH * 0.335),
                        parent=kopf, line=line)
        o.rotation_euler = (math.radians(-18), math.radians(16), 0)
    elif st == "bob":
        for sx in (1, -1):
            o = T.ellipsoid(f"{name}_bobseite_{sx}", (HW * 0.30, HD * 0.85, HH * 0.80), hm,
                            loc=(sx * HW * 0.43, 0.012, cz - HH * 0.16), parent=kopf, line=line)
            o.rotation_euler[1] = math.radians(sx * 6)
        T.ellipsoid(f"{name}_bobhinten", (HW * 1.06, HD * 0.55, HH * 0.78), hm, loc=(0, HD * 0.28, cz - HH * 0.14),
                    parent=kopf, line=line)
        o = T.ellipsoid(f"{name}_bobpony", (HW * 0.78, 0.05, 0.10), hm, loc=(-0.035, -HD * 0.395, cz + HH * 0.335),
                        parent=kopf, line=line)
        o.rotation_euler = (math.radians(-10), math.radians(22), 0)
    elif st == "grau":
        for sx in (1, -1):
            T.ellipsoid(f"{name}_koteletten_{sx}", (0.03, 0.06, 0.09), hm, loc=(sx * HW * 0.49, -0.02, cz - 0.0),
                        parent=kopf, line=line * 0.7)
    if s["cap"]:
        cm = T.mat(f"{name}_muetze", s["cap"])
        T.ellipsoid(f"{name}_muetzenform", (HW * 1.10, HD * 1.12, HH * 0.80), cm, loc=(0, 0.004, cz + HH * 0.22),
                    parent=kopf, line=line, cut=lambda v: v.z < -0.01)
        o = T.box(f"{name}_schirm", (HW * 0.78, 0.14, 0.018), cm, loc=(0, -HD * 0.60, cz + HH * 0.235), parent=kopf,
                  line=line, bevel=0.007)
        o.rotation_euler[0] = math.radians(-8)
    if s.get("kapuze_auf"):   # Kapuze über dem Kopf, vorn offen (Gesicht im Schatten)
        T.ellipsoid(f"{name}_kapuze_auf", (HW * 1.26, HD * 1.28, HH * 1.12), M["top"], loc=(0, HD * 0.09, cz + HH * 0.04),
                    parent=kopf, line=line, cut=lambda v: v.y < -HD * 0.28 and v.z > -HH * 0.30)


# ---------------------------------------------------------------- Folge 2: Nikolaus-Kostüm
def _oval(name, rx, ry, hgt, mat, loc, parent, line, r2x=None):
    """Elliptischer Ring/Zylinder (Gürtel, Mantelsaum): Kreiszylinder, in y gestaucht."""
    o = T.cylinder(name, rx, hgt, mat, loc=loc, parent=parent, line=line, segs=28, r2=r2x)
    o.scale = (1.0, ry / rx, 1.0)
    return o


def _kittel(name, s, torso, becken, h, W, line):
    """Staffel 2: weißer Arztkittel. Oben V-Ausschnitt mit hellblauem Hemd und Krawatte, Reverskragen, Brusttasche mit
    zwei Kulis, Namensschild, drei Knöpfe; unten ein Rock bis zur Mitte der Oberschenkel (am Becken) mit zwei Taschen;
    Stethoskop um den Nacken, Schläuche vorn herunter, silbernes Bruststück."""
    weiss = T.mat(f"{name}_kittel", s["top"])
    schatten = T.mat(f"{name}_kittel_falte", _shade(s["top"], 0.86))
    hemd = T.mat(f"{name}_hemd", s.get("shirt", "#9cc3e6"))
    T.ellipsoid(f"{name}_hemd", (0.15, 0.06, 0.24), hemd, loc=(0, -0.112, 0.47 * h), parent=torso, line=line * 0.8)
    if s["krawatte"]:
        km = T.mat(f"{name}_krawatte", s["krawatte"])
        T.box(f"{name}_krawatte", (0.045, 0.02, 0.2), km, loc=(0, -0.142, 0.43 * h), parent=torso, line=line * 0.6,
              bevel=0.006)
        T.box(f"{name}_krawattenknoten", (0.05, 0.024, 0.04), km, loc=(0, -0.136, 0.54 * h), parent=torso,
              line=line * 0.6, bevel=0.008)
    for sx in (1, -1):   # Revers
        o = T.box(f"{name}_revers_{sx}", (0.075, 0.022, 0.26), weiss, loc=(sx * 0.075, -0.127, 0.44 * h), parent=torso,
                  line=line * 0.8, bevel=0.008)
        o.rotation_euler[1] = math.radians(-sx * 16)
    T.box(f"{name}_brusttasche", (0.1, 0.018, 0.085), schatten, loc=(0.1 * W, -0.13, 0.34 * h), parent=torso,
          line=line * 0.6, bevel=0.006)
    for k, col in enumerate(("#2f5fb8", "#d9343f")):
        T.cylinder(f"{name}_kuli_{k}", 0.007, 0.075, T.mat(f"Kuli_{col}", col), loc=(0.085 * W + 0.025 * k, -0.132,
                                                                                    0.37 * h), parent=torso, line=0,
                   segs=8)
    T.box(f"{name}_namensschild", (0.085, 0.012, 0.03), T.mat("Namensschild", "#2b7f86"),
          loc=(-0.1 * W, -0.133, 0.36 * h), parent=torso, line=0)
    for k in range(3):
        T.ellipsoid(f"{name}_kittelknopf_{k}", (0.02, 0.01, 0.02), T.mat("Kittelknopf", "#c9ccd2"),
                    loc=(0.03, -0.131, (0.26 - 0.1 * k) * h), parent=torso, line=0)
    # Rock: offener Kegel vom Gürtel bis über die Knie (am Becken, dreht beim Vorbeugen nicht mit)
    rock = T.cylinder(f"{name}_kittelrock", 0.245 * W, 0.40 * h, weiss, loc=(0, 0.005, -0.16 * h), parent=becken,
                      line=line, segs=28, r2=0.215 * W, caps=False)
    rock.scale = (1.0, 0.66, 1.0)
    T.box(f"{name}_kittelschlitz", (0.012, 0.01, 0.40 * h), schatten, loc=(0.0, -0.163, -0.16 * h), parent=becken,
          line=0)
    for sx in (1, -1):
        T.box(f"{name}_kitteltasche_{sx}", (0.12, 0.02, 0.1), schatten, loc=(sx * 0.13 * W, -0.152, -0.1 * h),
              parent=becken, line=line * 0.6, bevel=0.006)
    if s["stetho"]:
        sm = T.mat(f"{name}_stetho", s["stetho"])
        silber = T.mat("Stetho_silber", "#c8ccd2")
        hals_z = 0.56 * h
        pts_l = [(0.07, 0.06, hals_z + 0.02), (0.11, -0.04, hals_z - 0.02), (0.075, -0.13, 0.42 * h),
                 (0.03, -0.142, 0.30 * h)]
        pts_r = [(-0.07, 0.06, hals_z + 0.02), (-0.11, -0.04, hals_z - 0.02), (-0.08, -0.13, 0.42 * h),
                 (-0.06, -0.14, 0.33 * h)]
        _stab(f"{name}_stetho_nacken", pts_l[0], pts_r[0], 0.011, sm, torso, 0)
        for nm_, pts in (("l", pts_l), ("r", pts_r)):
            for k in range(len(pts) - 1):
                _stab(f"{name}_stetho_{nm_}_{k}", pts[k], pts[k + 1], 0.011, sm, torso, 0)
        T.cylinder(f"{name}_stetho_kopf", 0.032, 0.016, silber, loc=(0.03, -0.15, 0.28 * h), parent=torso,
                   line=line * 0.5, axis="Y", segs=16)
        T.ellipsoid(f"{name}_stetho_ohr", (0.024, 0.024, 0.03), silber, loc=(-0.06, -0.145, 0.32 * h), parent=torso,
                    line=0)


def _mantel(name, s, torso, becken, h, W, line):
    """Roter Mantel über dem Rumpf, vorn ein V-Ausschnitt mit Pelzkanten (darunter die Warnweste des Müllmanns),
    schwarzer Gürtel mit goldener Schnalle, Rock bis zur Mitte der Oberschenkel mit Pelzsaum."""
    mm = T.mat(f"{name}_mantel", s["mantel"])
    pelz = T.mat("Pelz", s["pelz"])
    zc, sz = 0.25 * h, 0.78 * h            # Mitte und Höhe der Mantelform (im Rumpfraum): runder Bauch
    rx, ry = 0.50 * W / 2, 0.34 / 2
    zb = 0.045 * h                          # Gürtel
    zt = zc + sz / 2                        # oberer Rand

    def breite(z):                          # halbe Breite des V-Ausschnitts in Höhe z (Rumpfraum)
        return 0.012 + 0.095 * max(0.0, z - zb - 0.03) / (zt - zb)

    def offen(v):
        z = v.z + zc
        return v.y < -0.03 and z > zb + 0.03 and abs(v.x) < breite(z)
    T.ellipsoid(f"{name}_mantelform", (2 * rx, 2 * ry, sz), mm, loc=(0, 0, zc), parent=torso, line=line, cut=offen)
    if s.get("warnweste"):   # Warnweste unter dem Mantel (nur im Ausschnitt zu sehen), zwei Reflexstreifen
        wm = T.mat(f"{name}_warnweste", s["warnweste"])
        T.ellipsoid(f"{name}_westeninnen", (2 * rx * 0.93, 2 * ry * 0.9, sz * 0.94), wm, loc=(0, 0, zc), parent=torso,
                    line=0)
        rm = T.mat("Reflexsilber", "#dfe3e6")
        for k, z in enumerate((0.20 * h, 0.36 * h)):
            u = (z - zc) / (sz * 0.47)
            y = -ry * 0.9 * math.sqrt(max(0.0, 1 - u * u)) - 0.004
            T.box(f"{name}_westenreflex_{k}", (2 * breite(z) + 0.02, 0.012, 0.032), rm, loc=(0, y, z), parent=torso,
                  line=0)
    # Pelzkanten entlang des Ausschnitts
    for sx in (1, -1):
        pts = []
        for k in range(6):
            z = zb + 0.03 + (zt - 0.04 - zb - 0.03) * k / 5
            x = sx * (breite(z) + 0.012)
            u = (z - zc) / (sz / 2)
            q = 1 - u * u - (x / rx) ** 2
            y = -ry * math.sqrt(max(0.0, q)) - 0.004
            pts.append((x, y, z))
        for k in range(5):
            _stab(f"{name}_pelzkante_{sx}_{k}", pts[k], pts[k + 1], 0.026, pelz, torso, line * 0.7)
    # Gürtel mit Schnalle (Bauchumfang in Gürtelhöhe)
    u = (zb - zc) / (sz / 2)
    kb = math.sqrt(max(0.1, 1 - u * u))
    gm = T.mat("Guertel_schwarz", "#1b1a1e")
    _oval(f"{name}_guertel", rx * kb + 0.012, ry * kb + 0.012, 0.075, gm, (0, 0, zb), torso, line * 0.8)
    gold = T.mat("Schnalle_gold", "#e3b53c")
    T.box(f"{name}_schnalle", (0.11, 0.02, 0.09), gold, loc=(0, -ry * kb - 0.02, zb), parent=torso, line=line * 0.6,
          bevel=0.006)
    T.box(f"{name}_schnalle_innen", (0.06, 0.022, 0.045), gm, loc=(0, -ry * kb - 0.022, zb), parent=torso, line=0)
    # Rock am Becken (folgt dem Becken; Beine schwingen darunter): schließt oben bündig unter dem Gürtel an den
    # Mantel an und weitet sich nach unten bis knapp übers Knie; unten offen, Pelzsaum, Pelzkante vorn
    k_y = ry / rx * 1.06
    zo = 0.02 + zb + 0.012                  # Oberkante im Beckenraum (Rumpf sitzt 0,02 über dem Becken)
    lr = 0.44
    r_o, r_u = rx * kb + 0.004, rx * 1.24
    rock = T.cylinder(f"{name}_rock", r_u, lr, mm, loc=(0, 0, zo - lr / 2), parent=becken, line=line, segs=28,
                      r2=r_o, caps=False)
    rock.scale = (1.0, k_y, 1.0)
    zu = zo - lr
    _oval(f"{name}_saum", r_u + 0.014, (r_u + 0.014) * k_y, 0.075, pelz, (0, 0, zu + 0.02), becken, line * 0.8)
    _stab(f"{name}_rockkante", (0, -r_o * k_y - 0.006, zo - 0.035), (0, -r_u * k_y - 0.008, zu + 0.045), 0.03, pelz,
          becken, line * 0.6)


def _zipfelmuetze(name, s, kopf, HW, HD, HH, cz, line):
    """Rote Zipfelmütze mit Pelzrand (über den Brauen), Zipfel hängt nach hinten zur Seite, weißer Bommel.
    Folge 4: alles hängt an einem Drehpunkt in der Mitte des Pelzrands (<name>_muetze), Skalierung 0 → 1 setzt sie auf."""
    mm = T.mat(f"{name}_muetze", s["muetze"])
    pelz = T.mat("Pelz", s["pelz"])
    zr = cz + 0.125
    u = (zr - cz) / (HH / 2)
    k = math.sqrt(max(0.05, 1 - u * u))
    rx, ry = HW / 2 * k + 0.024, HD / 2 * k + 0.024
    basis = T.empty(f"{name}_muetze", (0, 0.012, zr), kopf)
    T.ellipsoid(f"{name}_muetzenkappe", (2 * rx * 0.97, 2 * ry * 0.97, 0.30), mm, loc=(0, 0, 0), parent=basis,
                line=line, cut=lambda v: v.z < -0.01)
    ring = T.torus(f"{name}_muetzenrand", rx, 0.034, pelz, loc=(0, 0, 0.004), parent=basis, line=line * 0.8,
                   axis="Z", segs=28, rsegs=10)
    ring.scale = (1.0, ry / rx, 1.0)
    # Zipfel: drei Kegelstücke, jedes weiter nach hinten und zur Seite gekippt
    piv = T.empty(f"{name}_zipfel", (0, 0.018, 0.11), basis, rot=(-38, 22, 0))
    r0, ln = rx * 0.72, 0.17
    for j in range(3):
        r1 = r0 * 0.6
        T.cylinder(f"{name}_zipfel_{j}", r0, ln, mm, loc=(0, 0, ln / 2), parent=piv, line=line, segs=20, r2=r1)
        nxt = T.empty(f"{name}_zipfel_{j}_ende", (0, 0, ln * 0.92), piv, rot=(-30, 16, 0))
        piv, r0, ln = nxt, r1, ln * 0.85
    T.ellipsoid(f"{name}_bommel", (0.08, 0.08, 0.08), pelz, loc=(0, 0, 0.02), parent=piv, line=line * 0.8, segs=14,
                rings=10)
    return basis


def _fakebart(name, s, kopf, HW, HD, HH, cz, hs, line):
    """Großer weißer Kostümbart mit Schnauzer an einem eigenen Drehpunkt (kann herunterrutschen).
    Deckt Mund und Schnurrbart der Figur ganz ab; Nase und Augen bleiben frei."""
    bm = T.mat(f"{name}_fakebart", s["fakebart"])
    piv = T.empty(f"{name}_bart", (0, -HD * 0.40, cz - 0.07 * hs), kopf)
    bx, by, bz = HW * 1.12, HD * 0.62, HH * 1.15
    zc = -0.075

    def oben(v):   # obere Kante: Mitte knapp unter dem Schnauzer, an den Seiten höher (Koteletten); hinten offen
        return v.z > 0.09 + 0.6 * abs(v.x) or v.y > 0.03
    T.ellipsoid(f"{name}_bartform", (bx, by, bz), bm, loc=(0, -0.012, zc), parent=piv, line=line, cut=oben)
    # Füllung: schließt die hinten offene Bartschale, damit man oben am Rand nicht hindurchsieht (Warnweste!)
    T.ellipsoid(f"{name}_bartfuell", (bx * 0.9, by * 0.8, bz * 0.88), bm, loc=(0, -0.006, zc), parent=piv, line=0,
                cut=lambda v: v.z > 0.072 + 0.6 * abs(v.x) or v.y > 0.03)
    for k, (x, z, r) in enumerate(((-0.07, -0.25, 0.10), (0.0, -0.28, 0.11), (0.07, -0.25, 0.10), (-0.11, -0.16, 0.09),
                                   (0.11, -0.16, 0.09))):
        T.ellipsoid(f"{name}_bartlocke_{k}", (r, r * 0.8, r * 1.1), bm, loc=(x, -0.03, z), parent=piv, line=line * 0.8,
                    segs=14, rings=8)
    for sx in (1, -1):   # Schnauzer: zwei Bögen über dem Mund
        o = T.ellipsoid(f"{name}_schnauzer_{sx}", (0.115 * hs, 0.05, 0.048 * hs), bm, loc=(sx * 0.047 * hs, -0.07, 0.022),
                        parent=piv, line=line * 0.7, segs=14, rings=8)
        o.rotation_euler[1] = math.radians(sx * 14)
    return piv


def _sack(name, s, torso, h, W, line):
    """Jutesack über der linken Schulter (hängt hinten), Kordel über die Schulter nach vorn."""
    sm = T.mat(f"{name}_sack", s["sack"])
    dunkel = T.mat(f"{name}_sackfalte", _shade(s["sack"], 0.78))
    piv = T.empty(f"{name}_sack", (0.20 * W, 0.30, 0.40 * h), torso, rot=(-12, -18, 0))
    T.ellipsoid(f"{name}_sackform", (0.62, 0.50, 0.78), sm, loc=(0, 0.06, -0.05), parent=piv, line=line * 1.2)
    T.cylinder(f"{name}_sackhals", 0.09, 0.16, sm, loc=(0, -0.08, 0.36), parent=piv, line=line, segs=16, r2=0.05)
    T.torus(f"{name}_sackband", 0.075, 0.018, dunkel, loc=(0, -0.08, 0.30), parent=piv, line=0, axis="Z", segs=18,
            rsegs=6)
    for k, (x, z) in enumerate(((-0.12, 0.1), (0.1, -0.05), (-0.04, -0.22))):   # Flicken/Falten
        T.box(f"{name}_sackflicken_{k}", (0.12, 0.02, 0.1), dunkel, loc=(x, -0.2, z), parent=piv, line=line * 0.5)
    # Kordel über die Schulter zur Brust
    _stab(f"{name}_kordel_a", (0.20 * W, 0.22, 0.62 * h), (0.17 * W, -0.05, 0.60 * h), 0.016, dunkel, torso, 0)
    _stab(f"{name}_kordel_b", (0.17 * W, -0.05, 0.60 * h), (0.09 * W, -0.17, 0.40 * h), 0.016, dunkel, torso, 0)
    return piv


# ---------------------------------------------------------------- Folge 3: Kapuze, Sonnenbrille, Polizeimütze
def _kapuze(name, s, M, kopf, HW, HD, HH, cz, line):
    """Hochgezogene Kapuze: Schale um den Kopf, vorn offen, Rand etwas dicker (Saum). Drehpunkt im Nacken: Skalierung
    0 -> 1 lässt sie im Schnitt hochklappen."""
    piv = T.empty(f"{name}_kapuze", (0, HD * 0.42, cz - HH * 0.30), kopf)
    off = (0, HD * 0.09 - HD * 0.42, HH * 0.09 + HH * 0.30)
    # Gesichtsöffnung oval (nur vorn): Seiten, Stirn und Kinn bleiben bedeckt, die Kapuze rahmt das Gesicht.
    # Kapuzenmitte liegt HD·0,09 hinter und HH·0,09 über der Kopfmitte; Gesichtsmitte knapp unter den Augen.
    zc, ax, az = -HH * 0.16, HW * 0.43, HH * 0.47
    T.ellipsoid(f"{name}_kapuze_auf", (HW * 1.32, HD * 1.32, HH * 1.36), M["top"], loc=off, parent=piv, line=line,
                segs=48, rings=24, cut=lambda v: v.y < -HD * 0.12 and (v.x / ax) ** 2 + ((v.z - zc) / az) ** 2 < 1.0)
    return piv


def _sonnenbrille(name, s, kopf, hs, ey, cz, line):
    """Schwarze Sonnenbrille: zwei große, leicht eckige Gläser, Steg, Bügel. Eigener Drehpunkt (rutscht runter)."""
    piv = T.empty(f"{name}_brille", (0, ey - 0.031, cz + 0.016 * hs), kopf)
    gm = T.mat(f"{name}_sonnengestell", "#101012")
    lm = T.mat(f"{name}_sonnenglas", s["sonnenbrille"])
    for sx in (1, -1):
        T.box(f"{name}_sonnenglas_{sx}", (0.10 * hs, 0.016, 0.078 * hs), lm, loc=(sx * 0.06 * hs, 0, 0), parent=piv,
              line=line * 0.9, bevel=0.018)
        T.box(f"{name}_sonnenglanz_{sx}", (0.022 * hs, 0.004, 0.05 * hs), T.mat("Brillenglanz", "#5a6a7a"),
              loc=(sx * 0.06 * hs - 0.022 * hs, -0.0095, 0.008 * hs), parent=piv, line=0)
        T.box(f"{name}_sonnenbuegel_{sx}", (0.008, 0.15, 0.01), gm, loc=(sx * 0.112 * hs, 0.075, 0.012 * hs), parent=piv,
              line=0)
    T.box(f"{name}_sonnensteg", (0.04 * hs, 0.012, 0.012), gm, loc=(0, 0, 0.014 * hs), parent=piv, line=0)
    T.box(f"{name}_sonnenoberkante", (0.24 * hs, 0.018, 0.014 * hs), gm, loc=(0, -0.002, 0.036 * hs), parent=piv,
          line=line * 0.6)
    return piv


def _polizeimuetze(name, s, kopf, HW, HD, HH, cz, hs, line):
    """Dunkelblaue Schirmmütze mit flachem Deckel, schwarzem Schirm und goldenem Abzeichen."""
    mm = T.mat(f"{name}_polizeimuetze", "#1d2a44")
    zr = cz + HH * 0.30
    T.cylinder(f"{name}_muetzenband", HW * 0.56, 0.09, T.mat("Muetzenband", "#16203a"), loc=(0, 0.01, zr),
               parent=kopf, line=line, segs=28)
    top = T.cylinder(f"{name}_muetzendeckel", HW * 0.66, 0.06, mm, loc=(0, 0.02, zr + 0.07), parent=kopf, line=line,
                     segs=28, r2=HW * 0.62)
    top.scale = (1.0, 1.1, 1.0)
    o = T.box(f"{name}_muetzenschirm", (HW * 0.72, 0.13, 0.016), T.mat("Schirm_schwarz", "#0d0f14"),
              loc=(0, -HD * 0.56, zr - 0.035), parent=kopf, line=line * 0.8, bevel=0.012)
    o.rotation_euler[0] = math.radians(-14)
    T.ellipsoid(f"{name}_muetzenstern", (0.05, 0.014, 0.05), T.mat("Polizeistern", "#e8c547"),
                loc=(0, -HD * 0.585, zr + 0.01), parent=kopf, line=line * 0.6)


# ---------------------------------------------------------------- Folge 4: Weihnachts-Outfit, Wellness-Abend
def _geweih(name, s, kopf, HW, HD, HH, cz, line):
    """Plüsch-Rentiergeweih auf einem Haarreif: zwei Stangen mit je zwei Enden, ragen seitlich aus der Mütze.
    Eigener Drehpunkt (Skalierung 0 → 1 setzt es auf)."""
    gm = T.mat(f"{name}_geweih", s["geweih"])
    hell = T.mat(f"{name}_geweih_hell", _shade(s["geweih"], 1.25))
    piv = T.empty(f"{name}_geweih", (0, 0.01, cz + HH * 0.36), kopf)
    for sx in (1, -1):
        p0 = (sx * HW * 0.30, 0.0, 0.0)
        p1 = (sx * HW * 0.52, 0.0, HH * 0.30)
        p2 = (sx * HW * 0.70, 0.02, HH * 0.58)
        p3 = (sx * HW * 0.78, 0.05, HH * 0.82)
        _stab(f"{name}_geweih_{sx}_0", p0, p1, 0.024, gm, piv, line * 0.8)
        _stab(f"{name}_geweih_{sx}_1", p1, p2, 0.021, gm, piv, line * 0.8)
        _stab(f"{name}_geweih_{sx}_2", p2, p3, 0.018, hell, piv, line * 0.8)
        # zwei Enden nach innen-oben
        for j, (pa, d) in enumerate(((p1, (-sx * 0.05, -0.01, 0.10)), (p2, (-sx * 0.045, -0.02, 0.085)))):
            pe = (pa[0] + d[0], pa[1] + d[1], pa[2] + d[2])
            _stab(f"{name}_geweih_{sx}_ende_{j}", pa, pe, 0.016, hell, piv, line * 0.8)
    return piv


LICHTER_FARBEN = ("#ff3b3b", "#ffd23b", "#38e06a", "#3bb4ff")


def _amtskette(name, s, torso, h, W, line):
    """Amtskette: goldene Glieder um den Hals, vorn bis auf die Brust, unten ein großes Medaillon (Stadtwappen-Gold)."""
    gold = T.mat(f"{name}_amtsgold", s["amtskette"])
    dunkel = T.mat(f"{name}_amtsgold_d", _shade(s["amtskette"], 0.72))
    sw = s.get("shoulder", 0.50) * W / 2

    def flaeche(x, z):
        best = 0.0
        for ax, ay, az, zc in ((0.215 * W, 0.13, 0.32 * h, 0.27 * h), (sw, 0.125, 0.10, 0.47 * h)):
            q = 1 - (x / ax) ** 2 - ((z - zc) / az) ** 2
            if q > 0:
                best = max(best, ay * math.sqrt(q))
        return best
    n = 22
    pts = []
    for k in range(n + 1):
        a = 2 * math.pi * k / n
        x = math.sin(a) * 0.19 * W
        vorn = max(0.0, math.cos(a))
        zt = 0.555 * h - 0.14 * h * vorn ** 2.0
        y = -(flaeche(x, zt) + 0.03) if math.cos(a) > 0 else -math.cos(a) * 0.16
        pts.append(Vector((x, y, zt)))
    for k in range(n):
        if math.cos(2 * math.pi * (k + 0.5) / n) < -0.2:
            continue     # hinten im Nacken unsichtbar
        p = pts[k].lerp(pts[k + 1], 0.5)
        T.ellipsoid(f"{name}_amtsglied_{k}", (0.03, 0.018, 0.03), gold if k % 2 == 0 else dunkel, loc=tuple(p),
                    parent=torso, line=0.002, segs=10, rings=6)
    unten = pts[0]
    T.cylinder(f"{name}_medaillon", 0.062, 0.018, gold, loc=(0, unten.y - 0.012, unten.z - 0.07), parent=torso, line=0.003,
               axis="Y", segs=24)
    T.cylinder(f"{name}_medaillon_innen", 0.04, 0.02, dunkel, loc=(0, unten.y - 0.016, unten.z - 0.07), parent=torso,
               line=0, axis="Y", segs=20)


def _lichter_hals(name, s, torso, h, W, line):
    """Lichterkette um den Hals, vorn bis zur Brust durchhängend (wie eine Kette). Kabel und dunkle Birnen fest am
    Rumpf; leuchtende Birnen in zwei Gruppen (<name>_lichter_a / _b, zum Blinken) unter dem Drehpunkt <name>_lichter
    (Skalierung 0 → 1 hängt die Kette um)."""
    km = T.mat("Kabel", "#141418")
    piv = T.empty(f"{name}_lichter", (0, 0, 0.52 * h), torso)
    ga = T.empty(f"{name}_lichter_a", (0, 0, 0), piv)
    gb = T.empty(f"{name}_lichter_b", (0, 0, 0), piv)
    sw = s.get("shoulder", 0.50) * W / 2

    def flaeche(x, z):   # vordere Körperoberfläche (Abstand nach −Y) von Rumpf und Schultern in Höhe z (Rumpfraum)
        best = 0.0
        for ax, ay, az, zc in ((0.215 * W, 0.13, 0.32 * h, 0.27 * h), (sw, 0.125, 0.10, 0.47 * h)):
            q = 1 - (x / ax) ** 2 - ((z - zc) / az) ** 2
            if q > 0:
                best = max(best, ay * math.sqrt(q))
        return best
    pts = []
    n = 28
    for k in range(n + 1):
        a = 2 * math.pi * k / n            # 0 = vorn Mitte
        x = math.sin(a) * 0.20 * W
        vorn = max(0.0, math.cos(a))       # 1 vorn, 0 an den Seiten und hinten
        zt = 0.555 * h - 0.17 * h * vorn ** 2.2   # vorn tief durchhängend, hinten auf den Schultern
        y = -(flaeche(x, zt) + 0.022) if math.cos(a) > 0 else -math.cos(a) * 0.17
        pts.append(Vector((x, y, zt - 0.52 * h)))
    for k in range(n):
        _stab(f"{name}_lichterkabel_{k}", tuple(pts[k]), tuple(pts[k + 1]), 0.006, km, piv, 0)
    nb = 14
    for i in range(nb):
        k = (i + 0.5) * n / nb
        j = int(k)
        p = pts[j].lerp(pts[j + 1], k - j)
        col = LICHTER_FARBEN[i % 4]
        dunkel = T.mat(f"Birne_aus_{col}", _shade(col, 0.42))
        T.ellipsoid(f"{name}_birne_{i}", (0.026, 0.026, 0.036), dunkel, loc=tuple(p + Vector((0, 0, -0.016))), parent=piv,
                    line=0.002, segs=10, rings=6)
        T.ellipsoid(f"{name}_licht_{i}", (0.034, 0.034, 0.046), T.mat(f"L_birne_{col}", col),
                    loc=tuple(p + Vector((0, 0, -0.016))), parent=ga if i % 2 == 0 else gb, line=0.0, segs=10, rings=6)
    return {"lichter": piv, "lichter_a": ga, "lichter_b": gb}


def _bademantel(name, s, M, torso, becken, h, W, line):
    """Flauschiger Bademantel: Schalkragen, V-Ausschnitt (Haut), Stoffgürtel mit Schleife, Rock bis über die Waden."""
    bm = T.mat(f"{name}_bademantel", s["bademantel"])
    kr = T.mat(f"{name}_frottee", _shade(s["bademantel"], 0.9))
    brust = T.mat(f"{name}_schlafanzug", s["schlafanzug"]) if s.get("schlafanzug") else M["skin"]
    zc, sz = 0.26 * h, 0.74 * h
    rx, ry = 0.49 * W / 2, 0.32 / 2
    zb = 0.08 * h
    zt = zc + sz / 2

    def breite(z):
        return 0.012 + 0.085 * max(0.0, z - zb - 0.03) / (zt - zb)

    def offen(v):
        z = v.z + zc
        return v.y < -0.03 and z > zb + 0.03 and abs(v.x) < breite(z)
    T.ellipsoid(f"{name}_bademantelform", (2 * rx, 2 * ry, sz), bm, loc=(0, 0, zc), parent=torso, line=line, cut=offen)
    T.ellipsoid(f"{name}_dekollete", (2 * rx * 0.93, 2 * ry * 0.9, sz * 0.94), brust, loc=(0, 0, zc), parent=torso,
                line=0)
    sw = s.get("shoulder", 0.50) * W   # Haut auch vor der Schulterform (sonst rosa Kante im Ausschnitt)
    if s.get("schlafanzug"):           # Knopfleiste und Knöpfe des Schlafanzugs im Ausschnitt
        kn = T.mat(f"{name}_schlafknopf", _shade(s["schlafanzug"], 0.62))
        for k in range(3):
            z = zb + 0.12 + 0.09 * k
            u = (z - zc) / (sz * 0.94 / 2)
            T.ellipsoid(f"{name}_schlafknopf_{k}", (0.02, 0.012, 0.02), kn,
                        loc=(0, -ry * 0.9 * math.sqrt(max(0.0, 1 - u * u)) - 0.002, z), parent=torso, line=0, segs=10, rings=6)
    T.ellipsoid(f"{name}_dekollete_o", (sw * 1.02, 0.25 * 1.04, 0.20 * 1.04), brust, loc=(0, 0, 0.47 * h),
                parent=torso, line=0, cut=lambda v: v.y > -0.02 or abs(v.x) > 0.14)
    for sx in (1, -1):   # Schalkragen: dicker Wulst entlang des Ausschnitts bis in den Nacken
        pts = []
        for k in range(6):
            z = zb + 0.03 + (zt - 0.04 - zb - 0.03) * k / 5
            x = sx * (breite(z) + 0.016)
            u = (z - zc) / (sz / 2)
            q = 1 - u * u - (x / rx) ** 2
            y = -ry * math.sqrt(max(0.0, q)) - 0.006
            pts.append((x, y, z))
        pts.append((sx * 0.085, 0.03, zt - 0.02))
        pts.append((0.0, 0.10, zt - 0.03))
        for k in range(len(pts) - 1):
            _stab(f"{name}_kragen_{sx}_{k}", pts[k], pts[k + 1], 0.034, kr, torso, line * 0.7)
    u = (zb - zc) / (sz / 2)
    kb = math.sqrt(max(0.1, 1 - u * u))
    _oval(f"{name}_bmguertel", rx * kb + 0.014, ry * kb + 0.014, 0.055, kr, (0, 0, zb), torso, line * 0.8)
    T.ellipsoid(f"{name}_bmknoten", (0.07, 0.05, 0.06), kr, loc=(0.05, -ry * kb - 0.025, zb), parent=torso,
                line=line * 0.7)
    for k, (dx, rz) in enumerate(((0.035, 8), (0.075, -10))):
        o = T.box(f"{name}_bmguertelende_{k}", (0.045, 0.022, 0.22), kr, loc=(dx, -ry * kb - 0.03, zb - 0.12),
                  parent=torso, line=line * 0.6, bevel=0.008)
        o.rotation_euler[1] = math.radians(rz)
    k_y = ry / rx * 1.04
    zo = 0.02 + zb + 0.01
    lr = 0.62 * h
    r_o, r_u = rx * kb + 0.004, rx * 1.18
    rock = T.cylinder(f"{name}_bmrock", r_u, lr, bm, loc=(0, 0, zo - lr / 2), parent=becken, line=line, segs=28,
                      r2=r_o, caps=False)
    rock.scale = (1.0, k_y, 1.0)
    _oval(f"{name}_bmsaum", r_u + 0.01, (r_u + 0.01) * k_y, 0.06, kr, (0, 0, zo - lr + 0.02), becken, line * 0.8)
    _stab(f"{name}_bmkante", (-0.02, -r_o * k_y - 0.006, zo - 0.03), (-0.05, -r_u * k_y - 0.008, zo - lr + 0.04), 0.022,
          kr, becken, line * 0.6)


def _turban(name, s, kopf, HW, HD, HH, cz, line):
    """Handtuch-Turban: Haube über Stirn, Scheitel und Hinterkopf, vorn ein gedrehter Wulst."""
    tm = T.mat(f"{name}_turban", s["turban"])
    td = T.mat(f"{name}_turban_falte", _shade(s["turban"], 0.88))
    zc = cz + HH * 0.22
    T.ellipsoid(f"{name}_turbanform", (HW * 1.16, HD * 1.18, HH * 0.98), tm, loc=(0, 0.018, zc), parent=kopf, line=line,
                cut=lambda v: v.z < (0.035 if v.y < -0.02 else -0.13))
    # Innenfutter mit nach innen gedrehten Flächen: Workbench blendet Rückseiten aus, sonst sieht man durch die Öffnung
    # die schwarze Kontur-Hülle von innen (wirkt wie schwarzes Haar)
    fu = T.ellipsoid(f"{name}_turbanfutter", (HW * 1.16 * 0.965, HD * 1.18 * 0.965, HH * 0.98 * 0.965), tm,
                     loc=(0, 0.018, zc), parent=kopf, line=0, cut=lambda v: v.z < (0.035 if v.y < -0.02 else -0.13))
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(fu.data)
    bmesh.ops.reverse_faces(bm, faces=bm.faces[:])
    bm.to_mesh(fu.data)
    bm.free()
    for k, (x, y, z, r, rx_) in enumerate(((-0.06, -0.10, 0.13, 0.075, 30), (0.0, -0.07, 0.17, 0.08, 10),
                                           (0.06, -0.02, 0.19, 0.07, -15))):
        o = T.ellipsoid(f"{name}_turbanwulst_{k}", (r * 1.6, r, r), td if k == 1 else tm,
                        loc=(x, y, zc + z - 0.05), parent=kopf, line=line * 0.8, segs=16, rings=10)
        o.rotation_euler = (math.radians(-20), math.radians(rx_), math.radians(25))


def _gurken(name, s, kopf, hs, ey, cz, line):
    """Zwei Gurkenscheiben vor den Augen, je an eigenem Drehpunkt (rutschen, werden hochgeschoben)."""
    fl = T.mat("Gurke_fleisch", "#cfe9a6")
    schale = T.mat("Gurke_schale", "#2f7a35")
    kern = T.mat("Gurke_kern", "#eef6d8")
    out = []
    for side, sx in (("l", 1), ("r", -1)):
        piv = T.empty(f"{name}_gurke_{side}", (sx * 0.056 * hs, ey - 0.03, cz + 0.02 * hs), kopf)
        T.cylinder(f"{name}_gurkenschale_{side}", 0.052 * hs, 0.012, schale, loc=(0, 0.002, 0), parent=piv,
                   line=line * 0.6, axis="Y", segs=24)
        T.cylinder(f"{name}_gurkenfleisch_{side}", 0.045 * hs, 0.013, fl, loc=(0, -0.001, 0), parent=piv, line=0,
                   axis="Y", segs=24)
        for k in range(6):
            a = 2 * math.pi * k / 6 + 0.3
            T.ellipsoid(f"{name}_gurkenkern_{side}_{k}", (0.009, 0.004, 0.014), kern,
                        loc=(math.cos(a) * 0.018 * hs, -0.008, math.sin(a) * 0.018 * hs), parent=piv, line=0,
                        segs=8, rings=4, rot=("Y", math.degrees(a) + 90))
        out.append(piv)
    return out


def _ranzen(name, s, torso, h, W, line):
    """Schulranzen auf dem Rücken: Korpus mit Deckel, Reflexstreifen, zwei Träger über die Schultern."""
    rm = T.mat(f"{name}_ranzen", s["ranzen"])
    dk = T.mat(f"{name}_ranzen_deckel", _shade(s["ranzen"], 0.8))
    T.box(f"{name}_ranzenkorpus", (0.34 * W, 0.17, 0.40 * h), rm, loc=(0, 0.21, 0.30 * h), parent=torso, line=line,
          bevel=0.04)
    T.box(f"{name}_ranzendeckel", (0.35 * W, 0.04, 0.24 * h), dk, loc=(0, 0.30, 0.38 * h), parent=torso, line=line * 0.8,
          bevel=0.02)
    T.box(f"{name}_ranzenreflex", (0.26 * W, 0.012, 0.035), T.mat("Reflexgelb", "#f2e94e"), loc=(0, 0.322, 0.30 * h),
          parent=torso, line=0)
    for sx in (1, -1):
        _stab(f"{name}_traeger_{sx}_a", (sx * 0.11 * W, 0.12, 0.47 * h), (sx * 0.13 * W, -0.03, 0.55 * h), 0.022, dk,
              torso, line * 0.6)
        _stab(f"{name}_traeger_{sx}_b", (sx * 0.13 * W, -0.03, 0.55 * h), (sx * 0.12 * W, -0.135, 0.30 * h), 0.022, dk,
              torso, line * 0.6)


# ------------------------------------------------------------------ „Neujahrsmorgen“
def _neujahr(name, s, R, kopf, torso, HW, HD, HH, cz, h, W, line):
    """Zubehör der Silvesternacht: Partyhut, Lockenwickler, Schlafmaske, Luftschlange; für dich Nudelsieb und Umhang."""
    if s["partyhut"]:
        fa, fb, kipp = s["partyhut"]
        piv = T.empty(f"{name}_partyhut", (HW * 0.13 * (1 if kipp > 0 else -1), 0.0, cz + HH * 0.455), kopf,
                      rot=(-6, kipp, 0))
        r, hk = HW * 0.27, HH * 0.62
        T.cylinder(f"{name}_partyhut_k", r, hk, T.mat(f"Partyhut_{fa}", fa), loc=(0, 0, hk / 2 - 0.02), parent=piv,
                   line=line * 0.8, segs=20, r2=0.006)
        for j in range(3):          # bunte Ringe
            z = hk * (0.12 + 0.24 * j)
            T.cylinder(f"{name}_partyhut_ring_{j}", r * (1 - z / hk) * 1.04 + 0.002, hk * 0.07, T.mat(f"Partyhut_{fb}", fb),
                       loc=(0, 0, z - 0.02), parent=piv, line=0, segs=20, r2=r * (1 - (z + hk * 0.07) / hk) * 1.04 + 0.002)
        for j in range(9):          # Puschel
            a = j * 0.7
            _stab(f"{name}_partyhut_puschel_{j}", (0, 0, hk - 0.03),
                  (0.05 * math.cos(a), 0.05 * math.sin(a), hk + 0.015 + 0.02 * (j % 3)), 0.006,
                  T.mat(f"Partyhut_{fb}", fb), piv, 0)
    if s["lockenwickler"]:
        lm, lk = T.mat(f"{name}_wickler", s["lockenwickler"]), T.mat("Wickler_kappe", "#f6f2ea")
        for j, (x, y, z, w) in enumerate(((-0.27, -0.33, 0.44, 24), (0.0, -0.38, 0.49, 0), (0.27, -0.33, 0.44, -24),
                                          (-0.36, 0.0, 0.40, 40), (0.36, 0.0, 0.40, -40), (-0.13, 0.05, 0.55, 8),
                                          (0.15, 0.05, 0.55, -8), (0.0, 0.33, 0.46, 0))):
            e = T.empty(f"{name}_wickler_{j}", (HW * x, HD * y, cz + HH * z), kopf, rot=(0, w, 0))
            T.cylinder(f"{name}_wickler_{j}_k", HW * 0.095, HW * 0.29, lm, parent=e, line=line * 0.7, axis="X", segs=16)
            for sx in (-1, 1):
                T.cylinder(f"{name}_wickler_{j}_kappe_{sx}", HW * 0.103, HW * 0.03, lk, loc=(sx * HW * 0.14, 0, 0),
                           parent=e, line=line * 0.5, axis="X", segs=16)
    if s["schlafmaske"]:
        sm = T.mat(f"{name}_schlafmaske", s["schlafmaske"])
        z0 = cz + HH * 0.20
        T.ellipsoid(f"{name}_schlafmaskenband", (HW * 1.07, HD * 1.1, HH * 0.16), sm, loc=(0, 0.004, z0), parent=kopf,
                    line=line * 0.7)
        for sx in (-1, 1):
            T.ellipsoid(f"{name}_schlafmaske_{sx}", (HW * 0.46, 0.05, HH * 0.24), sm,
                        loc=(sx * HW * 0.21, -HD * 0.5, z0 + 0.005), parent=kopf, line=line * 0.7)
            for j in range(4):      # geschlossene Augen mit Wimpern
                a = math.radians(-50 + 33 * j)
                _stab(f"{name}_schlafmaske_wimper_{sx}_{j}",
                      (sx * HW * 0.21 + 0.03 * math.sin(a), -HD * 0.5 - 0.028, z0 - 0.018 * math.cos(a)),
                      (sx * HW * 0.21 + 0.045 * math.sin(a), -HD * 0.5 - 0.028, z0 - 0.03 * math.cos(a) - 0.004), 0.003,
                      T.mat("Wimper_weiss", "#f6f2ea"), kopf, 0)
    if s["luftschlange"]:
        for j, farbe in enumerate(s["luftschlange"]):
            lm = T.mat(f"Luftschlange_{farbe}", farbe)
            n, pts = 46, []
            for k in range(n + 1):  # lockere Spirale um den Hals, vorn hängt ein Ende herunter
                u = k / n
                if u < 0.72:
                    a = -math.pi / 2 + 2 * math.pi * u / 0.72 + j * 0.5
                    c = Vector((0.155 * W * math.cos(a), 0.13 * math.sin(a), 0.49 * h - 0.03 * math.sin(a)))
                else:
                    v = (u - 0.72) / 0.28
                    c = Vector((0.07 - 0.14 * j, -0.17 - 0.025 * math.sin(math.pi * v), 0.49 * h - 0.42 * v))
                b = k * 1.35
                pts.append(c + Vector((0.022 * math.cos(b), 0.0, 0.022 * math.sin(b))))
            for k in range(n):
                _stab(f"{name}_luftschlange_{j}_{k}", pts[k], pts[k + 1], 0.0065, lm, torso, 0)
    if s["sieb"]:
        me = T.mat(f"{name}_sieb", s["sieb"])
        du = T.mat("Sieb_loch", "#4a515c")
        zr = cz + 0.115
        k = math.sqrt(max(0.05, 1 - ((zr - cz) / (HH / 2)) ** 2))
        rx, ry, rz = HW / 2 * k + 0.05, HD / 2 * k + 0.05, HH * 0.46
        piv = T.empty(f"{name}_muetze", (0, 0.008, zr), kopf, rot=(-5, 5, 0))
        T.ellipsoid(f"{name}_sieb_schale", (2 * rx, 2 * ry, 2 * rz), me, loc=(0, 0, 0), parent=piv, line=line,
                    cut=lambda v: v.z < -0.004)
        ring = T.torus(f"{name}_sieb_rand", rx, 0.014, me, parent=piv, line=line * 0.7, axis="Z", segs=32, rsegs=8)
        ring.scale = (1.0, ry / rx, 1.0)
        for i, (el, m) in enumerate(((18, 18), (37, 15), (56, 11), (75, 6))):   # Lochreihen
            for j in range(m):
                a = 2 * math.pi * (j + 0.5 * (i % 2)) / m
                e_ = math.radians(el)
                q = Vector((rx * math.cos(e_) * math.cos(a), ry * math.cos(e_) * math.sin(a), rz * math.sin(e_)))
                o = T.ellipsoid(f"{name}_sieb_loch_{i}_{j}", (0.017, 0.017, 0.008), du, loc=tuple(q * 1.004), parent=piv,
                                line=0, segs=8, rings=5)
                n_ = Vector((q.x / rx ** 2, q.y / ry ** 2, q.z / rz ** 2)).normalized()
                o.rotation_mode = "QUATERNION"
                o.rotation_quaternion = n_.to_track_quat("Z", "Y")
        for sx in (-1, 1):                  # Henkel
            T.torus(f"{name}_sieb_henkel_{sx}", 0.042, 0.009, me, loc=(sx * (rx + 0.028), 0, 0.012), parent=piv,
                    line=line * 0.6, axis="Z", segs=18, rsegs=6)
        R["muetze"] = piv
    if s["umhang"]:
        R["umhang"] = _umhang(name, s, torso, h, W, line)


def _umhang(name, s, torso, h, W, line):
    """Bettdecke als Umhang: am Hals geknotet, hängt hinten bis zu den Waden (Drehpunkt im Nacken: X = wehen)."""
    um = T.mat(f"{name}_umhang", s["umhang"])
    saum = T.mat(f"{name}_umhang_saum", "#f6f2ea")
    piv = T.empty(f"{name}_umhang", (0, 0.10, 0.49 * h), torso)
    nu, nv, L = 14, 9, 0.98 * h

    def punkt(u, v, ab):
        b = 0.36 * W + 0.36 * v ** 0.8
        y = 0.03 + 0.07 * v + 0.022 * v * math.sin(u * math.pi * 5.0) + ab
        return Vector(((u - 0.5) * b, y + 0.05 * (1 - (2 * u - 1) ** 2) * (1 - v), -L * v + 0.02 * math.cos(u * math.pi * 5) * v))

    def blatt(nm, v0, v1, mat_, ab, innen):
        """Ein Blatt der Decke; Rückseiten werden nicht gezeichnet, darum je ein Blatt für außen (+Y) und innen (−Y)."""
        bm = bmesh.new()
        gitter = [[bm.verts.new(punkt(i / nu, v0 + (v1 - v0) * j / nv, ab)) for i in range(nu + 1)] for j in range(nv + 1)]
        for j in range(nv):
            for i in range(nu):
                q = [gitter[j][i], gitter[j][i + 1], gitter[j + 1][i + 1], gitter[j + 1][i]]
                bm.faces.new(q[::-1] if innen else q)
        bm.normal_update()
        return T._obj(nm, bm, mat_, piv, line=0)
    dunkler = T.mat(f"{name}_umhang_innen", _shade(s["umhang"], 0.86))
    blatt(f"{name}_umhang_aussen", 0.0, 1.0, um, 0.010, False)
    blatt(f"{name}_umhang_innen", 0.0, 1.0, dunkler, 0.0, True)
    blatt(f"{name}_umhang_saum_a", 0.90, 0.95, saum, 0.014, False)      # heller Streifen am Saum
    blatt(f"{name}_umhang_saum_i", 0.90, 0.95, saum, -0.004, True)
    rand = [punkt(0, j / nv, 0.005) for j in range(nv + 1)] + [punkt(i / nu, 1.0, 0.005) for i in range(1, nu + 1)] \
        + [punkt(1.0, 1 - j / nv, 0.005) for j in range(1, nv + 1)]
    schwarz = T.mat(f"{name}_umhang_rand", "#0c0c0f")
    for i in range(len(rand) - 1):
        _stab(f"{name}_umhang_rand_{i}", rand[i], rand[i + 1], 0.007, schwarz, piv, 0)
    # Punkte auf der Decke
    for i, (u, v) in enumerate(((0.2, 0.2), (0.5, 0.12), (0.8, 0.22), (0.35, 0.4), (0.66, 0.42), (0.15, 0.56), (0.5, 0.62),
                                (0.85, 0.6), (0.3, 0.74), (0.7, 0.74))):
        q = punkt(u, v, 0.018)
        T.ellipsoid(f"{name}_umhang_punkt_{i}", (0.06, 0.012, 0.06), saum, loc=tuple(q), parent=piv, line=0, segs=12, rings=6)
    # Knoten vorn am Hals, zwei Zipfel über den Schultern (fest am Rumpf: der Umhang weht, der Knoten nicht)
    zo = 0.49 * h
    for sx in (-1, 1):
        _stab(f"{name}_umhang_zipfel_{sx}", (sx * 0.17 * W, 0.13, zo + 0.01), (sx * 0.045, -0.155, zo - 0.03), 0.038, um, torso, line * 0.8)
        _stab(f"{name}_umhang_ende_{sx}", (sx * 0.02, -0.175, zo - 0.045), (sx * 0.075, -0.20, zo - 0.15), 0.024, um, torso, line * 0.7)
    T.ellipsoid(f"{name}_umhang_knoten", (0.085, 0.06, 0.07), um, loc=(0, -0.17, zo - 0.035), parent=torso, line=line * 0.8)
    return piv
