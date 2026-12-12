"""Post-outcome robustness requested by referee R1 (all labelled exploratory/post-hoc):
year heterogeneity (Fisher), offset by year/quadrant/longitude, fixed rotation vs per-case IGRF declination,
a 'surveyed, not filing-only' tier, and a landmark-cluster bootstrap."""
import csv, json, re, math, pathlib, sys, numpy as np
from scipy import stats
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from q1q2 import points, dist_nm, G, NM

ROOT = pathlib.Path(__file__).resolve().parents[1]
F = {f["properties"]["wreck_id"]: f["properties"] for f in json.load(open(ROOT / "data_raw" / "ukho_wwshipwrecks_all.json"))["features"]}
L = [h for h in csv.DictReader(open(ROOT / "data" / "losses.csv")) if h["lm_status"] == "OK" and h["wreck_id"] and h["w_detected"] == "1"]
P = points(L)
for r in P:
    r["W"] = (float(r["w_lat"]), float(r["w_lon"]))
    r["dt"] = dist_nm(r["P"]["true"], r["W"]); r["dm"] = dist_nm(r["P"]["mag"], r["W"])
    az = G.inv(float(r["lm_lon"]), float(r["lm_lat"]), r["W"][1], r["W"][0])[0] % 360
    r["offset"] = ((az - float(r["bearing_deg"]) + 180) % 360) - 180
prim = [r for r in P if float(r["range_nm"]) >= 5]
out = {}


def summ(rows):
    if not rows:
        return dict(n=0)
    k = sum(r["dm"] < r["dt"] for r in rows)
    off = np.array([r["offset"] for r in rows])
    return dict(n=len(rows), f_mag=k / len(rows), p=stats.binomtest(k, len(rows)).pvalue, median_offset_deg=float(np.median(off)),
                circ_mean_offset_deg=float(np.degrees(np.angle(np.mean(np.exp(1j * np.radians(off)))))),
                mean_D=float(np.mean([r["D"] for r in rows])),
                median_d_true=float(np.median([r["dt"] for r in rows])), median_d_mag=float(np.median([r["dm"] for r in rows])))


early = [r for r in prim if r["date"][:4] <= "1916"]; late = [r for r in prim if r["date"][:4] >= "1917"]
ke, kl = sum(r["dm"] < r["dt"] for r in early), sum(r["dm"] < r["dt"] for r in late)
out["by_period"] = {"1914-16": summ(early), "1917": summ([r for r in prim if r["date"][:4] == "1917"]),
                    "1918": summ([r for r in prim if r["date"][:4] == "1918"]), "1917-18": summ(late),
                    "fisher_early_vs_late_p": float(stats.fisher_exact([[ke, len(early) - ke], [kl, len(late) - kl]])[1])}
out["by_quadrant"] = {q: summ([r for r in prim if lo <= float(r["bearing_deg"]) < hi]) for q, lo, hi in
                      (("N-E", 0, 90), ("E-S", 90, 180), ("S-W", 180, 270), ("W-N", 270, 360))}
out["by_longitude"] = {"W of 3W": summ([r for r in prim if float(r["lm_lon"]) < -3]),
                       "3W-0": summ([r for r in prim if -3 <= float(r["lm_lon"]) < 0]), "E of 0": summ([r for r in prim if float(r["lm_lon"]) >= 0])}
for per, rows in (("1914-16", early), ("1917-18", late)):
    out["by_longitude_" + per] = {"W of 3W": summ([r for r in rows if float(r["lm_lon"]) < -3]), "E of 3W": summ([r for r in rows if float(r["lm_lon"]) >= -3])}


# fixed rotation vs per-case IGRF: median miss distance and log-likelihood-free comparison
def med_with(rot_fn, rows):
    d = []
    for r in rows:
        lo2, la2, _ = G.fwd(float(r["lm_lon"]), float(r["lm_lat"]), float(r["bearing_deg"]) + rot_fn(r), float(r["range_nm"]) * NM)
        d.append(dist_nm((la2, lo2), r["W"]))
    return np.array(d)


dI = med_with(lambda r: r["D"], late); dF = med_with(lambda r: -16.0, late)
out["late_fixed16_vs_igrf"] = dict(n=len(late), median_igrf=float(np.median(dI)), median_fixed16=float(np.median(dF)),
                                   f_igrf_closer=float(np.mean(dI < dF)), wilcoxon_p=float(stats.wilcoxon(dI, dF).pvalue),
                                   D_range=[float(min(r["D"] for r in late)), float(max(r["D"] for r in late))])
# surveyed, not filing-only
FIL = re.compile(r"FILING ONLY|NOT LOCATED|NO TRACE|NOT FOUND|NOTHING FOUND|UNSUCCESSFUL|NO CONTACT")
txt = lambda r: " ".join((F[r["wreck_id"]].get(k) or "") for k in ("surveying_", "circumstan", "general_co"))
surv = [r for r in prim if not FIL.search(txt(r))]
out["surveyed_not_filing_only"] = {"all": summ(surv), "1914-16": summ([r for r in surv if r["date"][:4] <= "1916"]),
                                   "1917-18": summ([r for r in surv if r["date"][:4] >= "1917"])}
out["filing_only_or_not_located"] = summ([r for r in prim if FIL.search(txt(r))])
out["sonar_len_measured"] = {"all": summ([r for r in prim if F[r["wreck_id"]]["sonar_leng"] not in ("n/a", "0", "")]),
                             "1914-16": summ([r for r in early if F[r["wreck_id"]]["sonar_leng"] not in ("n/a", "0", "")]),
                             "1917-18": summ([r for r in late if F[r["wreck_id"]]["sonar_leng"] not in ("n/a", "0", "")])}
# landmark-cluster bootstrap
rng = np.random.default_rng(1212)
groups = {}
for r in prim:
    groups.setdefault(r["lm_match"], []).append(r)
keys = list(groups); fs = []
for _ in range(2000):
    s = [r for k in rng.choice(keys, len(keys)) for r in groups[k]]
    fs.append(np.mean([r["dm"] < r["dt"] for r in s]))
out["landmark_cluster_bootstrap"] = dict(n_landmarks=len(keys), f_mag_ci95=[float(np.percentile(fs, 2.5)), float(np.percentile(fs, 97.5))])
json.dump(out, open(ROOT / "results" / "robust_r1.json", "w"), indent=1, default=float)


def short(d):
    return {k: (round(v, 3) if isinstance(v, float) else v) for k, v in d.items() if k in ("n", "f_mag", "p", "median_offset_deg", "mean_D", "median_d_true", "median_d_mag")}


for k, v in out.items():
    if isinstance(v, dict) and "n" in v:
        print(k, short(v))
    elif isinstance(v, dict):
        for k2, v2 in v.items():
            print(k, k2, short(v2) if isinstance(v2, dict) else v2)

# --- referee R2: record-type subsets by period
phys = lambda r: F[r["wreck_id"]]["depth_qual"] == "least depth known" or F[r["wreck_id"]]["sonar_leng"] not in ("n/a", "0", "")
r2 = {}
for per, rows in (("1914-16", early), ("1917-18", late)):
    r2[per] = {"surveyed_or_depth_known": summ([r for r in rows if phys(r)]), "no_surveyed_object_evidence": summ([r for r in rows if not phys(r)]),
               "filing_only_or_not_located": summ([r for r in rows if FIL.search(txt(r))]), "not_filing_only": summ([r for r in rows if not FIL.search(txt(r))])}
out["r2_by_period_record_type"] = r2
out["primary_D_range"] = [float(min(r["D"] for r in prim)), float(max(r["D"] for r in prim))]
json.dump(out, open(ROOT / "results" / "robust_r1.json", "w"), indent=1, default=float)
for per, d in r2.items():
    for k, v in d.items():
        print("R2", per, k, short(v))
print("primary D range", out["primary_D_range"])
