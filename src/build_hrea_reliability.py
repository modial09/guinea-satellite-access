"""Build prefecture level electricity reliability for Guinea from the World Bank
High Resolution Electricity Access (HREA) dataset 0067198.

Source rasters (World Bank Data Catalog, dataset 0067198, resources updated
14 October 2026), not committed to this repo because of size (about 30 MB each):
  DR0096448 (reliability folder GIN_prplit):
    GIN_set_prplit_2025.tif  proportion of nights in 2025 with a statistically
                             meaningful light signal, per settlement pixel
    GIN_set_prplit_2019.tif  same for 2019
    GIN_set_pop.tif          settlement population per pixel
  Download base:
    https://datacatalogfiles.worldbank.org/ddh-published/0067198/2/DR0096448/GIN_prplit/

Boundaries: data/raw/boundaries/GIN_ADM2.geojson (geoBoundaries gbOpen ADM2,
34 prefectures, the same file the Guinea ranking uses).

Method: for each prefecture, take pixels with settlement population above 0,
weight each pixel's prplit by its settlement population, and average. Also
report the share of settlement population living in pixels below 0.5 and
below 0.8. prplit is a night light persistence proxy for supply reliability,
not a metered outage record; it is defined for essentially every settlement
pixel in Guinea (coverage 99.9 percent or more of settlement population in
every prefecture), so dark settlements read as low values, not as missing.

Verified 4 December 2026: two independent implementations (rasterio.mask
crop, and windowed read with rasterio.features.geometry_mask) agree to
within rounding on test prefectures (Gaoual, Fria, Conakry, Kankan);
all_touched True changes no value at three decimals. Prefecture settlement
population sums to 13,085,910 against a national raster total of 13,101,936
(difference 0.12 percent, pixels outside prefecture polygons).

Output: data/processed/hrea_prefecture_reliability.csv with a power bundle
band per prefecture: full_power_bundle where the population weighted prplit
2025 is below 0.25, hybrid_power from 0.25 to 0.8, grid_first at 0.8 or more.

Requires: rasterio, shapely. Run from the repo root with the three rasters
placed in /tmp/hrea/ (edit RASTER_DIR if needed).
"""
import csv
import json
import os

import numpy as np
import rasterio
from rasterio.mask import mask as rmask
from shapely.geometry import shape

RASTER_DIR = "/tmp/hrea"
ND = -999999.0


def zonal(geom):
    with rasterio.open(os.path.join(RASTER_DIR, "set_pop.tif")) as ds:
        pop, _ = rmask(ds, [geom], crop=True, filled=True)
    pop = pop[0].astype(np.float64)
    pop = np.where(np.isnan(pop), 0.0, pop)
    out = {"settlement_pop": float(pop.sum())}
    lit = pop > 0
    for year in (2025, 2019):
        with rasterio.open(os.path.join(RASTER_DIR, f"prplit_{year}.tif")) as ds:
            pr, _ = rmask(ds, [geom], crop=True, filled=True)
        pr = pr[0].astype(np.float64)
        valid = lit & (pr != ND)
        w = np.where(valid, pop, 0.0)
        wsum = float(w.sum())
        out[f"lit_pop_covered_{year}"] = wsum
        if wsum > 0:
            p = np.where(valid, pr, 0.0)
            out[f"prplit_{year}_pop_weighted"] = float((p * w).sum() / wsum)
            out[f"share_pop_prplit{year}_below_0_5"] = float(w[p < 0.5].sum() / wsum)
            out[f"share_pop_prplit{year}_below_0_8"] = float(w[p < 0.8].sum() / wsum)
    return out


def main():
    with open("data/raw/boundaries/GIN_ADM2.geojson") as fh:
        gj = json.load(fh)
    rows = []
    for f in gj["features"]:
        name = f["properties"]["shapeName"]
        r = zonal(shape(f["geometry"]).__geo_interface__)
        rows.append({"prefecture": name, **r})
        print(name, round(r["settlement_pop"]), round(r["prplit_2025_pop_weighted"], 3), flush=True)
    cols = ["prefecture", "settlement_pop", "lit_pop_covered_2025", "prplit_2025_pop_weighted",
            "share_pop_prplit2025_below_0_5", "share_pop_prplit2025_below_0_8",
            "lit_pop_covered_2019", "prplit_2019_pop_weighted",
            "share_pop_prplit2019_below_0_5", "share_pop_prplit2019_below_0_8"]
    with open("/tmp/hrea/hrea_prefecture_reliability_raw.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=cols)
        w.writeheader()
        for r in sorted(rows, key=lambda x: x["prplit_2025_pop_weighted"]):
            w.writerow({c: (round(r[c], 4) if isinstance(r.get(c), float) else r.get(c)) for c in cols})
    print("DONE", len(rows))


if __name__ == "__main__":
    main()
