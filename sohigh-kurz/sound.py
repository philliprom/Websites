"""Ton einer SO-HIGH-Kurzfolge: Stimmen vorn, dazu nur wenige, leise Geräusche, die man im Bild sieht (geraeusche.py der Folge).
Keine Musik: den Sound legt TikTok darunter.

  FOLGE=<name> vx/bin/python sound.py        -> <folge>/build/mix_ohne_musik.wav, <folge>/build/voice.wav
"""
import os

import numpy as np
import soundfile as sf

import klang as K
import pfad
import geraeusche as G  # noqa: E402  (geraeusche.py der Folge: RAUM, dazu())

# ---------------------------------------------------------------- Stimmen (RAUM: Sprecher -> (Raum, Hallanteil, Pegel dB))
RAUM = {"erzaehler": ("nah", 0.035, -17.5), **G.RAUM}
for l in K.TL["lines"]:
    p = os.path.join(pfad.EP, "tts_cache", "trim", f'{l["id"]}.wav')
    if not os.path.exists(p):
        raise SystemExit("Stimme fehlt: " + l["id"])
    raum, wet, db = RAUM[l["who"]]
    w = K.raender(K.laden(p))
    K.put(K.voice, K.laut(K.hall(w, raum, wet), db), l["start"], 1.0, 0.0)
G.dazu()

# ---------------------------------------------------------------- Ausgabe
mix = K.voice + K.fx + K.amb
for nm, x in (("mix_ohne_musik", mix), ("voice", K.voice)):
    pk = np.abs(x).max()
    y = x / pk * 10 ** (-1.0 / 20) if pk > 10 ** (-1.0 / 20) else x
    sf.write(os.path.join(pfad.BUILD, f"{nm}.wav"), y.astype(np.float32), K.SR)
sprech = np.abs(K.voice).mean(1) > 1e-3
laut = np.abs(K.fx).max(1) > 1e-5
print(f"Stimme {K.rms_db(K.voice[sprech]):6.1f} dB  Geräusche {K.rms_db(K.fx[laut]) if laut.any() else -99:6.1f} dB  Dauer {K.D:.2f} s")
