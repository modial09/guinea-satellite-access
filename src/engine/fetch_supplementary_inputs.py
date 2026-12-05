"""Pull World Bank inputs for the markets the original panel never held.

The panel in data/inventory/panel.csv covers 22 countries. The engine
completion work of 5 December 2026 adds the launched African markets
that were missing from it, plus the credible unlaunched markets, as a
supplementary file in data/engine/. Market facts (status, launch
timing, source class) are stated in MARKETS below, each with its
source. Every economic input comes from this pull of the World Bank
World Development Indicators API (source 2) and the Global Findex
database (source 28), both free with no key, pulled 5 December 2026.
Values are the latest published value in or before the reference year
2024, the same convention the panel uses. A value the source does not
publish stays blank. Nothing is filled by invention.

Household size is left blank for every supplementary market: no
sourced household size is on file for them in this repository, so
their households stay blank and the engine prints inputs incomplete
for them rather than inventing a household count.

Run: .venv/bin/python src/engine/fetch_supplementary_inputs.py
Output: data/engine/supplementary_countries.csv
"""

from __future__ import annotations

import json
import urllib.request
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "engine" / "supplementary_countries.csv"
REF_YEAR = 2024

# country, iso3, role, status, launch_date, source class for the market fact
MARKETS = [
    ("Burundi", "BDI", "launched_no_count", "launched", "",
     "launched market list, Tech.Africa checked 16 Jun 2026 and Space in Africa 2026 report summary; no regulator subscriber count found, searched 5 Dec 2026"),
    ("Central African Republic", "CAF", "launched_no_count", "launched", "2026-03",
     "licence March 2026 reported in dated launch roundups, November 2026; no regulator subscriber count found, searched 5 Dec 2026"),
    ("DR Congo", "COD", "launched_no_count", "launched", "2025-05",
     "licence granted by the ARPTC, announced May 2025 after the March 2024 ban was reversed; no ARPTC Starlink subscriber count found, repo search 4 Dec 2026 and rechecked 5 Dec 2026"),
    ("Eswatini", "SWZ", "launched_no_count", "launched", "",
     "launched market list, Tech.Africa checked 16 Jun 2026; ESCCOM publishes no Starlink count, repo search 4 Dec 2026"),
    ("Lesotho", "LSO", "launched_no_count", "launched", "2025-04-14",
     "LCA licensed Starlink on 14 April 2025 for 10 years, repo search 4 Dec 2026; no LCA subscriber statistic found"),
    ("Somalia", "SOM", "launched_no_count", "launched", "2025-04",
     "licence granted April 2025, reported at the time with the Lesotho licence; no regulator subscriber count found, searched 5 Dec 2026"),
    ("Sao Tome and Principe", "STP", "launched_no_count", "launched", "2025-12",
     "launch December 2025 reported by Space in Africa, 13 Dec 2025; no regulator subscriber count found, searched 5 Dec 2026"),
    ("Uganda", "UGA", "launched_no_count", "launched", "2026-05",
     "UCC licensed Starlink in May 2026 and commercial service began September 2026 in secondary reporting, repo search 4 Dec 2026; no UCC subscriber statistic found yet"),
    ("Cote d'Ivoire", "CIV", "launched_no_count", "launched", "2026",
     "launched after June 2026, reported in dated launch roundups, November 2026; no regulator subscriber count found, searched 5 Dec 2026"),
    ("Seychelles", "SYC", "launched_no_count", "launched", "2026",
     "launched after June 2026, reported in dated launch roundups, November 2026; no regulator subscriber count found, searched 5 Dec 2026"),
    ("Equatorial Guinea", "GNQ", "launched_no_count", "launched", "2026-08-29",
     "live 29 August 2026 on a provisional approval, reported at the time; no regulator subscriber count found, searched 5 Dec 2026"),
    ("Cameroon", "CMR", "not_launched_credible", "not_launched", "",
     "credible entry process: the ART submitted a draft concession agreement and technical specifications for Starlink Cameroun SARL, stated by the Minister of Posts and Telecommunications in the 2025 budget review, reported by Space in Africa 13 Dec 2025"),
    ("Tanzania", "TZA", "not_launched_credible", "not_launched", "",
     "documented licence application: TCRA publicly confirmed in November 2024 that Starlink Satellite Tanzania Limited had applied for national network facilities and national application services licences; still under review in June 2026 reporting"),
]

WDI = {
    "SP.POP.TOTL": "population_total",
    "NY.GDP.PCAP.CD": "gdp_per_capita_usd",
    "EG.ELC.ACCS.ZS": "electricity_access_pct",
    "IT.NET.USER.ZS": "internet_use_pct",
    "SP.URB.TOTL.IN.ZS": "urban_share_pct",
    "AG.LND.TOTL.K2": "land_area_km2",
}
FINDEX = {
    "account.t.d": "account_pct",
    "mobileaccount.t.d": "mobile_money_pct",
}


def fetch(url: str):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def pull(source: int, isos: str, indicators: dict) -> dict:
    out: dict = {}
    for code, label in indicators.items():
        data = fetch(
            f"https://api.worldbank.org/v2/country/{isos}/indicator/{code}"
            f"?format=json&per_page=20000&date=2018:2025&source={source}")
        for r in (data[1] or []):
            if r.get("value") is None:
                continue
            iso = r.get("countryiso3code") or r["country"]["id"]
            year = int(r["date"])
            if year > REF_YEAR:
                continue
            prev = out.setdefault(iso, {}).get(label)
            if prev is None or year > prev[0]:
                out[iso][label] = (year, float(r["value"]))
    return out


def main() -> None:
    isos = ";".join(m[1] for m in MARKETS)
    wdi = pull(2, isos, WDI)
    findex = pull(28, isos, FINDEX)
    rows = []
    for country, iso, role, status, launch, source_class in MARKETS:
        w = wdi.get(iso, {})
        f = findex.get(iso, {})

        def val(d, key):
            return d[key][1] if key in d else ""

        def yr(d, key):
            return d[key][0] if key in d else ""

        rows.append({
            "country": country, "iso3": iso, "role": role, "status": status,
            "launch_date": launch,
            "population_total": val(w, "population_total"),
            "population_year": yr(w, "population_total"),
            "households": "", "household_size": "",
            "household_size_basis": "not on file; left blank, never invented",
            "gdp_per_capita_usd": round(val(w, "gdp_per_capita_usd"), 2) if "gdp_per_capita_usd" in w else "",
            "gdp_year": yr(w, "gdp_per_capita_usd"),
            "electricity_access_pct": val(w, "electricity_access_pct"),
            "electricity_year": yr(w, "electricity_access_pct"),
            "internet_use_pct": val(w, "internet_use_pct"),
            "urban_share_pct": val(w, "urban_share_pct"),
            "account_pct": val(f, "account_pct"), "account_year": yr(f, "account_pct"),
            "mobile_money_pct": val(f, "mobile_money_pct"), "mobile_money_year": yr(f, "mobile_money_pct"),
            "land_area_km2": val(w, "land_area_km2"), "land_area_year": yr(w, "land_area_km2"),
            "kit_usd": "", "monthly_usd": "",
            "price_basis": "no price on file",
            "subscribers_latest": "", "subscribers_date": "",
            "source_class": source_class,
            "input_source": "World Bank WDI and Global Findex API pull, 5 Dec 2026; latest value in or before 2024",
        })
    df = pd.DataFrame(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print("wrote", OUT, len(df), "markets")


if __name__ == "__main__":
    main()
