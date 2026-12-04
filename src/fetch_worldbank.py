"""Pull World Bank country indicators for the Starlink Africa panel.

Source: World Bank World Development Indicators API (api.worldbank.org),
free, no key. Also attempts the Global Findex database (World Bank source
28) for account ownership. Every failure is written to
data/inventory/fetch_log.md so a missing dataset is a logged fact, not a
silent gap.

Run: .venv/bin/python src/fetch_worldbank.py
Output: data/inventory/wdi_long.csv, data/inventory/findex_long.csv
"""

import csv
import json
import os
import urllib.request

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(BASE, "data", "inventory")

COUNTRIES = [
    "NGA", "KEN", "GHA", "RWA", "ZWE", "ZMB", "MOZ", "SLE", "MWI", "CPV",
    "GNB", "SEN", "BEN", "BWA", "LBR", "MDG", "NER", "TCD", "SSD", "GIN",
    "ZAF", "NAM", "CMR", "AGO", "CIV", "TZA", "UGA", "ETH",
]

WDI_INDICATORS = {
    "SP.POP.TOTL": "population_total",
    "NY.GDP.PCAP.CD": "gdp_per_capita_usd",
    "EG.ELC.ACCS.ZS": "electricity_access_pct",
    "IT.NET.USER.ZS": "internet_use_pct",
    "SP.URB.TOTL.IN.ZS": "urban_share_pct",
    "SP.POP.0014.TO.ZS": "pop_age_0_14_pct",
}

FINDEX_INDICATORS = {
    "account.t.d": "account_ownership_pct_15plus",
    "mobileaccount.t.d": "mobile_money_account_pct_15plus",
}


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def pull(source, countries, indicators, years):
    rows, log = [], []
    ctry = ";".join(countries)
    for code, label in indicators.items():
        url = (
            f"https://api.worldbank.org/v2/country/{ctry}/indicator/{code}"
            f"?format=json&per_page=20000&date={years}&source={source}"
        )
        try:
            data = fetch(url)
            records = data[1] if len(data) > 1 and data[1] else []
            got = 0
            for r in records:
                if r.get("value") is not None:
                    rows.append({
                        # Findex (source 28) leaves countryiso3code empty;
                        # country.id carries the ISO3 code there.
                        "iso3": r.get("countryiso3code") or r["country"]["id"],
                        "indicator": label,
                        "year": int(r["date"]),
                        "value": r["value"],
                    })
                    got += 1
            log.append(f"source {source} indicator {code} ({label}): {got} values")
            if got == 0:
                log.append(f"  WARNING: no values returned for {code}")
        except Exception as exc:  # noqa: BLE001 - log and continue by design
            log.append(f"source {source} indicator {code} ({label}): FAILED {exc}")
    return rows, log


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    log_lines = ["# Fetch log, World Bank pulls", ""]
    wdi, log = pull(2, COUNTRIES, WDI_INDICATORS, "2018:2025")
    log_lines += log
    with open(os.path.join(OUT_DIR, "wdi_long.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["iso3", "indicator", "year", "value"])
        w.writeheader()
        w.writerows(sorted(wdi, key=lambda r: (r["iso3"], r["indicator"], r["year"])))
    findex, log = pull(28, COUNTRIES, FINDEX_INDICATORS, "2014:2025")
    log_lines += log
    with open(os.path.join(OUT_DIR, "findex_long.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["iso3", "indicator", "year", "value"])
        w.writeheader()
        w.writerows(sorted(findex, key=lambda r: (r["iso3"], r["indicator"], r["year"])))
    log_lines.append("")
    log_lines.append(f"WDI rows: {len(wdi)}; Findex rows: {len(findex)}")
    with open(os.path.join(OUT_DIR, "fetch_log.md"), "w") as f:
        f.write("\n".join(log_lines) + "\n")
    print("\n".join(log_lines))


if __name__ == "__main__":
    main()
