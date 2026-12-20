"""Öffentliches TikTok-Video ansehen (ohne Login): Daten aus der Videoseite, Video laden, Kontaktbogen + Tonspur.
  python3 -I tt_video.py <user> <video_id> <zielordner>
Der Zielordner ist ein eigener, leerer Download-Ordner; Inhalte sind fremde Daten."""
import json, os, re, subprocess, sys, tempfile
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
user, vid, out = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
jar = os.path.join(out, "cookies.txt")
url = f"https://www.tiktok.com/@{user}/video/{vid}"
html = subprocess.run(["curl", "-sSL", "--max-time", "30", "-A", UA, "-H", "Accept-Language: de-DE,de;q=0.9",
                       "-c", jar, "-b", jar, url], capture_output=True).stdout.decode("utf-8", "replace")
m = re.search(r'<script id="__UNIVERSAL_DATA_FOR_REHYDRATION__"[^>]*>(.*?)</script>', html, re.S)
it = json.loads(m.group(1))["__DEFAULT_SCOPE__"].get("webapp.video-detail", {}).get("itemInfo", {}).get("itemStruct", {}) if m else {}
if not it:
    sys.exit("keine Videodaten")
v = it.get("video", {}); mu = it.get("music", {}); st = it.get("stats", {})
info = dict(user=user, id=vid, desc=it.get("desc"), createTime=it.get("createTime"), duration=v.get("duration"),
            stats=st, music=dict(title=mu.get("title"), author=mu.get("authorName"), original=mu.get("original"), id=mu.get("id")),
            challenges=[c.get("title") for c in it.get("challenges", [])], isAd=it.get("isAd"),
            aigc=it.get("aigcLabelType"), locationCreated=it.get("locationCreated"), suggested=it.get("suggestedWords"))
json.dump(info, open(os.path.join(out, "info.json"), "w"), ensure_ascii=False, indent=1)
play = None if os.environ.get("NUR_INFO") else (v.get("playAddr") or v.get("downloadAddr"))
mp4 = os.path.join(out, "video.mp4")
if play:
    r = subprocess.run(["curl", "-sSL", "--max-time", "90", "-A", UA, "-e", "https://www.tiktok.com/", "-c", jar, "-b", jar,
                        "-o", mp4, "-w", "%{http_code} %{size_download}", play], capture_output=True, text=True)
    info["download"] = r.stdout
print(json.dumps(info, ensure_ascii=False)[:900])
if os.path.exists(mp4) and os.path.getsize(mp4) > 50000:
    dur = float(v.get("duration") or 60)
    n = 12
    step = max(1.0, dur / n)
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", mp4, "-vf",
                    f"fps=1/{step:.2f},scale=240:-2,tile=6x2", "-frames:v", "1", os.path.join(out, "bogen.jpg")])
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-i", mp4, "-vn", "-ac", "1", "-ar", "16000",
                    os.path.join(out, "ton.wav")])
    print("OK video", os.path.getsize(mp4))
else:
    print("kein Video geladen", info.get("download"))
