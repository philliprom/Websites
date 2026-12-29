"""Comic-Look: macht aus einem gerechneten Bild (Licht, Eigenfarbe, Tiefe, Flächenrichtung, Objektnummer) ein getuschtes Panel.

Licht wird in wenige Stufen geteilt, Schatten bekommen eine eigene Farbe, Umrisse und Kanten werden als schwarze Tusche gezogen, der Hintergrund
läuft in die Unschärfe. Aufruf je Bild: panel(schichten, look) → uint8-Bild (RGB)."""
import cv2
import numpy as np

LOOK = dict(schatten=(.20, .10, .34), schatten_misch=.55, stufen=(.16, .42, .78), hell=(.20, .52, .84, 1.12), weich=.035, kraft=1.35, saett=1.22, linie=1.0, innen=1.0, unscharf=0., scharf=None, vig=.55, glanz=.22,
            gamma=1.0, ton=(1., 1., 1.), kontrast=1.06, korn=.018, papier=.05)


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


def striche(B, L, Z, w, h):
    """Schnee als Striche in Flugrichtung: Zeilen (x0, y0, x1, y1, Dicke, Deckung, Entfernung), Maße in Bildbreiten; was näher liegt, verdeckt"""
    f = np.zeros((h, w), np.float32)
    for x0, y0, x1, y1, d, a, z in L:
        mx, my = int((x0 + x1) / 2 * w), int((y0 + y1) / 2 * w)
        if not (-60 < mx < w + 60 and -60 < my < h + 60) or z > Z[min(h - 1, max(0, my)), min(w - 1, max(0, mx))]: continue
        p = [(int(np.clip(x, -2, 3) * w * 16), int(np.clip(y, -2, 4) * w * 16)) for x, y in ((x0, y0), (x1, y1))]; cv2.line(f, *p, float(a), max(1, round(d * w)), cv2.LINE_AA, 4)
    f = np.maximum(f * .55, cv2.GaussianBlur(f, (0, 0), .9 * w / 1080))[..., None]; return B * (1 - f) + np.array((.94, .96, 1.), np.float32) * f


def scheine(B, L, Z, w, h):
    """Lichthöfe: Zeilen (x, y, Halbmesser, (r, g, b), Kraft, Entfernung), Maße in Bildbreiten; dazu ein dünner waagerechter Streif"""
    for x, y, r, c, k, z in L:
        cx, cy, R = x * w, y * w, max(4., r * w); ix, iy = int(np.clip(cx, 0, w - 1)), int(np.clip(cy, 0, h - 1))
        if k <= 0 or z > Z[iy, ix] * 1.04 + .6: continue
        x0, x1, y0, y1 = int(max(0, cx - 3.2 * R)), int(min(w, cx + 3.2 * R)), int(max(0, cy - 1.6 * R)), int(min(h, cy + 1.6 * R))
        if x1 <= x0 or y1 <= y0: continue
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32); dx, dy = (xx - cx) / R, (yy - cy) / R; d2 = dx * dx + dy * dy; g = .85 * np.exp(-d2 * 14) + .50 * np.exp(-d2 * 3.2) + .30 * np.exp(-(dx / 1.4) ** 2 - (dy / .045) ** 2)
        B[y0:y1, x0:x1] += (g * k)[..., None] * np.array(c, np.float32)
    return B


def panel(S, look=None, bild=0, groesse=None):
    """S: licht (h,w,3 linear, mit Eigenfarbe), farbe (h,w,3 linear), tiefe, normal, nummer, leucht (h,w,3 linear)"""
    q = {**LOOK, **(look or {})}; C, A, Z, N, I, E = S["licht"], S["farbe"], S["tiefe"], S["normal"], S["nummer"], S["leucht"]; h, w = Z.shape
    if groesse and groesse != w:                                                 # Linien erst in der Zielgröße ziehen, sonst wirken sie gestuft
        H = round(h * groesse / w); g = lambda a, f=cv2.INTER_LINEAR: cv2.resize(a, (groesse, H), interpolation=f); C, A, Z, N, E = (g(a) for a in (C, A, Z, N, E)); I = g(I, cv2.INTER_NEAREST); h, w = Z.shape
    li = np.maximum(C - E, 0) / np.maximum(A, .03); Y = li @ np.array([.2126, .7152, .0722], np.float32); Y = np.maximum(Y, 1e-5)
    ch = li / Y[..., None]; ch = cv2.GaussianBlur(ch, (0, 0), 3 * w / 1080); y = 1 - np.exp(-q["kraft"] * Y)
    a, b, c = q["stufen"]; f0, f1, f2, f3 = q["hell"]; ww = q["weich"]; s = f0 + (f1 - f0) * st(y, a, ww) + (f2 - f1) * st(y, b, ww) + (f3 - f2) * st(y, c, ww)
    s = .80 * s + .20 * (f0 + (f3 - f0) * y)                                     # ein Rest Verlauf, sonst wirkt es ausgeschnitten
    alb = l2s(A); g = alb.mean(-1, keepdims=True); alb = np.clip(g + (alb - g) * q["saett"], 0, 1); cs = np.clip(ch, 0, 3) ** .75; t = np.clip((s - f0) / (f3 - f0), 0, 1)[..., None]
    B = alb * s[..., None] * (1 + (cs - 1) * .85); sch = np.array(q["schatten"], np.float32); m = (1 - t) ** 1.6 * q["schatten_misch"]; B = B * (1 - m) + (B * .35 + sch * (alb * .55 + .22) * .9) * m
    B = B + l2s(np.clip(E, 0, 6) / (1 + .25 * np.clip(E, 0, 6))) * (E.max(-1, keepdims=True) > .02)
    L = tusche(Z, N, I, 1.25, q["linie"], q["innen"])[..., None]; tint = np.array((.035, .02, .05), np.float32); B = B * (1 - L) + tint * L
    if q.get("schnee") is not None: B = flocken(B, I == HIMMEL, q["schnee"], w, h)
    if q.get("sturm") is not None: B = striche(B, q["sturm"], Z, w, h)
    if q.get("schein"): B = scheine(B, q["schein"], Z, w, h)
    if q["unscharf"]:                                                            # Hintergrund und Vordergrund weich, scharf bei scharf ± Bereich
        z0 = q["scharf"] if q["scharf"] else float(np.median(Z[h // 3:h // 2, w // 3:2 * w // 3])); co = np.clip((np.abs(1 / np.maximum(Z, .05) - 1 / z0)) * z0 * q["unscharf"] - .18, 0, 1.6)
        s1, s2 = cv2.GaussianBlur(B, (0, 0), 4.0 * w / 1080), cv2.GaussianBlur(B, (0, 0), 10. * w / 1080); co = cv2.GaussianBlur(co.astype(np.float32), (0, 0), 2.5 * w / 1080)[..., None]
        B = B * np.clip(1 - co / .5, 0, 1) + s1 * np.clip(np.minimum(co / .5, (1.3 - co) / .8), 0, 1) + s2 * np.clip((co - .5) / .8, 0, 1)
    if q["glanz"]: hl = np.clip(B - .82, 0, None); B = B + q["glanz"] * (cv2.GaussianBlur(hl, (0, 0), 9 * w / 1080) + cv2.GaussianBlur(hl, (0, 0), 34 * w / 1080)) * 2.2
    B = np.clip(B * np.array(q["ton"], np.float32), 0, None); B = np.clip((B - .5) * q["kontrast"] + .5, 0, None) ** q["gamma"]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); d = ((xx / w - .5) / .62) ** 2 + ((yy / h - .44) / .66) ** 2; B *= (1 - q["vig"] * np.clip(d - .28, 0, 1.2) ** 1.25)[..., None]
    if q["korn"]: B += np.random.default_rng(bild).normal(0, q["korn"], (h, w, 1)).astype(np.float32)
    return (np.clip(B, 0, 1) * 255 + .5).astype(np.uint8)


# ------------------------------------------------------------------ Anbindung an Blender
def einrichten(breite=810, proben=4, faeden=4):
    import bpy
    import bau as B
    B.einrichten(breite, proben, faeden); s = bpy.context.scene; r = s.render; v = s.view_layers[0]
    for p in ("use_pass_z", "use_pass_normal", "use_pass_diffuse_color", "use_pass_object_index", "use_pass_emit"): setattr(v, p, True)
    r.image_settings.media_type = "MULTI_LAYER_IMAGE" if hasattr(r.image_settings, "media_type") else r.image_settings.media_type
    r.image_settings.file_format = "OPEN_EXR_MULTILAYER"; r.image_settings.color_depth = "16"; r.image_settings.exr_codec = "NONE"; s.view_settings.view_transform = "Standard"; r.film_transparent = False


def rechnen(datei="/dev/shm/dach.exr"):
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
