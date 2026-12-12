"""Fetch UKHO wrecks (EMODnet Human Activities WFS, OGL v3) in pages, with retries."""
import json, time, sys, urllib.request, urllib.parse, pathlib
OUT = pathlib.Path(__file__).resolve().parents[1] / "data_raw" / "ukho_wwshipwrecks_all.json"
BASE = "https://ows.emodnet-humanactivities.eu/wfs"
PAGE = 5000
feats = []
start = 0
while True:
    q = dict(service="WFS", version="2.0.0", request="GetFeature", typeNames="emodnet:wwshipwrecks",
             outputFormat="application/json", count=PAGE, startIndex=start, sortBy="wreck_id")
    url = BASE + "?" + urllib.parse.urlencode(q)
    for attempt in range(8):
        try:
            raw = urllib.request.urlopen(url, timeout=300).read()
            d = json.loads(raw)
            break
        except Exception as e:
            print("retry", start, attempt, str(e)[:80], flush=True); time.sleep(20 * (attempt + 1))
    else:
        sys.exit("failed at %d" % start)
    got = d["features"]; feats += got
    print(start, len(got), flush=True)
    if len(got) < PAGE: break
    start += PAGE; time.sleep(3)
json.dump({"type": "FeatureCollection", "features": feats,
           "source": BASE + " emodnet:wwshipwrecks (UKHO data, OGL v3)",
           "fetched": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}, open(OUT, "w"))
print("total", len(feats))
