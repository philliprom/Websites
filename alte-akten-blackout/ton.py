"""Ton für ALTE AKTEN: Fall 05 läuft ohne Beat, nur mit der Stimme. Die Bearbeitung der Stimme ist dieselbe wie in Fall 03.

  vx/bin/python ton.py     -> build/mix_ohne_beat.wav (nur Stimme); liegt build/beat.wav vor, zusätzlich build/mix.wav (mit Beat)
Keine Geräusche.
"""
import json
import os
import sys

import numpy as np
import soundfile as sf
from scipy.ndimage import uniform_filter1d
from scipy.signal import butter, firwin2, oaconvolve, sosfilt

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
ABSTAND = float(os.environ.get("ABSTAND", -10.0))       # Beat unter der Stimme, im Mittel während des Sprechens (Handyband ab 300 Hz)
DECKEL = float(os.environ.get("DECKEL", 1.5))           # lauter als dieser Mittelwert + DECKEL dB wird der Beat nirgends, auch nicht in Pausen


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


def farbe_gleich(st, tl):
    """Klangfarbe einzelner Zeilen an den Rest des Textes angleichen: sanfter Klangregler (linearphasig, höchstens ±5 dB),
    umgeschaltet in den Pausen. Die Kurven stehen in stimme/farbe.json, gemessen von stimme/werkzeug/stimmfarbe.py --angleichen."""
    p = os.path.join(HERE, "stimme", "farbe.json")
    if not os.path.exists(p) or os.environ.get("OHNE_FARBE"):
        return st
    F, Z, aus = json.load(open(p)), list(tl["zeilen"].items()), st.copy()
    f = np.geomspace(20, SR / 2, 200)
    for i, kurve in F["zeilen"].items():
        g = np.interp(np.log(f), np.log(F["mitte"]), np.clip(kurve, -5, 5))
        h = firwin2(2047, np.r_[0, f[:-1], SR / 2] / (SR / 2), db(np.r_[g[0], g]))
        k = [q for q, _ in Z].index(i)
        a = 0.0 if k == 0 else (Z[k - 1][1]["ende"] + Z[k][1]["start"]) / 2
        b = len(st) / SR if k == len(Z) - 1 else (Z[k][1]["ende"] + Z[k + 1][1]["start"]) / 2
        m = np.zeros(len(st))
        m[int(a * SR):int(b * SR)] = 1
        aus += mittel(m, .05) * (oaconvolve(st, h, "same") - st)
    print("Klangfarbe angeglichen:", " ".join(f"{i} ({min(k):+.1f} bis {max(k):+.1f} dB)" for i, k in F["zeilen"].items()))
    return aus


def zeilen_gleich(st, tl, grenze=6.0):
    """Jede Zeile auf dieselbe Lautheit im Handyband (ab 300 Hz, nur die lauten Silben): Aufnahmen aus verschiedenen
    Durchgängen liegen sonst bis 5 dB auseinander, und bei den leisen wirkt der Beat zu laut. Umgeschaltet wird in den Pausen."""
    h, wert = filt(st, "highpass", 300, 4), []
    Z = list(tl["zeilen"].values())
    for z in Z:
        e = mittel(h[int(z["start"] * SR):int(z["ende"] * SR)] ** 2, .10)[::SR // 100]
        wert.append(10 * np.log10(np.mean(e[e > e.max() * db(-25) ** 2])))
    ziel = np.median(wert)
    g = np.zeros(len(st))
    for k, (z, w) in enumerate(zip(Z, wert)):
        a = 0 if k == 0 else int((Z[k - 1]["ende"] + z["start"]) / 2 * SR)
        g[a:] = np.clip(ziel - w, -grenze, grenze)
    print("Zeilen angeglichen (dB):", " ".join(f"{i}{ziel - w:+.1f}" for i, w in zip(tl["zeilen"], wert)))
    return st * db(mittel(g, .06))


def deckeln(baender, st, rede):
    """Beat auf ABSTAND unter die Stimme setzen und laute Stellen begrenzen (Fenster ein Schlag: der Groove bleibt, nur
    ganze Stellen, die herausstechen, werden leiser). Bässe und der Rest getrennt, damit ein Bassschlag nicht alles drückt."""
    eng = lambda x: 10 * np.log10(np.mean(x) + 1e-12)
    laut = rede & (huellkurve(st, .10) > db(-40))
    stimme = eng(filt(st, "highpass", 300, 4)[laut] ** 2)
    oben = sum(baender[1:])
    g = db(stimme + ABSTAND - eng(filt(oben.mean(1), "highpass", 300, 4)[laut] ** 2))
    aus = []
    for x in (baender[0] * g, oben * g):
        e = np.sqrt(uniform_filter1d((x ** 2).mean(1), int(.38 * SR), mode="nearest") + 1e-12)
        grenze = np.sqrt(np.mean((x[laut] ** 2).mean(1))) * db(DECKEL)
        aus.append(x * uniform_filter1d(np.minimum(1.0, grenze / e), int(.12 * SR), mode="nearest")[:, None])
    print(f"Beat um {20 * np.log10(g):+.1f} dB auf {ABSTAND:.0f} dB unter die Stimme gesetzt")
    return sum(aus)


def main():
    tl = P.timeline()
    stimme, sr = sf.read(os.path.join(HERE, "build", "stimme.wav"), dtype="float32")
    b_ = os.path.join(HERE, "build", "beat.wav")
    beat, sr2 = sf.read(b_, dtype="float32") if os.path.exists(b_) else (np.zeros((len(stimme), 2), np.float32), SR)
    assert sr == SR and sr2 == SR
    n = max(len(stimme), len(beat))
    st = np.zeros(n)
    st[:len(stimme)] = stimme
    st = filt(st, "highpass", 70)
    st = farbe_gleich(st, tl)
    # etwas Präsenz (1,2–4,5 kHz), laute Zischlaute bis −7 dB: Stimme setzt sich gegen den Beat durch, ohne zu zischen
    st = st + (db(PRAESENZ) - 1) * filt(st, "bandpass", [1200, 4500])
    st = entzischen(st)
    st = zeilen_gleich(st, tl)
    # nur träger Pegelausgleich: Die Absätze sind am Stück gesprochen und schon gleich laut (zeit.py)
    env = huellkurve(st, AGC_FENSTER)
    ziel = db(-20)
    g = np.clip(ziel / (env + 1e-4), db(-AGC_GRENZE), db(AGC_GRENZE))
    g = mittel(g, AGC_GLATT)
    aktiv = env > db(-45)
    st = st * np.where(aktiv, g, 1.0)
    st *= db(-20) / (np.sqrt(np.mean(st[aktiv] ** 2)) + 1e-9)

    if not os.path.exists(b_):
        x = np.stack([st, st], 1)
        sf.write(os.path.join(HERE, "build", "mix_ohne_beat.wav"), (x / max(1.0, np.max(np.abs(x)) / db(-1))).astype(np.float32), SR)
        print(f"Ton: {n / SR:.1f} s, nur Stimme, RMS {20 * np.log10(np.sqrt(np.mean(st[aktiv] ** 2))):.1f} dB")
        return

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
    musik = deckeln([db(BEAT_DB) * b * g[:, None] * (db(BEAT_OBEN) if k else 1.0) for k, (b, g) in enumerate(zip(baender, stufen))], st, zeile > .5)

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
