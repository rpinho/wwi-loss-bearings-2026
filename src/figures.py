import csv, json, pathlib, sys, numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from q1q2 import points, dist_nm, G, NM
ROOT = pathlib.Path(__file__).resolve().parents[1]
F = {f["properties"]["wreck_id"]: f["properties"] for f in json.load(open(ROOT / "data_raw" / "ukho_wwshipwrecks_all.json"))["features"]}
L = [h for h in csv.DictReader(open(ROOT / "data" / "losses.csv")) if h["lm_status"] == "OK" and h["wreck_id"] and h["w_detected"] == "1" and float(h["range_nm"]) >= 5]
P = points(L)
fig, ax = plt.subplots(1, 3, figsize=(15, 4.6))
offs = np.arange(-40, 40.5, 1.0)
for lab, sel, col in (("1914-16 (n=%d)", lambda r: r["date"][:4] <= "1916", "#ff7f0e"), ("1917-18 (n=%d)", lambda r: r["date"][:4] >= "1917", "#1f77b4"), ("all (n=%d)", lambda r: True, "#333")):
    rows = [r for r in P if sel(r)]
    med = []
    for o in offs:
        d = [dist_nm(G.fwd(float(r["lm_lon"]), float(r["lm_lat"]), float(r["bearing_deg"]) + o, float(r["range_nm"]) * NM)[1::-1], (float(r["w_lat"]), float(r["w_lon"]))) for r in rows]
        med.append(np.median(d))
    ax[0].plot(offs, med, color=col, label=lab % len(rows))
mD = np.mean([r["D"] for r in P])
ax[0].axvline(0, color="grey", ls=":", label="read as TRUE (0°)"); ax[0].axvline(mD, color="#d62728", ls="--", label="IGRF-14 declination (mean %.1f°)" % mD)
ax[0].set_xlabel("rotation added to the reported compass bearing (deg)"); ax[0].set_ylabel("median miss distance to charted wreck (nm)")
ax[0].set_title("A. 1917-18: best-fit rotation = declination; 1914-16: true"); ax[0].legend(fontsize=8)
C = list(csv.DictReader(open(ROOT / "results" / "controls_strict.csv"))); C = [c for c in C if float(c["range_nm"]) >= 5]
t = np.array([float(c["d_true_nm"]) for c in C]); m = np.array([float(c["d_mag_nm"]) for c in C])
mx = 30; ax[1].plot([0, mx], [0, mx], "k:"); ax[1].set_xlim(0, mx); ax[1].set_ylim(0, mx)
ax[1].set_xlabel("miss distance, bearing read TRUE (nm)"); ax[1].set_ylabel("miss distance, bearing read MAGNETIC (nm)")
late = np.array([c["date"][:4] >= "1917" for c in C])
ax[1].scatter(t[~late], m[~late], s=10, alpha=.7, color="#ff7f0e", label="1914-16")
ax[1].scatter(t[late], m[late], s=10, alpha=.6, color="#1f77b4", label="1917-18"); ax[1].legend(fontsize=8)
ax[1].set_title("B. magnetic closer: 1917-18 %.0f%%, 1914-16 %.0f%%" % (100 * np.mean((m < t)[late]), 100 * np.mean((m < t)[~late])))
for tag, lab, x0 in (("", "frozen q=1 (assumes wreck always present; superseded)", -0.2), ("_q08", "q=0.08 (point estimate)", 0.0), ("_q31", "q=0.31 (upper 95% bound)", 0.2)):
    s = json.load(open(ROOT / "results" / f"q3_summary{tag}.json"))
    xs = np.arange(len(s["calibration"])); ys = [c["frac"] if c["frac"] is not None else 0 for c in s["calibration"]]
    ax[2].bar(xs + x0, ys, width=0.2, label=lab)
ax[2].set_xticks(range(5)); ax[2].set_xticklabels(["<.1", ".1-.3", ".3-.5", ".5-.7", ">.7"]); ax[2].set_xlabel("raw assignment probability bin")
ax[2].set_ylabel("observed fraction correct (held-out controls)"); ax[2].set_title("C. Calibration of candidate probabilities"); ax[2].legend(fontsize=8)
plt.tight_layout(); plt.savefig(ROOT / "results" / "fig1_declination_test.png", dpi=150)
print("ok")
