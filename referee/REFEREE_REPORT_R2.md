# Referee report (round 2): "Magnetic or true? Testing WWI ship-loss bearings against 316 charted wrecks"

Scope: I worked only inside `./`, with scripts and data in `_referee_audit/`.
- I re-fetched the UKHO layer from the EMODnet WFS: 67,391 features, 27,878 in the region, 15,217 "detected". These match the authors' counts.
- I re-fetched the three naval-history.net pages, one request every 6 s. All three SHA-256 hashes match `SHA256SUMS`.
- I re-downloaded the GeoNames dumps. They change daily, so I used them only as a cross-check.
- I did not fetch SRTM15+.
- I wrote my own parser, linker and Q1/Q2 code from FREEZE.txt: `p1.py`–`p5.py`. I used the authors' pinned `landmarks.csv` coordinates after checking them by hand (see (c)).

## 1. Executive assessment

**What holds up.**
- **Q1 is reproduced exactly from independent code.**
  - My bearing parser reads 2,440 entries and 1,969 with range and bearing. The authors have 1,968.
  - Linking gives 316 controls and 209 at ≥5 nm. IGRF-14 comes from my own ppigrf call, with positions from my own spherical formula.
  - The magnetic reading is closer in f = 0.7081 of cases, binomial p = 1.58×10⁻⁹. The placebo wins 0.0766. Medians are 4.13 / 2.79 / 7.28 nm for true / magnetic / placebo.
  - These match `results/q1q2.json` (0.7081, 1.58e-9, 0.0766).
- **The sign convention is correct.** True = compass + east-positive D. D is −13.5° to −20.3°, so the magnetic reading rotates the bearing counter-clockwise. The placebo is therefore the opposite rotation.
- **Round 1 was answered honestly.**
  - The authors re-led on the frozen decision, NO DETECTABLE EFFECT.
  - They fixed the geocoding (Gibraltar, Dunkirk, Mine Head, Morecambe Lt now excluded) and re-ran everything.
  - The frozen q=1 candidate tables are withdrawn, and LICENSE files are added.
  - The raw HTML and the unused Irish inventory are removed, and the presence wording is toned down.
- **Q2 is reproduced.** hit@1 is 76 vs 55 (all ranges) with McNemar p = 0.033, and 53 vs 36 at ≥5 nm with p = 0.060. Both match the report.
- **The 1917–18 rotation is real in the data.**
  - Median angular offset is −17°, and it is stable across ranges (−16.7°, −17.1°, −17.7° at 5–10, 10–20 and >20 nm).
  - Dropping the top-5 landmarks leaves f = 0.81. Excluding all 3 tonnage-mismatched links leaves 0.709. Excluding >30 nm outliers leaves 0.707.
  - A range-proportional rotation is not produced by coastline or landmark offset.

**What fails or is overstated.**
1. **The 1914–16 "true bearings" claim is not supported, and the "circularity" argument pools away a contradiction.** This is the main new finding of this round. See (d) and Fix 1.
2. **Q3 wording ("No unidentified wreck can be named") rests on a presence estimate that the authors' own validation shows is biased low.** The "upper bound" q = 0.31 is not an upper bound. See (f).
3. Minor numeric and release-hygiene slips (see (i), (j)).

No FATAL item from round 1 remains. I find no new FATAL item, but Fix 1 is a serious wording and evidence problem.

## 2. Detailed audit

### (a) Pre-registration
- Git order:
  - `7a5f145` FREEZE.txt, 08:27.
  - `9eff0ca` parser, gazetteer and A1–A6, 08:30.
  - `bf45c8a` linking and q1q2 code, 08:32.
  - `ca412ea` first results, 08:34.
  - `fb9afe9` A8/A9, 08:50.
  - Later commits are R1 fixes.
- FREEZE.txt has a single commit and was never edited.
- It is a self-timestamp, with no external registry. The whole project took about 2 hours. It carries weak evidential weight, but it is real, and the order is coherent.
- A1–A7 predate the first results commit. A7 changed the control definition before any distance was computed (326 vs 445 controls); I cannot verify "before any distance" beyond commit order. The loose definition is reported (f = 0.688).
- A8/A9 and A10–A15 are labelled post-outcome. A10–A12 changed the controls (326 → 316) after seeing results, but the direction is unchanged. This is disclosed.
- The frozen rule could never be satisfied: Tier A has n = 4 at ≥5 nm, split 2–2. The decision is correctly reported as NO DETECTABLE EFFECT, and the authors say so.
- Not done: the gufm1 sensitivity check, which FREEZE promised. The REPORT admits this.

### (b) Q1 re-derivation
See the executive assessment. My independent numbers are n = 209, f = 0.7081, p = 1.58e-9, f_anti = 0.0766.
- Compass points: I checked "S by E ½ E" = 163.125°, "E ¾ N" = 81.56°, "NNW ¼ W" = 334.69° and "N ½ W" = 354.4°.
- IGRF values for 1917–18 in these waters, about −16° to −20°, agree with the historic Admiralty chart variation of about 16–20°W.
- My D range for the primary set is −13.58° to −20.32°. README and REPORT say "−13.6° to −19.9°", which is the 1917–18 subset only (`late_fixed16_vs_igrf.D_range`). This is a minor misstatement.

### (c) Parser, gazetteer, linking, circularity
- **Parser.** Independent implementation: 0 differences in the 316 controls' bearings and ranges. The count differs by one entry (1,969 vs 1,968), which is immaterial.
- **Gazetteer.** I reviewed all 204 OK landmarks and checked more than 100 against my own geographic knowledge.
  - Examples checked: Bishop Rock, Fastnet, Ushant, Flamborough Head, Tory Island, Beachy Head, Trevose Head, Portland Bill, Smalls, Tuskar, Muckle Flugga, Skelligs, Eddystone, Anvil Point, Kish and Codling LV, Shipwash LV, Kentish Knock, Corton LV, Tearaght, Skerryvore, Longships, Casquets, Les Hanois, Runnelstone, Godrevy, Pendeen, Old Head of Kinsale, Girdleness, Rattray Head, Bell Rock, and others.
  - All are correct to within a few km. One mismatch: "the Start" resolves to the hamlet Start (50.29N, 3.67W), about 8 km from Start Point lighthouse. It is a single case.
  - Town and shoal centroids (Scarborough, Lowestoft, Kish Bank, Kentish Knock) are not the precise light positions. This adds noise equally to both readings.
  - High-n exclusions (Start Point, Wolf Rock, Owers LV, Mine Head, Gibraltar) are conservative. Whitby is dropped as "FOREIGN" because of Whitby, Ontario. That is over-conservative but harmless.
- **Linking.** I spot-checked 36 random links (name, grt, same-day date): all correct. Across all controls, tonnage agrees within 25% in 312 of 315. The three exceptions are LUSITANIA (396 vs 30,396), HESPERIAN (920 vs 9,599) and NORFOLK COAST (782 vs 982). Excluding them leaves f = 0.709. The big outliers (CANDIDATE 116 nm, FLORRIESTON 75 nm, HESPERIAN) are genuine bad reports or bad UKHO positions, not parser errors.
- **Circularity.** Not excluded. See (d).

### (d) Alternative explanations
I tested the following. Everything uses my own controls.

| Check | Result |
|---|---|
| Geodesic (pyproj vs spherical) | Same result |
| Range dependence of the offset (1917–18) | Constant in degrees: −16.7°, −17.1°, −17.7° |
| Landmark dependence | Top-5 dropped: f = 0.81. LV landmarks are weaker (0.67, n = 18) but not null |
| Offset vs local D | Slope 0.18 ± 1.5, p = 0.9. The data cannot distinguish IGRF from a fixed −16° |
| Time trend, 1917-01 to 1918-12 | f = 0.52 (n = 21) in 1917 H1 → 0.86 / 0.83 / 0.90 afterwards |

**New problem: the year split is partly a UKHO-record-type split.**
- In 1914–16 (n = 54) the "true" signal is concentrated in records without surveyed-object evidence.
  - Records with least depth known: n = 22, f = 0.68, median offset −13.7°. That is magnetic.
  - All other early records: n = 32, f = 0.25, offset ≈ 0°. That is true.
  - Fisher p = 0.002.
  - The authors' own `surveyed_not_filing_only` for 1914–16 gives n = 36, f = 0.50, offset −5.1°. Their sonar-length subset gives n = 18, offset −13.7°.
- So "1914–16 reports are consistent with true bearings" (README, REPORT §3.2, §4) is not established. A mixture of true-plotted UKHO report records and genuinely surveyed wrecks fits better.
- **The "filing only" argument hides this.** REPORT says the filing-only / not-located subset "shows no effect (f = 0.52, n = 44)" and that "any circularity would bias against the magnetic reading". That number pools the two periods.
  - By period, with my regex: 1917–18 n = 26, f = 0.69, offset −15.2°. 1914–16 n = 19, f = 0.26, offset +0.1°.
  - In 1917–18, UKHO-plotted-looking records sit at the magnetic position. So either UKHO's plots are not simply true plots of the HMSO text, or they plot by a year-dependent source convention.
  - Either way, the "circularity can only bias against magnetic" reasoning is not demonstrated. The honest statement is that the effect cannot be separated from how UKHO obtained its records. Tier A (n = 4 at ≥5 nm) cannot help.
- The 1917 H1 transition (f = 0.52, n = 21) looks gradual rather than a sharp 1916/17 break.

### (e) Q2
- Reproduced: 76 vs 55 (p = 0.033), and 53 vs 36 at ≥5 nm (p = 0.060).
- The test is valid but modest. The authors report it as modest. The ≥5 nm result is not significant at 0.05, and the report says so.

### (f) Q3
- The size model and the Sinkhorn design are reasonable. Calibration on held-out controls is sound in design. Candidate tables carry no positions (A15).
- **The presence estimator (A8/A13) is not sound.**
  - q = 0.078, 95% CI −0.14 to 0.31, which means the data are consistent with 0.
  - The control validation returns 0.73 where 1.0 is the ideal, so the estimator is biased low.
  - The authors dropped the rescaling. That is defensible, but then the "upper bound" q = 0.31 is the upper CI of a downward-biased estimator, and the rescaled value would be about 0.42.
  - The pseudo-report background ignores spatial density gradients.
- **Is "no wreck can be named (best ~13% → now 17%)" honest?**
  - It is accurate as "under q ≤ 0.31 no pair reaches the 0.30 threshold".
  - It is too strong as the unconditional headline "No unidentified wreck can be named". The README and REPORT body say the presence fraction is undetermined, but the section heading and bold summary do not.
  - At q = 0.31 the 0.3–0.5 bin is 12/12 correct. That means well-fitting pairs do exist among controls, and none of the 578 unmatched losses reaches that bin. That is informative, and it is honestly stated.
- Frozen q = 1 "probable" candidates: withdrawn (A14). Only the summary is kept. This is the right downgrade.
- `results/candidates_all_scored_q31.csv` still lists 193 ship-to-wreck_id pairs, each at calibrated p = 0.169, labelled "below threshold", with a `war_grave_flag` column (e.g. HAZELWOOD, 32 lives lost, d_mag = 0.5 nm). No positions are given, but it is a named pairing. See Fix 6.
- `results/candidates_q31.csv` is a header-only file with stale `lat_0p1,lon_0p1` columns. It is cosmetic, but it contradicts A15.

### (g) Prior art
- My web search found no study that systematically tests magnetic against true reading of HMSO or Admiralty loss bearings. That is weak evidence of absence.
- The McCartney (2022) open-access PDF exists at eprints.bournemouth.ac.uk/37818. The authors say they quote p. 25 directly. My fetch of that page was blocked by bot protection, so I could not verify the quote independently.
- "To our knowledge" is the right hedge. The REPORT also states that gyrocompass availability (1913) would not explain the shift.
- Not done: checking Admiralty and HMSO compilation practice in primary sources. This is the obvious explanation for any real convention change, and it is stated as open.

### (h) Ethics and law
- Only positions already published under the OGL are used.
- No candidate positions are released, there is no dive or access information, and the war-grave and PMRA notices are present.
- `data/losses.csv` carries full-precision positions of the 316 controls' named wrecks. This is legal under OGL. The README states it, but it contradicts the headline "we publish no positions" less than it first appears. It should read "no new positions".
- The Historic England flag promise is withdrawn (A15). That is acceptable because no candidates are published.
- The remaining named pairing file is addressed in Fix 6.

### (i) Numbers
Checked against the results files: 316 / 209 / 70.8% / 1.6e-9 / 7.7% / 4.14 → 2.81 / 4.1 → 2.8 nm; year table (54 / 72 / 83; 42.6 / 76.4 / 84.3%); Fisher 4.6e-7; fixed-vs-IGRF 58.7% and p = 0.016; 74 sonar (0.78); 129 surveyed (0.83); cluster-bootstrap CI 0.63–0.78 with 76 landmarks; Q2 76/55/11 and 53/36; 578 / 7,923; q = 0.08 with CI −14 to 31%; 17% with CI 15–19; 2,440 / 1,968 / 987; 27,878 / 15,217. All match.

Slips:
- "−13.6° to −19.9° here" is the 1917–18 range. The primary-set range is −13.6° to −20.3°.
- The README table says "Fisher p = 5×10⁻⁷", and REPORT says 4.6×10⁻⁷. Both round from the same value.
- The README's list of "other checks" cites 83% for the "surveyed" subset, which is the 1917–18 figure. The label is clear in the text, but the all-years 0.76 is not given.

### (j) Release hygiene
- No local paths or secrets were found. The LICENSE (MIT) and LICENSE-docs (CC BY 4.0) files are present and consistent with the README.
- `LICENSE` carries the author's full name. The git author is a real name with a noreply email. This is a deliberate attribution.
- `PRIOR_ART.md` still contains a third-party X handle and the Vetamore GitHub user, which are personal identifiers of a named third party. The REPORT also names "byrohan/Vetamore". Consider removing the handles or confirming that naming is intended.
- `data/ukho.csv` is gitignored and `data_raw/` raw files are not shipped. This is correct.
- `SHA256SUMS` lists the cities15000 and countryInfo hashes, which cannot be reproduced. The landmark table pins the results.
- `run_all.sh` uses `${PY:-python3}`. I did not run it in full.

## 3. Required fixes

**FATAL:** none.

**NON-FATAL (serious, should be done before release)**
1. **Rewrite the 1914–16 claim.** Replace "for 1914–16 the reports are consistent with true bearings" (README, REPORT §3.2 and §4) with "early records are a mixture. Surveyed or depth-known records lean magnetic (n = 22, f = 0.68, offset −13.7°). Records without surveyed-object evidence sit at the true position (n = 32, f = 0.25), consistent with UKHO having charted true-plotted reports." Report the subsets by period, not pooled.
2. **Fix the filing-only argument.** Report the filing-only subset by period (1917–18: n ≈ 26, f ≈ 0.69, offset ≈ −15°; 1914–16: n ≈ 19, f ≈ 0.26). Delete or qualify "any circularity would bias against the magnetic reading". State plainly that circularity through UKHO charting conventions cannot be excluded.
3. **Recommendation in §4** ("1914–16 reports appear true; plot 1917–18 as magnetic") should be rephrased as a hypothesis for archival checking, not as guidance.
4. **Q3 headline.** Change "No unidentified wreck can be named" to "No candidate reaches the reporting threshold under q ≤ 0.31, and q is not determined". Note that q = 0.31 is not an upper bound given the 0.73 validation (rescaled about 0.42).

**NON-FATAL (minor)**
5. Correct the declination range of the primary set to −13.6° to −20.3°, and give the 1917–18 range separately.
6. Remove `results/candidates_all_scored_q31.csv`, or strip the ship names and `war_grave_flag`. Delete the stale header-only `candidates_q31.csv`, which still has lat/lon column names.
7. Run the gufm1 sensitivity check that FREEZE promised, or state in FREEZE_AMENDMENTS that it is dropped.
8. Remove or justify the third-party handles in PRIOR_ART.md and REPORT §1.
9. Say "no new positions" instead of "no positions" in the ethics paragraph, since the full-precision positions of the controls' wrecks are in `data/losses.csv`.
10. Fix "the Start" (hamlet vs lighthouse) or drop it.

## Verdict
The central quantitative result is correct, independently reproduced, and reported against the authors' own pre-registered decision. The round 1 problems are fixed. What remains is an over-interpretation of the early-war data (the heterogeneity is partly a UKHO record-type artefact that the pooled "filing-only" statistic hides) and an over-strong Q3 headline. These are fixable by rewording and by reporting the subsets by period, without re-running the core analysis.

VERDICT: REVISE
