"""Build the capacity layer inputs: land area and ground segment facts.

Land area comes from the World Bank World Development Indicators API
(indicator AG.LND.TOTL.K2, source 2, free, no key), pulled 5 December
2026, latest value in or before 2024. Land area is the geographic
input to the capacity estimate in src/engine/capacity.py: a uniformly
spread constellation spends a share of its time over a country in
proportion to that country share of the Earth surface.

Ground segment facts (points of presence and gateways) are printed
only where a public source read on 5 December 2026 names them: the
OrbitMate ground infrastructure report of October 2026 identifies
Lagos, Nairobi and Johannesburg as Starlink points of presence in
Africa and a confirmed gateway deployment in Nigeria. Every other
market is printed as no in country point of presence or gateway found
in the sources read. That is a statement about the sources read, not
a claim that none exists.

Run: .venv/bin/python src/engine/build_capacity_inputs.py
Output: data/engine/capacity_inputs.csv
"""

from __future__ import annotations

import json
import urllib.request
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "engine" / "capacity_inputs.csv"
REF_YEAR = 2024

GROUND_SEGMENT = {
    "Nigeria": ("point of presence in Lagos; gateway deployment in Nigeria confirmed in public reporting",
                "OrbitMate ground infrastructure report, October 2026"),
    "Kenya": ("point of presence in Nairobi, launched August 2024; reported latency fell from about 229 ms to about 41 ms after it opened",
              "OrbitMate ground infrastructure report, October 2026"),
    "South Africa": ("point of presence in Johannesburg; South Africa has no licence, so the point of presence serves the region, not South African subscribers",
                     "OrbitMate ground infrastructure report, October 2026"),
}
DEFAULT_GROUND = ("no in country point of presence or gateway found in the sources read on 5 Dec 2026",
                  "sources read for this layer, 5 Dec 2026")


def fetch(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def main() -> None:
    inputs = pd.read_csv(ROOT / "data" / "engine" / "country_inputs.csv")
    supp_path = ROOT / "data" / "engine" / "supplementary_countries.csv"
    supp = pd.read_csv(supp_path) if supp_path.exists() else pd.DataFrame()
    land_supp = {}
    if not supp.empty:
        for _, r in supp.iterrows():
            if pd.notna(r.get("land_area_km2")):
                land_supp[r["iso3"]] = (float(r["land_area_km2"]), int(r["land_area_year"]))
    isos = ";".join(sorted(set(inputs.iso3) | set(land_supp)))
    data = fetch(
        f"https://api.worldbank.org/v2/country/{isos}/indicator/AG.LND.TOTL.K2"
        f"?format=json&per_page=20000&date=2018:2025&source=2")
    land = {}
    for r in (data[1] or []):
        if r.get("value") is None or int(r["date"]) > REF_YEAR:
            continue
        iso = r["countryiso3code"]
        if iso not in land or int(r["date"]) > land[iso][1]:
            land[iso] = (float(r["value"]), int(r["date"]))
    land.update({k: v for k, v in land_supp.items() if k not in land})
    rows = []
    countries = list(inputs.country)
    if not supp.empty:
        countries += [c for c in supp.country if c not in countries]
    iso_of = dict(zip(inputs.country, inputs.iso3))
    if not supp.empty:
        iso_of.update(dict(zip(supp.country, supp.iso3)))
    for country in countries:
        iso = iso_of[country]
        area, year = land.get(iso, ("", ""))
        note, source = GROUND_SEGMENT.get(country, DEFAULT_GROUND)
        rows.append({
            "country": country, "iso3": iso,
            "land_area_km2": area, "land_area_year": year,
            "land_area_source": "World Bank WDI AG.LND.TOTL.K2, API pull 5 Dec 2026" if area != "" else "not pulled",
            "ground_segment_note": note,
            "ground_segment_source": source,
        })
    df = pd.DataFrame(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print("wrote", OUT, len(df), "markets")


if __name__ == "__main__":
    main()
