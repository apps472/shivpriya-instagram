"""v2 decks: photo-first carousels, infographics, real-video reels."""
import os, re
import kb, v2
from build import title2, stop, half
USE_TAG = {"weav": ["weaving"], "warp": ["weaving"], "knit": ["knitting", "knitfabric"], "saree": ["saree", "market"], "suiting": ["fabric"], "shirting": ["fabric"],
  "industrial": ["factory"], "t-shirt": ["tshirt"], "home textile": ["bed", "curtains"], "towel": ["towel"], "carpet": ["carpet"], "rug": ["carpet"], "technical": ["factory", "net"],
  "glove": ["factory"], "embroidery": ["embroidery"], "apparel": ["tshirt", "garment"], "sportswear": ["sportswear", "knitfabric"], "upholstery": ["fabric"], "bed": ["bed"],
  "winter": ["knitfabric"], "sweater": ["knitfabric"], "cap": ["knitfabric"], "uniform": ["garment"], "hosiery": ["socks"], "sock": ["socks"], "innerwear": ["tshirt"],
  "narrow fabric": ["fabric"], "denim": ["denim"], "jeans": ["denim"], "casual": ["denim"], "legging": ["sportswear"], "swimwear": ["sportswear"], "net": ["net"], "mesh": ["net"],
  "athleisure": ["sportswear"]}
FAM_TAG = {"spun": ["yarn", "spinning"], "filament": ["yarn", "factory"], "dyed": ["yarn"], "fancy": ["yarn", "knitfabric"], "stretch": ["sportswear", "socks", "knitfabric"],
  "technical": ["net", "carpet", "factory"], "warm": ["knitfabric", "yarn"], "sustainable": ["cotton", "fabric", "yarn"]}
FAM_CLIP = {"spun": ["spinning", "thread"], "filament": ["thread", "spinning", "factory"], "dyed": ["thread", "factory"], "fancy": ["spinning", "thread", "knit"], "stretch": ["knit", "spinning", "factory"],
  "technical": ["factory"], "warm": ["knit", "spinning"], "sustainable": ["cotton", "spinning"]}
def ytags(name):
    v = kb.Y[name]; t = list(FAM_TAG.get(v["fam"], ["yarn"]))
    if "Cotton" in name or "Carded" in name or "Combed" in name: t = ["cotton", "yarn", "spinning"]
    if "Denim" in name or "Indigo" in name: t = ["denim", "yarn"]
    if "Linen" in name or "Flax" in name: t = ["fabric", "yarn"]
    return t
def utags(u): return USE_TAG.get(u, ["fabric"])

class Deck:
    def __init__(s, out, prefix): s.out, s.prefix, s.files = out, prefix, []
    def nxt(s):
        p = os.path.join(s.out, f"{s.prefix}-{len(s.files) + 1:02d}.jpg"); s.files.append(p); return p
    def pg(s): return f"{len(s.files):02d}"

def _why(dk, key):
    v2.stats(dk.nxt(), "Why Shivpriya", "Three Decades.|One Standard.", [("30+", "years in yarn"), ("2,500+", "customers across India"), ("50+", "mill partners"), ("22", "textile hubs served")],
             page=dk.pg(), photo=v2.pick(["factory", "spinning"], key)[0])

def yarn_deck(out, r, seed):
    dk = Deck(out, "c2"); ds = str(r["dt"]); ang = r["ang"]; A = r["wb"] if r["slot"] == "B" else r["wa"]; v = kb.Y[A]; T = title2(A)
    P = lambda tags, k, n=1: v2.pick(tags, f"{ds}-{k}", n)
    if ang.startswith("A vs B"):
        a, b = kb.Y[r["wa"]], kb.Y[r["wb"]]
        v2.cover(dk.nxt(), P(ytags(r["wa"]), "c")[0], "Which one, when", f"={r['wa']}|vs {r['wb']}.", "Same family, different jobs. Swipe to compare.", page=dk.pg())
        v2.split(dk.nxt(), P(ytags(r["wa"]), "a")[0], "Option A", title2(r["wa"]), [a["what"]], page=dk.pg())
        v2.split(dk.nxt(), P(ytags(r["wb"]), "b")[0], "Option B", title2(r["wb"]), [b["what"]], page=dk.pg())
        v2.compare(dk.nxt(), "Side by side", "Compare.|At a glance.", r["wa"], r["wb"],
                   [("Counts", a["c"], b["c"]), ("Strength", a["f"][0], b["f"][0]), ("Feel", a["f"][1], b["f"][1]), ("Best for", kb.USE_LINE[a["u"][0]].split(":")[0], kb.USE_LINE[b["u"][0]].split(":")[0])], page=dk.pg())
        v2.textslide(dk.nxt(), "Pick A when", title2(r["wa"]), [kb.USE_LINE[u].split(":")[0] for u in a["u"][:4]], page=dk.pg(), photo=P(utags(a["u"][0]), "ua")[0])
        v2.textslide(dk.nxt(), "Pick B when", title2(r["wb"]), [kb.USE_LINE[u].split(":")[0] for u in b["u"][:4]], page=dk.pg(), photo=P(utags(b["u"][0]), "ub")[0])
        v2.split(dk.nxt(), P(["weaving", "knitting"], "adv")[0], "Still not sure?", "Ask Us.|We Advise.", ["Technical support on count, blend, construction and end use", "Share your fabric and loom"], page=dk.pg())
    elif ang == "week recap":
        a, b = kb.Y[r["wa"]], kb.Y[r["wb"]]; q, ans = kb.QUIZ[r["week"] % len(kb.QUIZ)]
        v2.cover(dk.nxt(), P(ytags(r["wa"]), "c")[0], f"Week {r['week']} recap", "This Week|We Learned.", f"{r['wa']}  ·  {r['wb']}", page=dk.pg())
        for j, (nm, x) in enumerate(((r["wa"], a), (r["wb"], b))):
            v2.split(dk.nxt(), P(ytags(nm), f"r{j}")[0], "In one slide", title2(nm), [x["what"], "Counts: " + x["c"]], page=dk.pg())
        v2.quote(dk.nxt(), P(["yarn", "fabric"], "q")[0], stop(q) + "|", "Answer on the next slide", page=dk.pg())
        v2.textslide(dk.nxt(), "Answer", stop(ans) + "|", ["Save this post for later", "84 free guides: shivpriyatexchem.com/knowledge"], page=dk.pg(), photo=P(["yarn"], "qa")[0])
    else:
        v2.cover(dk.nxt(), P(ytags(A), "c")[0], {"counts & uses": "Counts & uses", "how to check quality": "Quality check", "the fabric it makes": "Yarn to fabric", "buying guide": "Buying guide"}[ang],
                 T, v["hook"], page=dk.pg())
        v2.split(dk.nxt(), P(ytags(A), "w")[0], "What is it?", T, [v["what"]], page=dk.pg())
        if ang == "counts & uses":
            v2.scale(dk.nxt(), "Counts we supply", "Counts.|" + ("Finer or coarser?" if "Ne" in v["c"] else "=" + v["c"]), v["c"], page=dk.pg(), photo=P(ytags(A), "s")[0])
            v2.textslide(dk.nxt(), "Types & variants", "Types.|Variants.", v["t"][:4], page=dk.pg(), photo=P(ytags(A), "t")[0])
            v2.checklist(dk.nxt(), "Key features", "Built To|Perform.", v["f"], page=dk.pg(), photo=P(ytags(A), "f")[0])
            for i, u in enumerate(v["u"][:2]):
                h, _, dt = kb.USE_LINE[u].partition(": ")
                v2.split(dk.nxt(), P(utags(u), f"u{i}")[0], f"Where it's used · 0{i+1}", stop(h) + "|", [dt[:1].upper() + dt[1:]] if dt else [], page=dk.pg())
            v2.quote(dk.nxt(), P(ytags(A), "fact")[0], "Did you know?|", v["fact"], page=dk.pg())
            _why(dk, ds + "w")
        elif ang == "how to check quality":
            for i, c in enumerate(kb.CHECK[v["fam"]]):
                h, dt = c.split(": ", 1)
                v2.split(dk.nxt(), P(ytags(A) + ["spinning", "factory"], f"q{i}")[0], f"Check {i+1} of 5", stop(h) + "|", [dt[:1].upper() + dt[1:]], page=dk.pg(), num=f"0{i+1}")
            v2.checklist(dk.nxt(), "Save this checklist", "Quality Is|Woven In.", [c.split(":")[0] for c in kb.CHECK[v["fam"]]], page=dk.pg(), photo=P(ytags(A), "cl")[0])
        elif ang == "the fabric it makes":
            for i, u in enumerate(v["u"][:4]):
                h, _, dt = kb.USE_LINE[u].partition(": ")
                v2.split(dk.nxt(), P(utags(u), f"u{i}")[0], f"End use {i+1:02d}", stop(h) + "|", ([dt[:1].upper() + dt[1:]] if dt else []) + [f"Why it works: {v['f'][i % 4].lower()}"], page=dk.pg())
            v2.flow(dk.nxt(), "From fibre to fabric", "How It|Gets There.", ["Fibre: from the mill's raw material", "Spinning: fibre becomes yarn", f"Yarn: {A.split(' (')[0]}", "Weaving or knitting: yarn becomes fabric", "Finishing: dyeing, printing, garmenting"], page=dk.pg(), photo=P(["weaving"], "fl")[0])
            v2.quote(dk.nxt(), P(ytags(A), "fact")[0], "Did you know?|", v["fact"], page=dk.pg())
        elif ang == "buying guide":
            v2.scale(dk.nxt(), "Counts we supply", "Pick The|Right Count.", v["c"], page=dk.pg(), photo=P(ytags(A), "s")[0])
            v2.flow(dk.nxt(), "How to order", "Order In|3 Steps.", ["Send 4 things: count, blend, shade, delivery location", "Sample cone first: run it on your machine", "Confirm: indicative rate within 24 hours"], page=dk.pg(), photo=P(["logistics", "market"], "fl")[0])
            v2.compare(dk.nxt(), "Mill-direct or stock-lot?", "Which Is|Right For You?", "Mill-direct", "Stock-lot",
                       [("Best for", "Planned, regular orders", "Quick, urgent need"), ("Quality", "Mill's own standard", "Check each lot"), ("Quantity", "Larger lots", "Smaller, ready lots")], page=dk.pg())
            v2.checklist(dk.nxt(), "Before you run it", "Check Before|You Run.", [c.split(":")[0] for c in kb.CHECK[v["fam"]]], page=dk.pg(), photo=P(ytags(A), "cl")[0])
            _why(dk, ds + "w")
    v2.cta(dk.nxt(), photo=P(["yarn", "spinning", "weaving"], "cta")[0], page=dk.pg())
    return dk.files

PCOVER = {"M": "Motivation Monday", "K": "Knowledge Tuesday", "H": "Textile cities", "A": "Buyer tips & Yarns AI", "F": "Yarn to fabric", "B": "Behind our floor", "V": "The Shivpriya story"}
CITY = {"Ichalkaranji": ["weaving", "factory"], "Surat": ["city-surat", "saree", "market"], "Bhiwandi": ["weaving", "factory"], "Bhilwara": ["fabric", "spinning"], "Tirupur": ["knitting", "tshirt"],
        "Ludhiana": ["knitfabric", "socks"], "Panipat": ["bed", "carpet", "curtains"], "Varanasi": ["city-varanasi", "saree"], "Malegaon": ["weaving"], "Ahmedabad": ["city-ahmedabad", "denim"],
        "Mumbai": ["city-mumbai", "market"], "Coimbatore": ["spinning", "cotton"], "Kolkata": ["city-kolkata", "market"], "Delhi": ["city-delhi", "market"], "22 hubs": ["logistics", "market"],
        "mill partners": ["spinning", "factory"]}
def ptags(k, key):
    if k == "H": return next((t for c, t in CITY.items() if c in key), ["market", "weaving", "logistics"])
    if k == "K":
        kl = key.lower()
        if any(w in kl for w in ("loom", "weav", "warp", "pick", "sizing", "greige", "woven")): return ["weaving", "fabric"]
        if "knit" in kl: return ["knitting", "knitfabric"]
        if any(w in kl for w in ("dye", "shade", "lustre", "lab dip")): return ["yarn", "fabric"]
        return ["yarn", "spinning"]
    if k == "F":
        m = {"Shirting": ["fabric"], "Suiting": ["fabric"], "Denim": ["denim"], "Sarees": ["saree", "market"], "Dress material": ["fabric", "market"], "Socks": ["socks"], "Towels": ["towel"],
             "Bedsheets": ["bed"], "Gloves": ["factory"], "Nets": ["net"], "Caps": ["knitfabric"], "T-shirts": ["tshirt"], "Carpets": ["carpet"], "Leggings": ["sportswear"],
             "Upholstery": ["fabric"], "Curtains": ["curtains"], "Sportswear": ["sportswear"], "Innerwear": ["tshirt", "knitfabric"], "Home furnishing": ["bed", "curtains"], "Medical textiles": ["fabric", "factory"]}
        return m.get(key, ["fabric"])
    return {"M": ["yarn", "weaving", "spinning", "fabric", "cotton"], "A": ["logistics", "market", "yarn"], "B": ["spinning", "factory", "yarn"], "V": ["factory", "yarn", "spinning"]}[k]
PCLIP = {"M": ["loom", "spinning", "thread", "fabric"], "K": ["loom", "spinning", "knit"], "H": ["factory", "loom", "logistics"], "A": ["logistics", "thread"], "F": ["fabric", "loom", "knit", "factory"], "B": ["spinning", "factory"], "V": ["factory", "spinning"]}

def pillar_deck(out, r, seed):
    dk = Deck(out, "c1"); k, key = r["pk"], r["pkey"]; ds = str(r["dt"])
    pts = {"M": kb.MOT, "K": kb.KNOW, "H": kb.HUBK, "A": kb.AIK, "F": kb.FABK, "B": kb.BTSK, "V": kb.VALK}[k][key]
    tg = ptags(k, key); P = lambda t, kk: v2.pick(t, f"{ds}-p{kk}")[0]
    person = k == "V" and "," in key
    ph0 = os.path.join(v2.ROOT, "assets", "photos", "office-team.jpg") if person else (os.path.join(v2.ROOT, "assets", "photos", "expo-booth.jpg") if "Expo" in key else P(tg, "c"))
    if k == "M":
        v2.quote(dk.nxt(), ph0, half(key), "Words from our office walls", page=dk.pg())
        v2.textslide(dk.nxt(), "What it means", "In The|Textile Trade.", [p.split(": ", 1)[-1] for p in pts], page=dk.pg(), photo=P(tg, "t"))
        v2.split(dk.nxt(), P(tg, "s"), "Apply it today", stop(pts[-1].split(": ")[-1]) + "|", ["Save it. Share it with your team."], page=dk.pg())
    else:
        ttl = f"Which Yarn For|{key}?" if k == "F" else half(key.split(" - ")[0].split(" (")[0] if len(key) < 40 else key.split(":")[0].split(" - ")[0])
        sub = key.split(" - ")[-1] if (k == "H" and " - " in key) else ("One of the 22 hubs we serve" if k == "H" else "Swipe to learn")
        v2.cover(dk.nxt(), ph0, PCOVER[k], ttl, sub, page=dk.pg())
        if k in ("A", "B") or key.startswith(("1996", "Since 1996", "Raw material")):
            v2.flow(dk.nxt(), PCOVER[k], "Step|By Step.", pts, page=dk.pg(), photo=P(tg, "f"))
            for i, p in enumerate(pts[:3]):
                h, _, dt = p.partition(": ")
                h = re.sub(r"^\d+\s+", "", h)
                v2.split(dk.nxt(), P(tg, f"s{i}"), f"Step {i+1:02d}", stop(h) + "|", [dt[:1].upper() + dt[1:]] if dt else [], page=dk.pg(), num=f"0{i+1}")
        elif "numbers" in key:
            v2.stats(dk.nxt(), "Ichalkaranji by numbers", "Manchester Of|Maharashtra.", [("60,000", "shuttle powerlooms"), ("15,000", "air-jet looms"), ("12 mn m", "fabric woven per day"), ("6s-120s", "yarn counts used")], page=dk.pg(), photo=P(tg, "st"))
        elif person or k == "V":
            v2.textslide(dk.nxt(), PCOVER[k], half(pts[0]), pts[1:], page=dk.pg(), photo=P(tg, "t") if not person else None)
            if not person:
                v2.stats(dk.nxt(), "Shivpriya in numbers", "Three Decades.|One Standard.", [("1996", "brokerage began"), ("2,500+", "customers across India"), ("27", "product lines"), ("300 t", "own output every month")], page=dk.pg(), photo=P(tg, "st"))
        else:
            for i, p in enumerate(pts[:4]):
                h, _, dt = p.partition(": ")
                if dt: v2.split(dk.nxt(), P(tg, f"s{i}"), f"{PCOVER[k]} · {i+1:02d}", stop(h) + "|", [dt[:1].upper() + dt[1:]], page=dk.pg())
                else: v2.split(dk.nxt(), P(tg, f"s{i}"), f"{PCOVER[k]} · {i+1:02d}", "=" + stop(p) if len(p) > 26 else stop(p) + "|", [], page=dk.pg())
            if k == "K": v2.checklist(dk.nxt(), "Save this", "Quick|Recap.", [p.split(":")[0] for p in pts[:5]], page=dk.pg(), photo=P(tg, "cl"))
    v2.cta(dk.nxt(), photo=P(tg, "cta"), page=dk.pg())
    return dk.files

def stories(out, r, seed):
    S = lambda nm: os.path.join(out, nm); ds = str(r["dt"]); A = r["wb"] if r["slot"] == "B" else r["wa"]; v = kb.Y[A]
    q, ans = kb.QUIZ[r["n"] % len(kb.QUIZ)]; P = lambda t, k: v2.pick(t, f"{ds}-st{k}")[0]; f = []
    v2.story(S("s1.jpg"), P(["weaving", "spinning", "yarn", "cotton"], 1), "Good morning", half(kb.MORNING[r["n"] % len(kb.MORNING)]), ["Team Shivpriya Texchem"]); f.append(("08:30", "s1.jpg"))
    v2.story(S("s2.jpg"), P(ytags(A), 2), "Yarn of the day", title2(A), [v["what"]]); f.append(("10:00", "s2.jpg"))
    v2.story(S("s3.jpg"), P(ytags(A), 3), "Counts we supply", "Counts.|=" + v["c"], [" · ".join(v["t"][:3]), "Indicative rate within 24 hours"]); f.append(("13:00", "s3.jpg"))
    v2.story(S("s4.jpg"), P(["yarn", "fabric"], 4), "Quick quiz", stop(q) + "|", ["Answer in tonight's story", "Or reply to us on WhatsApp"]); f.append(("15:30", "s4.jpg"))
    u = v["u"][0]; v2.story(S("s5.jpg"), P(utags(u), 5), "Where it's used", "From Loom|To Market.", [" · ".join(kb.USE_LINE[x].split(":")[0] for x in v["u"][:3])]); f.append(("18:00", "s5.jpg"))
    v2.story(S("s6.jpg"), P(["weaving", "yarn", "fabric"], 6), "Quiz answer", stop(ans) + "|", [kb.NIGHT[r["n"] % len(kb.NIGHT)], "Follow for one textile lesson a day"]); f.append(("21:00", "s6.jpg"))
    return f

def reels(out, r):
    ds = str(r["dt"]); A = r["wb"] if r["slot"] == "B" else r["wa"]; v = kb.Y[A]
    fc = FAM_CLIP.get(v["fam"], ["spinning"])
    b1 = [(r["ang"].split(":")[0].title() if not r["ang"].startswith("A vs") else "Which one, when", title2(A), [v["hook"]]),
          ("What is it?", title2(A), [v["what"]]),
          ("Counts we supply", "=" + v["c"] + "|", [" · ".join(v["t"][:3])]),
          ("Where it's used", "From Loom|To Market.", [" · ".join(kb.USE_LINE[u].split(":")[0] for u in v["u"][:3])])]
    r1 = v2.reel(out, "r1", b1, fc, ytags(A), ds + "r1")
    k, key = r["pk"], r["pkey"]; pts = {"M": kb.MOT, "K": kb.KNOW, "H": kb.HUBK, "A": kb.AIK, "F": kb.FABK, "B": kb.BTSK, "V": kb.VALK}[k][key]
    ttl = half(key) if k == "M" else (f"Which Yarn For|{key}?" if k == "F" else half(key.split(" - ")[0].split(" (")[0].split(":")[0]))
    b2 = [(PCOVER[k], ttl, [])] + [((p.partition(": ")[0] if ": " in p else f"{i+1:02d}"), stop(p.partition(": ")[2] or p) + "|", []) for i, p in enumerate(pts[:3])]
    r2 = v2.reel(out, "r2", b2, PCLIP[k], ptags(k, key), ds + "r2")
    return r1, r2
