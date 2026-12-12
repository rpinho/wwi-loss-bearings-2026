# Response to referee round 1

FATAL 1, retitle and re-lead: done. The title is now "Magnetic or true?". The frozen NO DETECTABLE EFFECT leads.
- The year split (1914–16 43%; 1917 76%; 1918 84%; Fisher p=4.6e-7) is in the README and in REPORT §3.2, with offsets by year.
- The π interpretation is removed from the headline.
- The cause is flagged as not established (a change in reporting practice is the hypothesis).

FATAL 2, stale candidate files: frozen q=1 tables are no longer written or released (A14). Released candidate tables carry no positions (A15).

FATAL 3, geocoding: A10 (every coastal homonym within 15 km), A11 ("Lt" means sea features only) and A12 (names that differ only by spacing).
- Gibraltar, Dunkirk and MineHead/Mine Head are now AMBIGUOUS. Morecambe Lt is UNRESOLVED. Everything was re-run.
- Q1: 218 -> 209 controls, f 0.702 -> 0.708.

NON-FATAL
4. Presence wording: "cannot be determined (8%, CI -14% to 31%)". The validation rescale is dropped. The same 578-loss set is used in presence and Q3 (A13).
   Q3 is run at q=0.08 and q=0.31; neither produces a listed candidate.
5. A "surveyed, not filing-only" tier is reported (1917–18: 0.83, n=129), and so is the filing-only subset (0.52). Tier A n=4 is stated.
   No independent identity source was added (uboat.net bars automated access).
6. S–W quadrant (0.55, −11°) and east of 0° (0.66, −11.7°) are reported. Fixed −16° vs IGRF per case: IGRF closer in 58.7% (Wilcoxon p=0.016).
7. Prior art now reads "to our knowledge". McCartney's reasoning is quoted from p.25 of the open-access PDF.
8. Hygiene:
   - LICENSE (MIT) and LICENSE-docs (CC BY 4.0) added.
   - naval-history.net HTML and the unused Irish inventory removed from the repo.
   - DATA_INVENTORY scrubbed.
   - data/ukho.csv no longer shipped; the README notes full-precision named positions in data/losses.csv.
   - The Historic England flag promise is withdrawn (A15).
   - SHA256SUMS paths fixed.
   - run_all uses ${PY:-python3}.
9. GeoNames is pinned via data/landmarks.csv (stated in the README).
Not done: gufm1 sensitivity (stated in Limitations); checking Admiralty practice in primary sources (stated as open).
