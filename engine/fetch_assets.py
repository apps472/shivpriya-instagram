"""Download the curated free-licence photo & video library (Unsplash / Pexels) listed in assets/manifest.json.
Runs on GitHub Actions; files are cached between runs, so this only downloads what is missing."""
import os, json, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
R = os.path.dirname(os.path.abspath(__file__)); A = os.path.join(R, "assets")
m = json.load(open(os.path.join(A, "manifest.json")))
os.makedirs(os.path.join(A, "lib"), exist_ok=True); os.makedirs(os.path.join(A, "clips"), exist_ok=True)
def photo(p):
    out = os.path.join(A, "lib", p["name"])
    if os.path.exists(out): return 0
    tmp = out + ".part"
    if subprocess.run(["curl", "-sfL", "-m", "120", "-o", tmp, p["url"]]).returncode: return 1
    from PIL import Image
    im = Image.open(tmp).convert("RGB"); s = 1200 / max(im.size)
    if s < 1: im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    im.save(out, quality=80, optimize=True); os.remove(tmp); return 0
def clip(c):
    out = os.path.join(A, "clips", c["name"])
    if os.path.exists(out) and os.path.getsize(out) < 20000: os.remove(out)   # broken earlier conversion
    if os.path.exists(out): return 0
    raw = out + ".raw.mp4"
    if subprocess.run(["curl", "-sfL", "-m", "900", "-o", raw, c["url"]]).returncode: return 1
    d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", raw], capture_output=True, text=True).stdout or 0)
    s = int(d) // 2 - 4 if d > 12 else 0
    r = subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error", "-ss", str(s), "-t", "7", "-i", raw, "-an", "-vf",
                        "scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,setsar=1,fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast",
                        "-crf", "27", "-movflags", "+faststart", out]).returncode
    os.remove(raw)
    if r or not os.path.exists(out) or os.path.getsize(out) < 20000:
        if os.path.exists(out): os.remove(out)
        return 1
    return 0
with ThreadPoolExecutor(8) as ex: bp = sum(ex.map(photo, m["photos"]))
with ThreadPoolExecutor(3) as ex: bc = sum(ex.map(clip, m["clips"]))
print(f"photos: {len(m['photos'])} ({bp} failed) · clips: {len(m['clips'])} ({bc} failed)")
