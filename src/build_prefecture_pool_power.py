#!/usr/bin/env python3
"""Loops Q1 (Starlink Africa programme, 4 Dec 2026): one prefecture level table
carrying the able pool, the HREA power band and the power bundle cost together.

The join the Loops P addendum named and refused to build from memory is built
here from a sourced mapping: the OCHA COD-AB Guinea administrative boundaries
(HDX dataset cod-ab-gin, gin_admin2.geojson, archived at
data/raw/boundaries/GIN_ADM2_OCHA.geojson), which carry adm1_name (region) and
adm2_name (prefecture) on every ADM2 feature. The geoBoundaries gbHumanitarian
ADM2 file for Guinea named in the Loops P addendum does not exist: the
geoBoundaries API returns Not Found for GIN at ADM0, ADM1 and ADM2 in the
gbHumanitarian collection (checked 4 Dec 2026). The OCHA file is the same
lineage as the repo's gbOpen ADM2 (whose stated source is WFP and OCHA ROWCA)
and carries both levels in one file, which is what the join needed.

Name matching: all 34 prefectures in data/processed/hrea_prefecture_reliability.csv
match an OCHA adm2_name exactly after accent, case and separator normalisation;
no name was matched by hand. The 8 OCHA adm1 names match the 8 region keys of
data/processed/guinea_able_pool_regions.csv exactly after lowercasing.

What the pool columns are, and are not. The able pool is measured at region by
milieu level (Loops P, EHCVM 2018/19 anchors). Each prefecture row therefore
carries its REGION's pool (urban cell, rural cell and total, printed with
region_ prefixes), never a prefecture pool. No prefecture level pool number is
printed anywhere in this file, deliberately: no prefecture level consumption
distribution or urbanisation split is on disk, and allocating the milieu split
pool across prefectures by total population would misstate exactly the urban
rural contrast the pool file exists to show. The one prefecture level share
printed, share_of_region_settlement_pop_pct, is pure HREA arithmetic (the
prefecture's settlement population over its region's), for orientation only.

Bundle costs are Loop M2's, by band (working paper
loops_m_watra_power_comparison.md, Part 2):
- full_power_bundle -> Design 18H: Mini about 2,900,000 GNF (range 2,500,000 to
  3,600,000); Standard about 6,700,000 (5,500,000 to 8,000,000).
- hybrid_power -> Design 6H with solar fitted: Mini about 1,500,000 (1,200,000
  to 1,900,000); Standard about 2,900,000 (2,400,000 to 3,600,000).
- grid_first -> Design 6H, solar optional, battery is the product: same 6H
  central figures; the Mini is about 1,150,000 GNF without the panel.
Costs rest on CFA zone retail anchors converted at about 14.6 GNF per CFA franc
plus a flagged installation allowance; the ground check replaces both (Loop M2).
"""

import csv
import json
import unicodedata
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

BAND_DESIGN = {
    "full_power_bundle": ("Design 18H", 2900000, "2500000-3600000", 6700000, "5500000-8000000"),
    "hybrid_power": ("Design 6H solar fitted", 1500000, "1200000-1900000", 2900000, "2400000-3600000"),
    "grid_first": ("Design 6H battery first, solar optional", 1500000, "1200000-1900000", 2900000, "2400000-3600000"),
}


def norm(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    return s.lower().replace(" ", "").replace("'", "").replace("-", "")


def main():
    ocha = json.loads((ROOT / "data/raw/boundaries/GIN_ADM2_OCHA.geojson").read_text())
    mapping = {}
    for f in ocha["features"]:
        p = f["properties"]
        mapping[norm(p["adm2_name"])] = (p["adm2_name"], p["adm1_name"], p["adm2_pcode"])

    with open(ROOT / "data/processed/guinea_able_pool_regions.csv") as fh:
        pool_rows = list(csv.DictReader(fh))
    pool = {}
    for r in pool_rows:
        key = (r["region"], r["case"])
        cell = pool.setdefault(key, {"urban": 0, "rural": 0, "total": 0, "total_mm": 0})
        cell[r["milieu"]] += int(r["able_pool_any_account"])
        cell["total"] += int(r["able_pool_any_account"])
        cell["total_mm"] += int(r["able_pool_mobile_money_only"])

    with open(ROOT / "data/processed/hrea_prefecture_reliability.csv") as fh:
        hrea_rows = list(csv.DictReader(fh))

    region_pop = defaultdict(int)
    for r in hrea_rows:
        _, adm1, _ = mapping[norm(r["prefecture"])]
        region_pop[adm1.lower()] += int(r["settlement_pop_hrea"])

    map_path = ROOT / "data/processed/prefecture_region_mapping.csv"
    with open(map_path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["prefecture", "adm2_pcode", "region_ocha_adm1", "region_pool_key"])
        for r in sorted(hrea_rows, key=lambda x: x["prefecture"]):
            adm2, adm1, pcode = mapping[norm(r["prefecture"])]
            w.writerow([r["prefecture"], pcode, adm1, adm1.lower()])

    out_path = ROOT / "data/processed/guinea_prefecture_pool_power.csv"
    fields = [
        "prefecture", "adm2_pcode", "region",
        "settlement_pop_hrea", "share_of_region_settlement_pop_pct",
        "prplit_2025_pop_weighted", "prplit_2019_pop_weighted",
        "power_bundle_band", "bundle_design",
        "bundle_cost_mini_gnf", "bundle_cost_mini_range_gnf",
        "bundle_cost_standard_gnf", "bundle_cost_standard_range_gnf",
        "region_pool_mini_lite_urban", "region_pool_mini_lite_rural",
        "region_pool_mini_lite_total_any_account",
        "region_pool_mini_lite_total_mobile_money_only",
        "region_pool_standard_total_any_account",
    ]
    with open(out_path, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        for r in sorted(hrea_rows, key=lambda x: float(x["prplit_2025_pop_weighted"])):
            _, adm1, pcode = mapping[norm(r["prefecture"])]
            rkey = adm1.lower()
            design, cmini, rmini, cstd, rstd = BAND_DESIGN[r["power_bundle_band"]]
            mini = pool[(rkey, "mini_lite")]
            std = pool[(rkey, "standard_residential")]
            w.writerow({
                "prefecture": r["prefecture"],
                "adm2_pcode": pcode,
                "region": rkey,
                "settlement_pop_hrea": r["settlement_pop_hrea"],
                "share_of_region_settlement_pop_pct": round(
                    100.0 * int(r["settlement_pop_hrea"]) / region_pop[rkey], 1),
                "prplit_2025_pop_weighted": r["prplit_2025_pop_weighted"],
                "prplit_2019_pop_weighted": r["prplit_2019_pop_weighted"],
                "power_bundle_band": r["power_bundle_band"],
                "bundle_design": design,
                "bundle_cost_mini_gnf": cmini,
                "bundle_cost_mini_range_gnf": rmini,
                "bundle_cost_standard_gnf": cstd,
                "bundle_cost_standard_range_gnf": rstd,
                "region_pool_mini_lite_urban": mini["urban"],
                "region_pool_mini_lite_rural": mini["rural"],
                "region_pool_mini_lite_total_any_account": mini["total"],
                "region_pool_mini_lite_total_mobile_money_only": mini["total_mm"],
                "region_pool_standard_total_any_account": std["total"],
            })
    print("wrote", out_path)
    print("wrote", map_path)


if __name__ == "__main__":
    main()
