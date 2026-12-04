"""Household funnel model for the Starlink Africa adoption study.

Purpose
-------
Pass the households of each country through seven filters, in a fixed
order, and count how many households remain after each filter. The final
count is an upper bound pool: households that could, on the stated rates
and assumptions, buy and use the service. It is not a forecast of sales.

The seven filters, in order:
1. Electricity access. Sourced rate from the country panel.
2. Kit affordability. Labelled assumption, method stated below.
3. Monthly affordability. Labelled assumption, method stated below.
4. Payment access. Sourced Findex rates from the country panel.
5. Seller access. No public source. Labelled range 0.4 to 0.8.
6. Capacity availability. Share of months since launch with sign ups
   open, from the pauses file where documented for the country, else a
   labelled range.
7. Installation confidence. No public source. Labelled range 0.5 to 0.9.

Affordability method, stated exactly
-------------------------------------
Household income is modelled as a lognormal distribution. A lognormal
distribution is a spread of incomes where most households sit below the
average and a smaller number of richer households pull the average up,
which matches how income is spread in real countries.

Mean household monthly income is approximated as GDP per person times
household size times an income adjustment factor of 0.7 (varied 0.6 to
0.8), divided by 12. The adjustment factor exists because GDP per person
counts all output in the economy, while households receive only part of
it as income they can spend.

The spread of the distribution comes from a Gini assumption of 0.40
(varied 0.35 to 0.45) if no sourced Gini is in the data. The Gini is a
standard measure of income inequality that runs from 0, where every
household earns the same, to 1, where one household earns everything.
For a lognormal distribution the Gini fixes the spread through the
relation Gini = 2 * Phi(sigma / sqrt(2)) - 1, where Phi is the standard
normal cumulative distribution and sigma is the spread of log income.

A household passes kit affordability if the kit cost, spread over 12
monthly payments, plus the monthly plan, takes no more than 15 percent
of monthly income (threshold varied 10 to 25 percent in the sensitivity
runs). A household passes monthly affordability if the monthly plan
alone takes no more than 10 percent of monthly income (varied 5 to 15
percent).

Every one of these affordability inputs is a labelled assumption, never
a finding: the adjustment factor, the Gini, both thresholds, and the 12
month spread of the kit cost.

Kit and monthly affordability both depend on the same household income,
so they are not multiplied as if they were separate chances. A household
passes both when its income clears the higher of the two income lines.
The code tracks the highest income line set so far, which keeps the
funnel counts honest and falling in order.

Countries
---------
Observed: Nigeria, Kenya, Ghana, Rwanda, Zimbabwe. Each has regulator
subscriber counts in the panel, latest date 2025-12-31 to 2026-06-30
depending on country.

Rwanda has no kit or monthly price in the panel or the prices file. Its
price inputs are the median kit and monthly snapshot prices of the other
four observed countries. That is an estimate, flagged in every output.

Guinea scenario: Guinea has no licence and no price. The scenario uses
the Guinea-Bissau launch prices held in the panel for Guinea-Bissau
(kit 400 dollars, monthly plan 63.16 dollars, snapshot at the
Guinea-Bissau launch on 2025-06-19). These are an anchor for a scenario,
never a Guinea price, and Guinea and Guinea-Bissau are never conflated.

Validation rule
---------------
The final pool must be larger than actual subscribers in every observed
country. If any country fails this floor test, the failure is reported
in funnel_notes.md with the filter that is probably too harsh. The model
is never tuned silently to pass.

Sources and dates
-----------------
Panel rates: World Bank and Findex values as held in
data/inventory/panel.csv, with the year of each value in that file
(electricity access and GDP per person at launch year, Findex account
and mobile money ownership for 2024 in most countries and 2017 for
Rwanda). Prices: panel snapshot prices checked 2026-06-16 against
Starlink order pages, except Guinea-Bissau launch prices of 2025-06-19.
Pauses: data/inventory/pauses.csv, scope section 5.4 dated 2026-12-04.
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

REPO_ROOT = Path(__file__).resolve().parents[2]
PANEL_PATH = REPO_ROOT / "data" / "inventory" / "panel.csv"
PAUSES_PATH = REPO_ROOT / "data" / "inventory" / "pauses.csv"
OUT_DIR = REPO_ROOT / "results" / "funnel"

OBSERVED = ["Nigeria", "Kenya", "Ghana", "Rwanda", "Zimbabwe"]
SCENARIO = ["Guinea"]
ALL_COUNTRIES = OBSERVED + SCENARIO

STAGES = [
    "households_start",
    "after_electricity",
    "after_kit_affordability",
    "after_monthly_affordability",
    "after_payment_access",
    "after_seller_access",
    "after_capacity_availability",
    "after_installation_confidence_final_pool",
]

CENTRAL = {
    "income_adjustment": 0.7,
    "gini": 0.40,
    "kit_threshold": 0.15,
    "monthly_threshold": 0.10,
    "kit_spread_months": 12,
    "seller_access": 0.6,
    "installation_confidence": 0.7,
    "capacity_undocumented": 0.85,
    "payment_basis": "account",
}

LOW = {
    "income_adjustment": 0.6,
    "gini": 0.45,
    "kit_threshold": 0.10,
    "monthly_threshold": 0.05,
    "kit_spread_months": 12,
    "seller_access": 0.4,
    "installation_confidence": 0.5,
    "capacity_undocumented": 0.70,
    "payment_basis": "mobile_money",
}

HIGH = {
    "income_adjustment": 0.8,
    "gini": 0.35,
    "kit_threshold": 0.25,
    "monthly_threshold": 0.15,
    "kit_spread_months": 12,
    "seller_access": 0.8,
    "installation_confidence": 0.9,
    "capacity_undocumented": 1.0,
    "payment_basis": "account",
}


def sigma_from_gini(gini: float) -> float:
    """Spread of log income implied by a Gini value for a lognormal."""
    return math.sqrt(2.0) * float(norm.ppf((gini + 1.0) / 2.0))


def share_above(mean_income: float, gini: float, income_line: float) -> float:
    """Share of households with monthly income above an income line."""
    if income_line <= 0:
        return 1.0
    sigma = sigma_from_gini(gini)
    mu = math.log(mean_income) - sigma**2 / 2.0
    z = (math.log(income_line) - mu) / sigma
    return float(1.0 - norm.cdf(z))


def capacity_rate(country: str, case: dict, documented: dict) -> float:
    """Share of time since launch with sign ups open.

    Documented countries use their pause days from the pauses work in the
    panel. The low case takes a further tenth off and the high case adds
    a tenth back, capped at 0 and 1, because the Nigeria pause that began
    in October 2025 has no documented end date. Countries with no
    documented pause use the labelled undocumented value for the case.
    """
    if country in documented:
        central_share = documented[country]
        if case is LOW:
            return max(0.0, central_share - 0.10)
        if case is HIGH:
            return min(1.0, central_share + 0.10)
        return central_share
    return case["capacity_undocumented"]


def documented_capacity(panel: pd.DataFrame) -> dict:
    """Open share for countries with country specific pause days."""
    out = {}
    for _, row in panel.iterrows():
        days = row.get("pause_days_country_specific")
        months = row.get("months_since_launch_at_latest")
        if pd.notna(days) and float(days) > 0 and pd.notna(months) and float(months) > 0:
            total_days = float(months) * 365.25 / 12.0
            out[row["country"]] = max(0.0, 1.0 - float(days) / total_days)
    return out


def run_funnel(country: str, row: pd.Series, case: dict, documented: dict,
               kit_usd: float, monthly_usd: float) -> dict:
    """Run one country through the seven filters under one case."""
    households = float(row["households_est"])
    counts = {"households_start": households}

    # Filter 1: electricity access, sourced panel rate.
    current = households * float(row["electricity_access_pct_at_launch"]) / 100.0
    counts["after_electricity"] = current

    # Filters 2 and 3: affordability, from the same income distribution.
    mean_income = (
        float(row["gdp_per_capita_usd_at_launch"])
        * float(row["household_size_est"])
        * case["income_adjustment"]
        / 12.0
    )
    kit_monthly_burden = kit_usd / case["kit_spread_months"] + monthly_usd
    kit_income_line = kit_monthly_burden / case["kit_threshold"]
    monthly_income_line = monthly_usd / case["monthly_threshold"]

    share_kit = share_above(mean_income, case["gini"], kit_income_line)
    current = counts["after_electricity"] * share_kit
    counts["after_kit_affordability"] = current

    joint_line = max(kit_income_line, monthly_income_line)
    share_joint = share_above(mean_income, case["gini"], joint_line)
    current = counts["after_electricity"] * share_joint
    counts["after_monthly_affordability"] = current

    # Filter 4: payment access, sourced Findex rates.
    if case["payment_basis"] == "mobile_money":
        pay_rate = float(row["mobile_money_account_pct_15plus"]) / 100.0
    else:
        pay_rate = float(row["account_ownership_pct_15plus"]) / 100.0
    current = current * pay_rate
    counts["after_payment_access"] = current

    # Filter 5: seller access, labelled range only, no public source.
    current = current * case["seller_access"]
    counts["after_seller_access"] = current

    # Filter 6: capacity availability.
    current = current * capacity_rate(country, case, documented)
    counts["after_capacity_availability"] = current

    # Filter 7: installation confidence, labelled range only.
    current = current * case["installation_confidence"]
    counts["after_installation_confidence_final_pool"] = current

    return counts


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    panel = pd.read_csv(PANEL_PATH)
    panel = panel.set_index("country")

    documented = documented_capacity(panel.reset_index())

    # Price inputs. Observed countries use their panel snapshot prices.
    # Rwanda has no price anywhere in the data, so it uses the median of
    # the other four observed countries, flagged as an estimate.
    prices = {}
    for country in OBSERVED:
        kit = panel.loc[country, "kit_usd_snapshot"]
        monthly = panel.loc[country, "monthly_usd_snapshot"]
        prices[country] = (
            None if pd.isna(kit) else float(kit),
            None if pd.isna(monthly) else float(monthly),
        )
    known_kits = [v[0] for v in prices.values() if v[0] is not None]
    known_monthly = [v[1] for v in prices.values() if v[1] is not None]
    median_kit = float(np.median(known_kits))
    median_monthly = float(np.median(known_monthly))
    price_note = {}
    for country in OBSERVED:
        if prices[country][0] is None:
            prices[country] = (median_kit, median_monthly)
            price_note[country] = (
                "Estimate: median kit and monthly snapshot price of the "
                "other four observed countries, because no Rwanda price "
                "exists in the panel or the prices file"
            )
        else:
            price_note[country] = (
                "Panel snapshot price, Starlink order pages checked "
                "2026-06-16"
            )

    # Guinea scenario: Guinea-Bissau launch prices from the panel, used
    # as a labelled anchor only. Guinea has no licence and no price.
    gnb = panel.loc["Guinea-Bissau"]
    prices["Guinea"] = (float(gnb["kit_usd_snapshot"]),
                        float(gnb["monthly_usd_snapshot"]))
    price_note["Guinea"] = (
        "Scenario anchor only: Guinea-Bissau launch prices of 2025-06-19 "
        "as held in the panel. Guinea has no licence and no price"
    )

    central_rows, range_rows = [], []
    central_final = {}
    for country in ALL_COUNTRIES:
        row = panel.loc[country]
        kit_usd, monthly_usd = prices[country]
        subscribers = row["subscribers_latest"]
        subscribers = None if pd.isna(subscribers) else float(subscribers)

        central = run_funnel(country, row, CENTRAL, documented, kit_usd, monthly_usd)
        low = run_funnel(country, row, LOW, documented, kit_usd, monthly_usd)
        high = run_funnel(country, row, HIGH, documented, kit_usd, monthly_usd)
        central_final[country] = central[STAGES[-1]]

        central_rows.append({
            "country": country,
            "country_type": "observed" if country in OBSERVED else "scenario_anchor_only",
            "households_start": central["households_start"],
            **{s: central[s] for s in STAGES[1:]},
            "actual_subscribers_latest": subscribers,
            "actual_subscribers_date": row["subscribers_latest_date"]
            if pd.notna(row["subscribers_latest_date"]) else "",
            "final_pool_above_actual_subscribers": (
                "" if subscribers is None
                else bool(central[STAGES[-1]] > subscribers)
            ),
            "kit_usd_used": kit_usd,
            "monthly_usd_used": monthly_usd,
            "price_basis": price_note[country],
        })
        for stage in STAGES:
            range_rows.append({
                "country": country,
                "stage": stage,
                "households_low_case": low[stage],
                "households_central_case": central[stage],
                "households_high_case": high[stage],
            })

    funnel = pd.DataFrame(central_rows)
    ranges = pd.DataFrame(range_rows)
    funnel.to_csv(OUT_DIR / "funnel_by_country.csv", index=False)
    ranges.to_csv(OUT_DIR / "funnel_ranges.csv", index=False)

    # Sensitivity: one fix at a time against the central case. Results
    # are scenario arithmetic, not forecasts.
    fixes = {
        "instalments_spread_kit_cost_over_24_months": {
            **CENTRAL, "kit_spread_months": 24,
        },
        "local_mobile_money_payment_raises_payment_access": {
            **CENTRAL, "payment_boost_points": 0.15,
        },
        "assisted_installation_raises_confidence": {
            **CENTRAL, "installation_confidence": 0.9,
        },
        "full_capacity_removes_capacity_filter": {
            **CENTRAL, "force_capacity": 1.0,
        },
        "more_sellers_raise_seller_access": {
            **CENTRAL, "seller_access": 0.8,
        },
    }

    sens_rows = []
    for country in ALL_COUNTRIES:
        row = panel.loc[country]
        kit_usd, monthly_usd = prices[country]
        base_final = central_final[country]
        subscribers = row["subscribers_latest"]
        if pd.isna(subscribers):
            conversion = None
        else:
            conversion = float(subscribers) / base_final

        for fix_name, case in fixes.items():
            case = dict(case)
            boost = case.pop("payment_boost_points", None)
            force_cap = case.pop("force_capacity", None)
            counts = run_funnel(country, row, case, documented, kit_usd, monthly_usd)
            final = counts[STAGES[-1]]
            if boost is not None:
                # Undo the central payment step and apply the boosted
                # rate: account ownership plus 15 percentage points,
                # capped at 0.98. Labelled scenario assumption.
                central_pay = float(row["account_ownership_pct_15plus"]) / 100.0
                boosted_pay = min(0.98, central_pay + boost)
                final = final / central_pay * boosted_pay
            if force_cap is not None:
                central_cap = capacity_rate(country, CENTRAL, documented)
                final = final / central_cap * force_cap
            extra_households = final - base_final
            sens_rows.append({
                "country": country,
                "fix": fix_name,
                "central_case_final_pool": base_final,
                "final_pool_with_fix": final,
                "extra_households_passing_all_filters": extra_households,
                "observed_conversion_rate": conversion,
                "extra_subscribers_if_observed_conversion_applied": (
                    None if conversion is None
                    else extra_households * conversion
                ),
                "basis": (
                    "Scenario arithmetic, not a forecast. Guinea has no "
                    "observed conversion rate, so no subscriber figure "
                    "is given for Guinea"
                    if conversion is None else
                    "Scenario arithmetic, not a forecast: extra "
                    "households times the observed conversion rate "
                    "(actual subscribers divided by the central case "
                    "final pool)"
                ),
            })

    sens = pd.DataFrame(sens_rows)
    sens.to_csv(OUT_DIR / "sensitivity.csv", index=False)

    print(funnel[["country", STAGES[-1], "actual_subscribers_latest",
                  "final_pool_above_actual_subscribers"]].to_string(index=False))
    print()
    print(sens.pivot_table(index="country", columns="fix",
                           values="extra_subscribers_if_observed_conversion_applied").round(0).to_string())


if __name__ == "__main__":
    main()
