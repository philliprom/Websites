"""Wie laut sind die Geräusche gegen die Stimme?   FOLGE=x <vx>/bin/python -B pruefen/geraeuschpegel.py [build-ordner einer anderen Folge]

Rechnet Mix minus Stimme und zeigt die lautesten Zehntelsekunden als Geräusch/Stimme in dB. Maß sind die gut gelaufenen Folgen vom
Dezember (S2F1, S2F2, S2F4): insgesamt −42 bis −46 dB, die lautesten Zehntel um −30 dB und meist dort, wo niemand spricht.
Unter −50 dB insgesamt hört man am Handy nichts mehr davon."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
import soundfile as sf

if len(sys.argv) > 1:
    B = sys.argv[1]
else:
    import pfad
    B = pfad.BUILD
m, sr = sf.read(os.path.join(B, "mix_ohne_musik.wav"))
v, sr2 = sf.read(os.path.join(B, "voice.wav"))
m, v = (x.mean(1) if x.ndim > 1 else x for x in (m, v))
n = min(len(m), len(v))
m, v = m[:n], v[:n]
g = float(np.dot(m, v) / np.dot(v, v))
r = m - g * v


def db(x):
    return 20 * np.log10(np.sqrt(np.mean(x * x)) + 1e-9)


w = int(sr * 0.1)
pk = [(i / 10, db(r[i * w:(i + 1) * w]), db(g * v[i * w:(i + 1) * w])) for i in range(n // w)]
print(f"Geräusche insgesamt {db(r):.1f} dB, Stimme {db(g * v):.1f} dB")
print("lauteste Zehntel (Zeit Geräusch/Stimme):", "  ".join(f"{a:.1f}s {b:.0f}/{max(c, -99):.0f}" for a, b, c in sorted(pk, key=lambda p: -p[1])[:24]))
