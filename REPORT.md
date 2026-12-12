# Magnetic or true? WWI HMSO loss bearings tested against 316 charted wrecks

Pre-registration: `FREEZE.txt` (commit 7a5f145) and `FREEZE_AMENDMENTS.txt`. A1–A7 came before any outcome was seen.
A8 onwards came after it, including A10–A15, which answer the first blind referee report (`referee/REFEREE_REPORT_R1.md`).

## 1. Question

The 1919 HMSO list *British Vessels Lost at Sea 1914–18* records most losses as "D miles BEARING from LANDMARK".

McCartney (2022, p. 25) built the largest systematic wreck inventory to date: 273 Irish Sea wrecks surveyed by multibeam. He plotted every such
bearing as true. The convention was rarely stated, an occasional "(mag)" suffix suggested that true was the default, and correcting every
record "would have served no purpose", because records already corrected would then be wrong.

On 12 Dec 2026, a single-wreck case relied on the opposite reading: SS *Vedamore*, in the public GitHub repository byrohan/Vetamore, cited here as prior work. To our knowledge, nobody has tested the
question across many wrecks. We ask: is the reported position closer to the surveyed wreck when the bearing is read as magnetic, rotated by
that year's IGRF-14 declination (−13.6° to −20.3° here; −13.6° to −19.9° for 1917–18)?

## 2. Data (all open)

- **Losses.** HMSO 1919 merchant losses, from the naval-history.net transcription.
  - 2,440 entries; 1,968 give a range and a bearing.
  - 987 of those name a landmark that resolves to a single coastal GeoNames feature within 47–62°N, 12°W–10°E.
  - Landmark rules A1–A6 and A10–A12 are in `FREEZE_AMENDMENTS.txt`. The matches are pinned in `data/landmarks.csv`.
- **Wrecks.** UKHO wreck records via EMODnet (OGL v3). 27,878 in the region, of which 15,217 were detected by sensor or diver.
- **Declination.** IGRF-14, computed at the landmark on the date of loss.

**Controls.** An HMSO loss linked by name and date (±3 days, unique on both sides) to a detected UKHO wreck.
- There are 316 controls; 209 of them are at a range of 5 nm or more.
- Only 8 (4 at ≥5 nm) carry explicit identity evidence in the UKHO text (Tier A). That text is cut off at about 190 characters.

## 3. Results

### 3.1 Pre-registered test (Q1)

In Tier B at ≥5 nm (n = 209), the magnetic reading is closer to the wreck in **70.8%** of cases (exact binomial p = 1.6×10⁻⁹).
- The placebo (the same rotation, applied the wrong way) wins 7.7%.
- Median miss distance: 4.14 nm read as true, 2.81 nm read as magnetic, 7.30 nm for the placebo.

**Frozen decision: NO DETECTABLE EFFECT.** The frozen rule also required Tier A to show f > 0.5. Tier A has 4 cases, split 2–2, and could
never have met that rule. We report the decision as frozen.

Sensitivity checks:
- The frozen "loose" definition of detection: n = 317, f = 0.69.
- Statute instead of nautical miles: f = 0.71.
- A bootstrap over landmark clusters (76 landmarks) gives a 95% CI for f of 0.63–0.78.

### 3.2 The effect depends on the year (post-outcome; `results/robust_r1.json`)

| Losses (≥5 nm) | n | Magnetic closer | Median offset of wreck from reported bearing | Mean IGRF declination | Median miss: true / magnetic (nm) |
|---|---|---|---|---|---|
| 1914–16 | 54 | 42.6% (p = 0.34) | −1.6° | −16.1° | 2.74 / 5.64 |
| 1917 | 72 | 76.4% | −16.4° | −16.2° | 4.54 / 2.11 |
| 1918 | 83 | 84.3% | −17.3° | −16.7° | 4.28 / 2.12 |

- The early and late periods differ: Fisher exact p = 4.6×10⁻⁷.
- In 1917–18, the wreck lies at an angle from the reported bearing that matches that year's declination, and the shift is the same at all ranges.
  - The rotation is in degrees, not miles, so it cannot be explained by a landmark sitting a fixed distance away.
  - The local declination for each loss fits better than a single fixed −16° rotation: it is closer in 58.7% of cases (Wilcoxon p = 0.016).
  - Plotting 1917–18 reports as true leaves them a median **4.4 nm** from the wreck; plotting them as magnetic, **2.1 nm**.
- 1914–16 is a mixture, not a "true" period:
  - Records with surveyed-object evidence (a known least depth or a sonar length) lean magnetic: f = 0.68, n = 22, offset −13.7°.
  - Records without that evidence sit at the true-plotted position: f = 0.25, n = 32, offset −0.4°.
  - The pooled 43% hides this split.

**Is this circular?** Could UKHO have charted these "wrecks" from the same reports? Subsets by period (`results/robust_r1.json`, `r2_by_period_record_type`):

| Subset | 1914–16 f (n, offset) | 1917–18 f (n, offset) |
|---|---|---|
| surveyed-object evidence (least depth known or sonar length) | 0.68 (22, −13.7°) | 0.78 (80, −19.6°) |
| no surveyed-object evidence | 0.25 (32, −0.4°) | 0.84 (75, −16.1°) |
| "filing only" / "not located" text | 0.28 (18, −0.1°) | 0.69 (26, −15.2°) |

- Records that are probably charted reports follow the charting convention of their period: true-plotted early, magnetic-consistent late.
- Records of surveyed objects favour the magnetic reading in both periods.
- **Circularity through UKHO charting conventions cannot be excluded.** Some 1917–18 charted positions may come from sources that already applied
  the magnetic reading. The surveyed-object subset is the cleanest evidence. Naming by proximity also cannot be excluded, because Tier A is too small.

**Where it is weaker.** By bearing quadrant, S–W bearings show f = 0.55 (median offset −11°). East of 0° the effect is f = 0.66
(offset −11.7°, mean declination −14.0°). Both are mainly early-war cases.

**Why do the periods differ?** We have not established it. The obvious hypothesis is a change in how losses were reported or compiled
(Admiralty or HMSO practice, or the source of the positions). It should be checked in the primary sources. McCartney (p. 25) notes that
gyrocompasses, which read true, were commercially available from 1913; they would not explain a change towards magnetic.

### 3.3 Blind recovery (Q2)

With wreck names hidden, does the nearest of 15,217 detected wrecks turn out to be the right one?
- Magnetic reading: 76 of 316. True: 55 of 316. Placebo: 11 of 316. McNemar p = 0.033 over all ranges, and 0.060 at ≥5 nm (53 vs 36 of 209).
- This is modest support. The pool of wrecks is the same one the controls are drawn from.

### 3.4 Candidates for unnamed wrecks (Q3): no candidate reaches the threshold

We scored 578 unmatched losses against 7,923 unnamed detected wrecks. Each loss is placed with the fitted mix of the two readings, pairs are
assigned with Sinkhorn normalisation, and probabilities are calibrated on held-out controls.

- **Frozen version (q = 1).** It assumes every loss's wreck is in the pool. This is wrong, and its "probable" list is not released (A14).
- **How many losses have their wreck in the pool at all? (A8/A13).**
  - Estimated from the excess of unnamed wrecks near each predicted point, against a background from the same landmark and range with the bearing rotated.
  - Result: 8% (95% CI −14% to 31%). Validated on controls, the method returns 0.73 against an ideal 1.0. It is biased low and imprecise,
    so q = 0.31 is not a hard upper bound (rescaled, about 0.42).
  - **The data cannot determine this fraction.**
- **Recalibrated with decoys:**
  - At q = 0.08, no pair reaches calibrated p ≥ 0.1.
  - At the upper bound, q = 0.31, the best pairs reach **17% (95% CI 15–19%)**.
  - Nothing reaches the 0.30 reporting threshold.
  - At q = 0.31 the 0.3–0.5 calibration bin is 12 of 12 correct (Fig. 1C). Those pairs are held-out control pairs; no unmatched loss scores that high.

**No candidate reaches the reporting threshold for any q ≤ 0.31, and q itself is not determined.** No unidentified wreck can be named with confidence from these open records. To name one, an archaeologist would need the wreck's dimensions from
multibeam (UKHO sonar length exists for only some records), a physical identifier, or archival evidence that ties the ship directly to the site.

## 4. What this means

- **For wreck-matching work, as a hypothesis to check in the archives.** For HMSO 1917–18 range-and-bearing reports in British and Irish waters, the
  magnetic reading puts reports nearer to surveyed wrecks. The surveyed objects of 1914–16 lean the same way.
  - Researchers plotting these reports should try both readings, and should check Admiralty and HMSO reporting practice before adopting either.
  - McCartney's true-north convention was chosen for the confined Irish Sea, where he judged the difference small. At about 16° the two readings
    differ by about 0.28 nm per nm of range: about 2.8 nm at 10 nm, and 5.6 nm at 20 nm.
- ***Vedamore*.** UKHO already holds a named *Vedamore* record (11296: "Reported Sinking", acoustic search 1985). It is one of our controls, so
  our pipeline does not test the Vetamore candidate. That candidate's magnetic reading of a 1917 report agrees with what we find for 1917.

## 5. Limitations

- Controls rest on UKHO names. Tier A, the strong-identity check, is too small to settle circularity. The physical and surveyed subsets are only partial answers.
- The year split, the quadrant and longitude results, and the fixed-versus-IGRF test were all done after the outcome was seen.
- Landmark geocoding is automatic. The referee's spot-check found 46 of 50 correct before fixes A10–A12. Errors add noise to both readings equally.
- Only the HMSO 1914–18 merchant list is used. There is no WWII list and no other register. The gufm1 sensitivity check promised in FREEZE was not run (A16).
- One known residual geocoding error remains: "the Start" (1 loss) resolves to the hamlet of Start, about 8 km from Start Point.
- The presence estimate for Q3 is biased and wide, and the Q3 probabilities depend on it.

## 6. Sensitivities and credits

Many of these wrecks are war graves; some are protected under the Protection of Military Remains Act 1986. We use only positions already
published under the OGL. We publish no new positions, no candidate positions and no dive or access information. Please leave these sites undisturbed.

Credit: UKHO and EMODnet Human Activities; HMSO (1919); Don Kindell and naval-history.net for the transcription; GeoNames; IAGA (IGRF-14).
Innes McCartney's inventory-scale method and his published position-error statistics are what this work builds on and tests against.
