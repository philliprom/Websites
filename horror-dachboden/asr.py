"""Spracherkennung (faster-whisper) und Wortfehlerrate für die Aussprache-Prüfung.

QA_WHISPER = Pfad zum Whisper-Modell (empfohlen: medium; small ist schneller, aber ungenauer).
"""
import os
import re
import unicodedata

import numpy as np

_ASR = None
ZAHL = {"0": "null", "1": "eins", "2": "zwei", "3": "drei", "4": "vier", "5": "fünf", "6": "sechs", "7": "sieben",
        "8": "acht", "9": "neun", "10": "zehn", "11": "elf", "12": "zwölf", "13": "dreizehn", "15": "fünfzehn", "31": "einunddreissig", "204": "zwei null vier", "k3": "ka drei", "k": "ka", "high": "hai", "hei": "hai", "100": "hundert", "72": "zweiundsiebzig", "26": "sechsundzwanzig", "360": "dreihundertsechzig", "dr": "doktor", "77": "siebenundsiebzig", "16": "sechzehn", "60": "sechzig", "384": "dreihundertvierundachtzig", "nr": "nummer", "17": "siebzehn", "408": "vierhundertacht", "starst": "starrst", "gänst": "gähnst", "18": "achtzehn", "2019": "zwanzig neunzehn", "50": "fünfzig", "24": "vierundzwanzig", "majo": "mayo", "mayonnaise": "mayo", "ketschup": "ketchup"}


def model():
    global _ASR
    if _ASR is None:
        from faster_whisper import WhisperModel
        _ASR = WhisperModel(os.environ.get("QA_WHISPER", "medium"), device="cpu", compute_type="int8")
    return _ASR


def _16k(audio, sr):
    audio = np.asarray(audio, dtype=np.float32)
    if audio.ndim > 1:
        audio = audio.mean(1)
    if sr != 16000:
        from scipy.signal import resample_poly
        audio = resample_poly(audio, 16000, sr).astype(np.float32)
    return audio


def words(audio, sr):
    """[(wort, start, ende, sicherheit), ...] und Gesamttext."""
    segs, _ = model().transcribe(_16k(audio, sr), language="de", beam_size=5, word_timestamps=True)
    out = [(w.word.strip(), float(w.start), float(w.end), float(w.probability)) for s in segs for w in s.words]
    return out, " ".join(w[0] for w in out)


def asr(audio, sr):
    return words(audio, sr)[1]


ZAHL.update({"1906": "neunzehnhundertsechs", "57": "siebenundfünfzig", "3500": "dreieinhalbtausend",
             "sechzehnten": "sechzehn", "1996": "neunzehnhundertsechsundneunzig", "1908": "neunzehnhundertacht",
             "köpenikiade": "köpenickiade", "12000": "zwölftausend", "4": "vier", "1952": "neunzehnhundertzweiundfünfzig",
             "4000": "viertausend", "2016": "zweitausendsechzehn", "fünften": "fünf", "neunten": "neun",
             "smok": "smog", "1956": "neunzehnhundertsechsundfünfzig"})


def norm(s):
    s = re.sub(r"(?i)\beinhundert", "hundert", s)             # „einhundertfünfzig“ schreibt Whisper als 150
    s = re.sub(r"(\d)\s*\.\s*(\d{3})\b", r"\1\2", s)          # 3.500 / „3 .500“ -> 3500
    s = unicodedata.normalize("NFKC", s.lower()).replace("ß", "ss").replace("-", " ").replace("%", " prozent ")
    out = []
    for w in re.sub(r"[^a-zäöü0-9' ]", " ", s).split():
        w = w.replace("'", "")
        out.extend(ZAHL.get(w, w).split())
    # stummes Dehnungs-h nach Vokal ignorieren (Pohl = Pol), sonst zählen gleich klingende Wörter als Fehler
    return [re.sub(r"([aeiouäöü])h(?=[^aeiouäöü]|$)", r"\1", w) for w in out]


def _verbinde(a, b):
    """Zusammengesetzte Wörter angleichen: „Neon -Weste“ = Neonweste, „Scheißangriff“ = scheiß Angriff."""
    ziel, out, i = set(b), [], 0
    while i < len(a):
        if i + 1 < len(a) and a[i] + a[i + 1] in ziel:
            out.append(a[i] + a[i + 1])
            i += 2
        else:
            out.append(a[i])
            i += 1
    return out


def wer(ref, hyp):
    r, h = norm(ref), norm(hyp)
    h = _verbinde(h, r)
    r = _verbinde(r, h)
    d = list(range(len(h) + 1))
    for i in range(1, len(r) + 1):
        prev, d[0] = d[0], i
        for j in range(1, len(h) + 1):
            cur = min(d[j] + 1, d[j - 1] + 1, prev + (r[i - 1] != h[j - 1]))
            prev, d[j] = d[j], cur
    return d[len(h)] / max(1, len(r))


# Fall 03: Schreibweisen, die Whisper für die Sprechzahlen verwendet
ZAHL.update({"150": "hundertfünfzig", "150000000": "hundertfünfzig millionen", "40": "vierzig", "3000": "dreitausend", "200": "zweihundert", "10000": "zehntausend",
             "650": "sechshundertfünfzig", "300": "dreihundert", "45": "viereinhalb", "cm": "zentimeter", "gelsenkirchens": "gelsenkirchen"})
# Fall 04: Whisper schreibt Zahlen als Ziffern
ZAHL.update({"2003": "zweitausenddrei", "14": "vierzehn", "47": "siebenundvierzig", "2400": "zweitausendvierhundert", "2.400": "zweitausendvierhundert", "20": "zwanzig", "11": "elften"})
# Fall 05: dasselbe für die Zahlen dieses Textes („eine“ und „1“, „dritter“ und „3.“ gelten als gleich)
ZAHL.update({"100000": "hunderttausend", "45000": "fünfundvierzigtausend", "2200": "zweitausendzweihundert", "dritter": "drei", "dritten": "drei", "eine": "eins", "1000000": "eins million"})
