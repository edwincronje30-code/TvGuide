"""Downloads Sky UK listings and saves them as guide.json (unofficial Sky source)."""
import gzip, json, re, time, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone

BASE = "https://awk.epgsky.com/hawk/linear"
REGION = "4101/1"  # London HD
# Add countries here, e.g. ["ZA", "NZ", "AU"]. Sky UK is always included.
COUNTRIES = ["ZA", "US"]
# For big countries, keep only channels whose names contain these words.
KEEP = {"US": ["ABC", "CBS", "NBC", "FOX", "PBS", "CNN", "ESPN", "HBO", "TNT", "TBS",
               "Discovery", "History", "National Geographic", "Disney", "Nickelodeon",
               "Cartoon Network", "Comedy Central", "AMC", "MTV", "Hallmark"]}

def xmltv(code):
    """Channels for one country from epg.pw."""
    url = f"https://epg.pw/xmltv/epg_{code}.xml.gz"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        raw = r.read()
    if raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    root = ET.fromstring(raw)
    found = {c.get("id"): {"n": c.findtext("display-name", ""), "c": "", "k": code, "p": []}
             for c in root.findall("channel")}
    now = time.time()
    when = lambda t: int(datetime.strptime(t, "%Y%m%d%H%M%S %z").timestamp())
    for e in root.findall("programme"):
        ch = found.get(e.get("channel"))
        if not ch or not e.get("stop"):
            continue
        start, stop = when(e.get("start")), when(e.get("stop"))
        if stop > now - 21600 and start < now + 691200:
            ch["p"].append([start, stop - start, e.findtext("title", ""), e.findtext("desc", "")[:100] if start < now + 172800 else ""])
    for ch in found.values():
        ch["p"].sort()
    words = KEEP.get(code)
    rx = re.compile(r"\b(" + "|".join(map(re.escape, words)) + r")\b", re.I) if words else None
    return [c for c in found.values() if c["p"] and (not rx or rx.search(c["n"]))][:400]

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
for offset in range(-1, 8):
    day = (today + timedelta(days=offset)).strftime("%Y%m%d")
    for i in range(0, len(ids), 10):
        data = get(f"{BASE}/schedule/{day}/{','.join(ids[i:i+10])}")
        for block in data.get("schedule", []):
            ch = channels.get(str(block.get("sid")))
            if not ch:
                continue
            for e in block.get("events", []):
                if "st" in e and "d" in e:
                    ch["p"][e["st"]] = [e["st"], e["d"], e.get("t", ""), e.get("sy", "")[:100] if e["st"] < time.time() + 172800 else ""]
        time.sleep(0.3)

out = [{"n": c["n"], "c": c["c"], "k": "GB", "p": [c["p"][k] for k in sorted(c["p"])]}
       for c in channels.values() if c["p"]]
if not out:
    raise SystemExit("No listings received; keeping the old guide.")
out.sort(key=lambda c: int(c["c"]) if c["c"].isdigit() else 9999)
for code in COUNTRIES:
    try:
        extra = xmltv(code)
        out += sorted(extra, key=lambda c: c["n"])
        print(code, len(extra), "channels")
    except Exception as err:
        print("Skipped", code, err)
with open("guide.json", "w") as f:
    json.dump({"updated": int(time.time()), "channels": out}, f, separators=(",", ":"))
print(len(out), "channels saved")
