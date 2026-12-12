#!/bin/sh
# Fetch the remaining public inputs. Run from the repo root. Hashes as of 2026-12-12: data_raw/SHA256SUMS
set -e
mkdir -p data_raw/nh data_raw/geonames data
for p in WW1LossesBrMS1914-16 WW1LossesBrMS1917 WW1LossesBrMS1918; do
  curl -s -A "Mozilla/5.0 (open-science research; polite single fetch)" -o data_raw/nh/$p.htm https://www.naval-history.net/$p.htm; sleep 5
done
for c in GB IE FR NL BE NO DK DE IM JE GG; do curl -s -o data_raw/geonames/$c.zip https://download.geonames.org/export/dump/$c.zip; (cd data_raw/geonames && unzip -oq $c.zip -x readme.txt); done
curl -s -o data_raw/geonames/cities15000.zip https://download.geonames.org/export/dump/cities15000.zip && (cd data_raw/geonames && unzip -oq cities15000.zip)
curl -s -o data_raw/geonames/countryInfo.txt https://download.geonames.org/export/dump/countryInfo.txt
# SRTM15+ V2.7 1-arcmin grid (Scripps, topex.ucsd.edu) for the coastal check; set TOPO=/path/to/topo_27.1.nc if already local
TOPO=${TOPO:-data_raw/topo_27.1.nc}
[ -f "$TOPO" ] || curl -s -o "$TOPO" https://topex.ucsd.edu/pub/global_topo_1min/topo_27.1.nc
"${PY:-python3}" src/extract_topo.py "$TOPO"
