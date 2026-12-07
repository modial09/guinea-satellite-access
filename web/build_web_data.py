#!/usr/bin/env python3
"""Build the web data files for the Starlink Africa interface.

Sources, all checked work in this repo:
- maps/layers/markets_35.geojson for geometry and map status.
- data/engine/country_inputs.csv for subscriber counts and dates. The
  geojson properties still carry Ghana at 22,706 (31 December 2025); the
  inputs file carries the newer NCA Q1 2026 bulletin count of 28,612 at
  31 March 2026, which is the count the doubling work uses, so Ghana is
  corrected here from the inputs file and the correction is deliberate.
- results/engine/country_engine_outputs.csv for able pools and the
  conversion percentages of the five measured markets.
- results/loop6/team_doubling_monthly.csv for the doubling chart totals.

Outputs:
- web/markets_web.geojson: geometry plus the properties the page needs,
  with extrusion heights in metres for MapLibre fill-extrusion.
- web/guinea_web.geojson: Guinea prefectures with night light reliability.
- web/story_data.js: window.STORY with the chart series and market table.
"""
import csv
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WEB = os.path.join(ROOT, "web")

MEASURED_ORDER = ["Nigeria", "Kenya", "Ghana", "Rwanda", "Benin"]


def load_csv(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def main():
    inputs = {r["country"]: r for r in load_csv(os.path.join(ROOT, "data/engine/country_inputs.csv"))}
    outputs = {r["country"]: r for r in load_csv(os.path.join(ROOT, "results/engine/country_engine_outputs.csv"))}

    with open(os.path.join(ROOT, "maps/layers/markets_35.geojson"), encoding="utf-8") as fh:
        markets = json.load(fh)

    features = []
    table = []
    for feat in markets["features"]:
        p = feat["properties"]
        name = p["country"]
        inp = inputs.get(name, {})
        out = outputs.get(name, {})
        subs = inp.get("subscribers_latest") or None
        subs = int(float(subs)) if subs else None
        subs_date = inp.get("subscribers_date") or None
        able = out.get("able_pool") or None
        able = int(float(able)) if able else None
        conv = out.get("conversion_pct") or None
        conv = float(conv) if conv else None
        props = {
            "country": name,
            "iso3": p.get("iso3"),
            "map_status": p.get("map_status"),
            "status": inp.get("status") or p.get("status"),
            "launch_date": inp.get("launch_date") or None,
            "households": int(float(inp["households"])) if inp.get("households") else None,
            "subscribers": subs,
            "subscribers_date": subs_date,
            "able_pool": able,
            "conversion_pct": conv,
            "source_class": inp.get("source_class") or "",
            # Extrusion heights in metres. Subscribers: 1 metre per 4
            # subscribers, capped for legibility; the scale is printed on
            # the page. Able pool: 1 metre per 100 households.
            "h_subs": round(subs / 4.0, 1) if subs else 0,
            "h_pool": round(able / 100.0, 1) if able else 0,
        }
        features.append({"type": "Feature", "properties": props, "geometry": feat["geometry"]})
        table.append(props)

    with open(os.path.join(WEB, "markets_web.geojson"), "w", encoding="utf-8") as fh:
        json.dump({"type": "FeatureCollection", "features": features}, fh)

    with open(os.path.join(ROOT, "maps/layers/guinea_prefectures_hrea.geojson"), encoding="utf-8") as fh:
        guinea = json.load(fh)
    gfeatures = []
    for feat in guinea["features"]:
        p = feat["properties"]
        rel = p.get("prplit_2025_pop_weighted")
        gfeatures.append({
            "type": "Feature",
            "properties": {
                "prefecture": p.get("prefecture"),
                "region": p.get("region_ocha_adm1"),
                "reliability": rel,
                "pop": p.get("settlement_pop_hrea"),
                "band": p.get("power_bundle_band"),
                # Height in metres: reliability scaled so Conakry at
                # 0.9984 stands near 25,000 metres. The scale is printed
                # on the page.
                "h_rel": round(rel * 25000, 1) if rel is not None else 0,
            },
            "geometry": feat["geometry"],
        })
    with open(os.path.join(WEB, "guinea_web.geojson"), "w", encoding="utf-8") as fh:
        json.dump({"type": "FeatureCollection", "features": gfeatures}, fh)

    monthly = load_csv(os.path.join(ROOT, "results/loop6/team_doubling_monthly.csv"))
    series = {}
    for scen in ["central", "fast", "central_conv80", "central_conv50", "slow_stress"]:
        totals = {0: 161902}
        for row in monthly:
            if row["scenario"] == scen:
                totals[int(row["month"])] = totals.get(int(row["month"]), 0) + int(row["total"])
        series[scen] = [totals[m] for m in range(0, 13)]

    summary = {r["scenario"]: r for r in load_csv(os.path.join(ROOT, "results/loop6/team_doubling_summary.csv"))}
    labels = {}
    for scen, row in summary.items():
        labels[scen] = {
            "month6": int(row["month6_total"]),
            "month7": int(row["month7_total"]),
            "month8": int(row["month8_total"]),
            "doubling_month": row["doubling_month"],
        }

    story = {"markets": table, "doubling": series, "doubling_labels": labels,
             "target": 323804, "base": 161902}
    with open(os.path.join(WEB, "story_data.js"), "w", encoding="utf-8") as fh:
        fh.write("window.STORY = ")
        json.dump(story, fh)
        fh.write(";\n")

    print("markets:", len(features), "guinea prefectures:", len(gfeatures))
    print("central series:", series["central"])


if __name__ == "__main__":
    main()
