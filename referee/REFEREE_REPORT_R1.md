# Referee report: "WWI ship-loss bearings were magnetic: a blind test on 326 charted wrecks"

Scope. I audited ./ only. My scripts and re-fetched data are in `_referee_audit/`. I re-fetched the UKHO layer from the EMODnet WFS: 67,391 features, 27,878 in the region, 15,217 "detected". Both counts match the authors'. I re-fetched the three naval-history.net pages and their SHA-256 hashes match `SHA256SUMS`. I did not re-download the GeoNames dumps. Those are rebuilt daily, so the recorded hashes cannot be reproduced; see NON-FATAL fix 9. I did not fetch the 550 MB SRTM grid.

## 1. Executive assessment

**What holds up.**
- The central empirical result is real and robust. Reading HMSO bearings as magnetic (true = compass + east-positive IGRF declination) puts the reported position closer to the linked, sensor-detected wreck in 70.2% of 218 cases. The exact binomial p is 2.3e-9. The placebo wins 8.3%.
- I re-derived this with my own code. It has an independent bearing parser, a spherical forward-position formula instead of pyproj, and my own ppigrf call. It gives 218, 0.7018, 2.33e-9, 0.0826, with medians of 4.15, 2.92 and 7.29 nm. The bearing parser agrees with the authors' on all 326 controls.
- The measured offset is a rotation, not an artefact. The median angular offset of wreck bearing from reported bearing is −15.8° (circular mean −15.0°; mean declination −16.4°). It is the same size at every range: −14.1° at 5–10 nm, −16.0° at 10–20 nm and −15.8° at more than 20 nm. A coastline or landmark offset would be roughly constant in length, not in angle.
- The pre-registration is real and the authors report a decision that goes against their own narrative.

**What fails or is overstated.**
1. **Headline and title.** "WWI ship-loss bearings were magnetic" is not what was pre-registered and found. The frozen decision is NO DETECTABLE EFFECT. That is partly an artefact of an underpowered Tier A rule, where n=4 and p=1.0 can never support "f>0.5". The authors' presentation is honest in the body but not in the title.
2. **Universality fails.** The effect is strongly heterogeneous by year.
   - 1914–16: f_mag = 0.42 (n=57), median offset ≈ −1°. Median d_true is 2.96 nm and median d_mag is 6.03 nm, so true is better.
   - 1917: 0.75. 1918: 0.85.
   - Fisher test, early vs late: p = 2e-7.
   - Heterogeneity by region is also visible (early west of 3°W: 0.25).
   - So the finding is "1917–18 HMSO bearings behave as magnetic". It is not "WWI bearings". The README does not state this, and the report calls the year pattern "unresolved". The mixture π=0.71 averages two regimes and is not interpretable as a single probability that a report is magnetic.
3. **Circularity is only partly excluded.**
   - Tier A is 4 controls at 5 nm or more. The text fields are truncated at about 190 characters, so the pre-registered circularity filter has essentially no power.
   - My text-based checks all keep f_mag at 0.70–0.75, and none is a clean independent test:
     - non-"filing only/not located" text: 0.75
     - "real survey words": 0.73
     - non-"Reported Sinking" original source: 0.71, p=0.036, n=28
     - sonar length consistent with grt: 0.73–0.75
   - Many "detected" controls are records whose text says "POSN FOR FILING ONLY" or "NOT LOCATED". In those, "acoustic sensor" is the sensor of a failed search. This subset (n=70) does not favour magnetic: f=0.60, median d_true 2.99 vs d_mag 3.54. If anything it argues against UKHO having plotted reports magnetically. The A7 "strict detection" definition therefore still admits non-surveyed positions. 288 of 326 controls have original source "Reported Sinking".
   - Naming-by-proximity (a sonar contact named after a nearby report plotted by the same convention) cannot be excluded with the data used.
4. **Q3 presence estimate is not informative.**
   - n_in = 1286.9 vs background 1249.3, an excess of 3%. q = 0.10 with a 95% CI of −0.12 to 0.33. The "validation" gives 0.74 on controls, which is a failed validation, and rescaling by it is ad hoc.
   - The background ignores spatial gradients in wreck density, such as shipping lanes and the coast. The pseudo-report offsets are fixed at ±30°/±45°.
   - "Only about 10–14% of losses appear to have their wreck in the open record" is therefore not demonstrated. The data cannot exclude 0% or 33–44%. "No wreck can be named (best ~13%)" is honest only as "not at the calibrated confidence under these assumptions".
   - Also, `presence.py` uses 644 unmatched losses (no A9 filter) while Q3 uses 600.
5. **Geocoding errors reach Q3.** Gibraltar (7 losses, "135 miles W from Gibraltar") is geocoded to a Norwegian islet at 58.19N 8.34E. Dunkirk goes to the same Norwegian coast. "Morecambe Lt" goes to the town instead of the lightvessel, about 40 km off. "MineHead" goes to Minehead, Somerset, rather than Mine Head, Waterford. These errors produce spurious Q3 candidates: PORT NICHOLSON in the frozen "probable" list has its position at 57.9N 6.4E, in the North Sea off Norway. The A2 foreign-name rule failed for Gibraltar and Dunkirk.
6. **Stale frozen outputs remain.**
   - `results/candidates.csv` and `candidates_all_scored.csv` still carry "probable archival candidate" at calibrated p=0.9 (CI 0.6–0.98), many with war_grave_flag=True and positions to 0.1°.
   - The report calls them inflated, but the files carry no warning.
   - The 0.5–0.7 and 0.7–1.0 calibration bins are built on 10 and 3 pairs.
   - The q=0.44 sensitivity bin 0.3–0.5 has 16/16 correct, which shows how fragile the binning is.

## 2. Detailed audit

### (a) Pre-registration
- Git order: FREEZE.txt and SHA256SUMS at 7a5f145 (08:27), parser and gazetteer with A1–A6 at 9eff0ca (08:30), linking and q1q2 code at bf45c8a (08:32), first results at ca412ea (08:34). FREEZE.txt is byte-identical to its committed version.
- All of this happened within about 2 hours on one day. The freeze is a self-timestamp with no external registry, so it carries weak evidential weight.
- A1–A6 were plausible pre-outcome refinements. A1–A6 were made on landmark output only, and the code is committed before results. I cannot verify the claim that no wreck data was looked at.
- **A7 was made after "counting records by type", and it changed the primary controls from 445/329 to 326/218.** It was committed before the results, which is acceptable. But it departs from the frozen definition and I could not verify that no distances had been seen. The loose version is reported as a sensitivity result, and the direction is unchanged.
- A8 and A9 are honestly labelled post-outcome. The Q1 decision logic in `q1q2.py` is coded exactly as frozen. The authors report NO DETECTABLE EFFECT despite p=2e-9. This is honest.
- Weakness: the frozen rule is badly designed (Tier A n=4 cannot decide). The freeze also mixes timing; the `data_raw/nh` HTML and the SHA256SUMS entry for `cities15000` are listed under a different path.

### (b) Q1 re-derivation
- Re-derived from `losses.csv` landmark coordinates and wreck links: n=218, f=0.7018, p=2.33e-9, f_anti=0.083.
- Sign convention verified. True = compass + D with D east-positive; D is negative (−13.5° to −20.3°), so the magnetic reading rotates the bearing counter-clockwise. A W bearing (270°) at 50N 5W in 1917 becomes about 253.4°. The placebo rotates the other way, so the sign is not confounded.
- IGRF values for 1917: Fastnet about −19.3°, Channel about −16.6°, North Sea about −16.7°, Irish Sea about −17.5°. These agree with the historical Admiralty variation (roughly 16–20°W). The scan also shows a time trend of 0.2–0.3°/yr, as expected.
- I did not check gufm1.

### (c) Parser, gazetteer, linking
- **Parser.** Quarter-point arithmetic verified against my own independent implementation: 0 mismatches over 326 controls, including the "S by E ½ E" toward-the-cardinal convention. Verified for N-crossing cases. Ranges with fractions parse correctly. Statute vs nautical miles is a sensitivity run; the result is unchanged. 1,968 of 2,440 entries have range and bearing.
- **Gazetteer.** I checked all 219 resolved landmarks by eye and 50 in detail. 46 of 50 are correct. Errors: Gibraltar (n=7) and Dunkirk (n=1) are placed in Norway, and Morecambe Lt (n=1) is placed on the town. "MineHead" (n=4) is ambiguous (Somerset or Waterford), and "Aran Island" is ambiguous. Ten or more further landmarks are "town for lightvessel or headland", for example Scarborough, a town centroid. Mis-geocodes inflate Q3's unmatched pool and add noise to Q1. Positions only matter in Q1 when they mis-link, and the large-outlier controls (BEDALE 156 nm, CANDIDATE 116 nm, FLORRIESTON 75 nm, TANDIL 60 nm) are mis-geocodes or mis-links.
- **Linking.** I spot-checked 32 random links (name equal, date same day, grt equal in all but a few rows). All plausible. 7 of 326 are fuzzy-name links (e.g. MONARSH to MONARCH, STRATHCARRON to STRATH CARRION), which are also plausible. The one-to-one uniqueness rule is sound.
- **Circularity.** UKHO circumstance and survey text cite "(WW1SL)", "(LL WW1)" and "POSN FOR FILING ONLY". This shows UKHO positions of many records are plotted from the same kind of report. The direction of that bias for magnetic vs true is unknown, and the "PA-like" evidence above suggests UKHO plotted them closer to true, not magnetic. So the bias, if any, goes against the finding.

### (d) Alternative explanations
- The clean per-control angular offset is −15.8° and constant over range (above). By bearing quadrant: N–E −15.7°, E–S −16.6°, W–N −15.0°, but the S–W quadrant gives only −6.9°. This is unexplained and may reflect the early-war entries or coastal geometry.
- By longitude: west of 3°W −16.0°, 3°W–0° −16.2°, east of 0° −10.8°, where mean declination is −14.1°.
- A landmark-cluster bootstrap gives f_mag 0.70 (95% CI 0.63–0.77). 17 of 22 landmarks with three or more controls favour magnetic, and only 2 favour true. Dropping any of the top five landmarks leaves f at 0.69–0.71.
- A pyproj versus spherical geodesic difference changes nothing. Coastline geometry and landmark offset would not produce a range-proportional rotation. A selection effect by the UKHO or by detection strategy cannot be excluded (see 3 above).
- The slope of offset on declination across the sample is 0.67 ± 0.61. This is uninformative because D varies by only 7° in the sample. The data cannot distinguish "rotation equals declination" from "constant 16° rotation".

### (e) Q2
- hit@1 is 78 vs 55 (all ranges, McNemar p=0.022) and 56 vs 37 at 5 nm or more (p=0.040). The test is valid but modest. The "blind pool" is the 15,217 detected wrecks, a pool the controls also come from. The top-1 rates (24% vs 17%) are modest. The placebo is 10/326. The Q2 claim holds but is weak.

### (f) Q3
- The size model and the Sinkhorn approach are reasonable. The calibration on controls is sound in design, with decoys from the thinned pool.
- The presence estimator A8 is unsound, as set out in point 4 of the executive assessment. It also assumes a single π (0.82 from split A) although Q1 shows regimes by year. The frozen run gives 17 "probable" and 95 "possible". The A8/A8hi runs give none.
- The downgrade is the right call and the final text is honest in direction. The wording should say "the open record cannot establish this" rather than "only about 10–14% have their wreck in the record". The frozen "probable" files must not ship (see fixes).
- The calibrated p uses bins with n=10 and n=3, which are not calibrated.

### (g) Prior art
- My web searches found no study that systematically tests magnetic against true reading of HMSO bearings. Searches returned a Canmore site record that mentions the 1915 magnetic variation, a sign that the issue is known in local records. Absence of hits is weak evidence. I could not open the McCartney PDF, so I could not verify that he "chose true bearings" or his stated reasons. I could not check the X post (HTTP 402 for the authors too).
- The claim should be "we are not aware of" rather than "no study".
- Authors should consult Admiralty practice. HMSO 1919 itself, Admiralty Hydrographic Dept and Lloyd's convention, and the 1914–16 vs 1917–18 change are the obvious explanation for the heterogeneity, and nobody has checked it in the primary sources.

### (h) Ethics and law
- Only OGL-published UKHO positions and wreck_ids are used. Candidate files round to 0.1° (about 11 km). No dive information is given. War grave and PMRA wording is present, and `war_grave_flag` is set from lives_lost.
- Gaps:
  - The FREEZE promised flags for Historic England designated sites, which are not implemented.
  - `data/ukho.csv`, `results/controls_strict.csv` and `data/losses.csv` redistribute full-precision positions of 27,877 wrecks and of the controls. This undermines the "0.1° only" statement. It is OGL data, so it is legal, but the README should say so, or the bulk table should be trimmed.
  - `candidates*.csv` lists lives lost and ship names next to positions. The stale "probable" files should go.

### (i) Numbers
Checked against the JSON/CSV files and all match:
- 218, 70%, 2e-9, 4.2→2.9 nm, 8%, −16° vs −16.4°
- 96, 74%, 3e-6, placebo 10%
- Q2 78/55/10 (p=0.022), 234/217
- π 71% (65–82)
- 600 and 7,923
- 17 probable and 95 possible
- 13% (9–19), about 20% at q=0.44
- 326, 8 and 4, 1,968 and 1,022, 27,878 and 15,217
- the 17%→24% top-1 rates

Mismatches and minor points:
- The README's "−14° to −20°" is rounded from −13.5° to −20.3°.
- "Wrecks 1914–16 still lean magnetic (0.58–0.65)" in the physical subsets contradicts the PA-like 0.32 only by composition.
- The REPORT's "0.10 (CI −0.12 to 0.33)" comes from 644 losses, not the 600 stated.
- The README title and "Result" paragraph lead with a conclusion the pre-registered rule did not reach.

### (j) Release hygiene
- No local paths or secrets found in text files. `DATA_INVENTORY.md` is an internal working note: it names "Ricardo" and uses "OWNER" asks. It also carries a third-party X handle. The git author is a real name with a GitHub noreply email.
- **There is no LICENSE file**, though the README says "Code: MIT, text CC BY 4.0".
- The three naval-history.net HTML pages (copyrighted transcription) are committed in full, although the README says "facts only".
- `data_raw/ie_wreck_inventory.csv` (5.9 MB, the Irish NMS inventory) is committed but not used by any analysis.
- `run_all.sh` calls `python`, not the venv. Two README claims ("Python 3.11+") are untested here.
- `SHA256SUMS` has a wrong path for cities15000.

## 3. Required fixes

**FATAL (release-blocking, but fixable without redoing the core analysis)**
1. Retitle and re-lead. State: "NO DETECTABLE EFFECT by the frozen rule; a strong post-hoc effect in 1917–18; no effect or reverse in 1914–16." Remove "WWI ship-loss bearings were magnetic" and the π interpretation. Report the year heterogeneity (Fisher p≈2e-7) in the README and the abstract, with the offset by year. Investigate or explicitly flag the cause (change in HMSO or Admiralty convention, UKHO plotting, region).
2. Remove or quarantine the stale frozen candidate files (`candidates.csv`, `candidates_all_scored.csv`) with "probable" labels and p=0.9, or rename them and add a visible "superseded: inflated, do not use" column and header. They include war-grave-flagged records and mis-geocoded ones.
3. Fix the geocoding (Gibraltar, Dunkirk, Morecambe Lt, MineHead and Aran Island ambiguity). Re-run Q1–Q3. Exclude any landmark outside the region. Check whether Q1 changes (it should not).

**NON-FATAL**
4. Replace the A8 claim "only about 10–14% have their wreck in the record" with "cannot be determined; CI includes 0 to ~0.4". Use a background that is matched for density. Do not rescale by the failed validation. Use the same 600 losses in `presence.py` and Q3.
5. Strengthen the circularity test: obtain the full UKHO text, or an independent source of identity (dimensions, wreck IDs from museum or dive sources, Wikipedia or uboat.net positions with permission). Report an explicit "surveyed, not 'filing only'" tier. State plainly that Tier A is n=4.
6. Report the S–W quadrant (−6.9°) and the east-of-0° offset, and test whether a fixed 16° offset fits as well as the IGRF per-case declination.
7. Prior art: reword to "to our knowledge". Verify McCartney's reasoning directly from the PDF and quote it.
8. Release hygiene:
   - add a LICENSE file
   - remove or replace the naval-history.net HTML (keep hashes plus the fetch script)
   - drop the unused Irish inventory
   - scrub `DATA_INVENTORY.md` of personal names, "OWNER" notes and the third-party handle
   - say in the README that full-precision UKHO positions are in `data/ukho.csv`, or trim them
   - implement the Historic England/PMRA flag, or remove the promise from FREEZE
   - fix the SHA256SUMS path
9. Pin GeoNames (archive the extracted subset or the match table `landmarks.csv` with a date) since the dumps change daily.

## Verdict
The primary quantitative result is correct, reproducible and mostly robust, and the authors are honest about the frozen decision. But the headline generalises to a regime (1914–16) where the data point the other way. The circularity filter has no power, the Q3 presence claim is unsupported, and the release still ships superseded "probable" candidates and mis-geocoded entries. This needs revision, not rejection.

VERDICT: REVISE
