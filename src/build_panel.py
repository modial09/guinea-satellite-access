"""Build the country panel used by the comparison model and the funnel.

Joins: launches.csv, subscribers.csv, prices.csv, pauses.csv,
wdi_long.csv, findex_long.csv (all in data/inventory/).

Definitions, stated once and used everywhere:
- Able household: a household estimated able to pay the full first year
  cost of a kit plus twelve monthly payments without borrowing for basic
  needs. The funnel model estimates this share; the panel carries the
  inputs, not the answer.
- Adoption per million people: latest regulator subscriber count divided
  by population in the same year, times one million.
- Kit price in months of income: kit price in US dollars divided by
  monthly GDP per person (GDP per capita divided by 12). GDP per person
  is a national average, not a household wage; the ratio is a burden
  comparison across countries, not a claim about any one family.

Household size values are approximate, drawn from DHS country reports of
various years, and are flagged low confidence. The tournament varies
household size by plus and minus 20 percent, so no headline rests on the
exact value.

Run: .venv/bin/python src/build_panel.py
Output: data/inventory/panel.csv
"""

import os

import numpy as np
import pandas as pd

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INV = os.path.join(BASE, "data", "inventory")

# Approximate mean household size, DHS country reports, various years.
# Low confidence, flagged in the output. Recheck pending.
HOUSEHOLD_SIZE = {
    "NGA": 5.0, "KEN": 3.9, "GHA": 4.0, "RWA": 4.3, "ZWE": 3.9,
    "GIN": 6.0, "SLE": 5.9, "ZMB": 5.0, "MOZ": 4.6, "MWI": 4.4,
    "GNB": 5.5, "SEN": 8.3, "CPV": 3.6,
}

# Rough US dollar values for local currency prices at the June 2026
# snapshot, used only to place countries on one axis. Source: scope
# section 5.2 conversions (kit USD 380 to 390 in most markets; Nigeria
# kit NGN 590,000 treated as about USD 407 per TechCabal December 2025
# pricing analysis). Flagged as snapshot estimates.
USD_PER_UNIT = {"NGN": 1 / 1450.0, "KES": 1 / 129.0, "GHS": 1 / 10.6,
                "XOF": 1 / 570.0, "USD": 1.0}


def wdi_at(wdi, iso3, indicator, year):
    sub = wdi[(wdi.iso3 == iso3) & (wdi.indicator == indicator) & (wdi.year <= year)]
    if sub.empty:
        return np.nan, np.nan
    row = sub.sort_values("year").iloc[-1]
    return row.value, int(row.year)


def main():
    launches = pd.read_csv(os.path.join(INV, "launches.csv"))
    subs = pd.read_csv(os.path.join(INV, "subscribers.csv"), parse_dates=["date"])
    prices = pd.read_csv(os.path.join(INV, "prices.csv"))
    pauses = pd.read_csv(os.path.join(INV, "pauses.csv"), parse_dates=["start_date", "end_date"])
    wdi = pd.read_csv(os.path.join(INV, "wdi_long.csv"))
    try:
        findex = pd.read_csv(os.path.join(INV, "findex_long.csv"))
    except FileNotFoundError:
        findex = pd.DataFrame(columns=["iso3", "indicator", "year", "value"])

    rows = []
    for _, L in launches.iterrows():
        iso3 = L.iso3
        r = {"country": L.country, "iso3": iso3, "status": L.status,
             "launch_date": L.launch_date if isinstance(L.launch_date, str) else ""}
        launched = isinstance(L.launch_date, str) and L.launch_date != ""
        launch_year = int(L.launch_date[:4]) if launched else 2024
        ref_year = launch_year if launched else 2024
        for ind in ["population_total", "gdp_per_capita_usd", "electricity_access_pct",
                    "internet_use_pct", "urban_share_pct", "pop_age_0_14_pct"]:
            val, yr = wdi_at(wdi, iso3, ind, ref_year)
            r[ind + "_at_launch"] = val
            r[ind + "_year"] = yr
        for ind in ["account_ownership_pct_15plus", "mobile_money_account_pct_15plus"]:
            val, yr = wdi_at(findex, iso3, ind, 2025)
            r[ind] = val
            r[ind + "_year"] = yr
        r["household_size_est"] = HOUSEHOLD_SIZE.get(iso3, np.nan)
        pop = r["population_total_at_launch"]
        r["households_est"] = pop / r["household_size_est"] if pop == pop and r["household_size_est"] == r["household_size_est"] else np.nan

        s = subs[subs.iso3 == iso3].sort_values("date")
        if not s.empty:
            latest = s.iloc[-1]
            r["subscribers_latest"] = int(latest.subscribers)
            r["subscribers_latest_date"] = latest.date.date().isoformat()
            pop_latest, pop_latest_year = wdi_at(wdi, iso3, "population_total", latest.date.year)
            # Stored explicitly after the 4 Dec 2026 audit found the
            # denominator year was recorded nowhere in the panel.
            r["population_year_for_adoption"] = pop_latest_year
            r["households_latest_est"] = pop_latest / r["household_size_est"] if pop_latest == pop_latest and r["household_size_est"] == r["household_size_est"] else np.nan
            r["adoption_per_million"] = latest.subscribers / pop_latest * 1e6 if pop_latest == pop_latest else np.nan
            r["adoption_per_100k_households"] = latest.subscribers / (pop_latest / r["household_size_est"]) * 1e5 if pop_latest == pop_latest and r["household_size_est"] == r["household_size_est"] else np.nan
            if launched:
                launch_dt = pd.Timestamp(L.launch_date)
                r["months_since_launch_at_latest"] = round((latest.date - launch_dt).days / 30.44, 1)
            first = s.iloc[0]
            span_months = max((latest.date - first.date).days / 30.44, 1.0)
            r["cagr_subscribers"] = (latest.subscribers / first.subscribers) ** (12.0 / span_months) - 1
        p = prices[prices.iso3 == iso3]
        if not p.empty:
            p = p.iloc[0]
            conv = USD_PER_UNIT.get(p.currency, np.nan)
            r["kit_usd_snapshot"] = p.kit_standard * conv if conv == conv else np.nan
            r["monthly_usd_snapshot"] = p.monthly_standard * conv if conv == conv else np.nan
            gdp_m = r["gdp_per_capita_usd_at_launch"] / 12.0
            r["kit_months_of_gdp_per_person"] = r["kit_usd_snapshot"] / gdp_m if gdp_m == gdp_m else np.nan
            r["monthly_share_of_gdp_per_person"] = r["monthly_usd_snapshot"] / gdp_m if gdp_m == gdp_m else np.nan
            r["has_lite_plan"] = int(isinstance(p.monthly_lite, (int, float)) and p.monthly_lite == p.monthly_lite)
        pz = pauses[pauses.iso3 == iso3]
        pause_days = 0
        for _, q in pz.iterrows():
            end = q.end_date if pd.notna(q.end_date) else q.start_date
            pause_days += max((end - q.start_date).days, 0)
        r["pause_days_country_specific"] = pause_days
        rows.append(r)

    panel = pd.DataFrame(rows)
    panel.to_csv(os.path.join(INV, "panel.csv"), index=False)
    print(panel[["iso3", "status", "subscribers_latest", "adoption_per_million",
                 "kit_months_of_gdp_per_person", "electricity_access_pct_at_launch"]].to_string())


if __name__ == "__main__":
    main()
