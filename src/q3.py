"""Q3: ranked archival candidates for unnamed charted wrecks (FREEZE section 8). Decision from Q1 = NO DETECTABLE EFFECT
-> predicted point is the fitted pi-mixture of the TRUE and MAG points (error model fitted on control split A only)."""
import csv, json, math, pathlib, sys, datetime as dt
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from q1q2 import points, mixture_fit, G, NM, xyz
from gazetteer import REGION

ROOT = pathlib.Path(__file__).resolve().parents[1]
RS = np.random.default_rng(1212)
BINS = [0, .1, .3, .5, .7, 1.0001]


def inreg(p):
    return REGION[0] <= p[0] <= REGION[1] and REGION[2] <= p[1] <= REGION[3]


def enu_km(lat0, lon0, lat, lon):
    """Small-area equirectangular offsets (km); adequate inside the scoring cutoff."""
    x = (lon - lon0) * 111.32 * np.cos(np.radians(lat0)); y = (lat - lat0) * 110.57
    return x, y


def size_model(U):
    x, y = [], []
    for u in U:
        if u["nname"] and u["detected"] == "1" and u["sonar_len"] and u["tonnage"]:
            try:
                t, l = float(u["tonnage"]), float(u["sonar_len"])
            except ValueError:
                continue
            if t > 10 and l > 5:
                x.append(math.log(t)); y.append(math.log(l))
    x, y = np.array(x), np.array(y)
    b, a = np.polyfit(x, y, 1)
    sig = float(np.std(y - (a + b * x)))
    return dict(a=float(math.exp(a)), b=float(b), sigma=sig, n=len(x))


def build(losses, wrecks, model, sm):
    pi, w, s0c, s1c, s0t, s1t = model
    W_lat = np.array([float(u["lat"]) for u in wrecks]); W_lon = np.array([float(u["lon"]) for u in wrecks])
    W_od = np.array([int(u["original_d"]) if u["original_d"] else 0 for u in wrecks])
    W_len = np.array([float(u["sonar_len"]) if u["sonar_len"] and float(u["sonar_len"]) > 0 else np.nan for u in wrecks])
    K = np.zeros((len(losses), len(wrecks)))
    for i, r in enumerate(losses):
        rng = float(r["range_nm"]); sc = s0c + s1c * rng; st = s0t + s1t * rng
        g = np.zeros(len(wrecks))
        for k, wt in (("mag", pi), ("true", 1 - pi)):
            x, y = enu_km(r["P"][k][0], r["P"][k][1], W_lat, W_lon); d2 = x * x + y * y
            g += wt * (w * np.exp(-d2 / (2 * sc * sc)) / (2 * math.pi * sc * sc) + (1 - w) * np.exp(-d2 / (2 * st * st)) / (2 * math.pi * st * st))
        yr = int(r["date"][:4])
        g[(W_od > 0) & (W_od < yr)] = 0.0
        if r["grt"]:
            Lexp = sm["a"] * float(r["grt"]) ** sm["b"]
            ratio = W_len / Lexp
            f = np.exp(-(np.log(ratio)) ** 2 / (2 * sm["sigma"] ** 2)) / (ratio * sm["sigma"] * math.sqrt(2 * math.pi))
            g = np.where(np.isnan(W_len), g, g * np.nan_to_num(f))
        K[i] = g
    return K


def unmatched_losses(ok, U):
    # A9: also drop losses whose name+date match ANY detected UKHO record (ambiguous links to an already-found wreck)
    from link import nname, name_match
    det_named = {}
    for u in U:
        if u["nname"] and u["detected"] == "1" and u["date_sunk"]:
            det_named.setdefault(u["date_sunk"][:6], []).append(u)

    def found_elsewhere(h):
        d = dt.date.fromisoformat(h["date"]); hn = nname(h["name"])
        for ym in {d.strftime("%Y%m"), (d - dt.timedelta(days=3)).strftime("%Y%m"), (d + dt.timedelta(days=3)).strftime("%Y%m")}:
            for u in det_named.get(ym, []):
                ud = dt.date(int(u["date_sunk"][:4]), int(u["date_sunk"][4:6]), int(u["date_sunk"][6:8]))
                if abs((ud - d).days) <= 3 and name_match(hn, u["nname"]):
                    return True
        return False
    return [h for h in ok if not (h["wreck_id"] and h["w_detected"] == "1") and not found_elsewhere(h)]


def sinkhorn(K, eta, iters=200):
    n, m = K.shape
    A = np.zeros((n + 1, m + 1)); A[:n, :m] = K; A[:n, m] = eta; A[n, :m] = eta; A[n, m] = 0
    for _ in range(iters):
        A[:n] /= A[:n].sum(1, keepdims=True)
        A[:, :m] /= A[:, :m].sum(0, keepdims=True)
    return A[:n, :m]


def main(q_pres=1.0, draws=1, tag=""):
    L = list(csv.DictReader(open(ROOT / "data" / "losses.csv")))
    U = list(csv.DictReader(open(ROOT / "data" / "ukho.csv")))
    Ubyid = {u["wreck_id"]: u for u in U}
    ok = [h for h in L if h["lm_status"] == "OK"]
    controls = [h for h in ok if h["wreck_id"] and h["w_detected"] == "1"]
    unmatched = unmatched_losses(ok, U)
    idx = RS.permutation(len(controls)); half = len(controls) // 2
    A = [controls[i] for i in idx[:half]]; B = [controls[i] for i in idx[half:]]
    PA, PB, PU = points(A), points(B), points(unmatched)
    for r in PA + PB:
        r["W"] = (float(r["w_lat"]), float(r["w_lon"]))
    PU = [r for r in PU if inreg(r["P"]["true"]) and inreg(r["P"]["mag"])]
    model, _, _ = mixture_fit(PA)
    sm = size_model(U)
    pool = [u for u in U if u["detected"] == "1" and not u["nname"]]
    # --- eta on split A
    wA = pool + [Ubyid[r["wreck_id"]] for r in PA]
    lA = PU + PA
    KA_full = build(lA, wA, model, sm)
    dr = np.random.default_rng(1212)
    keepsA = [dr.random(len(PA)) < q_pres for _ in range(draws)]
    best = None
    for eta in 10.0 ** np.arange(-14, 0.01, 0.25):
        ll = 0.0
        for keep in keepsA:
            cols = list(range(len(pool))) + [len(pool) + k for k in range(len(PA)) if keep[k]]
            P = sinkhorn(KA_full[:, cols], eta)
            colpos = {c: n for n, c in enumerate(cols)}
            for k in range(len(PA)):
                i = len(PU) + k
                ll += math.log(max(P[i, colpos[len(pool) + k]], 1e-12)) if keep[k] else math.log(max(1 - P[i].sum(), 1e-12))
        if best is None or ll > best[1]:
            best = (float(eta), ll)
    eta = best[0]
    # --- calibration on split B
    wB = pool + [Ubyid[r["wreck_id"]] for r in PB]
    lB = PU + PB
    KB_full = build(lB, wB, model, sm)
    nU = len(PU); nP = len(pool)
    tot = np.zeros(len(BINS) - 1); cor = np.zeros(len(BINS) - 1); top1 = 0
    P = None
    for d in range(draws):
        keep = dr.random(len(PB)) < q_pres
        cols = list(range(nP)) + [nP + k for k in range(len(PB)) if keep[k]]
        Pd = sinkhorn(KB_full[:, cols], eta)
        if P is None:
            P = sinkhorn(KB_full if q_pres >= 1 else KB_full[:, :nP], eta)  # candidate scoring: unnamed pool only (+ split-B losses as competitors)
        for k in range(len(PB)):
            row = Pd[nU + k]
            truecol = cols.index(nP + k) if keep[k] else -1
            for bi, (b0, b1) in enumerate(zip(BINS[:-1], BINS[1:])):
                sel = np.where((row >= max(b0, 0.01)) & (row < b1))[0]
                tot[bi] += len(sel); cor[bi] += int(truecol in set(sel.tolist()))
            top1 += int(keep[k] and int(np.argmax(row)) == truecol)
    calib = [dict(bin=[b0, min(b1, 1.0)], n_pairs=int(t), n_correct=int(c), frac=(c / t) if t else None)
             for b0, b1, t, c in zip(BINS[:-1], BINS[1:], tot, cor)]

    def wilson(k, n, z=1.96):
        if n == 0:
            return (None, None)
        ph = k / n; den = 1 + z * z / n; c = (ph + z * z / (2 * n)) / den; h = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / den
        return (c - h, c + h)

    def cal(p):
        for c in calib:
            if c["bin"][0] <= p < c["bin"][1] + 1e-9:
                return c
    cands = []
    for i in range(nU):
        for j in np.where(P[i, :nP] >= 0.1)[0]:
            c = cal(P[i, j])
            if c is None or not c["n_pairs"]:
                continue
            lo, hi = wilson(c["n_correct"], c["n_pairs"])
            r = PU[i]; u = pool[j]
            dmag = G.inv(r["P"]["mag"][1], r["P"]["mag"][0], float(u["lon"]), float(u["lat"]))[2] / NM
            dtru = G.inv(r["P"]["true"][1], r["P"]["true"][0], float(u["lon"]), float(u["lat"]))[2] / NM
            cands.append(dict(loss_id=r["loss_id"], ship=r["name"], date=r["date"], grt=r["grt"], report=r["place"],
                              cause=r["cause"], lives_lost=r["lives_lost"], ukho_link=("Reported Sinking record " + r["wreck_id"]) if r["wreck_id"] else "",
                              wreck_id=u["wreck_id"],  # no positions in released tables (A15)
                              sonar_len=u["sonar_len"], first_reported=u["original_d"], d_mag_nm=round(dmag, 2), d_true_nm=round(dtru, 2),
                              raw_p=round(float(P[i, j]), 3), calibrated_p=c["frac"], p_ci95=[round(lo, 2), round(hi, 2)],
                              n_calib=c["n_pairs"], calibrated=c["n_pairs"] >= 10,
                              war_grave_flag=int(r["lives_lost"] or 0) > 0))
    cands.sort(key=lambda c: (-(c["calibrated_p"] or 0), -c["raw_p"]))
    for c in cands:
        p = c["calibrated_p"] or 0
        c["label"] = ("probable archival candidate" if p >= 0.6 and c["calibrated"] else
                      "possible archival candidate" if p >= 0.3 else "below threshold")
    out = dict(q_presence=q_pres, draws=draws, model=dict(zip(["pi", "core_w", "s0c", "s1c", "s0t", "s1t"], map(float, model))), size_model=sm, eta=eta,
               eta_loglik=best[1], n_unmatched_losses=nU, n_unnamed_wrecks=nP, n_split_A=len(PA), n_split_B=len(PB),
               calibration=calib, splitB_top1=top1, n_listed=sum(1 for c in cands if c["label"] != "below threshold"))
    json.dump(out, open(ROOT / "results" / f"q3_summary{tag}.json", "w"), indent=1, default=float)
    if True:  # A14/A16: candidate tables are not written; summaries only
        json.dump(out, open(ROOT / "results" / f"q3_summary{tag}.json", "w"), indent=1, default=float)
        print(json.dumps(out, indent=1, default=float)); return
    if q_pres >= 1:  # A14: frozen q=1 candidate tables are not written (over-stated probabilities)
        print(json.dumps(out, indent=1, default=float)); return
    keys = list(cands[0].keys()) if cands else ["loss_id", "ship", "date", "wreck_id", "raw_p", "calibrated_p", "label"]
    with open(ROOT / "results" / f"candidates_all_scored{tag}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(cands)
    with open(ROOT / "results" / f"candidates{tag}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows([c for c in cands if c["label"] != "below threshold"])
    print(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    a = sys.argv[1:]
    if a:
        main(float(a[0]), int(a[1]), a[2])
    else:
        main()
