"""Q1 (true vs magnetic reading) and Q2 (blind recovery) on linked controls. FREEZE sections 4, 6, 7 (+A7)."""
import csv, json, math, pathlib, datetime as dt, sys
import numpy as np
from pyproj import Geod
from scipy import stats, optimize
import ppigrf

ROOT = pathlib.Path(__file__).resolve().parents[1]
G = Geod(ellps="WGS84")
NM = 1852.0
RNG = np.random.default_rng(1212)


def declination(lat, lon, date):
    Be, Bn, Bu = ppigrf.igrf(lon, lat, 0.0, dt.datetime(date.year, date.month, date.day))
    return float(np.degrees(np.arctan2(np.ravel(Be)[0], np.ravel(Bn)[0])))


def points(rows, unit=NM):
    out = []
    for h in rows:
        la, lo = float(h["lm_lat"]), float(h["lm_lon"])
        d = dt.date.fromisoformat(h["date"])
        D = declination(la, lo, d)
        b = float(h["bearing_deg"]); r = float(h["range_nm"]) * unit
        P = {}
        for k, az in (("true", b), ("mag", b + D), ("anti", b - D)):
            lo2, la2, _ = G.fwd(lo, la, az, r)
            P[k] = (la2, lo2)
        out.append(dict(h, D=D, P=P))
    return out


def dist_nm(a, b):
    return G.inv(a[1], a[0], b[1], b[0])[2] / NM


def boot_median(x, n=2000):
    x = np.asarray(x); m = [np.median(RNG.choice(x, len(x))) for _ in range(n)]
    return float(np.median(x)), float(np.percentile(m, 2.5)), float(np.percentile(m, 97.5))


def paired(rows, label):
    dt_ = np.array([dist_nm(r["P"]["true"], r["W"]) for r in rows])
    dm = np.array([dist_nm(r["P"]["mag"], r["W"]) for r in rows])
    da = np.array([dist_nm(r["P"]["anti"], r["W"]) for r in rows])
    n = len(rows)
    k = int((dm < dt_).sum()); ka = int((da < dt_).sum())
    res = dict(label=label, n=n, f_mag=k / n if n else None, p_mag=stats.binomtest(k, n).pvalue if n else None,
               f_anti=ka / n if n else None, p_anti=stats.binomtest(ka, n).pvalue if n else None)
    if n >= 5:
        res.update(median_true=boot_median(dt_), median_mag=boot_median(dm), median_anti=boot_median(da),
                   wilcoxon_mag_vs_true_p=float(stats.wilcoxon(dm, dt_).pvalue),
                   mean_true=float(dt_.mean()), mean_mag=float(dm.mean()))
    return res


def local_xy(P, W):
    """W relative to P in km (east, north)."""
    az, _, d = G.inv(P[1], P[0], W[1], W[0])
    return d / 1000 * math.sin(math.radians(az)), d / 1000 * math.cos(math.radians(az))


def g2(d2, s):
    return np.exp(-d2 / (2 * s * s)) / (2 * math.pi * s * s)


def mixture_fit(rows):
    rng = np.array([float(r["range_nm"]) for r in rows])
    d2t = np.array([sum(c * c for c in local_xy(r["P"]["true"], r["W"])) for r in rows])
    d2m = np.array([sum(c * c for c in local_xy(r["P"]["mag"], r["W"])) for r in rows])

    def unpack(th):
        pi = 1 / (1 + math.exp(-th[0])); w = 1 / (1 + math.exp(-th[1]))
        s0c, s1c, s0t, s1t = np.exp(th[2:6])
        return pi, w, s0c, s1c, s0t, s1t

    def nll(th):
        pi, w, s0c, s1c, s0t, s1t = unpack(th)
        sc = s0c + s1c * rng; st = s0t + s1t * rng
        g = lambda d2: w * g2(d2, sc) + (1 - w) * g2(d2, st)
        L = pi * g(d2m) + (1 - pi) * g(d2t)
        return -np.log(L + 1e-300).sum()

    best = None
    for p0 in (-2, 0, 2):
        th0 = np.array([p0, 1.0, math.log(2), math.log(0.05), math.log(15), math.log(0.3)])
        r = optimize.minimize(nll, th0, method="Nelder-Mead", options=dict(maxiter=20000, xatol=1e-6, fatol=1e-8))
        if best is None or r.fun < best.fun:
            best = r
    return unpack(best.x), best.fun, nll


def recovery(rows, pool_xyz, pool_ids, tree):
    out = {}
    for k in ("true", "mag", "anti"):
        h1 = h3 = w5 = 0
        for r in rows:
            P = r["P"][k]
            v = xyz(P[0], P[1])
            dd, ii = tree.query(v, k=3)
            ids = [pool_ids[i] for i in np.atleast_1d(ii)]
            h1 += ids[0] == r["wreck_id"]; h3 += r["wreck_id"] in ids
            w5 += dist_nm(P, r["W"]) <= 5
            r.setdefault("hit1", {})[k] = ids[0] == r["wreck_id"]
        out[k] = dict(hit1=h1, hit3=h3, within5nm=w5, n=len(rows))
    b = sum(1 for r in rows if r["hit1"]["mag"] and not r["hit1"]["true"])
    c = sum(1 for r in rows if r["hit1"]["true"] and not r["hit1"]["mag"])
    out["mcnemar_hit1_mag_vs_true"] = dict(mag_only=b, true_only=c, p=stats.binomtest(b, b + c).pvalue if b + c else None)
    return out


def xyz(lat, lon):
    la, lo = math.radians(lat), math.radians(lon)
    return np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)])


def main():
    from scipy.spatial import cKDTree
    L = list(csv.DictReader(open(ROOT / "data" / "losses.csv")))
    U = list(csv.DictReader(open(ROOT / "data" / "ukho.csv")))
    base = [h for h in L if h["lm_status"] == "OK" and h["wreck_id"]]
    B = [h for h in base if h["w_detected"] == "1"]
    Bloose = [h for h in base if h["w_detected_loose"] == "1"]
    res = {}
    for name, rows, unit in (("strict", B, NM), ("loose", Bloose, NM), ("strict_statute", B, 1609.344)):
        P = points(rows, unit)
        for r in P:
            r["W"] = (float(r["w_lat"]), float(r["w_lon"]))
        prim = [r for r in P if float(r["range_nm"]) >= 5]
        R = {}
        R["Q1_primary_tierB_range>=5"] = paired(prim, "Tier B, range>=5")
        R["Q1_tierA_range>=5"] = paired([r for r in prim if r["w_tierA"] == "1"], "Tier A, range>=5")
        R["tierB_all_ranges"] = paired(P, "Tier B all")
        R["tierA_all_ranges"] = paired([r for r in P if r["w_tierA"] == "1"], "Tier A all")
        for lo_, hi_ in ((0, 5), (5, 20), (20, 999)):
            R[f"range_{lo_}_{hi_}"] = paired([r for r in P if lo_ <= float(r["range_nm"]) < hi_], f"range {lo_}-{hi_}")
        for yrs in (("1914", "1915", "1916"), ("1917",), ("1918",)):
            R["year_" + "-".join(yrs)] = paired([r for r in prim if r["date"][:4] in yrs], "year " + "/".join(yrs))
        R["declination_deg_range"] = [min(r["D"] for r in P), max(r["D"] for r in P)]
        if name == "strict":
            (pi, w, s0c, s1c, s0t, s1t), nll_min, nll = mixture_fit(P)
            boots = []
            for _ in range(200):
                s = [P[i] for i in RNG.integers(0, len(P), len(P))]
                boots.append(mixture_fit(s)[0][0])
            R["mixture"] = dict(pi_magnetic=pi, pi_ci95=[float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5))],
                                core_weight=w, core_sigma_km="%.2f + %.3f*range_nm" % (s0c, s1c),
                                tail_sigma_km="%.2f + %.3f*range_nm" % (s0t, s1t), n=len(P))
            pool = [u for u in U if u["detected"] == "1"]
            tree = cKDTree(np.array([xyz(float(u["lat"]), float(u["lon"])) for u in pool]))
            R["Q2_recovery_tierB_all"] = recovery(P, None, [u["wreck_id"] for u in pool], tree)
            R["Q2_recovery_tierB_range>=5"] = recovery(prim, None, [u["wreck_id"] for u in pool], tree)
            with open(ROOT / "results" / "controls_strict.csv", "w", newline="") as f:
                w_ = csv.writer(f)
                w_.writerow(["loss_id", "name", "date", "range_nm", "bearing_deg", "landmark", "D_deg", "wreck_id", "tierA",
                             "d_true_nm", "d_mag_nm", "d_anti_nm"])
                for r in P:
                    w_.writerow([r["loss_id"], r["name"], r["date"], r["range_nm"], r["bearing_deg"], r["landmark"],
                                 round(r["D"], 2), r["wreck_id"], r["w_tierA"], round(dist_nm(r["P"]["true"], r["W"]), 2),
                                 round(dist_nm(r["P"]["mag"], r["W"]), 2), round(dist_nm(r["P"]["anti"], r["W"]), 2)])
        res[name] = R
    # decision (FREEZE section 6)
    p = res["strict"]["Q1_primary_tierB_range>=5"]; a = res["strict"]["Q1_tierA_range>=5"]
    if p["n"] < 40:
        dec = "UNDERPOWERED"
    elif p["p_mag"] < 0.01 and p["f_mag"] > 0.5 and (a["f_mag"] or 0) > 0.5 and p["f_anti"] <= 0.5:
        dec = "MAGNETIC HELPS"
    elif p["p_mag"] < 0.01 and p["f_mag"] < 0.5 and a["n"] and a["f_mag"] < 0.5:
        dec = "TRUE BETTER"
    else:
        dec = "NO DETECTABLE EFFECT"
    res["DECISION"] = dec
    json.dump(res, open(ROOT / "results" / "q1q2.json", "w"), indent=1, default=float)
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
