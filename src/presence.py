"""A8: estimate q = fraction of unmatched losses whose wreck is among the UKHO unnamed DETECTED wrecks,
from the excess wreck density near the predicted point over a local background ring."""
import csv, json, math, pathlib, sys, numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from q1q2 import points, dist_nm
from q3 import inreg, enu_km
ROOT = pathlib.Path(__file__).resolve().parents[1]
R_IN, R0, R1 = 3.0, 0, 0  # nm (ring unused; pseudo-report background)


from q1q2 import G, NM
from gazetteer import coastal, _topo
OFFS = (-45, -30, 30, 45)


def is_sea(lat, lon):
    lo, la, z = _topo()
    i = np.argmin(abs(lo - lon)); j = np.argmin(abs(la - lat))
    return z[j, i] < 0


def n_near(lat, lon, wl, wo):
    x, y = enu_km(lat, lon, wl, wo)
    return (np.sqrt(x * x + y * y) / 1.852 < R_IN).sum()


def counts(rows, wl, wo, pi):
    """Pseudo-report background: same landmark and range, bearing rotated by OFFS (sea points only)."""
    n_in = bg = 0.0
    for r in rows:
        for k, wt in (("mag", pi), ("true", 1 - pi)):
            n_in += wt * n_near(r["P"][k][0], r["P"][k][1], wl, wo)
        b = float(r["bearing_deg"]) + (r["D"] * pi)
        vals = []
        for o in OFFS:
            lo2, la2, _ = G.fwd(float(r["lm_lon"]), float(r["lm_lat"]), b + o, float(r["range_nm"]) * NM)
            if is_sea(la2, lo2):
                vals.append(n_near(la2, lo2, wl, wo))
        bg += np.mean(vals) if vals else 0.0
    return n_in, bg


def main():
    L = list(csv.DictReader(open(ROOT / "data" / "losses.csv")))
    U = list(csv.DictReader(open(ROOT / "data" / "ukho.csv")))
    s = json.load(open(ROOT / "results" / "q3_summary.json")); pi = s["model"]["pi"]
    ok = [h for h in L if h["lm_status"] == "OK"]
    ctrl = points([h for h in ok if h["wreck_id"] and h["w_detected"] == "1"])
    from q3 import unmatched_losses
    un = [r for r in points(unmatched_losses(ok, U)) if inreg(r["P"]["true"]) and inreg(r["P"]["mag"])]  # same 600-loss set as Q3 (A9)
    pool = [u for u in U if u["detected"] == "1" and not u["nname"]]
    wl = np.array([float(u["lat"]) for u in pool]); wo = np.array([float(u["lon"]) for u in pool])
    # P(true wreck within R_IN of mixture point) from controls
    pin = np.mean([pi * (dist_nm(r["P"]["mag"], (float(r["w_lat"]), float(r["w_lon"]))) < R_IN) +
                   (1 - pi) * (dist_nm(r["P"]["true"], (float(r["w_lat"]), float(r["w_lon"]))) < R_IN) for r in ctrl])
    n_in, bg = counts(un, wl, wo, pi)
    q = (n_in - bg) / (pin * len(un))
    # validation: controls against pool + their own wrecks -> q should be ~1
    cw = {r["wreck_id"]: r for r in ctrl}
    wl2 = np.concatenate([wl, [float(r["w_lat"]) for r in ctrl]]); wo2 = np.concatenate([wo, [float(r["w_lon"]) for r in ctrl]])
    c_in, c_bg = counts(ctrl, wl2, wo2, pi)
    q_ctrl = (c_in - c_bg) / (pin * len(ctrl))
    # bootstrap over losses
    rng = np.random.default_rng(1212); qs = []
    for _ in range(200):
        sm = [un[i] for i in rng.integers(0, len(un), len(un))]
        a, b = counts(sm, wl, wo, pi); qs.append((a - b) / (pin * len(sm)))
    out = dict(R_in_nm=R_IN, ring_nm=[R0, R1], p_within_Rin_controls=float(pin), n_unmatched=len(un), n_in=float(n_in), background=float(bg),
               q_unmatched=float(q), q_ci95=[float(np.percentile(qs, 2.5)), float(np.percentile(qs, 97.5))],
               q_controls_validation=float(q_ctrl))
    json.dump(out, open(ROOT / "results" / "presence_q.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


main()
