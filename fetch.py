"""Downloads Sky UK listings and saves them as guide.json (unofficial Sky source)."""
import json, time, urllib.request
from datetime import datetime, timedelta, timezone

BASE = "https://awk.epgsky.com/hawk/linear"
REGION = "4101/1"  # London HD

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception:
            if attempt == 2:
                raise
            time.sleep(5)

channels = {}
for s in get(f"{BASE}/services/{REGION}")["services"]:
    channels[s["sid"]] = {"n": s["t"], "c": str(s.get("c", "")), "p": {}}

ids = list(channels)
today = datetime.now(timezone.utc)
for offset in (-1, 0, 1, 2):
    day = (today + timedelta(days=offset)).strftime("%Y%m%d")
    for i in range(0, len(ids), 10):
        data = get(f"{BASE}/schedule/{day}/{','.join(ids[i:i+10])}")
        for block in data.get("schedule", []):
            ch = channels.get(str(block.get("sid")))
            if not ch:
                continue
            for e in block.get("events", []):
                if "st" in e and "d" in e:
                    ch["p"][e["st"]] = [e["st"], e["d"], e.get("t", ""), e.get("sy", "")[:160]]
        time.sleep(0.3)

out = [{"n": c["n"], "c": c["c"], "p": [c["p"][k] for k in sorted(c["p"])]}
       for c in channels.values() if c["p"]]
if not out:
    raise SystemExit("No listings received; keeping the old guide.")
out.sort(key=lambda c: int(c["c"]) if c["c"].isdigit() else 9999)
with open("guide.json", "w") as f:
    json.dump({"updated": int(time.time()), "channels": out}, f, separators=(",", ":"))
print(len(out), "channels saved")
