# Maps: the map layers and the GeoLibre project

A layer is one set of shapes drawn on a map, together with the data held for each shape. Each single shape and its data row is called a feature. A prefecture is a local area in Guinea, smaller than a region. This folder holds four layers for the Starlink Africa engine.

Read these three limits first.

1. There is no operator coverage layer in this set. No layer shows where Starlink, or any other single operator, does or does not provide service. The section at the end of this page explains why.
2. The able pool layer is at region level only. It does not give a pool size for any single prefecture. Layer 3 below explains this in full.
3. Only five of the 35 markets are measured. Measured means a real subscriber count exists for that market. The other 30 are mapped only, which means they appear on the map with no subscriber claim.

The layers were built only from files already in this repository, plus two openly licensed boundary sources named below. Every number in this readme names the repo file it came from. The build script is `maps/build_layers.py`. Running it again rebuilds every layer and the project file.

Guinea and Guinea-Bissau are different countries. They appear as separate features in the market layer. They are never merged, pooled or compared as one place in any layer here.

## How to open the project in GeoLibre

GeoLibre is free open source map software from opengeos. GIS is short for geographic information system, which here simply means software for making and viewing maps. Its project format is documented at geolibre.app under Project Format. Projects are saved as `.geolibre` files. The app still opens the earlier `.geolibre.json` name. The format version the current app writes is 0.2.0. A GeoJSON layer, which is a map data file in a common text format, can carry its features inside the project file itself.

1. Open web.geolibre.app in a browser.
2. Choose Project, then Open From, and select `maps/starlink_africa_engine.geolibre.json` from this repo. The identical file is also saved as `maps/starlink_africa_engine.geolibre` for the desktop app.
3. All four layers are stored inside the project file. No other file, account or network source is needed for the layers to draw. The basemap is the background map that sits under the layers. Its style address is left empty, which the format defines as a blank background. The project therefore also opens offline.
4. To use a single layer on its own, add the matching file from `maps/layers/` as a vector layer. A vector layer is a layer made of shapes such as country outlines and points. GeoLibre reads both the GeoJSON version and the GeoParquet version. GeoParquet is the same map data held in a compact table format.

What you see on open: the 35 market layer is on top. Below it sits the Guinea prefecture reliability layer, then the Ookla tile points. The able pool prefecture layer is loaded but switched off. It uses the same prefecture shapes as the reliability layer, so showing both at once would hide the reliability layer.

## Layer inventory

### 1. markets_35.geojson and markets_35.parquet

One feature per market, 35 features in total, from `data/engine/country_inputs.csv`.

Fields: country, iso3, role, status and launch date come from `data/engine/country_inputs.csv`. Households and the latest subscriber count and its date come from the same file. Able pool and conversion percentage come from `results/engine/country_engine_outputs.csv`. A `map_status` field was built for this map.

The `map_status` field has two values. `measured` means the repo holds a regulator or citable subscriber count for that market. `mapped_only` means the market is in the engine inputs but has no such count. Five markets are measured and 30 are mapped only, counted from `data/engine/country_inputs.csv`.

The five measured markets and their conversion percentages, all from the `conversion_pct` column of `results/engine/country_engine_outputs.csv`, with subscriber counts from `data/engine/country_inputs.csv`:

| Market | Conversion percent | Subscribers | Source files |
| --- | --- | --- | --- |
| Nigeria | 3.5 | 98,642 | `results/engine/country_engine_outputs.csv`, `data/engine/country_inputs.csv` |
| Kenya | 3.44 | 27,616 | `results/engine/country_engine_outputs.csv`, `data/engine/country_inputs.csv` |
| Ghana | 7.49 | 22,706 | `results/engine/country_engine_outputs.csv`, `data/engine/country_inputs.csv` |
| Rwanda | 7.7 | 3,969 | `results/engine/country_engine_outputs.csv`, `data/engine/country_inputs.csv` |
| Benin | 5.65 | 3,063 | `results/engine/country_engine_outputs.csv`, `data/engine/country_inputs.csv` |

Conversion here means actual subscribers divided by the engine able pool, times 100, as defined in `src/engine/country_engine.py`. Guinea is a mapped only feature in this layer with role `entry_case`: it has no licence, no official price and no subscriber count, as its row in `data/engine/country_inputs.csv` states. Guinea-Bissau is its own mapped only feature with iso3 GNB.

Geometry source and licence: Natural Earth 1:50m Admin 0 Countries. The file is `ne_50m_admin_0_countries.geojson` in the natural-earth-vector repository on GitHub. Its shapes were matched to the repo rows on the ISO A3 code, which is the three letter country code. Natural Earth data is in the public domain. The Natural Earth terms state that all versions of Natural Earth raster and vector data are in the public domain and may be used without permission. The 1:50m scale was used rather than 1:110m. The 1:110m file has no shape for Cabo Verde, Sao Tome and Principe or Seychelles. All 35 markets needed one feature each.

Styling: measured markets are filled in deep navy (hex 0b2a5b). Mapped only markets are filled in light grey (hex c9ced6). Each feature carries its colour in its own `fill` property. GeoLibre reads that property on GeoJSON layers when `simpleStyleEnabled` is set, and the project file sets it.

What this layer proves: the engine evidence base is five measured markets, not 35. The other 30 markets are mapped context with no conversion claim attached to them.

What this layer does not prove: it does not show where service is available inside any country. It does not show that any mapped only market will gain subscribers, or how many.

### 2. guinea_prefectures_hrea.geojson and guinea_prefectures_hrea.parquet

One feature per Guinea prefecture, 34 features, joined on the ADM2 P-code.

HREA is short for High Resolution Electricity Access, the World Bank dataset named in `data/raw/SOURCES.md`. Its prplit measure is the share of nights in a year when a place shows a meaningful light signal at night. A high prplit value suggests steadier power. It does not record actual power cuts.

Attribute source: the reliability fields come from `data/processed/hrea_prefecture_reliability.csv`. They are the population weighted mean of prplit for 2025 and for 2019, the change between those two years, the shares of settlement population below 0.5 and below 0.8 in 2025, and the equal weights ranking. The settlement population and the power bundle band come from `data/processed/guinea_prefecture_pool_power.csv`. The two files are matched to the boundary file by `adm2_pcode`, the code that names each prefecture. The prefecture to region mapping is in `data/processed/prefecture_region_mapping.csv`.

The reliability range in the data runs from 0.0672 for Koubia to 0.9984 for Conakry, both from `data/processed/hrea_prefecture_reliability.csv`. Prplit is a proxy. A proxy is a stand in measure used when the direct measure does not exist. Prplit stands in for supply reliability. It is not a metered outage record. That limit is recorded in `data/raw/SOURCES.md`.

Geometry source and licence: OCHA COD-AB, Guinea Subnational Administrative Boundaries, HDX dataset cod-ab-gin, file gin_admin2.geojson. It is already archived in this repo at `data/raw/boundaries/GIN_ADM2_OCHA.geojson`. That file holds 34 ADM2 features. ADM2 means the second level of administration, which in Guinea is the prefecture. It was valid on 2016-03-04, version v01, as recorded in `SOURCES.md`. Licence: Creative Commons Attribution 3.0 for Intergovernmental Organisations (CC BY 3.0 IGO), the licence HDX lists for this dataset. Attribution: OCHA Field Information Services Section, Guinea Subnational Administrative Boundaries, via the Humanitarian Data Exchange. The underlying data was collected from WFP and cleaned and P-coded by OCHA and ITOS, as the dataset record states. P-coded means each area was given its standard code.

Styling: prefectures are shaded in five steps of navy, by `prplit_2025_pop_weighted`. The colour is stored per feature in the `fill` property. Darker means a higher share of nights with a meaningful light signal.

What this layer proves: power reliability in Guinea varies widely from prefecture to prefecture. The power bundle band in the data follows that spread. The band counts are 19 prefectures full power bundle, 13 hybrid and 2 grid first, counted from `data/processed/guinea_prefecture_pool_power.csv`.

What this layer does not prove: it does not prove how often the power actually cut out in any home or business. No meter recorded those cuts. The layer rests on light seen at night, as explained above.

### 3. guinea_prefectures_able_pool.geojson and guinea_prefectures_able_pool.parquet

The same 34 prefecture features and the same OCHA COD-AB shapes as layer 2. This layer carries the able pool fields the repo honestly supports. The able pool means the households that pass every test in the funnel described on the front page.

Read this layer at region level only. The honest limit is stated in `SOURCES.md` and kept in every feature under the field `pool_note`. The able pool is measured at region level only, split by milieu, which here means urban or rural. Those figures are in `data/processed/guinea_able_pool_regions.csv`. No consumption distribution at prefecture level is on disk, so no prefecture level pool is printed. Each prefecture feature instead carries the pool of its whole region, under the `region_pool_` fields from `data/processed/guinea_prefecture_pool_power.csv`. It also carries its own share of the region settlement population, its power bundle band, and its bundle design and costs, all from the same file. The field `pool_level` is set to `region` on all 34 features, so no reader can mistake the level.

The national able pool behind those region cells is 240,716 households for the Mini on Lite central case, from `data/processed/guinea_able_pool.csv`. The region cells in `data/processed/guinea_able_pool_regions.csv` are the source of the region totals carried here.

What this layer proves: where the able pool sits at the level the data supports, which is region level with an urban or rural split. It also shows which power bundle each prefecture would need.

What this layer does not prove: it does not prove a pool size for any single prefecture. A prefecture shape on this layer carries the pool of its whole region. Reading that number as the prefecture own pool would be wrong.

### 4. guinea_ookla_tiles_latest.geojson and guinea_ookla_tiles_latest.parquet

901 point features. There is one point for each tile row in `data/processed/guinea_tiles_latest.csv`. A tile is a small square area used by the Ookla data. Each point sits at the tile centre longitude and latitude stored in that file. Each point also carries test counts, device counts, weighted average download speed and population from the same file. It also carries the prefecture the tile was assigned to in that file.

Source and licence: Ookla Speedtest open data, licence CC BY-NC-SA 4.0. That licence allows academic use with attribution and no commercial use, as recorded in `data/raw/SOURCES.md`. Tiles mix every network of a type, fixed or mobile. No tile reading is therefore about satellite service alone, or about any single operator. That limit is stored on every feature in the field `network_scope`. It is also recorded in `data/raw/SOURCES.md`.

What this layer proves: where measured internet tests exist in Guinea at all, and how thin that coverage is outside a few prefectures.

What this layer does not prove: it does not prove where Starlink provides service, and it does not prove where any other single operator provides service. The tiles mix tests from every network of a type. It is context about existing networks as a group, not a coverage map for any one operator.

## Operator coverage: there is no operator coverage layer, and why

No operator coverage layer was built. That means no layer for a rival operator, and no layer for Starlink either. No file in this repo shows where any one operator does or does not provide service. The check behind that finding:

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

GeoParquet note: the parquet files carry a `geo` metadata key in the GeoParquet 1.0.0-beta.1 shape with WKB encoded geometry. WKB is a compact way of writing a shape as data. This is the format GeoLibre imports as GeoJSON through DuckDB-WASM, as its data formats page states.

## Rebuild

Run `python3 maps/build_layers.py` from the repo root. It uses plain Python. It needs the pyarrow package only to write the parquet files. It reads the Natural Earth file from the public natural-earth-vector address. It reads every other input from this repo.
