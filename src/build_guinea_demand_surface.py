"""Build the first Guinea demand surface.

Joins the latest quarter of measured Ookla activity for Guinea (fixed and
mobile tiles) to the Meta and CIESIN population grid, and summarises the
result by prefecture (geoBoundaries ADM2). Population is aggregated from the
grid points into zoom 16 tiles, the same tiling Ookla uses, so activity and
population describe the same small areas.

Outputs, in data/processed/:
  guinea_tiles_latest.csv: one row per tile with measured activity in the
    chosen quarter, with population, prefecture, tests and mean speeds.
  guinea_demand_surface_by_prefecture.csv: one row per prefecture with
    population, active tiles, tests, tests per thousand people, the share of
    the prefecture population living in tiles with measured activity, and
    test weighted mean download speed.

Run: python src/build_guinea_demand_surface.py [quarter_start_date]
Default quarter is 2026-07-01 (the third quarter of 2026), the latest Ookla
quarter pulled for this project.
"""
import sys, os, json, math
import numpy as np
import pandas as pd
import shapely
from shapely.geometry import shape
from shapely.strtree import STRtree

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ZOOM = 16

def tile_xy_from_lonlat(lon, lat):
    n = 2.0 ** ZOOM
    x = np.floor((lon + 180.0) / 360.0 * n).astype(np.int64)
    lat_rad = np.radians(lat)
    y = np.floor((1.0 - np.log(np.tan(lat_rad) + 1.0 / np.cos(lat_rad)) / np.pi) / 2.0 * n).astype(np.int64)
    return x, y

def quadkey_to_xy(qk):
    z = len(qk); x = 0; y = 0
    for i, ch in enumerate(qk):
        mask = 1 << (z - 1 - i); d = ord(ch) - 48
        if d & 1: x |= mask
        if d & 2: y |= mask
    return x, y

def load_prefectures():
    with open(os.path.join(ROOT, "data/raw/boundaries/GIN_ADM2.geojson")) as f:
        gj = json.load(f)
    names = [feat["properties"]["shapeName"] for feat in gj["features"]]
    geoms = [shape(feat["geometry"]) for feat in gj["features"]]
    return names, geoms

def assign_units(lons, lats, geoms):
    pts = shapely.points(np.asarray(lons), np.asarray(lats))
    tree = STRtree(geoms)
    pairs = tree.query(pts, predicate="within")
    unit = np.full(len(pts), -1, dtype=np.int64)
    unit[pairs[0]] = pairs[1]
    return unit

def main():
    quarter = sys.argv[1] if len(sys.argv) > 1 else "2026-07-01"
    names, geoms = load_prefectures()

    pop = pd.read_csv(os.path.join(ROOT, "data/raw/population/gin_general_2020.csv"))
    pop.columns = ["lon", "lat", "population"]
    pop["tx"], pop["ty"] = tile_xy_from_lonlat(pop.lon.values, pop.lat.values)
    pop_tile = pop.groupby(["tx", "ty"], as_index=False).population.sum()
    pop_tile["unit"] = assign_units(
        (pop_tile.tx + 0.5) / 2.0 ** ZOOM * 360.0 - 180.0,
        np.degrees(np.arctan(np.sinh(np.pi * (1.0 - 2.0 * (pop_tile.ty + 0.5) / 2.0 ** ZOOM)))),
        geoms)
    pop_in = pop_tile[pop_tile.unit >= 0].copy()
    pop_in["prefecture"] = pop_in.unit.map(lambda u: names[u])
    pref_pop = pop_in.groupby("prefecture").population.sum().rename("population_grid_2020")
    print(f"population grid total inside prefectures: {pref_pop.sum():,.0f} "
          f"(grid total before assignment: {pop.population.sum():,.0f})")

    frames = []
    for net in ["fixed", "mobile"]:
        path = os.path.join(ROOT, f"data/raw/ookla/{quarter}_{net}_GIN.csv")
        d = pd.read_csv(path, dtype={"quadkey": str})
        d["quadkey"] = d.quadkey.str.zfill(16)
        d["network"] = net
        frames.append(d)
    act = pd.concat(frames, ignore_index=True)
    xy = act.quadkey.map(quadkey_to_xy)
    act["tx"] = [a for a, b in xy]; act["ty"] = [b for a, b in xy]
    act["unit"] = assign_units(act.lon.values, act.lat.values, geoms)
    act = act[act.unit >= 0].copy()
    act["prefecture"] = act.unit.map(lambda u: names[u])

    tiles = act.groupby(["quadkey", "tx", "ty", "lon", "lat", "prefecture"]).apply(
        lambda g: pd.Series({
            "tests_fixed": g.loc[g.network == "fixed", "tests"].sum(),
            "tests_mobile": g.loc[g.network == "mobile", "tests"].sum(),
            "tests_total": g.tests.sum(),
            "devices_total": g.devices.sum(),
            "avg_d_kbps_weighted": np.average(g.avg_d_kbps, weights=g.tests) if g.tests.sum() else np.nan,
        }), include_groups=False).reset_index()
    tiles = tiles.merge(pop_tile[["tx", "ty", "population"]], on=["tx", "ty"], how="left")
    tiles["population"] = tiles.population.fillna(0.0)
    tiles = tiles.sort_values("tests_total", ascending=False)
    os.makedirs(os.path.join(ROOT, "data/processed"), exist_ok=True)
    tiles.to_csv(os.path.join(ROOT, "data/processed/guinea_tiles_latest.csv"), index=False)

    surf = pd.DataFrame({"prefecture": names})
    surf = surf.merge(pref_pop, left_on="prefecture", right_index=True, how="left")
    g = tiles.groupby("prefecture")
    surf = surf.merge(g.agg(
        active_tiles=("quadkey", "nunique"),
        tests_total=("tests_total", "sum"),
        tests_fixed=("tests_fixed", "sum"),
        tests_mobile=("tests_mobile", "sum"),
        population_in_active_tiles=("population", "sum"),
    ), left_on="prefecture", right_index=True, how="left")
    surf = surf.merge(g.apply(
        lambda x: np.average(x.avg_d_kbps_weighted, weights=x.tests_total),
        include_groups=False).rename("avg_d_kbps_weighted"), left_on="prefecture", right_index=True, how="left")
    surf["tests_per_1000_population"] = surf.tests_total / surf.population_grid_2020 * 1000.0
    surf["share_population_in_active_tiles"] = surf.population_in_active_tiles / surf.population_grid_2020
    surf = surf.fillna({"active_tiles": 0, "tests_total": 0, "tests_fixed": 0, "tests_mobile": 0,
                        "population_in_active_tiles": 0, "share_population_in_active_tiles": 0})
    surf = surf.sort_values("tests_per_1000_population", ascending=False)
    surf.to_csv(os.path.join(ROOT, "data/processed/guinea_demand_surface_by_prefecture.csv"), index=False)
    print(f"quarter {quarter}: tiles with activity {len(tiles)}, total tests {int(tiles.tests_total.sum())}")
    print(surf.head(10).to_string(index=False))

if __name__ == "__main__":
    main()
