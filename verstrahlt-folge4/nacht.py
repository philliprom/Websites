"""Nachtfarben für ein Set: Während `with Nacht():` werden alle Materialfarben dunkler und bläulich, außer
leuchtenden Dingen (Materialname beginnt mit „L_“: Laternen, erleuchtete Fenster, Birnen, Mond) und dem warmen
Innenlicht („F_“). Figuren werden danach ohne Umfärbung gebaut (sie stehen im Licht).
"""
import toon as T

_ORIG = T.mat


def nachtfarbe(hexc, mul=(0.34, 0.38, 0.52), add=(0.015, 0.025, 0.075)):
    c = hexc.lstrip("#")
    rgb = [int(c[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return "#%02x%02x%02x" % tuple(int(255 * min(1.0, v * m + a)) for v, m, a in zip(rgb, mul, add))


class Nacht:
    """hell: Präfixe ohne Umfärbung; halb: Präfixe, die nur wenig dunkler werden (Schnee im Mondlicht, Lichtkegel)."""

    def __init__(self, hell=("L_", "F_", "Kontur"), halb=("H_",), mul=(0.34, 0.38, 0.52), add=(0.015, 0.025, 0.075)):
        self.hell, self.halb, self.mul, self.add = hell, halb, mul, add

    def mat(self, name, color, tex=None, cull=False):
        if isinstance(color, str) and tex is None and not name.startswith(self.hell):
            if name.startswith(self.halb):
                color = nachtfarbe(color, (0.62, 0.68, 0.84), (0.02, 0.03, 0.07))
            else:
                color = nachtfarbe(color, self.mul, self.add)
        return _ORIG(name, color, tex=tex, cull=cull)

    def __enter__(self):
        T.mat = self.mat
        return self

    def __exit__(self, *a):
        T.mat = _ORIG
        return False
