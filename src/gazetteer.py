"""Landmark geocoding from GeoNames (FREEZE.txt section 3). Blind to wreck positions."""
import re, csv, math, pathlib, functools, unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[1]
REGION = (47.0, 62.0, -12.0, 10.0)
COUNTRIES = ["GB", "IE", "FR", "NL", "BE", "NO", "DK", "DE", "IM", "JE", "GG"]
PRIORITY = [{"CAPE", "PT", "PROM", "HDLD", "PTS"}, {"LTHSE"}, {"ISL", "ISLS", "ISLET", "RK", "RKS"},
            {"BNK", "BNKS", "SHOL", "SHOLS", "SAND", "RF", "BAR"}]
SUFFIXES = ["", " point", " head", " island", " rock", " rocks", " lighthouse", " bank", " sand", " shoal", " shoals"]
ABBR = [(r"\bl\.?\s?v\.?$", ""), (r"\blightvessel$", ""), (r"\blight ?ship$", ""), (r"\blh$", ""), (r"\blt$", ""),
        (r"\blighthouse$", ""), (r"\bc\b\.?", "cape"), (r"\bpt\b\.?", "point"), (r"\bhd\b\.?", "head"),
        (r"\bis\b\.?", "island"), (r"\bi\b\.?", "island"), (r"\bsaint\b", "st"), (r"\bste?\b\.?", "st"),
        (r"^the\s+", ""), (r"\bn\b", "north"), (r"\bs\b", "south"), (r"\be\b", "east"), (r"\bw\b", "west")]


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"['’`]", "", s)
    s = re.sub(r"[^a-z0-9 .]", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


def norm_landmark(s):
    s = norm(s)
    for pat, rep in ABBR:
        s = re.sub(pat, rep, s).strip()
    s = s.replace(".", " ")
    return re.sub(r"\s+", " ", s).strip()


def key(s):
    s = norm(s).replace(".", " ")
    s = re.sub(r"\bsaint\b", "st", s)
    s = re.sub(r"^the\s+", "", s)
    return re.sub(r"\s+", " ", s).strip()


@functools.lru_cache(None)
def index():
    idx = {}
    lat0, lat1, lon0, lon1 = REGION
    for c in COUNTRIES:
        with open(ROOT / "data_raw" / "geonames" / f"{c}.txt", encoding="utf-8") as f:
            for row in csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
                lat, lon = float(row[4]), float(row[5])
                if not (lat0 - 1 <= lat <= lat1 + 1 and lon0 - 1 <= lon <= lon1 + 1):
                    continue
                fclass, fcode = row[6], row[7]
                names = {row[1], row[2]} | set(x for x in row[3].split(",") if x and len(x) < 60)
                for n in names:
                    k = key(n)
                    if k:
                        idx.setdefault(k, []).append((lat, lon, fclass, fcode, row[1]))
    return idx


@functools.lru_cache(None)
def nospace():
    out = {}
    for k in index():
        out.setdefault(k.replace(" ", ""), []).append(k)
    return out


@functools.lru_cache(None)
def foreign_names():
    """Names of countries and of cities >=15k population outside REGION (amendment A2)."""
    lat0, lat1, lon0, lon1 = REGION
    out, inside = set(), set()
    with open(ROOT / "data_raw" / "geonames" / "cities15000.txt", encoding="utf-8") as f:
        for row in csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE):
            lat, lon = float(row[4]), float(row[5])
            tgt = inside if (lat0 <= lat <= lat1 and lon0 <= lon <= lon1) else out
            tgt.add(key(row[1])); tgt.add(key(row[2]))
    out -= inside
    for line in open(ROOT / "data_raw" / "geonames" / "countryInfo.txt", encoding="utf-8"):
        if not line.startswith("#"):
            out.add(key(line.split("\t")[4]))
    return out


@functools.lru_cache(None)
def _topo():
    import numpy as np
    t = np.load(ROOT / "data" / "topo_region.npz")
    return t["lon"], t["lat"], t["z"]


def coastal(lat, lon, radius_km=5.0):
    """Amendment A3: a sea landmark must have sea (SRTM15+ 1-arcmin z<0) within radius_km."""
    import numpy as np
    lo, la, z = _topo()
    dlat = radius_km / 111.2
    dlon = dlat / max(0.1, math.cos(math.radians(lat)))
    jj = (la >= lat - dlat) & (la <= lat + dlat)
    ii = (lo >= lon - dlon) & (lo <= lon + dlon)
    return bool((z[np.ix_(jj, ii)] < 0).any())


def tier(fclass, fcode):
    for i, s in enumerate(PRIORITY):
        if fcode in s:
            return i
    if fclass == "P" or fcode in {"HBR", "PRT", "HBRX"}:
        return len(PRIORITY)
    return len(PRIORITY) + 1


def km(a, b):
    p = math.pi / 180
    dlat, dlon = (b[0] - a[0]) * p, (b[1] - a[1]) * p
    h = math.sin(dlat / 2) ** 2 + math.cos(a[0] * p) * math.cos(b[0] * p) * math.sin(dlon / 2) ** 2
    return 12742 * math.asin(math.sqrt(h))


def resolve(landmark):
    """Return (lat, lon, status, matched_name). status in OK / AMBIGUOUS / UNRESOLVED."""
    base = norm_landmark(landmark)
    is_lv = bool(re.search(r"\bl\.?\s?v\.?$|lightvessel$|light ?ship$|\blt\.?$", norm(landmark)))  # A11 adds "Lt"
    idx = index()
    lat0, lat1, lon0, lon1 = REGION
    inreg = lambda hs: [h for h in hs if lat0 <= h[0] <= lat1 and lon0 <= h[1] <= lon1
                        and (not is_lv or tier(h[2], h[3]) < len(PRIORITY))]
    # A4: the exact base name first; generic suffixes only if the base name finds nothing
    hits = inreg(idx.get(key(base), []))
    for k2 in nospace().get(key(base).replace(" ", ""), ()):  # A12: "MineHead" vs "Mine Head"
        if k2 != key(base):
            hits += inreg(idx.get(k2, []))
    if not hits:
        for suf in SUFFIXES[1:]:
            hits += idx.get(key(base + suf), [])
        hits = inreg(hits)
    if key(base) in foreign_names() and not any(tier(h[2], h[3]) < len(PRIORITY) for h in hits):
        return None, None, "FOREIGN", ""
    if not hits:
        return None, None, "UNRESOLVED", ""
    hits = [h for h in hits if coastal(h[0], h[1]) and tier(h[2], h[3]) <= len(PRIORITY)]  # A3, A6
    if not hits:
        return None, None, "INLAND", ""
    best = min(tier(h[2], h[3]) for h in hits)
    top = [h for h in hits if tier(h[2], h[3]) == best]
    if max(km(a, b) for a in top for b in top) > 10:
        return None, None, "AMBIGUOUS", "; ".join(sorted({t[4] for t in top}))[:120]
    lat = sum(t[0] for t in top) / len(top)
    lon = sum(t[1] for t in top) / len(top)
    # A10: every accepted coastal homonym (any tier) must lie within 15 km of the chosen point
    if any(km((lat, lon), (h[0], h[1])) > 15 for h in hits):
        return None, None, "AMBIGUOUS", "cross-tier: " + "; ".join(sorted({t[4] + "[" + t[3] + "]" for t in hits}))[:120]
    return lat, lon, "OK", top[0][4] + f" [{top[0][3]}]"


if __name__ == "__main__":
    import collections
    R = list(csv.DictReader(open(ROOT / "data" / "hmso_losses.csv")))
    lms = collections.Counter(r["landmark"] for r in R if r["landmark"])
    out, st = [], collections.Counter()
    for lm, n in lms.items():
        lat, lon, s, m = resolve(lm)
        st[s] += n
        out.append(dict(landmark=lm, n=n, lat=lat, lon=lon, status=s, matched=m))
    out.sort(key=lambda r: -r["n"])
    with open(ROOT / "data" / "landmarks.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
    print(st)
