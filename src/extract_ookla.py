"""Extract Ookla tiles for Guinea (GIN) and Guinea-Bissau (GNB) from a global
quarterly performance parquet file. Tiles are assigned to a country when the
tile centre falls inside the country polygon (geoBoundaries gbOpen ADM0).
Output: one CSV per country per input file, with tile centre coordinates.
"""
import sys, os, json, math
import numpy as np
import pandas as pd
import pyarrow.parquet as pq
from shapely.geometry import shape, Point
from shapely.strtree import STRtree

GEO_DIR = os.environ.get("GEOBOUNDARIES_DIR", os.path.expanduser("~/workspace/.scratch-ookla/geo"))

def load_country(name):
    with open(os.path.join(GEO_DIR, f"{name}_ADM0.geojson")) as f:
        gj = json.load(f)
    geoms = [shape(feat["geometry"]) for feat in gj["features"]]
    return geoms

COUNTRIES = {"GIN": load_country("GIN"), "GNB": load_country("GNB")}
TREES = {k: STRtree(v) for k, v in COUNTRIES.items()}
# rough bounding boxes for a cheap first filter: (lonmin, latmin, lonmax, latmax)
BBOX = {"GIN": (-15.1, 7.2, -7.6, 12.7), "GNB": (-17.8, 10.8, -13.6, 12.7)}

def quadkey_to_xy(qk):
    z = len(qk)
    x = 0; y = 0
    for i, ch in enumerate(qk):
        mask = 1 << (z - 1 - i)
        d = ord(ch) - 48
        if d & 1: x |= mask
        if d & 2: y |= mask
    return x, y

def xy_to_lonlat(x, y, z):
    n = 2.0 ** z
    lon = (x + 0.5) / n * 360.0 - 180.0
    lat = math.degrees(math.atan(math.sinh(math.pi * (1.0 - 2.0 * (y + 0.5) / n))))
    return lon, lat

def main(parquet_path, out_dir):
    cols = ["quadkey", "avg_d_kbps", "avg_u_kbps", "avg_lat_ms", "tests", "devices"]
    df = pq.read_table(parquet_path, columns=cols).to_pandas()
    z = df["quadkey"].str.len().iloc[0]
    xy = df["quadkey"].map(quadkey_to_xy)
    xs = np.array([a for a, b in xy]); ys = np.array([b for a, b in xy])
    n = 2.0 ** z
    df["lon"] = (xs + 0.5) / n * 360.0 - 180.0
    df["lat"] = np.degrees(np.arctan(np.sinh(np.pi * (1.0 - 2.0 * (ys + 0.5) / n))))
    base = os.path.basename(parquet_path).replace("_performance_", "_").replace("_tiles.parquet", "")
    results = {}
    for ctry, geoms in COUNTRIES.items():
        lonmin, latmin, lonmax, latmax = BBOX[ctry]
        sub = df[(df.lon >= lonmin) & (df.lon <= lonmax) & (df.lat >= latmin) & (df.lat <= latmax)]
        if len(sub) == 0:
            results[ctry] = (0, 0)
            continue
        pts = [Point(lon, lat) for lon, lat in zip(sub.lon, sub.lat)]
        tree = TREES[ctry]
        keep = []
        for i, p in enumerate(pts):
            idx = tree.query(p)
            if len(idx) and geoms[idx[0]].contains(p):
                keep.append(i)
        out = sub.iloc[keep].copy()
        out.insert(0, "country", ctry)
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, f"{base}_{ctry}.csv")
        out.to_csv(out_path, index=False)
        results[ctry] = (len(out), int(out["tests"].sum()))
        print(f"{base} {ctry}: tiles={len(out)} tests={int(out['tests'].sum())} -> {out_path}")
    return results

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
