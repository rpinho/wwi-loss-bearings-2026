"""Link HMSO losses to UKHO wrecks by name and date (FREEZE section 5). Writes data/ukho.csv, data/losses.csv."""
import json, csv, re, pathlib, datetime as dt, collections, sys
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from gazetteer import resolve, REGION

ROOT = pathlib.Path(__file__).resolve().parents[1]
DETECT = {"acoustic sensor", "video sensor", "diver sighting", "physical snag", "magnetic sensor", "Photo-plots", "LIDAR",
          "Satellite Imagery"}
TIER_A_YES = re.compile(r"CONFIRMED|IDENTIFIED|IDENTITY|BELL|NAME ON|BUILDER|DIVERS? (?:REPORT|CONFIRM|IDENT)|DIVED")
TIER_A_NO = re.compile(r"POSSIBLY|PROBABLY|UNCONFIRMED|NOT CONFIRMED")
PREFIX = re.compile(r"^(?:SS|HMS|HMT|SV|MV|HMD|HMY|S S|H M S)\s+")


def nname(s):
    s = re.sub(r"[^A-Z0-9 ]", " ", s.upper())
    s = re.sub(r"\s+", " ", s).strip()
    s = PREFIX.sub("", s)
    return s.replace(" ", "")


def lev1(a, b):
    if a == b:
        return True
    if abs(len(a) - len(b)) > 1:
        return False
    # edit distance exactly 1
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    if len(a) > len(b):
        a, b = b, a
    for i in range(len(b)):
        if b[:i] + b[i + 1:] == a:
            return True
    return False


def name_match(a, b):
    return a == b or (min(len(a), len(b)) >= 7 and lev1(a, b))


def ukho_table():
    F = json.load(open(ROOT / "data_raw" / "ukho_wwshipwrecks_all.json"))["features"]
    rows = []
    for f in F:
        p = f["properties"]
        lon, lat = f["geometry"]["coordinates"][:2] if f.get("geometry") else (None, None)
        if lat is None:
            continue
        txt = " ".join((p.get(k) or "") for k in ("surveying_", "circumstan", "general_co"))
        ld = p.get("last_detec") or "n/a"
        det = (p.get("original_s") in DETECT) or (p.get("last_senso") in DETECT)  # A7 strict (primary)
        det_loose = det or bool(re.fullmatch(r"\d{4}", ld))  # frozen section-5 definition (sensitivity)
        ds = p.get("date_sunk") or "n/a"
        od = p.get("original_d") or "n/a"
        sl = p.get("sonar_leng") or "n/a"
        rows.append(dict(wreck_id=p["wreck_id"], name=p["name"], nname=nname(p["name"]) if p["name"] != "n/a" else "",
                         lat=lat, lon=lon, date_sunk=ds if re.fullmatch(r"\d{8}", ds) else "",
                         year_sunk=ds[:4] if re.fullmatch(r"\d{4}\d*", ds) else "",
                         original_d=od if re.fullmatch(r"\d{4}", od) else "", detected=int(det), detected_loose=int(det_loose),
                         tierA=int(bool(TIER_A_YES.search(txt)) and not TIER_A_NO.search(txt)),
                         sonar_len=sl if re.fullmatch(r"[\d.]+", sl) else "", tonnage=p.get("tonnage") or "",
                         original_s=p.get("original_s"), last_senso=p.get("last_senso"), last_detec=ld))
    return rows


def main():
    U = ukho_table()
    lat0, lat1, lon0, lon1 = REGION
    U = [u for u in U if lat0 <= u["lat"] <= lat1 and lon0 <= u["lon"] <= lon1]
    with open(ROOT / "data" / "ukho.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(U[0].keys())); w.writeheader(); w.writerows(U)
    named = [u for u in U if u["nname"]]
    by_first = collections.defaultdict(list)
    for u in named:
        by_first[u["nname"][:2]].append(u)
    H = list(csv.DictReader(open(ROOT / "data" / "hmso_losses.csv")))
    lmcache = {}
    out = []
    for i, h in enumerate(H):
        h["loss_id"] = f"H{i:04d}"
        if h["landmark"]:
            if h["landmark"] not in lmcache:
                lmcache[h["landmark"]] = resolve(h["landmark"])
            la, lo, st, m = lmcache[h["landmark"]]
        else:
            la, lo, st, m = None, None, "NO_RB", ""
        h.update(lm_lat=la if la is not None else "", lm_lon=lo if lo is not None else "", lm_status=st, lm_match=m)
        hn = nname(h["name"])
        hd = dt.date.fromisoformat(h["date"])
        cands = []
        pool = named if len(hn) >= 7 else by_first.get(hn[:2], [])
        for u in pool:
            if not name_match(hn, u["nname"]):
                continue
            if u["date_sunk"]:
                ud = dt.date(int(u["date_sunk"][:4]), int(u["date_sunk"][4:6]), int(u["date_sunk"][6:8]))
                if abs((ud - hd).days) <= 3:
                    cands.append(u)
            elif u["year_sunk"] == str(hd.year):
                cands.append(("YEARONLY", u))
        exact = [c for c in cands if not isinstance(c, tuple)]
        yo = [c[1] for c in cands if isinstance(c, tuple)]
        link = exact[0] if len(exact) == 1 else (yo[0] if not exact and len(yo) == 1 else None)
        h["n_link_cands"] = len(exact) + len(yo)
        h["wreck_id"] = link["wreck_id"] if link else ""
        out.append(h)
    # uniqueness on the UKHO side
    cnt = collections.Counter(h["wreck_id"] for h in out if h["wreck_id"])
    U_by = {u["wreck_id"]: u for u in U}
    for h in out:
        if h["wreck_id"] and cnt[h["wreck_id"]] > 1:
            h["wreck_id"] = ""; h["n_link_cands"] = -1
        u = U_by.get(h["wreck_id"])
        h["w_lat"] = u["lat"] if u else ""; h["w_lon"] = u["lon"] if u else ""
        h["w_detected"] = u["detected"] if u else ""; h["w_tierA"] = u["tierA"] if u else ""
        h["w_detected_loose"] = u["detected_loose"] if u else ""
    with open(ROOT / "data" / "losses.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0].keys())); w.writeheader(); w.writerows(out)
    rb = [h for h in out if h["lm_status"] == "OK"]
    print("losses", len(out), "landmark OK", len(rb), "linked", sum(1 for h in out if h["wreck_id"]),
          "linked+lmOK", sum(1 for h in rb if h["wreck_id"]),
          "tierB(linked,detected,lmOK)", sum(1 for h in rb if h["wreck_id"] and h["w_detected"] == 1),
          "tierA", sum(1 for h in rb if h["wreck_id"] and h["w_detected"] == 1 and h["w_tierA"] == 1))
    print("UKHO in region", len(U), "named", len(named), "detected", sum(u["detected"] for u in U),
          "unnamed detected", sum(1 for u in U if u["detected"] and not u["nname"]))


if __name__ == "__main__":
    main()
