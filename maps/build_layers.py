"""Build the GeoLibre spatial layers for the Starlink Africa engine.

Every attribute value is read from an existing repo file. Geometry comes
from two openly licensed sources only:

1. Natural Earth 1:50m Admin 0 Countries (public domain), fetched from the
   natural-earth-vector repository on GitHub, for the 35 market map.
2. OCHA COD-AB Guinea ADM2 boundaries (HDX dataset cod-ab-gin), already
   archived in this repo at data/raw/boundaries/GIN_ADM2_OCHA.geojson,
   for the Guinea prefecture layers.

Run: python3 maps/build_layers.py
Outputs: GeoJSON and GeoParquet under maps/layers/, plus the GeoLibre
project file maps/starlink_africa_engine.geolibre.json
"""
import csv
import json
import math
import os
import struct
import urllib.request

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(REPO, "maps", "layers")
NE_URL = ("https://raw.githubusercontent.com/nvkelso/natural-earth-vector/"
          "master/geojson/ne_50m_admin_0_countries.geojson")
NE_CACHE = "/tmp/ne_50m_admin_0_countries.geojson"

NAVY = "#0b2a5b"
GREY = "#c9ced6"


def num(v):
    if v is None or v == "":
        return None
    try:
        f = float(v)
    except ValueError:
        return v
    return int(f) if f == int(f) and abs(f) < 1e15 else f


def read_csv(path):
    with open(os.path.join(REPO, path), newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def fetch_ne():
    if not os.path.exists(NE_CACHE):
        urllib.request.urlretrieve(NE_URL, NE_CACHE)
    with open(NE_CACHE, encoding="utf-8") as fh:
        return json.load(fh)


# ---------------------------------------------------------------- markets
def build_markets():
    inputs = read_csv("data/engine/country_inputs.csv")
    engine = {r["country"]: r for r in read_csv("results/engine/country_engine_outputs.csv")}
    ne = fetch_ne()
    by_iso = {}
    for feat in ne["features"]:
        p = feat["properties"]
        for key in ("ISO_A3", "ADM0_A3"):
            if p.get(key) and p[key] != "-99":
                by_iso.setdefault(p[key], feat)
    features, missing = [], []
    for row in inputs:
        src = by_iso.get(row["iso3"])
        if src is None:
            missing.append(row["iso3"])
            continue
        eng = engine.get(row["country"], {})
        measured = row["role"] == "measured"
        conv = num(eng.get("conversion_pct")) if measured else None
        props = {
            "country": row["country"],
            "iso3": row["iso3"],
            "role": row["role"],
            "status": row["status"],
            "map_status": "measured" if measured else "mapped_only",
            "launch_date": row["launch_date"] or None,
            "households": num(row["households"]),
            "subscribers_latest": num(row["subscribers_latest"]),
            "subscribers_date": row["subscribers_date"] or None,
            "able_pool": num(eng.get("able_pool")),
            "conversion_pct": conv,
            "source_class": row["source_class"],
            "fill": NAVY if measured else GREY,
            "fill-opacity": 0.85 if measured else 0.7,
            "stroke": "#ffffff",
            "stroke-width": 0.5,
        }
        features.append({"type": "Feature", "properties": props,
                         "geometry": src["geometry"]})
    if missing:
        raise SystemExit(f"No Natural Earth geometry for: {missing}")
    return {"type": "FeatureCollection", "features": features}


# ------------------------------------------------------------- prefectures
def load_pref_geometry():
    path = os.path.join(REPO, "data/raw/boundaries/GIN_ADM2_OCHA.geojson")
    with open(path, encoding="utf-8") as fh:
        gj = json.load(fh)
    out = {}
    for feat in gj["features"]:
        p = feat["properties"]
        out[p["adm2_pcode"]] = (p, feat["geometry"])
    return out


def reliability_color(v):
    """Five step navy ramp on prplit_2025 (0 to 1). Higher is more reliable."""
    if v is None:
        return "#d9d9d9"
    steps = [(0.15, "#dbe4f2"), (0.30, "#9db6d9"), (0.50, "#5b84bd"),
             (0.75, "#2c5596"), (1.01, NAVY)]
    for limit, color in steps:
        if v < limit:
            return color
    return NAVY


def build_prefectures():
    geom = load_pref_geometry()
    pool = {r["adm2_pcode"]: r for r in read_csv("data/processed/guinea_prefecture_pool_power.csv")}
    hrea = {r["prefecture"]: r for r in read_csv("data/processed/hrea_prefecture_reliability.csv")}
    mapping = {r["adm2_pcode"]: r for r in read_csv("data/processed/prefecture_region_mapping.csv")}
    hrea_feats, pool_feats = [], []
    for pcode, (bp, geometry) in sorted(geom.items(), key=lambda kv: kv[1][0]["adm2_name"]):
        pr = pool.get(pcode)
        if pr is None:
            raise SystemExit(f"Prefecture {pcode} missing from pool power file")
        hr = hrea.get(pr["prefecture"]) or hrea.get(bp["adm2_name"])
        base = {
            "prefecture": pr["prefecture"],
            "adm2_pcode": pcode,
            "region": pr["region"],
            "region_ocha_adm1": mapping.get(pcode, {}).get("region_ocha_adm1"),
            "boundary_source": "OCHA COD-AB Guinea ADM2, HDX dataset cod-ab-gin, file gin_admin2.geojson, valid_on 2016-03-04, version v01",
            "area_sqkm": num(bp.get("area_sqkm")),
        }
        hprops = dict(base)
        hprops.update({
            "settlement_pop_hrea": num(pr["settlement_pop_hrea"]),
            "prplit_2025_pop_weighted": num(pr["prplit_2025_pop_weighted"]),
            "prplit_2019_pop_weighted": num(pr["prplit_2019_pop_weighted"]),
            "prplit_change_2019_to_2025": num(hr["prplit_change_2019_to_2025"]) if hr else None,
            "share_pop_prplit2025_below_0_5": num(hr["share_pop_prplit2025_below_0_5"]) if hr else None,
            "share_pop_prplit2025_below_0_8": num(hr["share_pop_prplit2025_below_0_8"]) if hr else None,
            "ranking_rank_equal_weights": num(hr["ranking_rank_equal_weights"]) if hr else None,
            "power_bundle_band": pr["power_bundle_band"],
            "fill": reliability_color(num(pr["prplit_2025_pop_weighted"])),
            "fill-opacity": 0.85,
            "stroke": "#ffffff",
            "stroke-width": 0.5,
        })
        hrea_feats.append({"type": "Feature", "properties": hprops, "geometry": geometry})

        pprops = dict(base)
        pprops.update({
            "pool_level": "region",
            "pool_note": ("The able pool is measured at region by milieu level only. "
                          "Each prefecture row carries its region pool under region_pool fields. "
                          "No prefecture level pool is printed, because no prefecture level "
                          "consumption distribution is on disk in this repo."),
            "settlement_pop_hrea": num(pr["settlement_pop_hrea"]),
            "share_of_region_settlement_pop_pct": num(pr["share_of_region_settlement_pop_pct"]),
            "power_bundle_band": pr["power_bundle_band"],
            "bundle_design": pr["bundle_design"],
            "bundle_cost_mini_gnf": num(pr["bundle_cost_mini_gnf"]),
            "bundle_cost_standard_gnf": num(pr["bundle_cost_standard_gnf"]),
            "region_pool_mini_lite_urban": num(pr["region_pool_mini_lite_urban"]),
            "region_pool_mini_lite_rural": num(pr["region_pool_mini_lite_rural"]),
            "region_pool_mini_lite_total_any_account": num(pr["region_pool_mini_lite_total_any_account"]),
            "region_pool_mini_lite_total_mobile_money_only": num(pr["region_pool_mini_lite_total_mobile_money_only"]),
            "region_pool_standard_total_any_account": num(pr["region_pool_standard_total_any_account"]),
            "fill": reliability_color(num(pr["prplit_2025_pop_weighted"])),
            "fill-opacity": 0.6,
            "stroke": "#ffffff",
            "stroke-width": 0.5,
        })
        pool_feats.append({"type": "Feature", "properties": pprops, "geometry": geometry})
    return ({"type": "FeatureCollection", "features": hrea_feats},
            {"type": "FeatureCollection", "features": pool_feats})


# ------------------------------------------------------------------ ookla
def build_ookla_tiles():
    rows = read_csv("data/processed/guinea_tiles_latest.csv")
    feats = []
    for r in rows:
        if r["prefecture"] == "":
            continue
        props = {
            "quadkey": r["quadkey"],
            "prefecture": r["prefecture"],
            "lon": num(r["lon"]),
            "lat": num(r["lat"]),
            "tests_fixed": num(r["tests_fixed"]),
            "tests_mobile": num(r["tests_mobile"]),
            "tests_total": num(r["tests_total"]),
            "devices_total": num(r["devices_total"]),
            "avg_d_kbps_weighted": num(r["avg_d_kbps_weighted"]),
            "population": num(r["population"]),
            "network_scope": "All fixed and mobile networks mixed. No tile reading is satellite specific or operator specific.",
            "fill": "#e07b39",
            "marker-color": "#e07b39",
        }
        feats.append({"type": "Feature", "properties": props,
                      "geometry": {"type": "Point",
                                   "coordinates": [float(r["lon"]), float(r["lat"])]}})
    return {"type": "FeatureCollection", "features": feats}


# ------------------------------------------------------------- geoparquet
def wkb_geometry(geom):
    """Minimal WKB encoder for Point, Polygon and MultiPolygon."""
    def ring(r):
        out = struct.pack("<I", len(r))
        for x, y in r:
            out += struct.pack("<dd", float(x), float(y))
        return out

    def polygon(p):
        out = struct.pack("<I", len(p))
        for r in p:
            out += ring(r)
        return out

    t = geom["type"]
    if t == "Point":
        x, y = geom["coordinates"]
        return b"\x01" + struct.pack("<I", 1) + struct.pack("<dd", float(x), float(y))
    if t == "Polygon":
        return b"\x01" + struct.pack("<I", 3) + polygon(geom["coordinates"])
    if t == "MultiPolygon":
        polys = geom["coordinates"]
        body = struct.pack("<I", len(polys))
        for p in polys:
            body += b"\x01" + struct.pack("<I", 3) + polygon(p)
        return b"\x01" + struct.pack("<I", 6) + body
    raise ValueError(f"Unsupported geometry {t}")


def bbox(geom):
    xs, ys = [], []

    def walk(c):
        if isinstance(c[0], (int, float)):
            xs.append(c[0]); ys.append(c[1])
        else:
            for part in c:
                walk(part)
    walk(geom["coordinates"])
    return [min(xs), min(ys), max(xs), max(ys)]


def write_geoparquet(fc, path):
    import pyarrow as pa
    import pyarrow.parquet as pq

    keys = []
    for f in fc["features"]:
        for k in f["properties"]:
            if k not in keys:
                keys.append(k)
    cols = {}
    for k in keys:
        vals = [f["properties"].get(k) for f in fc["features"]]
        if all(v is None or isinstance(v, str) for v in vals):
            cols[k] = pa.array(vals, type=pa.string())
        elif all(v is None or isinstance(v, (int, float)) and not isinstance(v, bool) for v in vals):
            cols[k] = pa.array([None if v is None else float(v) for v in vals], type=pa.float64())
        else:
            cols[k] = pa.array([None if v is None else str(v) for v in vals], type=pa.string())
    geoms = [wkb_geometry(f["geometry"]) for f in fc["features"]]
    cols["geometry"] = pa.array(geoms, type=pa.binary())
    table = pa.table(cols)
    boxes = [bbox(f["geometry"]) for f in fc["features"]]
    geo_meta = {
        "version": "1.0.0-beta.1",
        "primary_column": "geometry",
        "columns": {"geometry": {
            "encoding": "WKB",
            "geometry_types": sorted({f["geometry"]["type"] for f in fc["features"]}),
            "crs": {"$schema": "https://proj.org/schemas/v0.5/projjson.schema.json",
                    "type": "GeographicCRS", "name": "WGS 84",
                    "datum": {"type": "GeodeticReferenceFrame", "name": "World Geodetic System 1984"},
                    "coordinate_system": {"subtype": "ellipsoidal", "axis": [
                        {"name": "Longitude", "abbreviation": "Lon", "direction": "east", "unit": "degree"},
                        {"name": "Latitude", "abbreviation": "Lat", "direction": "north", "unit": "degree"}]}},
            "bbox": [min(b[0] for b in boxes), min(b[1] for b in boxes),
                     max(b[2] for b in boxes), max(b[3] for b in boxes)],
        }},
    }
    table = table.replace_schema_metadata({b"geo": json.dumps(geo_meta).encode()})
    pq.write_table(table, path)


def write_geojson(fc, name):
    path = os.path.join(OUT, name)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(fc, fh)
    return path


# ---------------------------------------------------------------- project
def layer(layer_id, name, fc, style, visible=True):
    full_style = {
        "minZoom": 0, "maxZoom": 24,
        "fillColor": style.get("fillColor", "#3b82f6"),
        "strokeColor": style.get("strokeColor", "#ffffff"),
        "strokeWidth": style.get("strokeWidth", 1),
        "strokeWidthUnit": "pixels",
        "strokeOpacity": 1, "strokeDash": [], "strokeBlur": 0,
        "fillOpacity": style.get("fillOpacity", 0.8),
        "circleRadius": style.get("circleRadius", 6),
        "simpleStyleEnabled": True,
        "rasterBrightnessMin": 0, "rasterBrightnessMax": 1,
        "rasterSaturation": 0, "rasterContrast": 0, "rasterHueRotate": 0,
    }
    return {
        "id": layer_id, "name": name, "type": "geojson",
        "source": {"type": "geojson"}, "visible": visible, "opacity": 1,
        "style": full_style, "metadata": {}, "geojson": fc,
    }, full_style


def build_project(markets, hrea_fc, pool_fc, tiles_fc):
    layers, styles = [], {}
    specs = [
        ("markets-35", "35 markets: measured and mapped only", markets,
         {"fillColor": NAVY, "strokeColor": "#ffffff", "strokeWidth": 0.5, "fillOpacity": 0.85}),
        ("guinea-prefectures-hrea", "Guinea prefectures: night light reliability (HREA)", hrea_fc,
         {"fillColor": NAVY, "strokeColor": "#ffffff", "strokeWidth": 0.5, "fillOpacity": 0.85}),
        ("guinea-prefectures-able-pool", "Guinea prefectures: able pool by region", pool_fc,
         {"fillColor": "#5b84bd", "strokeColor": "#ffffff", "strokeWidth": 0.5, "fillOpacity": 0.6}),
        ("guinea-ookla-tiles", "Guinea Ookla tiles: latest quarter in repo", tiles_fc,
         {"fillColor": "#e07b39", "strokeColor": "#e07b39", "strokeWidth": 1, "fillOpacity": 0.9, "circleRadius": 4}),
    ]
    for lid, name, fc, st in specs:
        lay, full = layer(lid, name, fc, st, visible=(lid != "guinea-prefectures-able-pool"))
        layers.append(lay)
        styles[lid] = full
    project = {
        "version": "0.2.0",
        "name": "Starlink Africa Engine: Markets and Guinea Prefectures",
        "mapView": {"center": [5.0, 8.0], "zoom": 3, "bearing": 0, "pitch": 0,
                    "bbox": [-20.0, -35.0, 52.0, 32.0]},
        "basemapStyleUrl": "",
        "basemapVisible": True,
        "basemapOpacity": 1,
        "layers": layers,
        "styles": styles,
        "metadata": {
            "description": ("Spatial layers built from this repo only. Measured markets carry a "
                            "conversion percentage from results/engine/country_engine_outputs.csv. "
                            "Guinea prefectures carry HREA night light reliability and region level "
                            "able pool fields. Guinea and Guinea-Bissau are separate countries and "
                            "are never merged in these layers."),
            "sources": "See maps/README.md for the source and licence of every layer.",
            "built_by": "maps/build_layers.py",
        },
    }
    path = os.path.join(REPO, "maps", "starlink_africa_engine.geolibre.json")
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(project, fh)
    # The current GeoLibre name for the same file contents.
    path2 = os.path.join(REPO, "maps", "starlink_africa_engine.geolibre")
    with open(path2, "w", encoding="utf-8") as fh:
        json.dump(project, fh)
    return path, path2


def main():
    os.makedirs(OUT, exist_ok=True)
    markets = build_markets()
    hrea_fc, pool_fc = build_prefectures()
    tiles_fc = build_ookla_tiles()
    for fc, name in [(markets, "markets_35.geojson"),
                     (hrea_fc, "guinea_prefectures_hrea.geojson"),
                     (pool_fc, "guinea_prefectures_able_pool.geojson"),
                     (tiles_fc, "guinea_ookla_tiles_latest.geojson")]:
        write_geojson(fc, name)
        write_geoparquet(fc, os.path.join(OUT, name.replace(".geojson", ".parquet")))
        print(name, len(fc["features"]))
    build_project(markets, hrea_fc, pool_fc, tiles_fc)
    print("project written")


if __name__ == "__main__":
    main()
