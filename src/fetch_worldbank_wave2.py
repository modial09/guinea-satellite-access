"""Wave 2 extension pull, 4 December 2026.

Adds WDI indicators the first two pulls did not carry, at the finest level
the World Bank API publishes (national annual; rural and urban electricity
access are the finest geographic split available in WDI), for the same 28
country panel. Also retries the two indicators the first log recorded as
failed or empty (national electricity access EG.ELC.ACCS.ZS, and the Findex
mobile money account code), and tries extra Findex 2025 indicators.
Every failure is written to data/inventory/fetch_log_wave2.md.
Output: data/inventory/wdi_wave2_long.csv, data/inventory/findex_wave2_long.csv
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

WDI_NEW = {
    "EG.ELC.ACCS.RU.ZS": "electricity_access_rural_pct",
    "EG.ELC.ACCS.UR.ZS": "electricity_access_urban_pct",
    "IT.NET.BBND": "fixed_broadband_subscriptions_total",
    "SI.POV.DDAY": "poverty_headcount_3usd_pct",
    "SI.POV.LMIC": "poverty_headcount_lower_middle_income_pct",
    "SP.RUR.TOTL.ZS": "rural_population_share_pct",
    "IT.NET.SECR.P6": "secure_internet_servers_per_million",
    "NY.GDP.MKTP.CD": "gdp_current_usd",
}
WDI_RETRY = {"EG.ELC.ACCS.ZS": "electricity_access_pct"}
FINDEX_NEW = {
    "account.t.d": "account_ownership_pct_15plus",
    "mobileaccount.t.d": "mobile_money_account_pct_15plus",
    "g20.t.d": "made_or_received_digital_payment_pct_15plus",
    "saved.fin.t.d": "saved_at_financial_institution_pct_15plus",
    "borrowed.t.d": "borrowed_any_source_pct_15plus",
}


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return json.loads(resp.read().decode("utf-8"))


def pull(source, indicators, years):
    rows, log = [], []
    ctry = ";".join(COUNTRIES)
    for code, label in indicators.items():
        url = (f"https://api.worldbank.org/v2/country/{ctry}/indicator/{code}"
               f"?format=json&per_page=20000&date={years}&source={source}")
        try:
            data = fetch(url)
            records = data[1] if len(data) > 1 and data[1] else []
            got = 0
            for r in records:
                if r.get("value") is not None:
                    rows.append([r["countryiso3code"], label, r["date"], r["value"]])
                    got += 1
            log.append(f"source {source} indicator {code} ({label}): {got} values")
            if got == 0:
                log.append(f"  WARNING: no values returned for {code}")
        except Exception as e:
            log.append(f"source {source} indicator {code} ({label}): FAILED {e}")
    return rows, log


def main():
    log = ["# Fetch log, Wave 2 World Bank pulls, 2026-12-04", ""]
    wdi_rows, l1 = pull(2, {**WDI_NEW, **WDI_RETRY}, "2015:2025")
    log += l1 + [""]
    fin_rows, l2 = pull(28, FINDEX_NEW, "2011:2025")
    log += l2 + [""]
    for name, rows in [("wdi_wave2_long.csv", wdi_rows), ("findex_wave2_long.csv", fin_rows)]:
        with open(os.path.join(OUT_DIR, name), "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["iso3", "indicator", "year", "value"])
            w.writerows(sorted(rows))
        log.append(f"{name}: {len(rows)} rows")
    with open(os.path.join(OUT_DIR, "fetch_log_wave2.md"), "w") as f:
        f.write("\n".join(log) + "\n")
    print("\n".join(log))


if __name__ == "__main__":
    main()
