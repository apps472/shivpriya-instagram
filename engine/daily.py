"""Runs on GitHub Actions every night: renders the next days of the 1-year plan into _media/ (pushed to the 'media' branch)
and adds their posts to posts/queue.json. Env AHEAD = days ahead to build (default 2)."""
import os, sys, json, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build, cal
IST = datetime.timezone(datetime.timedelta(hours=5, minutes=30))
today = datetime.datetime.now(IST).date(); ahead = int(os.environ.get("AHEAD") or 2)
end = cal.END
days = [today + datetime.timedelta(days=k) for k in range(-1, ahead + 1)]
days = [d for d in days if cal.START <= d <= end]
print("Building:", [d.isoformat() for d in days])
q = json.load(open("posts/queue.json")); have = {p["id"] for p in q}; added = 0
import v2
UF = "posts/used.json"
try: used = json.load(open(UF))
except Exception: used = {}
if days: used = {k: v for k, v in used.items() if v < days[0].isoformat()}   # the window is re-rendered, forget its old picks
v2.USE = used
errors = 0
for d in days:
    v2.CUR = d.isoformat()
    try: its = build.build("_media", d)
    except Exception as e:                      # one bad day must never stop the others
        import traceback; traceback.print_exc(); errors += 1
        open("posts/build_errors.txt", "a").write(f"{d}: {traceback.format_exc()[-1500:]}\n"); continue
    # media is re-rendered for the whole window, so refresh unposted items of that day (slide counts can change)
    pre = f"y{d.isoformat()}-"
    q = [p for p in q if not (p["id"].startswith(pre) and not p.get("posted"))]; have = {p["id"] for p in q}
    for it in its:
        if it["id"] not in have: q.append(it); have.add(it["id"]); added += 1
if os.environ.get("POST_TODAY") == "1":   # manual run: make today's remaining posts due right now
    nowt = datetime.datetime.now(IST).strftime("%Y-%m-%d %H:%M"); pre = f"y{today.isoformat()}-"
    for p in q:
        if p["id"].startswith(pre) and not p.get("posted"): p["at"] = nowt
json.dump(q, open("posts/queue.json", "w"), indent=2, ensure_ascii=False)
json.dump(v2.USE, open(UF, "w"), indent=0, sort_keys=True)
print(f"Added {added} queue items; window has {len(days)} days")
open(os.environ.get("GITHUB_OUTPUT", "/dev/null"), "a").write(f"built={len(days)}\n")
