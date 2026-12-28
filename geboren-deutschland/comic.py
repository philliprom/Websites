"""Holzstich-Look: macht aus einem gerechneten Bild (Licht, Eigenfarbe, Tiefe, Flächenrichtung, Objektnummer) eine alte Buchillustration.

Helligkeit wird in Stufen geteilt und mit Stichlinien schraffiert, dann in eine einzige kühle oder warme Farbreihe übersetzt; nur was rot ist,
bleibt rot. Umrisse als schwarze Tusche, Hintergrund unscharf. Aufruf je Bild: panel(schichten, look) → uint8-Bild (RGB)."""
import cv2
import numpy as np

# Verläufe dunkel → hell: draußen kaltes Mondblau, drinnen Kerzenlicht, Schlussteil neutral
NACHT = ((.030, .040, .075), (.115, .155, .235), (.355, .430, .530), (.720, .785, .845), (.960, .975, .985))
MORGEN = ((.050, .060, .080), (.200, .235, .275), (.500, .545, .590), (.810, .840, .860), (.975, .980, .980))
KERZE = ((.045, .030, .040), (.195, .140, .135), (.480, .385, .320), (.830, .735, .600), (.990, .940, .840))
NEBEL = ((.040, .050, .070), (.160, .190, .220), (.430, .470, .500), (.760, .785, .790), (.970, .970, .960))
ROT = ((.16, .01, .02), (.45, .03, .04), (.78, .07, .07), (.96, .22, .16), (1., .62, .50))
LOOK = dict(palette=NACHT, stufen=(.14, .40, .76), hell=(.10, .40, .78, 1.10), weich=.05, kraft=1.35, linie=1.0, innen=1.0, unscharf=0., scharf=None, vig=.60, glanz=.25, kontrast=1.0, korn=.016, schraff=.80, weite=9.5, rot=1., heller=0.)


def s2l(x): return np.where(x <= .04045, x / 12.92, ((x + .055) / 1.055) ** 2.4)
def l2s(x): x = np.clip(x, 0, None); return np.where(x <= .0031308, x * 12.92, 1.055 * x ** (1 / 2.4) - .055)
def st(x, a, w): t = np.clip((x - a) / (2 * w) + .5, 0, 1); return t * t * (3 - 2 * t)


def tusche(tiefe, normal, nummer, breite, linie=1., innen=1.):
    """Linienstärke 0…1: Umrisse (Tiefensprung, andere Nummer) dick, Falten und Kanten dünner"""
    h, w = tiefe.shape; k = max(1, round(w / 1080 * 1.6)); Z = np.minimum(tiefe, 60.)
    # Tiefensprung relativ zur Entfernung, gemessen als Abweichung von der Ebene (zweite Ableitung), damit schräge Böden keine Linien bekommen
    def ab(a, dx, dy):                                                           # verschoben, am Bildrand fortgesetzt statt umlaufend
        p = max(abs(dx), abs(dy)); q = np.pad(a, ((p, p), (p, p)) + ((0, 0),) * (a.ndim - 2), "edge"); return q[p - dy:p - dy + h, p - dx:p - dx + w]
    e = np.zeros((h, w), np.float32)
    for dx, dy in ((k, 0), (0, k), (k, k), (k, -k)):
        p, m = ab(Z, dx, dy), ab(Z, -dx, -dy); e = np.maximum(e, np.abs(p + m - 2 * Z) / (Z * .012 + .004))
    e = np.clip((e - 1.) / 1.2, 0, 1)
    n = np.zeros((h, w), np.float32); u = np.zeros((h, w), np.float32)
    for dx, dy in ((k, 0), (0, k)):
        d = 1 - np.sum(ab(normal, dx, dy) * ab(normal, -dx, -dy), -1); n = np.maximum(n, d); u = np.maximum(u, (np.abs(ab(nummer, dx, dy) - ab(nummer, -dx, -dy)) > .5).astype(np.float32))
    n = np.clip((n - .30) / .45, 0, 1) * innen; n *= np.clip(3.2 - Z * .35, .25, 1)
    aussen = np.maximum(e, u); r = max(1, round(breite * w / 1080)); el = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1)); aussen = cv2.dilate(aussen, el)
    L = np.maximum(aussen, n * .85); return np.clip(cv2.GaussianBlur(L, (0, 0), .75 * w / 1080) * 1.35 * linie, 0, 1)


HIMMEL = 298                                                                     # Objektnummer aller Himmelsflächen: Nur dort schneit es


def flocken(B, maske, T, w, h, n=230):
    """weiche Flocken vor dem Himmel, drei Tiefen, gleichmäßig fallend"""
    if not maske.any(): return B
    r = np.random.default_rng(3); f = np.zeros((h, w), np.float32); k = w / 1080
    for x, y, g, p in r.random((n, 4)): v = 90 + 260 * g; X = (x * 1200 + 26 * np.sin(T * 1.5 + p * 6.28) + T * 40 * (g + .3)) % 1200 - 60; Y = (y * 2040 + T * v) % 2040 - 60; cv2.circle(f, (int(X * k * 16), int(Y * k * 16)), int((1.6 + 4.6 * g ** 1.6) * k * 16), .55 + .45 * g, -1, cv2.LINE_AA, 4)
    m = cv2.erode(maske.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(np.float32); f = (cv2.GaussianBlur(f, (0, 0), 1.1 * k) * m)[..., None]; return B * (1 - f) + np.array((.93, .95, 1.), np.float32) * f


def verlauf(P, L):
    """Helligkeit L (h, w) → Farbe aus fünf Stützen"""
    x = np.linspace(0, 1, len(P)); T = np.stack([np.interp(np.linspace(0, 1, 1024), x, [p[k] for p in P]) for k in range(3)], 1).astype(np.float32); return T[(np.clip(L, 0, 1) * 1023).astype(np.int32)]


_R = {}


def rauschen(h, w, seed, grob):
    k = (h, w, seed, grob)
    if k not in _R: _R[k] = cv2.resize(np.random.default_rng(seed).random((max(2, h // grob), max(2, w // grob)), np.float32), (w, h), interpolation=cv2.INTER_CUBIC) * 2 - 1
    return _R[k]


def schraffur(L, I, h, w, takt, weite):
    """Stichlinien: je dunkler, desto breiter; Richtung wechselt je Gegenstand; leicht zittrig wie von Hand (takt = 8 je Sekunde)"""
    k = w / 1080; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); wb = rauschen(h, w, 3 + takt % 4, int(70 * k)) * 3.2 * k + rauschen(h, w, 9, int(240 * k)) * 9 * k; a = np.radians(52 + 17 * ((I.astype(np.int32) * 7) % 5 - 2)).astype(np.float32); c, s = np.cos(a), np.sin(a); aus = np.zeros((h, w), np.float32)
    for q, (grenze, dreh) in enumerate(((.62, 0), (.30, 1))):
        u = (xx * (-s) + yy * c if dreh else xx * c + yy * s) + wb; p = np.abs(((u / (weite * k)) % 1) - .5) * 2; b = np.clip((grenze - L) / grenze, 0, 1); b = b ** .8 * (.62 if q == 0 else .55) * (1 + .25 * rauschen(h, w, 21 + q, int(34 * k))); aus = np.maximum(aus, np.clip((p - (1 - b)) / .16 + .5, 0, 1) * np.clip(b * 7, 0, 1))
    return aus


def panel(S, look=None, bild=0, groesse=None):
    """S wie aus rechnen(); look["palette"] = fünf Farben dunkel → hell, Rot bleibt Rot"""
    q = {**LOOK, **(look or {})}; C, A, Z, N, I, E = S["licht"], S["farbe"], S["tiefe"], S["normal"], S["nummer"], S["leucht"]; h, w = Z.shape
    if groesse and groesse != w:
        H = round(h * groesse / w); g = lambda a, f=cv2.INTER_LINEAR: cv2.resize(a, (groesse, H), interpolation=f); C, A, Z, N, E = (g(a) for a in (C, A, Z, N, E)); I = g(I, cv2.INTER_NEAREST); h, w = Z.shape
    li = np.maximum(C - E, 0) / np.maximum(A, .03); Y = np.maximum(li @ np.array([.2126, .7152, .0722], np.float32), 1e-5); y = 1 - np.exp(-q["kraft"] * Y)
    a, b, c = q["stufen"]; f0, f1, f2, f3 = q["hell"]; ww = q["weich"]; s = f0 + (f1 - f0) * st(y, a, ww) + (f2 - f1) * st(y, b, ww) + (f3 - f2) * st(y, c, ww); s = .72 * s + .28 * (f0 + (f3 - f0) * y)
    alb = l2s(A); mx = alb.max(-1); rot = np.clip((alb[..., 0] - np.maximum(alb[..., 1], alb[..., 2])) / np.maximum(mx, .05) * 2.6 - 1.05, 0, 1) * (mx > .12) * q["rot"]; al = np.where(rot > .3, .52 + .25 * mx, alb @ np.array([.30, .59, .11], np.float32)); L = al * s + q["heller"]
    e = l2s(np.clip(E, 0, 6) / (1 + .25 * np.clip(E, 0, 6))); el = e.max(-1); er = np.clip((e[..., 0] - np.maximum(e[..., 1], e[..., 2])) * 2.2 - .5, 0, 1); hell = el > .02
    if q["schraff"]: X = schraffur(np.where(hell, 1., L), I, h, w, bild // 4, q["weite"]); L = L * (1 - X * q["schraff"] * .72)
    L = np.clip((L - .5) * q["kontrast"] + .5, 0, 1.15); B = verlauf(q["palette"], L * .97); B = B * (1 - rot[..., None]) + verlauf(ROT, L * 1.05) * rot[..., None]
    if hell.any(): G = verlauf(q["palette"], np.clip(el, 0, 1)) * (1 - er[..., None]) + verlauf(ROT, np.clip(el * .9, 0, 1)) * er[..., None]; m = hell[..., None].astype(np.float32); B = B * (1 - m) + np.maximum(B, G) * m
    T = tusche(Z, N, I, 1.35, q["linie"], q["innen"])[..., None]; B = B * (1 - T) + np.array(q["palette"][0], np.float32) * .55 * T
    if q.get("schnee") is not None: B = flocken(B, I == HIMMEL, q["schnee"], w, h)
    if q["unscharf"]:
        z0 = q["scharf"] if q["scharf"] else float(np.median(Z[h // 3:h // 2, w // 3:2 * w // 3])); co = np.clip((np.abs(1 / np.maximum(Z, .05) - 1 / z0)) * z0 * q["unscharf"] - .18, 0, 1.6); s1, s2 = cv2.GaussianBlur(B, (0, 0), 4.0 * w / 1080), cv2.GaussianBlur(B, (0, 0), 10. * w / 1080); co = cv2.GaussianBlur(co.astype(np.float32), (0, 0), 2.5 * w / 1080)[..., None]
        B = B * np.clip(1 - co / .5, 0, 1) + s1 * np.clip(np.minimum(co / .5, (1.3 - co) / .8), 0, 1) + s2 * np.clip((co - .5) / .8, 0, 1)
    if q["glanz"]: hl = np.clip(B - .80, 0, None) + .35 * np.clip(B[..., :1] - B[..., 1:2] - .5, 0, None) * np.array((1., .12, .08), np.float32); B = B + q["glanz"] * (cv2.GaussianBlur(hl, (0, 0), 9 * w / 1080) + cv2.GaussianBlur(hl, (0, 0), 36 * w / 1080)) * 2.2
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); d = ((xx / w - .5) / .62) ** 2 + ((yy / h - .44) / .66) ** 2; B = B * (1 - q["vig"] * np.clip(d - .28, 0, 1.2) ** 1.25)[..., None]; B = B * (1 + .030 * rauschen(h, w, 40 + bild // 4 % 3, 3) + .035 * rauschen(h, w, 44, 26))[..., None]                    # Papier
    if q["korn"]: B = B + np.random.default_rng(bild).normal(0, q["korn"], (h, w, 1)).astype(np.float32)
    return (np.clip(B, 0, 1) * 255 + .5).astype(np.uint8)


# ------------------------------------------------------------------ Anbindung an Blender
def einrichten(breite=810, proben=4, faeden=4):
    import bpy
    import bau as B
    B.einrichten(breite, proben, faeden); s = bpy.context.scene; r = s.render; v = s.view_layers[0]
    for p in ("use_pass_z", "use_pass_normal", "use_pass_diffuse_color", "use_pass_object_index", "use_pass_emit"): setattr(v, p, True)
    r.image_settings.media_type = "MULTI_LAYER_IMAGE" if hasattr(r.image_settings, "media_type") else r.image_settings.media_type
    r.image_settings.file_format = "OPEN_EXR_MULTILAYER"; r.image_settings.color_depth = "16"; r.image_settings.exr_codec = "NONE"; s.view_settings.view_transform = "Standard"; r.film_transparent = False


def rechnen(datei="/dev/shm/geb.exr"):
    """rechnet das Bild und gibt die Schichten zurück"""
    import os
    import bpy
    import OpenEXR
    s = bpy.context.scene; s.render.filepath = datei; s.render.use_file_extension = False; bpy.ops.render.render(write_still=True)
    with OpenEXR.File(datei, separate_channels=True) as f:
        K = {}
        for p in f.parts:
            for n, c in p.channels.items(): K[n] = np.asarray(c.pixels, np.float32)
    os.remove(datei)
    def hol(name, teile):
        for k in K:
            if k.lower().endswith((name + "." + teile[0]).lower()): v = k[:-len(teile[0])]; return np.stack([K[v + t] for t in teile], -1)
        raise KeyError(name, sorted(K))
    S = dict(licht=hol("Combined", "RGB"), farbe=hol("Diffuse Color", "RGB"), normal=hol("Normal", "XYZ"), leucht=hol("Emission", "RGB"))
    z = [k for k in K if ".depth." in k.lower() or k.lower().endswith(".z") and "normal" not in k.lower() or k == "Z"]; i = [k for k in K if "index" in k.lower()]
    S["tiefe"] = np.minimum(K[z[0]], 1e4); S["nummer"] = K[i[0]]; return S
