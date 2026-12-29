"""Die Leute im Zug: Schaffner (der Erzähler), der Mann mit dem Kaffee in der viel zu großen Lokführerjacke, der echte Lokführer im Hemd und die Fahrgäste.
Kleidung liegt als Schale auf dem Körper aus mensch.py; aufdruck() klebt ein gezeichnetes Bild faltenfrei auf die Jacke."""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

import bau as B
import bilder
import kopf as P
import mensch as M
from bau import ell, kap, kas, kasten, knete, kugel, mat, nur, ring, rohr, weg, zus, zyl
from mensch import keil, kragen, pantoffel, stoff, streif

V = Vector

SCHAFFNER = dict(haut="#efb78e", rot="#dc7058", tief="#8d5258", alt=.0, voll=.35, nase=.95, ohr=1.18, haar="#5a3420", haarart="kurz", braue="#55301c", brauedick=1.05, iris="#4a8a56", ringe=.25, falten=.28, auge=.0282, breit=1.0, kinn=.92, lippe="#c06a5a")
KAFFEE = dict(haut="#d6b49a", rot="#b8685a", tief="#4e3a5e", alt=.22, voll=-.38, nase=1.14, ohr=1.02, haar="#1b1722", haarart="glatt", braue="#17131c", brauedick=1.15, stoppeln="#2c2434", iris="#9aa23a", ringe=1.0, falten=.85, auge=.0252, breit=.93, kinn=1.25, hoehle=1.15, lippe="#a86258")
HUBER = dict(haut="#efb898", rot="#de6c5a", tief="#8d5058", alt=.50, voll=1.0, nase=1.22, ohr=1.12, haar="#b8662f", haarart="kranz", braue="#b8662f", brauedick=1.35, schnurr=1.05, iris="#5a8ab0", ringe=.35, falten=.7, auge=.0245, lippe="#b8604f", breit=1.03)
FRAU = dict(haut="#edbb9c", rot="#e07a68", tief="#8d5a62", alt=.0, voll=.0, nase=.80, ohr=.8, haar="#6e2a1a", haarart="bob", braue="#5a2418", brauedick=.62, iris="#3f7a58", ringe=.2, falten=.12, auge=.0290, breit=.93, kinn=.70, lippe="#cc2f3a")
OMA = dict(haut="#ecc4a8", rot="#dc7a6e", tief="#8d5a68", alt=1., voll=.45, nase=1.05, ohr=1.05, haar="#e6e4ee", haarart="dutt", braue="#d8d4de", brauedick=.75, iris="#6a8ac0", ringe=.55, falten=.9, auge=.0262, kinn=.85, lippe="#c45468")
ANZUG = dict(haut="#dfae88", rot="#cc6a52", tief="#7a4a50", alt=.15, voll=.25, nase=1.08, ohr=1.0, haar="#2c1d18", haarart="glatt", braue="#241712", brauedick=1.25, stoppeln="#4a3028", iris="#5a3a22", ringe=.5, falten=.5, auge=.0262)
TEEN = dict(haut="#f0c2a2", rot="#e4806a", tief="#93606a", alt=.0, voll=-.05, nase=.88, ohr=1.05, haar="#d8a440", haarart="wirr", braue="#a87a30", brauedick=.9, iris="#4f7f9c", ringe=.15, falten=.08, auge=.0288, breit=.96, kinn=.9)


# ------------------------------------------------------------------ Hilfen für Kleidung
def rand_y(form, x, z, hinten=False, d=0.):
    """y der Oberfläche von form (um d aufgeblasen) an der Stelle (x, z), von vorn oder hinten gesehen"""
    Y = np.linspace(.42, -.02, 160) if hinten else np.linspace(-.42, .02, 160); D = form.f(np.stack([np.full(160, x), Y, np.full(160, z)], 1)) - d; k = np.where(D < 0)[0]
    if not len(k): return Y[-1]
    i = k[0]
    if i == 0: return Y[0]
    a, b = D[i - 1], D[i]; return Y[i - 1] + (Y[i] - Y[i - 1]) * a / (a - b)


def aufdruck(s, name, bild, x0, x1, z0, z1, form, d, hinten=False, leucht=0., nr=0):
    """gezeichnetes Bild auf dem Stoff: Gitter, das der Oberfläche folgt"""
    nx, nz = 17, 9; X, Z = np.linspace(x0, x1, nx), np.linspace(z0, z1, nz); V_ = [(x, rand_y(form, x, z, hinten, d), z) for z in Z for x in X]; Q = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(nz - 1) for i in range(nx - 1)]
    if hinten: Q = [q[::-1] for q in Q]
    o = B.objekt(name, V_, Q, mat("#ffffff", .7, .1, 40, bild=bilder.T + bild + ".png", leucht=leucht, name="t_" + bild), s.rumpf); L = o.data.uv_layers.new(name="UVMap"); li = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get("vertex_index", li)
    u, v = (li % nx) / (nx - 1), (li // nx) / (nz - 1); u = 1 - u if hinten else u; L.data.foreach_set("uv", np.stack([u, v], 1).astype(np.float32).ravel()); o.pass_index = nr or s.nr + 18; return o


def krawatte(s, farbe, form, d, z0=.12, z1=.425, b=.024):
    Z = np.linspace(z1 - .020, z0, 24); G = [ell((0, rand_y(form, 0, z, False, d + .003) - .004, z), (.010 + b * ((z1 - z) / (z1 - z0)) ** .7, .008, .020)) for z in Z]; k = ell((0, rand_y(form, 0, z1, False, d) - .010, z1), (.021, .014, .018)); o = knete(s.n + "_krawatte", zus(.008, *G, k), stoff(farbe, .15, 30.), .0045, s.rumpf); o.pass_index = s.nr + 19; return o


def guertel(s, farbe="#2a1a14", schnalle="#c8a040", d=.012):
    g = s.rumpf; knete(s.n + "_guertel", nur(weg(.0, s.shell(d), s.shell(.0)), kas((0, 0, -.022), (.5, .5, .017), .004)), mat(farbe, .5, .15), .005, g).pass_index = s.nr + 14; y = rand_y(s.kern, 0, -.022, False, d); kasten(s.n + "_schnalle", (.040, .008, .034), mat(schnalle, .3, .05, glanz=.5), (0, y - .003, -.022), .004, g).pass_index = s.nr + 16


def hosenbund(s, farbe): knete(s.n + "_hosenbund", nur(s.shell(.006), kas((0, 0, -.075), (.5, .5, .060), .01)), stoff(farbe), .007, s.rumpf).pass_index = s.nr + 15


def schluessel(name, eltern=None, m_=1., band="#d8342c"):
    """großer Schlüssel, Bart nach −z, Griffring bei z = 0; mit rotem Anhänger"""
    g = B.leer(name, (0, 0, 0), eltern); g.scale = (m_,) * 3; me = mat("#d8b050", .25, .06, 40, glanz=.6); o = knete(name + "_k", zus(.002, ring((0, 0, .0), .0125, .0032, (90, 0, 0)), kap((0, 0, -.014), (0, 0, -.066), .0034), kas((.0085, 0, -.0600), (.0070, .0018, .0055), .0008), kas((.0070, 0, -.0480), (.0055, .0018, .0040), .0008), ring((0, 0, -.018), .0035, .0022)), me, .0011, g); return g


def schluesselbund(name, eltern=None, m_=1.):
    """Ring mit drei Schlüsseln und rotem Anhänger; der große hängt vorn"""
    g = B.leer(name, (0, 0, 0), eltern); g.scale = (m_,) * 3; me = mat("#b8bcc8", .25, .05, 40, glanz=.6); knete(name + "_ring", ring((0, 0, .012), .0165, .0018, (90, 0, 0)), me, .001, g); a = schluessel(name + "_a", g); a.location = (0, -.004, -.014)
    for i, (w, l) in enumerate(((26, .8), (-24, .72))): b = schluessel(f"{name}_b{i}", g, l); b.location = (.008 * (1 if w > 0 else -1), .004, -.004); b.rotation_euler = (0, math.radians(-w), 0)
    kasten(name + "_anh", (.020, .004, .046), mat("#d8342c", .5, .05), (-.020, .008, -.030), .003, g, (0, 14, 0)); return g


def brille(s, farbe="#6a2a3a"):
    k = s.K; q = k.q; m = mat(farbe, .35, .05, glanz=.4); g = k.wurzel; G = []
    for x in (-1, 1): G += [ring((x * k.ax, -.119, .010), .0310, .0030, (90, 0, 0)), kap((x * (k.ax + .030), -.112, .016), (x * .108, .012, .018), .0028)]
    o = knete(s.n + "_brille", zus(.002, *G, kap((-.012, -.126, .016), (.012, -.126, .016), .0028)), m, .0022, g); o.pass_index = s.nr + 19; return o


# ------------------------------------------------------------------ Kleidung
def schaffner(s):
    """hellblaues Hemd, dunkelblaue Weste, rote Krawatte, rote Mütze, Schlüsselbund am Gürtel"""
    g = s.rumpf; hemd = stoff("#cfe0f0", .3); knete(s.n + "_hemd", s.shell(.004), hemd, .008, g).pass_index = s.nr + 16; F_ = s.shell(.016)
    knete(s.n + "_weste", weg(.004, nur(F_, zus(.05, kas((0, 0, .190), (.142, .5, .270), .03), kas((0, 0, .055), (.6, .5, .135), .03))), keil(.012, .082, .13, .47), s.shell(.004)), stoff("#22386a", .35, 14.), .006, g).pass_index = s.nr + 17; kragen(s, .021, stoff("#e8f0fa", .1), s.nr + 25, .405); krawatte(s, "#d0302c", s.kern, .010)
    M.knoepfe(s, (.105, .045, -.010), "#d8b050", .016, .016, .009); kasten(s.n + "_name", (.050, .004, .017), mat("#f0ead8", .5, .02), (.078, rand_y(s.kern, .078, .300, False, .018) - .001, .300), .002, g, (0, 0, 18)).pass_index = s.nr + 18
    hosenbund(s, "#1c2748"); guertel(s); s.aermel, s.bund, s.hose, s.schuh, s.armdick = hemd, stoff("#e8f0fa", .1), stoff("#1c2748"), pantoffel("#20181c", "#0e0a0e"), .053
    k = s.K; q = k.wurzel; rot = stoff("#b8242c", .15, 20.); dunkel = mat("#1a1c30", .5, .06)
    o = B.dreh(s.n + "_muetze", [(0, .216), (.070, .215), (.128, .206), (.152, .192), (.156, .182), (.150, .172), (.128, .132), (.119, .112), (.117, .100)], rot, (0, .018, .0), q, (-7, 0, 0), 56, False); o.scale = (1, 1.10, 1); o.pass_index = s.nr + 20
    o = B.dreh(s.n + "_paspel", [(.150, .186), (.158, .186), (.160, .182), (.158, .178), (.150, .178)], dunkel, (0, .018, .0), q, (-7, 0, 0), 56, False); o.scale = (1, 1.10, 1); o.pass_index = s.nr + 21
    knete(s.n + "_band", nur(P.F_schale(k.form, .020), kas((0, .02, .096), (.2, .25, .017), .004)), dunkel, .0045, q).pass_index = s.nr + 21; knete(s.n + "_schirm", weg(.004, ell((0, -.098, .084), (.094, .082, .011), (16, 0, 0)), P.F_schale(k.form, .008)), mat("#14141c", .18, .03, glanz=.7), .004, q).pass_index = s.nr + 22
    zyl(s.n + "_abz", .017, .007, mat("#e0b850", .25, .05, glanz=.6), (0, rand_y(P.F_schale(k.form, .020), 0, .100) - .001, .100), q, (90, 0, 0), .003, 22).pass_index = s.nr + 23
    b = s.bund_ = schluesselbund(s.n + "_bund_", g, 1.55); b.location = (-.118, rand_y(s.kern, -.118, -.02, False, .016) - .012, -.052)


def lokjacke(s):
    """Lokführerjacke, drei Nummern zu groß: hängende Schultern, Ärmel bis über die Finger, fremdes Namensschild"""
    g = s.rumpf; knete(s.n + "_pulli", s.shell(.003), stoff("#26222e", .3), .008, g).pass_index = s.nr + 16; knete(s.n + "_rolli", zus(.012, *[ring((0, .024, .478 + .016 * i), .064 - .003 * i, .013) for i in range(3)]), stoff("#26222e", .2), .005, g).pass_index = s.nr + 16
    w = zus(.07, s.kern, ell((0, .004, -.10), (.178, .140, .135)), kap((-.172, .012, .425), (.172, .012, .425), .052), ell((0, .01, .13), (.186, .140, .19)), kas((0, .012, -.10), (.172, .122, .17), .07)); s.weit = w; sch = lambda d: P.F_schale(w, d); navy = stoff("#2b4a8a", .65, 11.); gelb = mat("#d8f03a", .6, .1, 40, leucht=.12)
    offen = keil(.014, .052, -.40, .47); innen = P.F_schale(w, -.012); koerper = kas((0, 0, .105), (.6, .6, .355), .02)
    knete(s.n + "_jacke", weg(.004, nur(sch(.016), koerper), offen, innen), navy, .007, g).pass_index = s.nr + 17
    for i, z in enumerate((.205, .020)): knete(f"{s.n}_streifen{i}", weg(.0, nur(sch(.0195), kas((0, 0, z), (.6, .6, .017), .003)), offen, innen), gelb, .005, g).pass_index = s.nr + 18
    ring_ = weg(.0, nur(ell((0, .018, .500), (.118, .108, .13)), kas((0, 0, .498), (.4, .4, .040), .012)), ell((0, .018, .500), (.103, .093, .14)), keil(.030, .046, .44, .56)); knete(s.n + "_jkragen", ring_, stoff("#22396c", .4, 14.), .005, g).pass_index = s.nr + 19
    for x in (-1, 1): kasten(f"{s.n}_schulter{x}", (.105, .050, .012), mat("#d8a83a", .5, .1), (x * .158, .012, .497), .004, g, (0, x * 17, 0)).pass_index = s.nr + 24
    aufdruck(s, s.n + "_ruecken", "lokfuehrer", -.150, .150, .270, .350, w, .0215, True, .10, s.nr + 23); aufdruck(s, s.n + "_schild", "name_huber", .062, .148, .288, .334, w, .0225, False, .10, s.nr + 22)
    hosenbund(s, "#3a3a44"); s.aermel, s.bund, s.hose, s.schuh, s.armdick = navy, stoff("#22396c", .3), stoff("#3a3a44"), pantoffel("#5a4636", "#2a2018"), .070; s.aermel_lang = .085


def hemd_huber(s):
    """weißes Hemd, hochgekrempelte Ärmel, Hosenträger, Krawatte: dem Mann ist die Jacke abhandengekommen"""
    g = s.rumpf; w = stoff("#f4f1e8", .35, 13.); knete(s.n + "_hemd", s.shell(.007), w, .008, g).pass_index = s.nr + 16; kragen(s, .014, stoff("#ffffff", .1), s.nr + 25, .398); krawatte(s, "#27467e", s.kern, .009, .14)
    for x in (-1, 1): knete(f"{s.n}_traeger{x}", weg(.0, nur(s.shell(.0125), kas((x * .092, 0, .21), (.0145, .5, .30), .003)), s.shell(.0)), mat("#b83a30", .7, .1), .0045, g).pass_index = s.nr + 17
    hosenbund(s, "#2a3a62"); guertel(s); s.aermel, s.bund, s.hose, s.schuh, s.armdick = w, stoff("#ffffff", .1), stoff("#2a3a62"), pantoffel("#20181c"), .060; s.kurz = .50


def mantel(farbe="#c0282c", schal="#e8d8b0"):
    """knielanger Mantel mit Knopfleiste, Gürtel und Schal"""
    def f(s):
        g = s.rumpf; w = zus(.05, s.kern, kas((0, .004, -.12), (.184, .130, .13), .08), kas((0, -.014, -.32), (.214, .140, .10), .08)); st_ = stoff(farbe, .4, 12.); knete(s.n + "_mantel", nur(P.F_schale(w, .016), kas((0, 0, .075), (.6, .6, .43), .02)), st_, .008, g).pass_index = s.nr + 16
        knete(s.n + "_mguertel", nur(P.F_schale(w, .023), kas((0, 0, .055), (.6, .6, .020), .004)), stoff("#7a1a1e", .2), .006, g).pass_index = s.nr + 17; kasten(s.n + "_mschnalle", (.046, .010, .046), mat("#e0b850", .3, .05, glanz=.5), (0, rand_y(w, 0, .055, False, .024) - .003, .055), .006, g).pass_index = s.nr + 18
        for i, z in enumerate((.31, .22, .13, -.05, -.15)): kugel(f"{s.n}_mknopf{i}", .0125, mat("#2a1418", .4, .05), (.022, rand_y(w, .022, z, False, .016), z), g, 16, (1, .45, 1)).pass_index = s.nr + 18
        knete(s.n + "_schal", zus(.018, *[ring((0, .018 - .008 * i, .452 + .024 * i), .084 - .006 * i, .023, (10 - 4 * i, 5 * i, 0)) for i in range(3)]), stoff(schal, .5, 26.), .006, g).pass_index = s.nr + 19; s.aermel, s.bund, s.hose, s.schuh, s.armdick = st_, stoff("#7a1a1e", .2), stoff("#2a2434"), pantoffel("#3a1a20"), .056
    return f


def strick(f1, f2):
    def f(s): g = s.rumpf; m = streif(f1, f2, 13, "z", .34); knete(s.n + "_pulli", s.shell(.012), m, .008, g).pass_index = s.nr + 16; knete(s.n + "_halsb", ring((0, .022, .470), .068, .014), stoff(f2, .2), .006, g).pass_index = s.nr + 17; s.aermel, s.bund, s.hose, s.schuh, s.armdick = m, stoff(f2, .2), stoff("#4a3a4a"), pantoffel("#5a3a4a"), .052
    return f


def anzug(s):
    g = s.rumpf; knete(s.n + "_hemd", s.shell(.004), stoff("#eef2f8", .2), .008, g).pass_index = s.nr + 16; J = stoff("#3c4450", .35, 14.); knete(s.n + "_jacke", weg(.004, nur(s.shell(.020), kas((0, 0, .19), (.5, .5, .275), .01)), keil(.016, .078, .06, .47), s.shell(.004)), J, .007, g).pass_index = s.nr + 17
    kragen(s, .024, stoff("#eef2f8", .1), s.nr + 25, .405); krawatte(s, "#3a7a5a", s.kern, .010); s.aermel, s.bund, s.hose, s.schuh, s.armdick = J, stoff("#eef2f8", .1), stoff("#3c4450"), pantoffel("#1a1418"), .055


def kapuze(s):
    """Kapuzenpulli und dicke Kopfhörer"""
    g = s.rumpf; m = stoff("#e07a2a", .5, 12.); knete(s.n + "_hoodie", nur(P.F_schale(zus(.06, s.kern, ell((0, .008, .02), (.158, .122, .16))), .014), kas((0, 0, .20), (.6, .6, .30), .03)), m, .008, g).pass_index = s.nr + 16; knete(s.n + "_kap", zus(.03, ell((0, .125, .430), (.115, .062, .080)), *[kap((x * .085, -.020, .462), (x * .100, .080, .470), .032) for x in (-1, 1)]), m, .007, g).pass_index = s.nr + 17
    k = s.K; kh = mat("#e8e8f0", .3, .04, glanz=.4); A = [(.128 * math.cos(a), .030, .040 + .150 * math.sin(a)) for a in np.linspace(.02, math.pi - .02, 13)]; rohr(s.n + "_buegel", A, .011, kh, k.wurzel, 10).pass_index = s.nr + 18
    for x in (-1, 1): knete(f"{s.n}_hoerer{x}", zus(.008, ell((x * .124, .014, -.004), (.024, .042, .050)), ell((x * .136, .014, -.004), (.018, .030, .036))), kh if x > 0 else kh, .004, k.wurzel).pass_index = s.nr + 19
    s.aermel, s.bund, s.hose, s.schuh, s.armdick = m, stoff("#c0641e", .2), stoff("#4a5a78"), pantoffel("#e8e4d8", "#f8f4ea"), .057


# ------------------------------------------------------------------ Besetzung
def wer(name):
    """baut eine Figur der Besetzung"""
    Me = M.Mensch
    if name == "ich": return Me("ich", SCHAFFNER, schaffner, 20, hoch=1.0, bauch=.22, posen=("ruhe", "greif", "offen", "faust"))
    if name == "er": return Me("er", KAFFEE, lokjacke, 50, hoch=1.05, bauch=.0, posen=("ruhe", "greif", "offen", "faust", "zeig"))
    if name == "huber": return Me("huber", HUBER, hemd_huber, 80, hoch=.99, bauch=1.0, breit=1.05, posen=("ruhe", "greif", "leg", "offen"))
    if name == "frau": return Me("frau", FRAU, mantel(), 110, hoch=.97, posen=("ruhe", "greif", "offen", "kralle"))
    if name == "oma": f = Me("oma", OMA, strick("#8a5aa8", "#d8b8e0"), 140, hoch=.92, bauch=.5, posen=("ruhe", "offen"), beine=False); brille(f); return _neu(f)
    if name == "anzug": f = Me("anzug", ANZUG, anzug, 170, hoch=1.0, bauch=.25, posen=("ruhe", "offen"), beine=False); brille(f, "#1c1c24"); return _neu(f)
    if name == "teen": return Me("teen", TEEN, kapuze, 200, hoch=.95, posen=("ruhe", "offen"), beine=False)


def _neu(f):
    """nachträglich angesteckte Teile mitzählen"""
    f.alle = [o for o in bpy.data.objects if o.name == f.n or o.name.startswith(f.n + "_")]; return f
