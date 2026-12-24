"""Punkt-in-Vieleck-Test ohne Zusatzpaket."""
import numpy as np


def innen(P, ringe):
    P = np.asarray(P, float)
    drin = np.zeros(len(P), bool)
    for r in ringe:
        q = np.asarray(r, float)
        a, b = q, np.roll(q, -1, 0)
        k = (P[:, 0] > q[:, 0].min()) & (P[:, 0] < q[:, 0].max()) & (P[:, 1] > q[:, 1].min()) & (P[:, 1] < q[:, 1].max())
        i = np.nonzero(k)[0]
        for s in range(0, len(i), 20000):
            j = i[s:s + 20000]
            x, y = P[j, 0][:, None], P[j, 1][:, None]
            quer = (a[None, :, 1] > y) != (b[None, :, 1] > y)
            with np.errstate(divide="ignore", invalid="ignore"):
                xs = (b[None, :, 0] - a[None, :, 0]) * (y - a[None, :, 1]) / (b[None, :, 1] - a[None, :, 1]) + a[None, :, 0]
            drin[j] ^= (quer & (x < xs)).sum(1) % 2 == 1
    return drin
