# Prior art: declination-corrected matching of loss reports to unidentified wrecks

Written 2026-12-12, before any matching. Sources are linked inline.

## 1. The prompt: SS Vedamore and "GPT-6.3 Astra"

- An X post of 12 Dec 2026 announced the work below. X returned HTTP 402 to the fetcher, so the post and its replies are unread.
- Repo: https://github.com/byrohan/Vetamore. One commit, created 2026-12-12. The code has no licence. INFOMAR data is credited CC BY 4.0 and UKHO data OGL v3.
- What the repo did, for one wreck:
  - **Loss report:** the captain's account in a US diplomatic telegram of 13 Feb 1917 (FRUS 1917 Supp 1, doc 132): "20 miles south Bull Rock, 20 miles west Fastnet".
  - **Correction:** read the two bearings as magnetic, with IGRF-14 declination (−19.3° at Fastnet, −19.7° at Bull Rock, via ppigrf). The two 20 nm endpoints are 18.44 km apart if the bearings are true and 1.26 km apart if they are magnetic.
  - **Search:** four readings were tested (true or magnetic × nautical or statute miles), and the best-fitting one was kept.
  - **Match:** in the GSI/INFOMAR wreck inventory (608 records), the nearest unnamed wreck (survey KRY21_03) is 2.81 km away; the runner-up is 10.75 km. Its footprint is 140 × 20 m against the ship's 136.6 × 14.6 m. A UKHO 1953 salvage position lies 1.49 km from the site; a 1969 account lies 19.35 km from it.
  - **No control wrecks.** The repo states that the result is a candidate, not an identification.
- **Our reading:**
  - "Reconstructed earth's magnetic field" overstates the work: it was a single IGRF lookup.
  - The idea underneath is sound and specific. A position given as a compass bearing and distance from a landmark is biased by that year's declination, which in WWI SW Ireland was about 19–20°W. That shifts a 20 nm report by about 6.7 nm (≈12 km).
  - The weakness is that one case, with the reading chosen after the fact from four options, cannot tell a real effect from a lucky fit.

## 2. Practice: how wrecks are normally identified

- **McCartney, *Echoes from the Deep* (Sidestone 2022), the Bangor University / Prince Madog Irish Sea programme.** Free PDF: https://eprints.bournemouth.ac.uk/37818/. This is the closest prior art: systematic matching at scale.
  - **Survey:** every one of the 273 UKHO-charted wrecks deeper than 21 m in about 7,500 nm² was surveyed by multibeam in 2020.
  - **Phase 1:** each UKHO wreck card was checked against the measured size of its wreck. 110 of 273 were amended, and the number of UNKNOWN wrecks rose from 101 to 161.
  - **Phase 2:** wrecks were matched to a GIS database of loss records (Lloyd's *War Losses*, Board of Trade casualty returns, Larn, the U-boat war diaries) using dimensions, position and archival accounts. 129 of the 161 were named, leaving 32 UNKNOWN. 21 recorded losses in the area matched no wreck.
  - **Position error (Table 4.1):** the recorded loss position lies a mean of 5.2 nm (median 4.5 nm) from the matched wreck. For previously CONFIRMED wrecks it is a mean of 4.5 nm (median 2.2 nm), with a range up to 34.9 nm. For comparison, the Jutland 1916 wrecks lie a mean of 3.5 nm from their recorded positions (McCartney 2016).
  - **Declination (p. 25):** he explicitly chose not to correct. Every range and bearing was plotted as true, because the convention was rarely stated and an occasional "(mag)" suffix implied that true was the default. In his words, correcting every record "would have served no purpose". He added that in the confined Irish Sea the distances would not make a significant difference. He also notes that gyrocompasses, which read true, were commercially available from 1913.
  - **UK-wide extrapolation:** about 59% of the roughly 6,239 offshore wrecks in the UK EEZ would be UNKNOWN, about 3,700 wrecks.
- **English Channel U-boat wrecks (McCartney):** 26 of 63 were "mystery" sites. The official attribution of which boat sank where was 36–57% right, depending on the period. https://eprints.bournemouth.ac.uk/37816/
- **NOAA/BOEM *Norlindo* (Gulf of Mexico):** across 15 confirmed sinkings, the U-boat war-diary (KTB) grid square usually beat the American reported position, and most American positions were more than 10 nm out. No declination correction was made. https://oceanexplorer.noaa.gov/explorations/21norlindo/features/methodology.html
- **UKHO:** wreck cards are graded CONFIRMED, (PROBABLY) or (POSSIBLY), and many identifications came from divers. The wreck section stopped answering outside enquiries in 2011. A subset is re-served openly through EMODnet under OGL v3 (see DATA_INVENTORY.md).
- **NOAA AWOIS:** retired in 2016 and replaced by ENC WRECKS, in which about 1% of points carry a name.
- **Ireland (GSI/INFOMAR, National Monuments Service):** about 480–608 surveyed wrecks against about 18,000 recorded losses.
- **Historic England "Unpath'd Waters":** links loss, build and seabed records; it publishes no matching statistics. https://historicengland.org.uk/research/current/discover-and-understand/coastal-and-marine/unpathd-waters/
- **Wrecksite.eu, uboat.net, MSDS Marine, Wessex Archaeology, Sea War Museum Jutland:** identify wrecks case by case from archives, survey and diving. We found no published matching statistics from them.
- **Machine learning:** the published work detects wrecks in bathymetry (Southampton 2025, https://eprints.soton.ac.uk/504110/; ShipwreckFinder, https://arxiv.org/abs/2509.21386). It does not link wrecks to loss records.

## 3. Has declination-corrected matching been done at scale?

**Not to our knowledge.** The main programme (McCartney 2022) considered a blanket correction and rejected it, because the bearing convention of each record is unknown. *Vedamore* (2026-12-12) is a single, uncontrolled case. We found no study that measures whether WWI/WWII range-and-bearing loss reports read better as magnetic or as true.

## 4. Verdict: proceed, with the question reframed

The open, testable question is McCartney's own: **for loss reports given as a range and bearing from a landmark, does reading the bearing as magnetic (using that year's declination) bring the reported position closer to the confirmed wreck than reading it as true?**

- This can be measured directly on named, surveyed wrecks before any candidate is proposed. If the answer is yes for a class of records (by period, source or region), the correction is justified for that class. Only then do we search the corrected areas for UNKNOWN wrecks.
- If the answer is no, that is a publishable negative result that supports McCartney's choice, and the candidate list is built without the correction.
- **Scope:** UK and Irish waters plus the southern North Sea. This is where the open UKHO-via-EMODnet layer (OGL v3) carries both named and unnamed wrecks, the reported-sinking history text, and the dates.
- **Not duplicated:** McCartney's Irish Sea box, 32 UNKNOWN wrecks that he already worked through. We report overlap with it as a cross-check, not as a new result.

## 5. Sensitivities, carried into every step

- Many of these sites are war graves. Wrecks designated under the UK Protection of Military Remains Act 1986 and the Protection of Wrecks Act 1973 are protected.
- We use only positions already published under an open licence (UKHO/EMODnet OGL, the Irish NMS CC BY inventory). We publish no position that is not already public, and nothing that encourages diving.
- We credit the archives (UKHO, NMS Ireland, INFOMAR/GSI, Lloyd's, the HMSO lists) and the descendants' and researchers' sites we rely on (uboat.net, naval-history.net, Irish Wrecks Online).
- A match is an "archival candidate" with a stated probability, never an identification. Confirming an identity needs physical evidence such as a bell or a builder's plate.
