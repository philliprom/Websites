"""Ton für ALTE AKTEN: Sprecher und eigener Techno-Beat (deutlich hörbar, unter der Stimme nur leicht abgesenkt).

  vx/bin/python ton.py     -> build/mix.wav (mit Beat) und build/mix_ohne_beat.wav (nur Stimme)
Keine Geräusche: Nur Stimme und Beat tragen das Video.
"""
import os
import sys

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, sosfilt

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import plan as P  # noqa: E402

SR = 48000
BEAT_DB = float(os.environ.get("BEAT_DB", -13.0))     # Pegel des Beats (Spitze −1 dBFS vor dem Absenken); −9 war „zu laut“
DUCK_TIEF = float(os.environ.get("DUCK_TIEF", -2.0))    # Absenkung unter der Stimme: unter 250 Hz (Kick, Bass)
DUCK_TIEF_SILBE = float(os.environ.get("DUCK_TIEF_SILBE", -3.0))  # zusätzlich unter 250 Hz in lauten Silben
DUCK_MITTE = float(os.environ.get("DUCK_MITTE", -8.0))  # 250–1500 Hz (Kick-Knack, Acid), nur in lauten Silben
DUCK_PRAES = float(os.environ.get("DUCK_PRAES", -15.0))  # 1,5–5 kHz (Konsonanten), nur in lauten Silben
AGC_FENSTER = float(os.environ.get("AGC_FENSTER", 0.40))   # Pegelautomatik der Stimme: träge, damit die Betonung bleibt
AGC_GLATT = float(os.environ.get("AGC_GLATT", 0.5))        # Glättung der Verstärkung (s)
AGC_GRENZE = float(os.environ.get("AGC_GRENZE", 2.5))      # höchstens ± so viel dB
PRAESENZ = float(os.environ.get("PRAESENZ", 2.5))          # Anhebung 1,2–4,5 kHz (Fall 02: 3,5 dB, klang schärfer)
DUCK_HOCH = float(os.environ.get("DUCK_HOCH", -4.0))    # über 5 kHz (Hats), nur in lauten Silben
BEAT_OBEN = float(os.environ.get("BEAT_OBEN", 6.0))     # zusätzlich über 250 Hz: das, was Handys wiedergeben


def db(x):
    return 10 ** (x / 20)


def filt(x, art, f, o=2):
    return sosfilt(butter(o, f, art, fs=SR, output="sos"), x)


def mittel(x, sek):
    """Gleitender Mittelwert über sek Sekunden."""
    return uniform_filter1d(x, max(1, int(sek * SR)), mode="constant")


def huellkurve(x, fenster=0.03):
    return np.sqrt(np.maximum(mittel(x ** 2, fenster), 0))


def entzischen(x, schwelle_db=-34.0, hoechstens_db=-7.0):
    """Dynamischer De-Esser: nur laute Zischlaute (4–9 kHz) werden leiser, der Rest bleibt."""
    band = filt(x, "bandpass", [4000, 9000])
    ueber = 20 * np.log10(huellkurve(band, 0.004) + 1e-9) - schwelle_db
    g = db(np.clip(-0.65 * ueber, hoechstens_db, 0.0))
    g = mittel(g, 0.003)
    return x - (1 - g) * band


def silben_druck(st, angriff=0.005, rueckgang=0.08, unten=-45.0, spanne=20.0, vorlauf=0.02):
    """Dynamischer Sidechain: 0 zwischen den Wörtern, 1 in lauten Silben (schnell rein, in 80 ms wieder raus).
    Mit Vorlauf: der Beat weicht schon 20 ms vor einem Laut aus, damit Anlaute wie „k“ in „kriecht“ nicht unter
    einem Kick oder Clap verschwinden. Gerechnet mit 1 kHz und dann auf 48 kHz gedehnt."""
    hop = SR // 1000
    k = len(st) // hop
    e = np.sqrt((st[:k * hop].reshape(k, hop) ** 2).mean(1)) + 1e-9
    roh = np.clip((20 * np.log10(e) - unten) / spanne, 0, 1)
    a, r = np.exp(-1 / (angriff * 1000)), np.exp(-1 / (rueckgang * 1000))
    s = np.zeros(k)
    v = 0.0
    for i in range(k):
        c = a if roh[i] > v else r
        v = c * v + (1 - c) * roh[i]
        s[i] = v
    L = int(vorlauf * 1000)
    s = np.maximum.reduce([np.concatenate([s[j:], np.zeros(j)]) for j in range(0, L + 1, 2)])
    return np.interp(np.arange(len(st)), np.arange(k) * hop, s)


def main():
    tl = P.timeline()
    stimme, sr = sf.read(os.path.join(HERE, "build", "stimme.wav"), dtype="float32")
    beat, sr2 = sf.read(os.path.join(HERE, "build", "beat.wav"), dtype="float32")
    assert sr == SR and sr2 == SR
    n = max(len(stimme), len(beat))
    st = np.zeros(n)
    st[:len(stimme)] = stimme
    st = filt(st, "highpass", 70)
    # etwas Präsenz (1,2–4,5 kHz), laute Zischlaute bis −7 dB: Stimme setzt sich gegen den Beat durch, ohne zu zischen
    st = st + (db(PRAESENZ) - 1) * filt(st, "bandpass", [1200, 4500])
    st = entzischen(st)
    # nur träger Pegelausgleich: Die Absätze sind am Stück gesprochen und schon gleich laut (zeit.py)
    env = huellkurve(st, AGC_FENSTER)
    ziel = db(-20)
    g = np.clip(ziel / (env + 1e-4), db(-AGC_GRENZE), db(AGC_GRENZE))
    g = mittel(g, AGC_GLATT)
    aktiv = env > db(-45)
    st = st * np.where(aktiv, g, 1.0)
    st *= db(-20) / (np.sqrt(np.mean(st[aktiv] ** 2)) + 1e-9)

    # Beat unter jeder Zeile (Zeitleiste) weich absenken; in den Pausen kommt er voll zurück.
    # Der Beat soll wie im Nachrichten-Stil tragen: Tiefen fast voll, Mitten/Höhen etwas leiser (Konsonanten).
    zeile = np.zeros(n)
    for z in tl["zeilen"].values():
        zeile[int(max(0.0, z["start"] - 0.06) * SR):int(min(n / SR, z["ende"] + 0.12) * SR)] = 1.0
    duck = mittel(zeile, 0.12)
    musik = beat[:n] if len(beat) >= n else np.pad(beat, ((0, n - len(beat)), (0, 0)))
    baender = []
    rest = musik
    for grenze in (250, 1500, 5000):
        teil = np.stack([filt(rest[:, c], "lowpass", grenze) for c in range(2)], 1)
        baender.append(teil)
        rest = rest - teil
    baender.append(rest)
    druck = silben_druck(st)
    druck_k = silben_druck(filt(st, "bandpass", [1500, 6000]), unten=-58.0, spanne=16.0)   # Konsonanten
    stufen = [db(DUCK_TIEF) ** duck * db(DUCK_TIEF_SILBE) ** druck, db(DUCK_MITTE) ** druck, db(DUCK_PRAES) ** np.maximum(druck, druck_k),
              db(DUCK_HOCH) ** np.maximum(druck, druck_k)]
    musik = db(BEAT_DB) * sum(b * g[:, None] * (db(BEAT_OBEN) if k else 1.0)
                              for k, (b, g) in enumerate(zip(baender, stufen)))

    if os.environ.get("STEMS"):
        for name, x in (("stem_stimme", st), ("stem_musik", musik.mean(1))):
            sf.write(os.path.join(HERE, "build", f"{name}.wav"), x.astype(np.float32), SR)
    trocken = st
    mit = np.stack([trocken, trocken], 1) + musik
    ohne = np.stack([trocken, trocken], 1)
    for name, x in (("mix", mit), ("mix_ohne_beat", ohne)):
        x = x / max(1.0, np.max(np.abs(x)) / db(-1))
        sf.write(os.path.join(HERE, "build", f"{name}.wav"), x.astype(np.float32), SR)
    print(f"Ton: {n / SR:.1f} s; Stimme RMS {20 * np.log10(np.sqrt(np.mean(st[aktiv] ** 2))):.1f} dB, "
          f"Beat RMS {20 * np.log10(np.sqrt(np.mean(musik ** 2)) + 1e-9):.1f} dB")


if __name__ == "__main__":
    main()
