# Maps: spatial layers and the GeoLibre project

This folder holds the map layers for the Starlink Africa engine, built only from files already in this repository plus two openly licensed boundary sources named below. Every number in this readme names the repo file it came from. The build script is `maps/build_layers.py`; rerunning it rebuilds every layer and the project file.

Guinea and Guinea-Bissau are different countries. They appear as separate features in the market layer and are never merged, pooled or compared as one place in any layer here.

## How to open the project in GeoLibre

GeoLibre is the free open source GIS from opengeos. Its project format is documented at geolibre.app under Project Format: projects are saved as `.geolibre` files, the app still opens the earlier `.geolibre.json` name, the format version the current app writes is 0.2.0, and a GeoJSON layer can carry its features inline in the project file.

1. Open web.geolibre.app in a browser.
2. Choose Project, then Open From, and select `maps/starlink_africa_engine.geolibre.json` from this repo. The identical file is also saved as `maps/starlink_africa_engine.geolibre` for the desktop app.
3. All four layers are embedded inline in the project file, so no other file, account or network source is needed for the layers to draw. The basemap style URL is left empty, which the format defines as a blank background, so the project also opens offline.
4. To use a single layer on its own, add the matching file from `maps/layers/` as a vector layer. GeoLibre reads both the GeoJSON and the GeoParquet version.

What you see on open: the 35 market layer is on top, then the Guinea prefecture reliability layer, then the Ookla tile points. The able pool prefecture layer is loaded but switched off, because it shares the prefecture geometry with the reliability layer and would hide it.

## Layer inventory

### 1. markets_35.geojson and markets_35.parquet

One feature per market, 35 features in total, from `data/engine/country_inputs.csv`.

Fields: country, iso3, role, status and launch date from `data/engine/country_inputs.csv`; households and the latest subscriber count and its date from the same file; able pool and conversion percentage from `results/engine/country_engine_outputs.csv`; and a `map_status` field built for this map.

The `map_status` field has two values. `measured` means the repo holds a regulator or citable subscriber count for that market. `mapped_only` means the market is in the engine inputs but has no such count. Five markets are measured and 30 are mapped only, counted from `data/engine/country_inputs.csv`.

The five measured markets and their conversion percentages, all from the `conversion_pct` column of `results/engine/country_engine_outputs.csv`, with subscriber counts from `data/engine/country_inputs.csv`:

| Market | Conversion percent | Subscribers | Source files |
| --- | --- | --- | --- |
| Nigeria | 3.5 | 98,642 | `results/engine/country_engine_outputs.csv`, `data/engine/country_inputs.csv` |
| Kenya | 3.44 | 27,616 | `results/engine/country_engine_outputs.csv`, `data/engine/country_inputs.csv` |
| Ghana | 7.49 | 22,706 | `results/engine/country_engine_outputs.csv`, `data/engine/country_engine_outputs.csv` |
| Rwanda | 7.7 | 3,969 | `results/engine/country_engine_outputs.csv`, `data/engine/country_inputs.csv` |
| Benin | 5.65 | 3,063 | `results/engine/country_engine_outputs.csv`, `data/engine/country_inputs.csv` |

Conversion here means actual subscribers divided by the engine able pool, times 100, as defined in `src/engine/country_engine.py`. Guinea is a mapped only feature in this layer with role `entry_case`: it has no licence, no official price and no subscriber count, as its row in `data/engine/country_inputs.csv` states. Guinea-Bissau is its own mapped only feature with iso3 GNB.

Geometry source and licence: Natural Earth 1:50m Admin 0 Countries, file `ne_50m_admin_0_countries.geojson` in the natural-earth-vector repository on GitHub, matched to the repo rows on the ISO A3 code. Natural Earth data is in the public domain; the Natural Earth terms state that all versions of Natural Earth raster and vector data are in the public domain and may be used without permission. The 1:50m scale was used rather than 1:110m because the 1:110m file carries no polygon for Cabo Verde, Sao Tome and Principe or Seychelles, and all 35 markets needed one feature each.

Styling: measured markets are filled in deep navy (hex 0b2a5b) through a per feature `fill` property, and mapped only markets in light grey (hex c9ced6). GeoLibre honours per feature simplestyle properties on GeoJSON layers when `simpleStyleEnabled` is set, which the project file sets.

What this layer proves: the engine evidence base is five measured markets, not 35. The other 30 markets are mapped context with no conversion claim attached to them.

### 2. guinea_prefectures_hrea.geojson and guinea_prefectures_hrea.parquet

One feature per Guinea prefecture, 34 features, joined on the ADM2 P-code.

Attribute source: `data/processed/hrea_prefecture_reliability.csv` for the reliability fields (the population weighted mean of the HREA prplit measure for 2025 and 2019, the change between them, the shares of settlement population below 0.5 and below 0.8 in 2025, and the equal weights ranking), and `data/processed/guinea_prefecture_pool_power.csv` for the settlement population and the power bundle band. The join key is `adm2_pcode`, carried by both the boundary file and `data/processed/guinea_prefecture_pool_power.csv`, with the prefecture to region mapping in `data/processed/prefecture_region_mapping.csv`.

The reliability range in the data runs from 0.0672 for Koubia to 0.9984 for Conakry, both from `data/processed/hrea_prefecture_reliability.csv`. Prplit is a night light persistence proxy for supply reliability, not a metered outage record; that limit is recorded in `data/raw/SOURCES.md`.

Geometry source and licence: OCHA COD-AB, Guinea Subnational Administrative Boundaries, HDX dataset cod-ab-gin, file gin_admin2.geojson, already archived in this repo at `data/raw/boundaries/GIN_ADM2_OCHA.geojson` (34 ADM2 features, valid on 2016-03-04, version v01, as recorded in `SOURCES.md`). Licence: Creative Commons Attribution 3.0 for Intergovernmental Organisations (CC BY 3.0 IGO), the licence HDX lists for this dataset. Attribution: OCHA Field Information Services Section, Guinea Subnational Administrative Boundaries, via the Humanitarian Data Exchange; underlying data collected from WFP and cleaned and P-coded by OCHA and ITOS, as the dataset record states.

Styling: prefectures are shaded on a five step navy ramp by `prplit_2025_pop_weighted`, stored per feature in the `fill` property. Darker means a higher share of nights with a meaningful light signal.

What this layer proves: power reliability in Guinea is a prefecture level problem with a wide spread, and the power bundle band in the data (19 prefectures full power bundle, 13 hybrid, 2 grid first, counted from `data/processed/guinea_prefecture_pool_power.csv`) follows that spread.

### 3. guinea_prefectures_able_pool.geojson and guinea_prefectures_able_pool.parquet

The same 34 prefecture features and the same OCHA COD-AB geometry as layer 2, carrying the able pool fields the repo honestly supports.

The honest limit, stated in `SOURCES.md` and kept in every feature under the field `pool_note`: the able pool is measured at region by milieu level only, in `data/processed/guinea_able_pool_regions.csv`. No prefecture level consumption distribution is on disk, so no prefecture level pool is printed. Each prefecture feature instead carries its region pool under the `region_pool_` fields from `data/processed/guinea_prefecture_pool_power.csv`, its own share of the region settlement population, its power bundle band and its bundle design and costs from the same file. The field `pool_level` is set to `region` on all 34 features so no reader can mistake the level.

The national able pool behind those region cells is 240,716 households for the Mini on Lite central case, from `data/processed/guinea_able_pool.csv`. The region cells in `data/processed/guinea_able_pool_regions.csv` are the source of the region totals carried here.

What this layer proves: where the able pool sits at the level the data supports, region and urban or rural split, and which power bundle each prefecture would need. It does not prove a pool size for any single prefecture.

### 4. guinea_ookla_tiles_latest.geojson and guinea_ookla_tiles_latest.parquet

901 point features, one per tile row in `data/processed/guinea_tiles_latest.csv`, placed at the tile centre longitude and latitude stored in that file, with test counts, device counts, weighted average download speed and population from the same file, and the prefecture each tile was assigned to in that file.

Source and licence: Ookla Speedtest open data, licence CC BY-NC-SA 4.0 (academic use with attribution, no commercial use), as recorded in `data/raw/SOURCES.md`. Tiles mix every network of a type, fixed or mobile, so no tile reading is satellite specific or operator specific; that limit is stored on every feature in the field `network_scope` and is also recorded in `data/raw/SOURCES.md`.

What this layer proves: where measured internet tests exist in Guinea at all, and how thin that coverage is outside a few prefectures. It is coverage context for existing networks, not a Starlink coverage map and not a rival operator map.

## Rival coverage: what was not built, and why

No rival operator coverage layer was built. The check behind that finding:

1. `data/processed/ookla_coverage_table.csv` holds counts only: quarter, network type, country, tile counts, test counts and device counts for Guinea and Guinea-Bissau. It has no geometry and no operator field, so it cannot become a coverage layer for any named rival.
2. The Orange material in `docs/STARLINK_AFRICA_BRIEF_2026-12-05.md` is text evidence about one operator in Guinea, including prices read on the Orange site and a mobile subscription share. The repo holds no Orange coverage geometry, no tower file and no service polygon from any sourced file, so drawing an Orange coverage area would mean inventing a boundary. That was not done.
3. The only sourced rival context geometry in the repo is the Ookla tile point layer above, which is network type level, not operator level.

If a sourced operator coverage file is added to the repo later, it can be built as a fifth layer with the same pattern: geometry from the sourced file only, licence recorded here, and no hand drawn coverage shapes.

## Files

| File | What it is |
| --- | --- |
| `maps/starlink_africa_engine.geolibre.json` | The GeoLibre project, format version 0.2.0, all four layers embedded inline |
| `maps/starlink_africa_engine.geolibre` | The same project contents under the current GeoLibre file name, for the desktop app |
| `maps/build_layers.py` | The build script that produces every layer and both project files |
| `maps/layers/markets_35.geojson` and `.parquet` | Layer 1, 35 features |
| `maps/layers/guinea_prefectures_hrea.geojson` and `.parquet` | Layer 2, 34 features |
| `maps/layers/guinea_prefectures_able_pool.geojson` and `.parquet` | Layer 3, 34 features |
| `maps/layers/guinea_ookla_tiles_latest.geojson` and `.parquet` | Layer 4, 901 features |

GeoParquet note: the parquet files carry a `geo` metadata key in the GeoParquet 1.0.0-beta.1 shape with WKB encoded geometry, which is the format GeoLibre imports as GeoJSON through DuckDB-WASM, as its data formats page states.

## Rebuild

Run `python3 maps/build_layers.py` from the repo root. It needs pandas free plain Python plus pyarrow for the parquet files, reads the Natural Earth file from the public natural-earth-vector address, and reads every other input from this repo.
