import os
import json, re, subprocess, sys
import numpy as np
H = os.environ["WERKZEUG"] + "/hoerproben"; A = json.load(open(H + "/auswahl.json", encoding="utf8"))["stimmen"]; t = 0
v = H + "/hoerproben_erzaehler.mp4"; y = np.frombuffer(subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-i", v, "-ac", "1", "-ar", "48000", "-f", "f32le", "-"], capture_output=True).stdout, np.float32)
for a in A:
    d = a["dauer"] + 1.1; r = subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-ss", f"{t:.3f}", "-t", f"{d:.3f}", "-i", v, "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; r = r[r.rindex("Summary"):]
    s = y[int(t * 48000):int((t + .5) * 48000)]; print(a["nr"], a["name"], f"ab {int(t // 60)}:{t % 60:04.1f}  {re.search(r'I:\s+(-?[\d.]+)', r)[1]} LUFS  Spitze {re.search(r'Peak:\s+(-?[\d.]+)', r)[1]} dBTP  Stille davor {20 * np.log10(np.abs(s).max() + 1e-9):.0f} dB", flush=True); t += d
