"""Cut the region (45-64N, 14W-12E) from SRTM15+ V2.7 1-arcmin topo_27.1.nc into data/topo_region.npz."""
import sys, pathlib, numpy as np, netCDF4 as nc
ROOT = pathlib.Path(__file__).resolve().parents[1]
d = nc.Dataset(sys.argv[1]); lon = d["lon"][:]; lat = d["lat"][:]
i = np.where((lon >= -14) & (lon <= 12))[0]; j = np.where((lat >= 45) & (lat <= 64))[0]
z = d["z"][j.min():j.max() + 1, i.min():i.max() + 1]
np.savez_compressed(ROOT / "data" / "topo_region.npz", lon=lon[i.min():i.max() + 1], lat=lat[j.min():j.max() + 1], z=np.asarray(z, dtype=np.float32))
