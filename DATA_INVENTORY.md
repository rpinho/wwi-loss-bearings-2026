# Data inventory (checked live 2026-12-12)

Each source lists access, content, whether it carries identification status, and licence.

## Core: one open dataset holds both sides

**UKHO wrecks via EMODnet Human Activities**
- **Access:** WFS `https://ows.emodnet-humanactivities.eu/wfs`, layer `emodnet:wwshipwrecks`, served as GeoJSON. Licence OGL v3, no registration. This open subset settles the UKHO licence question.
- **Size:** 67,391 records worldwide: 26,604 named and 40,787 with `name='n/a'` (unknown). In UK and Irish waters (48–62N, 12W–3E) there are about 21,900 records, about 11,200 of them named.
- **Fields used:** `name`, `date_sunk`, `circumstan` (loss account, e.g. "SUNK BY GERMAN SUBMARINE 30M OFF NEWHAVEN. (LL WW1)"), `surveying_` (survey history with reported positions such as "1917 REPD POSN 37MILES FROM BEACHY HEAD"), `original_s` ("Reported Sinking" = charted only at the reported position, never found), `last_detec` (year of the last sonar detection), sonar length/width, `depth`, `water_dept`, `tonnage`.
- **How it splits:**
  - (a) Named and detected, with a loss account in the text: **controls**.
  - (b) Named "Reported Sinking" positions with no detection: **losses not yet found**.
  - (c) Unnamed and detected: **unidentified wrecks**.
  - Matching (b) against (c) is the core task.
- **Caveat:** `surveying_` looks truncated at about 200 characters. Check this before freezing.
- **Caveat:** UKHO names were partly assigned from the reported positions, so a control set taken from them is circular. Use the strength of the identification (e.g. "CONFIRMED", a diver's ID or a bell mentioned in the text) where the text shows it, and report results with and without that filter.

## Loss reports

- **Wreck Inventory of Ireland (National Monuments Service).** About 18,000 records, mostly before 1946, each with a Lloyd's List citation and a `Source of Co-ordinate` field.
  - CSV (5.9 MB): `https://www.arcgis.com/sharing/rest/content/items/d4b084c880b546fabe38345461b563d2/data`.
  - Licence CC BY 4.0. The bulk CSV needs no terms. the online Wreck Viewer has a terms click-through, so we do not use it.
- **Wikipedia "List of shipwrecks in <month> <year>".** CC BY-SA 4.0, through the MediaWiki API. Coordinates are patchy (e.g. 176 in March 1917). Useful as an independent second loss report.
- **naval-history.net (*British Vessels Lost at Sea*, HMSO 1919, transcribed).** Mostly range and bearing ("40 miles NE by E of …"), which is exactly the class the declination test needs.
  - The site is copyright. The underlying 1919 HMSO text is Crown copyright, now expired.
  - We would extract facts only (ship, date, range, bearing, landmark) and cite the source, at a polite rate. OK to extract facts from it?
- **uboat.net WWI (7,672 hits) and WWII (about 3,500 merchants).** Lat/lon for many entries.
  - robots.txt bars AI crawlers, so it is not used.
- **Lloyd's War Losses.** Print only, copyright. Not usable in bulk.
- **wrecksite.eu.** Subscription. not used.
- **NOAA AWOIS.** Retired, official downloads dead. A northeast-US mirror has 3,167 records (1,059 UNKNOWN). Public domain. A possible third region, later.

## Charted wrecks (other registers)

- **EMODnet `heritageshipwrecks`:** 7,073 records combining SHOM, NMS Ireland, Historic England and the Oxford Roman database. Licence not yet read; check it before use.
- **NOAA ENC Direct WRECKS** (REST, public domain): about 1% of points named, so weak for identification.
- **Netherlands:** RCE "Historische wrakarchieven" (CC0) and Rijkswaterstaat SonarReg (about 30k objects, mostly open). Formats still to check.
- **Norway** (Kulturminner, NLOD) and **New Zealand** (LINZ 50763, possible chart royalty terms): later, if needed. for LINZ terms.
- **Historic England protected wrecks** (Open Data Hub, OGL v3): used to flag designated sites.

## Bathymetry (for checking candidate sizes)

- **INFOMAR** (Ireland, high-resolution multibeam): CC BY 4.0.
- **EMODnet Bathymetry DTM** (about 115 m): CC BY 4.0. Too coarse for wreck sizes; useful only for depth.
- **NOAA NCEI multibeam / BAG**: public domain, US.
- **GEBCO 2024**: free with attribution. Depth only.
- The UKHO sonar length and width fields carry most of the size evidence.

## Geomagnetic models

- **IGRF-14** (1900 onward) via `ppigrf` (MIT). Installed in `.venv` and tested: SW Ireland declination was −19.4° in 1917, −15.1° in 1942 and −2.4° in 2026.
- **gufm1** (1590–1990): `https://geomag.colorado.edu/images/GUFM/gufm1.txt`, needed for losses before 1900.
- **COV-OBS.x2** (1840–2020, with an ensemble, giving declination uncertainty): `https://www.spacecenter.dk/files/magnetic-models/COV-OBSx2/`, read with `chaosmagpy` (MIT).
- **NOAA HDGM:** commercial. not needed, not used.

## Regions, in order of priority

1. UK and Irish waters, Western Approaches and the Channel.
2. Southern North Sea.
3. US Northeast (AWOIS mirror), only if time allows.

## Access decisions taken

1. uboat.net: not used. Its robots.txt bars automated agents.
2. naval-history.net: only facts were extracted (ship, date, range, bearing, landmark), with credit. The pages are not redistributed.
3. The INFOMAR Wreck Viewer, wrecksite.eu, NOAA HDGM and LINZ chart data: not used.
