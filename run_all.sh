#!/bin/sh
# Full pipeline, in order. Python 3.11+ with: ppigrf numpy pandas pyproj scipy netCDF4 matplotlib
set -e
"${PY:-python3}" src/fetch_ukho.py            # UKHO wrecks via EMODnet WFS (OGL v3), ~93 MB
sh src/fetch_other.sh               # HMSO transcription, GeoNames, SRTM15+ cut
"${PY:-python3}" src/parse_hmso.py            # data/hmso_losses.csv
"${PY:-python3}" src/gazetteer.py             # data/landmarks.csv
"${PY:-python3}" src/link.py                  # data/ukho.csv, data/losses.csv
"${PY:-python3}" src/q1q2.py                  # results/q1q2.json, results/controls_strict.csv   (Q1, Q2)
"${PY:-python3}" src/explore_rotation.py      # results/explore_rotation.json (exploratory)
"${PY:-python3}" src/robust_physical.py       # results/robust_physical.json (post-outcome robustness)
"${PY:-python3}" src/robust_r1.py             # results/robust_r1.json (referee R1 robustness: year, quadrant, fixed vs IGRF)
"${PY:-python3}" src/q3.py 1.0 1 ""           # frozen Q3 (q=1): calibration summary only (A14)
"${PY:-python3}" src/presence.py              # results/presence_q.json (A8)
"${PY:-python3}" src/q3.py 0.08 10 _q08       # Q3 at the presence point estimate
"${PY:-python3}" src/q3.py 0.31 10 _q31       # Q3 at the upper 95% bound
"${PY:-python3}" src/figures.py               # results/fig1_declination_test.png
