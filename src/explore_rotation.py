"""EXPLORATORY (post-freeze, not a decision input): best-fit rotation offset vs IGRF declination."""
import csv, json, pathlib, sys, numpy as np, datetime as dt
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from q1q2 import points, dist_nm, G, NM
ROOT = pathlib.Path(__file__).resolve().parents[1]
L = [h for h in csv.DictReader(open(ROOT / "data" / "losses.csv")) if h["lm_status"] == "OK" and h["wreck_id"] and h["w_detected"] == "1"]
P = points(L)
out = {}
for lab, sel in (("all", lambda r: True), ("1914-16", lambda r: r["date"][:4] <= "1916"), ("1917", lambda r: r["date"][:4] == "1917"),
                 ("1918", lambda r: r["date"][:4] == "1918")):
    rows = [r for r in P if sel(r) and float(r["range_nm"]) >= 5]
    W = [(float(r["w_lat"]), float(r["w_lon"])) for r in rows]
    scan = []
    for off in np.arange(-40, 40.5, 1.0):
        d = []
        for r, w in zip(rows, W):
            lo2, la2, _ = G.fwd(float(r["lm_lon"]), float(r["lm_lat"]), float(r["bearing_deg"]) + off, float(r["range_nm"]) * NM)
            d.append(dist_nm((la2, lo2), w))
        scan.append((float(off), float(np.median(d)), float(np.mean(np.log(np.array(d) + 0.1)))))
    best_med = min(scan, key=lambda x: x[1]); best_log = min(scan, key=lambda x: x[2])
    out[lab] = dict(n=len(rows), mean_D=float(np.mean([r["D"] for r in rows])), best_offset_median=best_med[0],
                    best_offset_logmean=best_log[0], median_at_0=[s for s in scan if s[0] == 0][0][1], median_at_best=best_med[1])
json.dump(out, open(ROOT / "results" / "explore_rotation.json", "w"), indent=1)
print(json.dumps(out, indent=1))
