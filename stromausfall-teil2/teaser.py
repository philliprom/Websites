"""Vorspann (Flash-Forward): der gruseligste Moment der Fassung (weiße Augen + tiefe Stimme) als erste ~2 s, danach das
ganze Video. Grund: in Teil 1 sprangen die meisten Zuschauer bei 0:01 ab – das erste Bild muss sofort packen.

  python3 teaser.py <timeline.json der Fassung> <video.mp4>   (ersetzt video.mp4, Original nach build/*_ohne_vorspann.mp4)
"""
import json
import os
import shutil
import subprocess
import sys

tl, video = sys.argv[1], sys.argv[2]
L = {l["id"]: l for l in json.load(open(tl))["lines"]}
zid = "xa4" if "xa4" in L else "xb4"
a, b = L[zid]["start"] - 0.15, L[zid]["end"] + 0.25
d = b - a
roh = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build", os.path.basename(video).replace(".mp4", "_ohne_vorspann.mp4"))
shutil.copy(video, roh)
fc = (f"[0:v]trim={a:.3f}:{b:.3f},setpts=PTS-STARTPTS[v0];"
      f"[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st={d - 0.12:.3f}:d=0.12[a0];"
      "[0:v]setpts=PTS-STARTPTS[v1];[0:a]asetpts=PTS-STARTPTS[a1];[v0][a0][v1][a1]concat=n=2:v=1:a=1[v][a]")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", roh, "-filter_complex", fc, "-map", "[v]", "-map", "[a]", "-c:v", "libx264",
                "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "44100",
                "-movflags", "+faststart", video], check=True)
print(f"Vorspann {zid}: {a:.2f}–{b:.2f} s ({d:.2f} s) vor das Video gesetzt -> {video}")
