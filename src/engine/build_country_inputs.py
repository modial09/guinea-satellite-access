"""Build the Decision Engine country inputs file.

Every row is built from the programme inventory files, never typed from
memory:

- data/inventory/panel.csv for households, income, electricity, payment
  rates and subscriber counts (World Bank and Findex values at launch
  year, as held in the panel).
- data/processed/pause_exposure.csv for the capacity open share
  (1 minus capacity pause exposure).
- results/wave3/unified_funnel_central.csv is NOT read here; the engine
  recomputes pools from these inputs.

Price basis per country is printed in the price_basis column. Rwanda
and Benin prices are the flagged estimates the Wave 3 model used
(Rwanda: Standard kit RWF 549,000 and Residential RWF 60,000 at a
flagged 1,450 RWF per USD, Wave 1 Loop B; Benin: launch prices CFA
400,000 kit and CFA 30,000 monthly at a flagged 600 CFA per USD,
Agence Ecofin launch reporting, November 2023). Guinea prices are the
legal offer built by the programme, not a market price: Mini kit USD
200 (Starlink price table checked 16 June 2026) and Lite month USD
45.00 (397,831 GNF at the BCRG rate of 8,840.6873 GNF per USD,
4 December 2026). Guinea and Guinea-Bissau are separate countries and
are never merged: Guinea-Bissau appears only as its own launched row.

Rwanda subscribers: the panel carries 4,002, a satellite category point.
The engine uses the RURA Starlink named count of 3,969 (June 2026),
following the programme ruling in src/models/wave3.py.

Run: .venv/bin/python src/engine/build_country_inputs.py
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "data" / "engine" / "country_inputs.csv"

# country, role in the engine
ROLES = {
    "Nigeria": "measured",
    "Kenya": "measured",
    "Ghana": "measured",
    "Rwanda": "measured",
    "Benin": "measured",
    "Zimbabwe": "annex_category_count",
    "Botswana": "annex_secondary_count",
    "Cabo Verde": "annex_derived_count",
    "Guinea": "entry_case",
    "Senegal": "launched_no_count",
    "Mozambique": "launched_no_count",
    "Malawi": "launched_no_count",
    "Zambia": "launched_no_count",
    "Sierra Leone": "launched_no_count",
    "Guinea-Bissau": "launched_no_count",
    "South Africa": "not_launched",
    "Namibia": "not_launched",
}

FLAGGED_PRICES = {  # kit USD, monthly USD, basis
    "Rwanda": (549000 / 1450.0, 60000 / 1450.0,
               "flagged estimate: RWF prices at 1,450 RWF per USD, Wave 1 Loop B"),
    "Benin": (400000 / 600.0, 30000 / 600.0,
              "flagged estimate: CFA launch prices at 600 CFA per USD, Ecofin Nov 2023"),
    "Guinea": (200.0, 397831 / 8840.6873,
               "programme legal offer: Mini kit USD 200 (price table 16 Jun 2026); Lite month 397,831 GNF at BCRG 4 Dec 2026"),
}

BENIN_HH_SIZE = 4.8  # estimate, flagged, as in src/models/wave3.py


def main() -> None:
    panel = pd.read_csv(ROOT / "data/inventory/panel.csv").set_index("country")
    pause = pd.read_csv(ROOT / "data/processed/pause_exposure.csv").set_index("iso3")
    rows = []
    for country, role in ROLES.items():
        r = panel.loc[country]
        iso = r["iso3"]
        households = r["households_est"]
        hh_size = r["household_size_est"]
        if country == "Benin" and pd.isna(households):
            hh_size = BENIN_HH_SIZE
            households = float(r["population_total_at_launch"]) / BENIN_HH_SIZE
        kit, monthly, basis = (FLAGGED_PRICES.get(country) or (
            r["kit_usd_snapshot"], r["monthly_usd_snapshot"],
            "panel snapshot checked 16 Jun 2026" if pd.notna(r["kit_usd_snapshot"]) else "no price on file"))
        subs = r["subscribers_latest"]
        if country == "Rwanda":
            subs = 3969.0  # RURA Starlink named count, June 2026
        open_share = None
        if iso in pause.index and pd.notna(pause.loc[iso, "pause_exposure_capacity"]):
            open_share = round(1.0 - float(pause.loc[iso, "pause_exposure_capacity"]), 3)
        capacity_basis_override = None
        if country == "Zimbabwe":
            # The pause file exposure for Zimbabwe is an open ended upper
            # bound (Harare, no documented end). Used as a capacity share
            # it cuts the pool below the category count, which is
            # impossible for a pool. Wave 3 therefore kept the labelled
            # annex value of 0.85; the engine does the same and prints it.
            open_share = 0.85
            capacity_basis_override = "labelled annex value 0.85 from Wave 3; the pause file exposure is an open ended upper bound and is not a capacity share"
        rows.append({
            "country": country,
            "iso3": iso,
            "role": role,
            "status": r["status"],
            "launch_date": r["launch_date"] if pd.notna(r["launch_date"]) else "",
            "households": round(float(households)) if pd.notna(households) else "",
            "household_size": hh_size if pd.notna(hh_size) else "",
            "gdp_per_capita_usd": round(float(r["gdp_per_capita_usd_at_launch"]), 2),
            "gdp_year": int(r["gdp_per_capita_usd_year"]),
            "electricity_access_pct": r["electricity_access_pct_at_launch"],
            "electricity_year": int(r["electricity_access_pct_year"]),
            "internet_use_pct": r["internet_use_pct_at_launch"],
            "urban_share_pct": r["urban_share_pct_at_launch"],
            "account_pct": r["account_ownership_pct_15plus"] if pd.notna(r["account_ownership_pct_15plus"]) else "",
            "account_year": int(r["account_ownership_pct_15plus_year"]) if pd.notna(r["account_ownership_pct_15plus_year"]) else "",
            "mobile_money_pct": r["mobile_money_account_pct_15plus"] if pd.notna(r["mobile_money_account_pct_15plus"]) else "",
            "mobile_money_year": int(r["mobile_money_account_pct_15plus_year"]) if pd.notna(r["mobile_money_account_pct_15plus_year"]) else "",
            "gini": 0.40,
            "gini_basis": "assumption 0.40, varied 0.35 to 0.45 in the funnel grid; Guinea survey build uses its measured distribution separately",
            "kit_usd": round(float(kit), 2) if pd.notna(kit) else "",
            "monthly_usd": round(float(monthly), 2) if pd.notna(monthly) else "",
            "price_basis": basis,
            "capacity_open_share": open_share if open_share is not None else "",
            "capacity_basis": capacity_basis_override or ("pause exposure file" if open_share is not None else "no pause record; engine central case uses the labelled undocumented share"),
            "subscribers_latest": int(subs) if pd.notna(subs) else "",
            "subscribers_date": r["subscribers_latest_date"] if pd.notna(r["subscribers_latest_date"]) else "",
            "months_since_launch": r["months_since_launch_at_latest"] if pd.notna(r["months_since_launch_at_latest"]) else "",
            "cagr_subscribers": round(float(r["cagr_subscribers"]), 3) if pd.notna(r["cagr_subscribers"]) else "",
        })
    df = pd.DataFrame(rows)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT, index=False)
    print("wrote", OUT, len(df), "countries")
    print(df[["country", "role", "households", "kit_usd", "monthly_usd",
              "subscribers_latest"]].to_string(index=False))


if __name__ == "__main__":
    main()
