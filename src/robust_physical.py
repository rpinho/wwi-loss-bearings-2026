"""ROBUSTNESS (post-outcome, labelled): does the magnetic effect hold on controls that are physical objects (sonar length measured)
versus controls that look like charted report positions (depth unknown, no sonar data)?"""
import json, csv, pathlib, numpy as np
from scipy import stats
ROOT = pathlib.Path(__file__).resolve().parents[1]
F = {f["properties"]["wreck_id"]: f["properties"] for f in json.load(open(ROOT / "data_raw" / "ukho_wwshipwrecks_all.json"))["features"]}
C = list(csv.DictReader(open(ROOT / "results" / "controls_strict.csv")))
groups = {
    "physical_sonar_len": lambda p: p["sonar_leng"] not in ("n/a", "", "0"),
    "least_depth_known": lambda p: p["depth_qual"] == "least depth known",
    "pa_like_depth_unknown_no_sonar": lambda p: p["depth_qual"] == "depth unknown" and p["sonar_leng"] in ("n/a", "", "0"),
}
out = {}
for g, f in groups.items():
    for rmin in (0, 5):
        rows = [r for r in C if f(F[r["wreck_id"]]) and float(r["range_nm"]) >= rmin]
        dt_ = np.array([float(r["d_true_nm"]) for r in rows]); dm = np.array([float(r["d_mag_nm"]) for r in rows]); da = np.array([float(r["d_anti_nm"]) for r in rows])
        k = int((dm < dt_).sum()); ka = int((da < dt_).sum()); n = len(rows)
        out[f"{g}_range>={rmin}"] = dict(n=n, f_mag=k / n, p=stats.binomtest(k, n).pvalue, f_anti=ka / n,
                                         median_true=float(np.median(dt_)), median_mag=float(np.median(dm)),
                                         by_year={y: (lambda s: dict(n=len(s), f_mag=float(np.mean([float(r['d_mag_nm']) < float(r['d_true_nm']) for r in s])) if s else None))(
                                             [r for r in rows if r["date"][:4] in ys]) for y, ys in (("1914-16", ("1914", "1915", "1916")), ("1917-18", ("1917", "1918")))})
json.dump(out, open(ROOT / "results" / "robust_physical.json", "w"), indent=1)
for k, v in out.items():
    print(f"{k:42s} n={v['n']:3d} f_mag={v['f_mag']:.2f} p={v['p']:.1e} f_anti={v['f_anti']:.2f} med t/m={v['median_true']:.2f}/{v['median_mag']:.2f} {v['by_year']}")
