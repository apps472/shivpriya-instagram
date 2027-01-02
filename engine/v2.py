"""v2 visual system: photo-first slides, infographics and real-video reels. Brand: navy/blue/sky/white, Poppins, logo top-left."""
import os, re, math, hashlib, json, subprocess, random
from PIL import Image, ImageDraw, ImageFilter
import brand
F, NAVY, BLUE, SKY, WHITE, GREY, MIST = brand.F, brand.NAVY, brand.BLUE, brand.SKY, brand.WHITE, brand.GREY, brand.MIST
ROOT = brand.ROOT
LIB = os.path.join(ROOT, "assets", "lib")
CLIPS = os.path.join(ROOT, "assets", "clips")
INK = (10, 22, 50)

def _files(d):
    return sorted(f for f in os.listdir(d)) if os.path.isdir(d) else []
PHOTOS, VIDEOS = {}, {}
for f in _files(LIB):
    if f.endswith(".jpg"): PHOTOS.setdefault(f.split("__")[0], []).append(os.path.join(LIB, f))
for f in _files(CLIPS):
    if f.endswith(".mp4") and os.path.getsize(os.path.join(CLIPS, f)) > 20000: VIDEOS.setdefault(f.split("__")[0], []).append(os.path.join(CLIPS, f))

def h(*a): return int(hashlib.md5("|".join(map(str, a)).encode()).hexdigest()[:8], 16)

USE, CUR = {}, "2000-01-01"   # name -> last date used (least-recently-used rotation, so photos and clips don't repeat)
def pick(tags, key, n=1, pool=PHOTOS):
    c = []
    for t in tags:
        for p in pool.get(t, []):
            if p not in c: c.append(p)
    if len(c) < n:
        for t in (("yarn", "fabric", "weaving", "spinning") if pool is PHOTOS else ("loom", "spinning", "factory")):
            for p in pool.get(t, []):
                if p not in c: c.append(p)
    if not c: return [None] * n
    c.sort(key=lambda p: (USE.get(os.path.basename(p), "0000"), h(key, p)))
    out = c[:n]
    while len(out) < n: out.append(c[len(out) % len(c)])
    for p in out: USE[os.path.basename(p)] = CUR
    return out

# ---------- primitives ----------
BLUE_GRADE = 0.42   # 0 = original colours, 1 = pure navy-to-sky duotone; keeps the whole feed in the blue theme
def blue(p):
    from PIL import ImageOps
    g = ImageOps.grayscale(p); duo = ImageOps.colorize(g, black=(8, 20, 52), mid=(43, 93, 184), white=(228, 238, 252))
    return Image.blend(p, duo, BLUE_GRADE)
def _cover(im, photo, box, dark=0.0):
    x0, y0, x1, y1 = box; bw, bh = x1 - x0, y1 - y0
    p = Image.open(photo).convert("RGB"); s = max(bw / p.width, bh / p.height)
    p = p.resize((int(p.width * s) + 1, int(p.height * s) + 1), Image.LANCZOS)
    p = p.crop(((p.width - bw) // 2, (p.height - bh) // 2, (p.width - bw) // 2 + bw, (p.height - bh) // 2 + bh))
    p = blue(p)
    if dark: p = Image.blend(p, Image.new("RGB", p.size, NAVY), dark)
    im.paste(p, (x0, y0))

def _grad(im, box, a0, a1, color=NAVY):
    x0, y0, x1, y1 = box; bh = y1 - y0
    g = Image.new("L", (1, bh))
    for y in range(bh): g.putpixel((0, y), int(255 * (a0 + (a1 - a0) * (y / max(1, bh - 1)) ** 1.4)))
    im.paste(Image.new("RGB", (x1 - x0, bh), color), (x0, y0), g.resize((x1 - x0, bh)))

def _logo(im, y=60, x=70):
    lg = brand._logo(78); im.paste(lg, (x, y), lg)

def _page(d, W, page):
    if page: d.text((W - 70, 100), page, font=F("Medium", 26), fill=WHITE, anchor="rm")

def _foot(d, W, H, light=False):
    d.text((70, H - 62), "shivpriyatexchem.com", font=F("Medium", 24), fill=MIST if not light else GREY, anchor="lm")
    d.text((W - 70, H - 62), f"WhatsApp {brand.WA}", font=F("Medium", 24), fill=MIST if not light else GREY, anchor="rm")

def _chip(d, x, y, text, size=24, fill=SKY, fg=NAVY):
    f = F("Bold", size); w = d.textlength(text.upper(), font=f)
    d.rounded_rectangle([x, y, x + w + 36, y + size + 22], radius=(size + 22) // 2, fill=fill)
    d.text((x + 18, y + (size + 22) // 2), text.upper(), font=f, fill=fg, anchor="lm")
    return y + size + 22

def _title(d, x, y, title, size, maxw, center=False):
    return brand._title(d, x, y, title, F("Bold", size), maxw, center)

def _text(d, x, y, text, size, maxw, fill=MIST, gap=1.35, font="Regular", center=False):
    f = F(font, size)
    for ln in brand._wrap(d, text, f, maxw):
        d.text((x, y), ln, font=f, fill=fill, anchor="ma" if center else "la"); y += int(size * gap)
    return y

def tsize(t, big=78, mid=66, small=56):
    n = len(t.replace("|", "").replace("=", ""))
    return big if n < 22 else mid if n < 34 else small

# ---------- square slides 1080x1080 ----------
W = H = 1080
def cover(path, photo, kicker, title, sub="", page=None):
    im = Image.new("RGB", (W, H), NAVY)
    if photo: _cover(im, photo, (0, 0, W, H)); _grad(im, (0, 0, W, 300), 0.75, 0.0); _grad(im, (0, 380, W, H), 0.0, 0.96)
    d = ImageDraw.Draw(im); _logo(im); _page(d, W, page)
    y = 610 - (40 if len(title) > 30 else 0)
    y = _chip(d, 70, y, kicker, 22) + 26
    y = _title(d, 70, y, title, tsize(title, 80, 68, 58), W - 140) + 10
    if sub: _text(d, 70, y, sub, 32, W - 160, fill=WHITE)
    _foot(d, W, H); im.save(path, quality=90)

def split(path, photo, kicker, title, points=(), page=None, num=None):
    im = Image.new("RGB", (W, H), NAVY)
    ph = 560 if sum(len(p) for p in points) < 90 else 470
    if photo: _cover(im, photo, (0, 0, W, ph)); _grad(im, (0, 0, W, 190), 0.7, 0.0); _grad(im, (0, ph - 170, W, ph), 0.0, 1.0)
    d = ImageDraw.Draw(im); _logo(im); _page(d, W, page)
    y = ph
    if num: d.text((70, y - 20), num, font=F("Bold", 120), fill=SKY, anchor="ls")
    y = _chip(d, 70, y, kicker, 20) + 24
    y = _title(d, 70, y, title, tsize(title, 60, 54, 46), W - 140) + 18
    d.rectangle([70, y, 170, y + 6], fill=SKY); y += 36
    big = sum(len(p) for p in points) < 90; pf = F("Regular", 38 if big else 33); lh = 52 if big else 45
    for p in points:
        d.ellipse([72, y + 16, 88, y + 32], fill=SKY)
        for ln in brand._wrap(d, p, pf, W - 200): d.text((110, y), ln, font=pf, fill=WHITE); y += lh
        y += 10
    _foot(d, W, H); im.save(path, quality=90)

def textslide(path, kicker, title, points=(), page=None, photo=None):
    """Light slide (white) for variety - navy text, thumbnail photo circle."""
    im = Image.new("RGB", (W, H), (244, 247, 252)); d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 150], fill=NAVY); _logo(im, 36); _page(d, W, page)
    if photo:
        t = Image.new("RGB", (300, 300)); _cover(t, photo, (0, 0, 300, 300))
        m = Image.new("L", (300, 300), 0); ImageDraw.Draw(m).ellipse([0, 0, 299, 299], fill=255); im.paste(t, (W - 370, 200), m)
        d.ellipse([W - 374, 196, W - 66, 504], outline=SKY, width=6)
    y = 210; f = F("Bold", 22); d.text((70, y), kicker.upper(), font=f, fill=BLUE); y += 50
    for i, part in enumerate(title.split("|")):
        txt = part.strip(); txt = txt[1:] if txt.startswith("=") else txt.upper()
        for ln in brand._wrap(d, txt, F("Bold", 58), W - 140 - (340 if photo else 0)):
            d.text((70, y), ln, font=F("Bold", 58), fill=BLUE if i else NAVY); y += 66
    y = max(y + 30, 540 if photo else y + 30); pf = F("Regular", 34)
    for i, p in enumerate(points):
        d.rounded_rectangle([70, y, W - 70, y + 92], radius=18, fill=WHITE, outline=(214, 224, 240), width=2)
        d.text((110, y + 46), f"{i + 1:02d}", font=F("Bold", 34), fill=BLUE, anchor="lm")
        ln = brand._wrap(d, p, F("Medium", 30), W - 300)[:2]
        d.text((190, y + 46 - (17 if len(ln) > 1 else 0)), ln[0], font=F("Medium", 30), fill=NAVY, anchor="lm")
        if len(ln) > 1: d.text((190, y + 63), ln[1], font=F("Medium", 30), fill=NAVY, anchor="lm")
        y += 108
    d.line([(70, H - 100), (W - 70, H - 100)], fill=(214, 224, 240), width=2); _foot(d, W, H, light=True); im.save(path, quality=90)

def stats(path, kicker, title, items, page=None, photo=None):
    im = Image.new("RGB", (W, H), NAVY)
    if photo: _cover(im, photo, (0, 0, W, H), dark=0.82)
    d = ImageDraw.Draw(im); _logo(im); _page(d, W, page)
    y = _chip(d, 70, 210, kicker, 20) + 24; y = _title(d, 70, y, title, 56, W - 140) + 40
    n = len(items); cols = 2; cw = (W - 140 - 30) // 2; ch = 190
    for i, (num, lab) in enumerate(items[:4]):
        x = 70 + (i % cols) * (cw + 30); yy = y + (i // cols) * (ch + 26)
        d.rounded_rectangle([x, yy, x + cw, yy + ch], radius=22, fill=(255, 255, 255) if False else (28, 50, 98), outline=(60, 95, 160), width=2)
        d.rectangle([x + 30, yy + 30, x + 90, yy + 36], fill=SKY)
        d.text((x + 30, yy + 52), num, font=F("Bold", 64 if len(num) < 8 else 48), fill=WHITE)
        _text(d, x + 30, yy + 130, lab, 24, cw - 60, fill=MIST)
    _foot(d, W, H); im.save(path, quality=90)

def flow(path, kicker, title, steps, page=None, photo=None):
    im = Image.new("RGB", (W, H), NAVY)
    if photo: _cover(im, photo, (0, 0, W, H), dark=0.86)
    d = ImageDraw.Draw(im); _logo(im); _page(d, W, page)
    y = _chip(d, 70, 200, kicker, 20) + 22; y = _title(d, 70, y, title, 54, W - 140) + 36
    n = len(steps); gap = min(120, (H - 140 - y) // max(1, n))
    for i, s in enumerate(steps):
        cy = y + i * gap + 34
        d.ellipse([70, cy - 34, 138, cy + 34], fill=SKY); d.text((104, cy), f"{i + 1}", font=F("Bold", 32), fill=NAVY, anchor="mm")
        if i < n - 1: d.line([(104, cy + 36), (104, cy + gap - 36)], fill=SKY, width=4)
        head, _, det = s.partition(": ")
        head = re.sub(r"^\d+\s+", "", head)
        d.text((170, cy - (18 if det else 0)), head, font=F("Bold", 34), fill=WHITE, anchor="lm")
        if det: d.text((170, cy + 22), brand._wrap(d, det, F("Regular", 27), W - 260)[0], font=F("Regular", 27), fill=MIST, anchor="lm")
    _foot(d, W, H); im.save(path, quality=90)

def _nums(c):
    v = [int(x) for x in re.findall(r"(\d+)", c.split("/")[-1] if "Nm" in c else c)]
    return v
def scale(path, kicker, title, c, page=None, photo=None):
    """Count range bar on a log scale: Ne (spun) or Denier (filament)."""
    im = Image.new("RGB", (W, H), NAVY)
    if photo: _cover(im, photo, (0, 0, W, 430)); _grad(im, (0, 0, W, 180), 0.7, 0); _grad(im, (0, 260, W, 430), 0, 1)
    d = ImageDraw.Draw(im); _logo(im); _page(d, W, page)
    y = _chip(d, 70, 440, kicker, 20) + 22; y = _title(d, 70, y, title, 56, W - 140) + 30
    den = "D" in c and "Ne" not in c; nm = "Nm" in c
    part = c.split(" / ")[0]
    nums = [int(x) for x in re.findall(r"(?:\d/)?(\d+)", part) if int(x) > 1] or [20, 40]
    lo, hi = min(nums[:2]), max(nums[:2]) if len(nums) > 1 else nums[0] * 2
    a, b = (20, 3000) if den else ((2, 160) if not nm else (10, 80))
    X = lambda t: 90 + (W - 180) * (math.log(max(a, min(b, t))) - math.log(a)) / (math.log(b) - math.log(a))
    by = y + 80
    d.rounded_rectangle([90, by, W - 90, by + 26], radius=13, fill=(40, 64, 112))
    d.rounded_rectangle([X(lo), by - 6, max(X(hi), X(lo) + 30), by + 32], radius=19, fill=SKY)
    ticks = [20, 75, 150, 300, 600, 1000, 3000] if den else ([2, 6, 10, 20, 30, 40, 60, 80, 120] if not nm else [10, 20, 30, 40, 60, 80])
    for t in ticks:
        d.line([(X(t), by + 40), (X(t), by + 56)], fill=GREY, width=3)
        d.text((X(t), by + 80), f"{t}{'D' if den else ('' if nm else 's')}", font=F("Medium", 24), fill=MIST, anchor="mm")
    u = "Denier: weight of 9,000 m - higher = thicker" if den else ("Nm: metric count - higher = finer" if nm else "Ne count: higher = finer yarn")
    d.text((90, by + 140), u, font=F("Medium", 30), fill=WHITE)
    d.text((90, by + 190), f"We supply: {c}", font=F("Bold", 34), fill=SKY)
    _foot(d, W, H); im.save(path, quality=90)

def compare(path, kicker, title, A, B, rows, page=None):
    """rows: list of (label, a, b)"""
    im = Image.new("RGB", (W, H), NAVY); d = ImageDraw.Draw(im); _logo(im); _page(d, W, page)
    y = _chip(d, 70, 200, kicker, 20) + 22; y = _title(d, 70, y, title, 52, W - 140) + 30
    cw = (W - 140 - 20) // 2
    for i, (nm, col) in enumerate(((A, SKY), (B, WHITE))):
        x = 70 + i * (cw + 20)
        d.rounded_rectangle([x, y, x + cw, y + 70], radius=16, fill=col)
        d.text((x + cw // 2, y + 35), brand._wrap(d, nm.split(" (")[0], F("Bold", 28), cw - 30)[0], font=F("Bold", 28), fill=NAVY, anchor="mm")
    y += 90
    for lab, a, b in rows:
        d.text((70, y), lab.upper(), font=F("Bold", 20), fill=GREY); y += 32
        for i, t in enumerate((a, b)):
            x = 70 + i * (cw + 20); d.rounded_rectangle([x, y, x + cw, y + 78], radius=14, fill=(28, 50, 98))
            ln = brand._wrap(d, t, F("Medium", 26), cw - 36)[:2]
            for k, l in enumerate(ln): d.text((x + 18, y + 39 + (k - (len(ln) - 1) / 2) * 30), l, font=F("Medium", 26), fill=WHITE, anchor="lm")
        y += 96
    _foot(d, W, H); im.save(path, quality=90)

def checklist(path, kicker, title, items, page=None, photo=None):
    im = Image.new("RGB", (W, H), NAVY)
    if photo: _cover(im, photo, (0, 0, W, H), dark=0.84)
    d = ImageDraw.Draw(im); _logo(im); _page(d, W, page)
    y = _chip(d, 70, 200, kicker, 20) + 22; y = _title(d, 70, y, title, 54, W - 140) + 36
    for it in items:
        d.rounded_rectangle([70, y, 118, y + 48], radius=10, fill=SKY)
        d.line([(82, y + 25), (92, y + 36), (108, y + 14)], fill=NAVY, width=6)
        _text(d, 140, y + 4, it, 32, W - 230, fill=WHITE, font="Medium"); y += 78
    _foot(d, W, H); im.save(path, quality=90)

def quote(path, photo, q, sub="", page=None):
    im = Image.new("RGB", (W, H), NAVY)
    if photo: _cover(im, photo, (0, 0, W, H), dark=0.55); _grad(im, (0, 0, W, 260), 0.6, 0)
    d = ImageDraw.Draw(im); _logo(im); _page(d, W, page)
    d.text((W // 2, 330), "\u201c", font=F("Bold", 200), fill=SKY, anchor="mm")
    y = _title(d, W // 2, 420, q, tsize(q, 76, 64, 54), W - 180, center=True) + 20
    if sub: _text(d, W // 2, y, sub, 30, W - 200, fill=WHITE, center=True)
    _foot(d, W, H); im.save(path, quality=90)

def cta(path, photo=None, page=None):
    im = Image.new("RGB", (W, H), NAVY)
    if photo: _cover(im, photo, (0, 0, W, H), dark=0.8)
    d = ImageDraw.Draw(im); _page(d, W, page)
    lg = brand._logo(120); im.paste(lg, ((W - lg.width) // 2, 200), lg)
    d.text((W // 2, 420), "YARN MADE FOR YOU.", font=F("Bold", 62), fill=WHITE, anchor="mm")
    d.text((W // 2, 490), "Need a rate? Indicative rate within 24 hours.", font=F("Regular", 32), fill=MIST, anchor="mm")
    d.rounded_rectangle([140, 570, W - 140, 680], radius=55, fill=WHITE)
    d.text((W // 2, 625), f"WhatsApp  {brand.WA}", font=F("Bold", 44), fill=NAVY, anchor="mm")
    d.text((W // 2, 760), "www.shivpriyatexchem.com", font=F("Medium", 32), fill=SKY, anchor="mm")
    d.text((W // 2, 815), "Mumbai · Bhiwandi · Surat · Ichalkaranji", font=F("Regular", 28), fill=MIST, anchor="mm")
    d.text((W // 2, 930), "Follow for one textile lesson a day", font=F("Medium", 28), fill=GREY, anchor="mm")
    im.save(path, quality=90)

# ---------- stories 1080x1920 ----------
SW, SH = 1080, 1920
def story(path, photo, kicker, title, lines=(), cta_text=f"WhatsApp  {brand.WA}"):
    im = Image.new("RGB", (SW, SH), NAVY)
    if photo: _cover(im, photo, (0, 0, SW, SH)); _grad(im, (0, 0, SW, 420), 0.7, 0); _grad(im, (0, 700, SW, SH), 0, 0.97)
    d = ImageDraw.Draw(im); _logo(im, 220)
    y = 1040 - (60 if len(title) > 28 else 0)
    y = _chip(d, 80, y, kicker, 28) + 34
    y = _title(d, 80, y, title, tsize(title, 92, 78, 66), SW - 160) + 24
    for l in lines: y = _text(d, 80, y, l, 40, SW - 160, fill=WHITE) + 8
    if cta_text:
        d.rounded_rectangle([80, SH - 330, SW - 80, SH - 214], radius=58, fill=WHITE)
        d.text((SW // 2, SH - 272), cta_text, font=F("Bold", 42), fill=NAVY, anchor="mm")
    d.text((SW // 2, SH - 140), "shivpriyatexchem.com", font=F("Regular", 30), fill=MIST, anchor="mm")
    im.save(path, quality=90)

# ---------- reels ----------
def _overlay(path, kicker, title, lines=(), pos="bottom"):
    """Transparent 720x1280 overlay with text on a soft navy band."""
    w, hh = 720, 1280; im = Image.new("RGBA", (w, hh), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    band = Image.new("L", (1, 600))
    for y in range(600): band.putpixel((0, y), int(235 * (y / 599) ** 1.2))
    im.paste(Image.new("RGBA", (w, 600), NAVY + (255,)), (0, hh - 600), band.resize((w, 600)))
    top = Image.new("L", (1, 220))
    for y in range(220): top.putpixel((0, y), int(170 * (1 - y / 219)))
    im.paste(Image.new("RGBA", (w, 220), NAVY + (255,)), (0, 0), top.resize((w, 220)))
    lg = brand._logo(56); im.paste(lg, (48, 150), lg)
    y = hh - 470
    if kicker:
        f = F("Bold", 18); tw = d.textlength(kicker.upper(), font=f)
        d.rounded_rectangle([48, y, 48 + tw + 28, y + 38], radius=19, fill=SKY); d.text((62, y + 19), kicker.upper(), font=f, fill=NAVY, anchor="lm"); y += 56
    y = brand._title(d, 48, y, title, F("Bold", 54 if len(title) < 26 else 44), w - 96) + 10
    for l in lines:
        for ln in brand._wrap(d, l, F("Medium", 28), w - 96): d.text((48, y), ln, font=F("Medium", 28), fill=WHITE); y += 38
    im.save(path)

def _endcard(path):
    w, hh = 720, 1280; im = Image.new("RGB", (w, hh), NAVY); d = ImageDraw.Draw(im)
    lg = brand._logo(90); im.paste(lg, ((w - lg.width) // 2, 420), lg)
    d.text((w // 2, 600), "YARN MADE FOR YOU.", font=F("Bold", 44), fill=WHITE, anchor="mm")
    d.rounded_rectangle([60, 660, w - 60, 740], radius=40, fill=WHITE)
    d.text((w // 2, 700), f"WhatsApp  {brand.WA}", font=F("Bold", 32), fill=NAVY, anchor="mm")
    d.text((w // 2, 800), "www.shivpriyatexchem.com", font=F("Regular", 26), fill=MIST, anchor="mm")
    d.text((w // 2, 845), "Mumbai · Bhiwandi · Surat · Ichalkaranji", font=F("Regular", 22), fill=MIST, anchor="mm")
    im.save(path, quality=92)

GRADE = "hue=s=0.6,colorbalance=rs=-0.10:gs=-0.02:bs=0.14:rm=-0.08:bm=0.10:rh=-0.04:bh=0.06"
def reel(out, name, beats, clip_tags, photo_tags, key):
    """beats: list of (kicker, title, lines) - 4 beats of ~6.4 s over real video clips (photos as fallback) + 3.4 s end card."""
    clips = pick(clip_tags, key, n=len(beats), pool=VIDEOS) if clip_tags else [None] * len(beats)
    photos = pick(photo_tags, key + "p", n=len(beats))
    inp, flt, n = [], [], len(beats); dur = 6.4
    for i, (k, t, ls) in enumerate(beats):
        ov = os.path.join(out, f"_{name}o{i}.png"); _overlay(ov, k, t, ls)
        src = clips[i]
        if src:
            inp += ["-stream_loop", "-1", "-t", str(dur), "-i", src]
            flt.append(f"[{2*i}:v]scale=720:1280:force_original_aspect_ratio=increase,crop=720:1280,setsar=1,fps=30,trim=0:{dur},setpts=PTS-STARTPTS,{GRADE}[b{i}]")
        else:
            ph = photos[i]
            if not ph:
                ph = os.path.join(out, f"_{name}bg{i}.jpg"); Image.new("RGB", (720, 1280), NAVY).save(ph)
            inp += ["-loop", "1", "-t", str(dur), "-i", ph]
            flt.append(f"[{2*i}:v]scale=792:1408:force_original_aspect_ratio=increase,crop=792:1408,zoompan=z='min(zoom+0.0008,1.08)':d={int(dur*30)}:s=720x1280:fps=30,setsar=1,{GRADE}[b{i}]")
        inp += ["-loop", "1", "-t", str(dur), "-i", ov]
        fd = ",fade=t=in:st=0:d=0.35" if i else ""   # first frame must not be black: Instagram uses it as the grid cover
        flt.append(f"[b{i}][{2*i+1}:v]overlay=0:0:format=auto,format=yuv420p{fd}[v{i}]")
    ec = os.path.join(out, f"_{name}end.jpg"); _endcard(ec)
    inp += ["-loop", "1", "-t", "3.4", "-i", ec]; flt.append(f"[{2*n}:v]fps=30,format=yuv420p,setsar=1,fade=t=in:st=0:d=0.35[v{n}]")
    flt.append("".join(f"[v{i}]" for i in range(n + 1)) + f"concat=n={n+1}:v=1:a=0[vout]")
    total = dur * n + 3.4
    mp4 = os.path.join(out, f"{name}.mp4")
    rc = subprocess.run(["ffmpeg", "-nostdin", "-y", "-loglevel", "error"] + inp + ["-f", "lavfi", "-t", str(total), "-i", "anullsrc=r=44100:cl=stereo",
                    "-filter_complex", ";".join(flt), "-map", "[vout]", "-map", f"{2*n+1}:a", "-t", str(total), "-c:v", "libx264", "-preset", "fast",
                    "-crf", "27", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "64k", "-movflags", "+faststart", mp4]).returncode
    if rc and clip_tags:   # a bad clip must never cost the reel: retry on photos only
        for f in os.listdir(out):
            if f.startswith(f"_{name}"): os.remove(os.path.join(out, f))
        return reel(out, name, beats, [], photo_tags, key)
    if rc: raise RuntimeError(f"reel {name} failed")
    for f in os.listdir(out):
        if f.startswith(f"_{name}"): os.remove(os.path.join(out, f))
    return os.path.basename(mp4)
