"""Parse the HMSO 1919 British merchant losses (naval-history.net transcription) into facts only.
FREEZE.txt section 2. Output: data/hmso_losses.csv (name, grt, date, range_nm, bearing_deg, landmark, cause, lives_lost)."""
import re, html, csv, pathlib, datetime as dt

ROOT = pathlib.Path(__file__).resolve().parents[1]
PAGES = ["WW1LossesBrMS1914-16", "WW1LossesBrMS1917", "WW1LossesBrMS1918"]
MONTHS = {m: i for i, m in enumerate(["January", "February", "March", "April", "May", "June", "July", "August",
                                      "September", "October", "November", "December"], 1)}
FRAC = {"½": .5, "¼": .25, "¾": .75}
# 32-point compass
PTS = ["N", "N by E", "NNE", "NE by N", "NE", "NE by E", "ENE", "E by N", "E", "E by S", "ESE", "SE by E", "SE", "SE by S",
       "SSE", "S by E", "S", "S by W", "SSW", "SW by S", "SW", "SW by W", "WSW", "W by S", "W", "W by N", "WNW", "NW by W",
       "NW", "NW by N", "NNW", "N by W"]
PT_DEG = {p: i * 11.25 for i, p in enumerate(PTS)}
CARD = {"N": 0, "E": 90, "S": 180, "W": 270}


WORD = {"North": "N", "South": "S", "East": "E", "West": "W"}


def bearing_to_deg(b):
    b = re.sub(r"\s+", " ", b.strip())
    b = WORD.get(b, b)
    m = re.fullmatch(r"(\d{1,3})\s*(?:deg|°)", b)
    if m:
        return float(m.group(1))
    # optional quarter-point suffix: "E ¾ N", "S by E ½ E"
    m = re.fullmatch(r"(.+?)(?: (\d)?([½¼¾]) ([NSEW]))?", b)
    base, whole, frac, toward = m.group(1), m.group(2), m.group(3), m.group(4)
    if base not in PT_DEG:
        return None
    d = PT_DEG[base]
    if frac:
        q = (int(whole) if whole else 0) + FRAC[frac]
        target = CARD[toward]
        diff = ((target - d + 180) % 360) - 180
        if diff == 0:
            return None
        d = d + q * 11.25 * (1 if diff > 0 else -1)
    return d % 360


BEAR_RE = r"(?:North|South|East|West|\d{1,3}\s*deg|(?:[NSEW]{1,3}(?: by [NSEW])?)(?: \d?[½¼¾] [NSEW])?)"
PLACE_RE = re.compile(r"^(\d+(?:\s*[½¼¾])?|[½¼¾])\s*miles?\s+(" + BEAR_RE + r")\s+(?:from|of|off)\s+(.+)$")


def parse_range(s):
    s = s.replace(" ", "")
    v = 0.0
    m = re.match(r"(\d+)?([½¼¾])?", s)
    if m.group(1):
        v += float(m.group(1))
    if m.group(2):
        v += FRAC[m.group(2)]
    return v


ENTRY_RE = re.compile(r"^(?P<name>[A-Z][A-Z0-9 .'&\-()]+?),\s*(?P<rest>.*)$")


def entries():
    for p in PAGES:
        t = open(ROOT / "data_raw" / "nh" / f"{p}.htm", encoding="latin-1").read()
        for para in re.findall(r"<p[^>]*>(.*?)</p>", t, flags=re.S):
            s = html.unescape(re.sub(r"<[^>]+>", " ", para))
            s = re.sub(r"\s+", " ", s).strip()
            if re.search(r"\d+\s*grt", s) and re.search(r"\b(19\d\d)\b", s):
                yield p, s


def parse(s):
    m = ENTRY_RE.match(s)
    if not m:
        return None
    name = m.group("name").strip()
    rest = m.group("rest")
    g = re.search(r"([\d,]+)\s*grt", rest)
    grt = int(g.group(1).replace(",", "")) if g else None
    d = re.search(r"(\d{1,2})\s+(" + "|".join(MONTHS) + r")\s+(19\d\d)", rest)
    if not d:
        return None
    date = dt.date(int(d.group(3)), MONTHS[d.group(2)], int(d.group(1)))
    after = rest[d.end():].lstrip(" ,")
    parts = [x.strip() for x in after.split(",")]
    place = parts[0] if parts else ""
    cause = ", ".join(parts[1:])
    lives = re.search(r"(\d+) lives? lost", cause)
    rec = dict(name=name, grt=grt, date=date.isoformat(), place=place, cause=cause,
               lives_lost=int(lives.group(1)) if lives else 0, range_nm="", bearing_deg="", bearing_text="", landmark="")
    pm = PLACE_RE.match(place)
    if pm:
        r = parse_range(pm.group(1))
        b = bearing_to_deg(pm.group(2))
        if b is not None and 0.5 <= r <= 150:
            rec.update(range_nm=r, bearing_deg=b, bearing_text=pm.group(2), landmark=pm.group(3).strip())
    return rec


def main():
    out = []
    for page, s in entries():
        r = parse(s)
        if r:
            r["page"] = page
            out.append(r)
    (ROOT / "data").mkdir(exist_ok=True)
    with open(ROOT / "data" / "hmso_losses.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
        w.writeheader(); w.writerows(out)
    rb = [r for r in out if r["range_nm"] != ""]
    print(f"entries {len(out)}  with range+bearing {len(rb)}")


if __name__ == "__main__":
    main()
