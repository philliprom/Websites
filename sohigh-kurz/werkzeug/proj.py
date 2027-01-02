"""Bildpunkte vorab ausrechnen: px(kamera, ziel, brennweite, punkt) -> (x, y, Abstand) bei 1080x1920."""
import math
def _n(v):
    l = math.sqrt(sum(a * a for a in v)); return tuple(a / l for a in v)
def _x(a, b): return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def _d(a, b): return sum(x * y for x, y in zip(a, b))
def px(k, z, l, p):
    f = _n(tuple(b - a for a, b in zip(k, z))); r = _n(_x(f, (0, 0, 1))); u = _x(r, f)
    v = tuple(b - a for a, b in zip(k, p)); t = _d(v, f)
    if t <= 0: return (None, None, round(t, 2))
    s = 1920 * l / 36
    return (round(540 + s * _d(v, r) / t), round(960 - s * _d(v, u) / t), round(t, 2))
def zeig(name, k, z, l, **p):
    print(name, " ".join(f"{n}={px(k, z, l, q)}" for n, q in p.items()))
