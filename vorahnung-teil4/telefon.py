"""Handylautsprecher (Teil 4, Zweig A): Finns eigene Stimme kommt aus dem Telefon, das er vor sich hält.

Band 300–3800 Hz (Telefonband, etwas weiter für Deutlichkeit), leichte Sättigung, kleiner Raumanteil. Absichtlich mild:
Lehre aus dem Feueralarm – zu harte Filter machten „Warum“ zu „Baron“.
"""
import numpy as np
from scipy.signal import butter, sosfilt


def filter(w, sr, lo=300.0, hi=3800.0, drive=1.6, raum=0.12):
    w = np.asarray(w, dtype=np.float32)
    sos = butter(4, [lo, hi], btype="bandpass", fs=sr, output="sos")
    y = sosfilt(sos, w)
    pk = np.abs(y).max() + 1e-9
    y = np.tanh(drive * y / pk) / np.tanh(drive) * pk          # kleiner Lautsprecher: leicht gesättigt
    # kurzer Raumanteil (zwei frühe Reflexionen), damit es nicht „im Ohr“ klingt
    for d, g in ((0.011, raum), (0.023, raum * 0.6)):
        k = int(d * sr)
        y[k:] += g * y[:-k]
    y *= np.abs(w).max() / (np.abs(y).max() + 1e-9)
    return y.astype(np.float32)
