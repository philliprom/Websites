"""Mischung für sound.py: Hintergrund, Schreie und Akzente unter die Stimmen legen.

Wirklichkeit (ab dem Weiß), wie bisher: Bezug ist der Pegel der lauten Silben (±0,25 s gehalten), der Hintergrund bleibt
mind. 13,5 dB darunter (höchstens 20 dB Absenkung), Schreie 22 dB unter den Wörtern.

Vision (bis zum Weiß): Dort lag mit 22 dB Abstand, Haltezeit und Wortpausen-Schwelle die ganze Kulisse bei etwa −40 dB.
Zwischen den Rufen blieb fast Stille (Ruf – Stille – Ruf, „abgehackt“), und der Draht-Knall ging unter. Jetzt:
  * Abgesenkt wird je Zeile (Beginn bis Ende laut Zeitleiste), nicht je Wort: unter einer Zeile kein Pumpen,
    zwischen zwei Zeilen kommt die Kulisse schnell zurück.
  * Der volle Abstand gilt nur über VIS_BASS Hz (Sprachband). Rumpeln und Bässe bleiben fast stehen, die Kulisse läuft durch.
  * Akzente (Riss-Knall, Aufschlag) liegen auf eigener Spur: unter Silben kurz abgesenkt, in Pausen voll.

Werte testen ohne Neuberechnung: VORMISCH=<datei.npz> sound.py speichert die Spuren vor dem Mischen;
MISCH='{"vis_abst": 18}' überschreibt Werte aus P (auch beim normalen Lauf).
"""
import json
import math
import os

import numpy as np
from scipy.ndimage import maximum_filter1d
from scipy.signal import butter, sosfiltfilt

P = dict(
    abst=13.5, maxduck=20.0, halt=0.5, aktiv=-45.0, att=0.02, rel=0.3,   # Wirklichkeit (unverändert)
    schrei_abst=22.0,
    vis_abst=20.0, vis_maxduck=26.0, vis_rel=0.12,      # Vision: Sprachband unter einer Zeile, schnell zurück danach
    vis_bass=300.0, vis_bass_anteil=0.3,                # darunter nur 30 % der Absenkung (Rumpeln läuft durch)
    vis_schrei_abst=18.0, vis_schrei_rel=0.09,
    akz_db=0.0, akz_abst=6.0, akz_maxduck=24.0, akz_halt=0.06, akz_schwelle=-50.0, akz_att=0.004, akz_rel=0.05,
)


def pegel_db(x, sr, win):
    k = int(win * sr)
    p = np.convolve((x ** 2).mean(1) if x.ndim > 1 else x ** 2, np.ones(k) / k, mode="same")
    return 10 * np.log10(p + 1e-10)


def glaetten(need, sr, att, rel, block=64):
    """Ziel-Absenkung in dB (je Sample) -> Verlauf mit Anstiegs-/Abklingzeit (blockweise; att/rel Zahl oder Feld)."""
    m = len(need)
    att = np.broadcast_to(np.asarray(att, float), (m,))
    rel = np.broadcast_to(np.asarray(rel, float), (m,))
    g = np.zeros(m)
    cur = 0.0
    for i in range(0, m, block):
        tgt = need[i]
        cur = tgt + (cur - tgt) * math.exp(-block / ((att[i] if tgt < cur else rel[i]) * sr))
        g[i:i + block] = cur
    return g


def vorlauf(need, sr, s):
    k = int(s * sr)
    return -maximum_filter1d(-need, size=k, origin=-(k // 2))


def mischen(bed, mus, fx, schrei, akz, voice, sr, weiss, zeilen, stems=False, **kw):
    """zeilen: [(start, ende), …] der Zeilen in der Vision. Gibt die abgesenkten Spuren zurück (ohne Stimme)."""
    p = dict(P, **json.loads(os.environ.get("MISCH") or "{}"), **kw)
    n = len(voice)
    tt = np.arange(n) / sr
    vis = tt < weiss
    in_zeile = np.zeros(n, bool)
    for a, b in zeilen:
        in_zeile |= (tt >= a) & (tt < b - 0.04)
    back = bed + mus + fx
    v_db = pegel_db(voice, sr, 0.1)
    b_db = pegel_db(back, sr, 0.1)
    v_ref = maximum_filter1d(v_db, size=int(p["halt"] * sr))
    need = np.where(v_ref > p["aktiv"], np.minimum(0.0, (v_ref - p["abst"]) - b_db), 0.0)
    need = np.maximum(need, -p["maxduck"])
    need_v = np.where(in_zeile, np.minimum(0.0, (v_ref - p["vis_abst"]) - b_db), 0.0)
    need = np.where(vis, np.maximum(need_v, -p["vis_maxduck"]), need)
    g = glaetten(vorlauf(need, sr, 0.03), sr, p["att"], np.where(vis, p["vis_rel"], p["rel"]))
    gain = 10 ** (g / 20)
    gain_bass = np.where(vis, 10 ** (g * p["vis_bass_anteil"] / 20), gain)
    i1 = min(n, int((weiss + 0.3) * sr))
    sos = butter(4, p["vis_bass"], btype="lowpass", fs=sr, output="sos")

    def absenken(x):
        y = x * gain[:, None]
        bass = sosfiltfilt(sos, x[:i1], axis=0)      # Vision: Bässe weniger absenken (Summe bleibt außerhalb gleich)
        y[:i1] += bass * (gain_bass[:i1] - gain[:i1])[:, None]
        return y

    vd = pegel_db(voice.mean(1), sr, 0.03)
    vd_ref = maximum_filter1d(vd, size=int(p["halt"] * sr))
    s_db = pegel_db(schrei.mean(1), sr, 0.03)
    need_s = np.where(vd_ref > p["aktiv"], np.minimum(0.0, (vd_ref - p["schrei_abst"]) - s_db), 0.0)
    need_sv = np.where(in_zeile, np.minimum(0.0, (vd_ref - p["vis_schrei_abst"]) - s_db), 0.0)
    need_s = np.where(vis, need_sv, need_s)
    gs = glaetten(need_s, sr, 0.008, np.where(vis, p["vis_schrei_rel"], 0.09))
    # Akzente: Bezug ist der Augenblickspegel innerhalb einer Zeile, nur nach vorn gehalten (schützt Silbenanfänge wie
    # das F von „Finn“, gibt nach dem Wortende sofort frei); Pausen und Lücken zwischen den Zeilen bleiben frei
    k = max(1, int(p["akz_halt"] * sr))
    va = maximum_filter1d(vd, size=k, origin=-(k // 2))
    a_db = pegel_db(akz.mean(1), sr, 0.03)
    need_a = np.where(in_zeile & (va > p["akz_schwelle"]), np.minimum(0.0, (va - p["akz_abst"]) - a_db), 0.0)
    need_a = np.maximum(need_a, -p["akz_maxduck"])
    ga = glaetten(vorlauf(need_a, sr, 0.01), sr, p["akz_att"], p["akz_rel"], block=32) + p["akz_db"]
    out = dict(back=absenken(back), schrei=schrei * (10 ** (gs / 20))[:, None], akz=akz * (10 ** (ga / 20))[:, None])
    if stems:
        out.update(bed=absenken(bed), mus=absenken(mus), fx=absenken(fx) + out["akz"])
    return out


def endmix(m, voice):
    """Hintergrund weich begrenzen, Stimme dazu, Spitze höchstens 0,98. -> (mix, stimme wie im mix)"""
    mix = m["back"] + m["schrei"] + m["akz"]
    mix = np.tanh(mix * 1.1) / 1.1 + voice * 0.95
    s = 0.98 / max(np.abs(mix).max(), 0.98)
    return mix * s, voice * 0.95 * s
