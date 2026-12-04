#!/usr/bin/env python3
"""Guinea's own able pool: the household funnel on Guinea's measured
consumption distribution, at the programme's legal Guinea prices.

Why this file exists
--------------------
The main funnel (src/models/funnel.py) runs a Guinea scenario anchored
on Guinea-Bissau launch prices and a GDP based income guess. This build
replaces both with Guinea's own evidence:

  * Distribution: INS Guinea EHCVM 2018/19 as analysed in the World
    Bank Guinea Poverty Assessment (2022). Poverty line 5,006,362 GNF
    per person per year; poorest quintile holds 9 percent of national
    consumption, richest quintile 36 percent; richest quintile mean
    consumption about 11,000,000 GNF per person per year, which with
    its 36 percent share implies a national mean of about 6,110,000
    GNF per person per year. Gini 29.6 (2018, repo WDI pull; the
    assessment prints 27.2 spatially adjusted, 0.30 unadjusted).
  * Prices: Loop A's legal Guinea stack (work log, Wave 1), December
    2026 francs at the BCRG official rate. Mini on Lite: first payment
    3,845,993 GNF including the first month, so the kit line excluding
    the first month is 3,448,162 and the monthly is 397,831. Standard
    on Residential: first payment 6,547,614, kit line 6,061,376,
    monthly 486,238.
  * Price bridge: the distribution is in 2018/19 francs, the prices in
    December 2026 francs. December 2026 prices are deflated by the
    cumulative CPI factor from mid 2019 to end 2025, 1.74, built from
    World Bank annual inflation for Guinea (FP.CPI.TOTL.ZG: 2020
    10.60, 2021 12.60, 2022 10.49, 2023 7.80, 2024 8.12, 2025 3.57
    percent, plus half of 2019's 9.47). 2026 inflation is not yet
    published annually; on the 2025 trend it is low single digits, so
    the pool is a slight overstatement, bounded by the 1.85 sensitivity
    run printed in the output notes.

Method, mirroring src/models/funnel.py so the numbers compare
--------------------------------------------------------------
Filters in the funnel's order: electricity access (53.8 percent, WDI
2024, panel), then kit and monthly affordability as one joint test on
a lognormal consumption distribution (a household passes both when
its consumption clears the higher of the two income lines; kit test:
kit spread over 12 months plus the monthly takes no more than 15
percent of monthly household consumption; monthly test: the monthly
alone takes no more than 10 percent), then payment access (Findex any
account 36.0 percent of adults, 2024, panel; mobile money only 25.8
percent printed as the stricter variant). Household consumption is
per person consumption times the panel household size of 6.0, which
assumes household size does not vary with consumption; richer Guinean
households are in fact smaller, so the household level spread is
understated and the pool is, on that account too, an upper bound.

The funnel's last three filters (seller access, capacity, installation
confidence) are NOT applied: they are unmeasured ranges in the main
funnel, Guinea has no launch capacity to measure, and Loops K5 and L5
counted only 9 to 10 advertised sellers, all Conakry based. The output
is therefore the able pool before those three filters, which is what
Wave 3 asked for. It is an upper bound, not a forecast.
"""

import csv
import math
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "processed" / "guinea_able_pool.csv"
ND = NormalDist()

HOUSEHOLDS = 2_459_131          # panel.csv GIN: pop 14,754,785 (2024) / size 6.0
HH_SIZE = 6.0
ELEC_RATE = 0.538               # WDI 2024 electricity access, panel
ACCOUNT_RATE = 0.360            # Findex 2024 any account, panel
MOMO_RATE = 0.258               # Findex 2024 mobile money, panel
MEAN_PC_YEAR = 6_110_000        # GNF per person per year, 2018/19 prices (derived above)
GINI = 0.296                    # WDI 2018, repo pull
CPI_BRIDGE = 1.74               # mid 2019 to end 2025, World Bank CPI

CASES = {
    "mini_lite": {"kit_line": 3_448_162, "monthly": 397_831},
    "standard_residential": {"kit_line": 6_061_376, "monthly": 486_238},
}


def sigma_from_gini(g):
    return math.sqrt(2) * ND.inv_cdf((1 + g) / 2)


def pass_share(monthly_hh_line, mean_pc_year=MEAN_PC_YEAR, gini=GINI):
    """Share of households whose monthly consumption clears the line."""
    sigma = sigma_from_gini(gini)
    mu_pc = math.log(mean_pc_year) - sigma**2 / 2
    # household monthly consumption = per person annual / 12 * HH_SIZE,
    # same lognormal shape, shifted by log(HH_SIZE / 12)
    mu_hh_month = mu_pc + math.log(HH_SIZE / 12)
    z = (math.log(monthly_hh_line) - mu_hh_month) / sigma
    return 1 - ND.cdf(z)


def run(case, kit_threshold=0.15, monthly_threshold=0.10, bridge=CPI_BRIDGE,
        elec_rate=ELEC_RATE):
    kit_m = case["kit_line"] / bridge
    mon_m = case["monthly"] / bridge
    kit_line_hh = (kit_m / 12 + mon_m) / kit_threshold
    mon_line_hh = mon_m / monthly_threshold
    line = max(kit_line_hh, mon_line_hh)
    share = pass_share(line)
    after_elec = HOUSEHOLDS * elec_rate
    after_afford = after_elec * share
    return {
        "binding_line_gnf_2019_per_month": round(line),
        "binding_test": "kit" if kit_line_hh >= mon_line_hh else "monthly",
        "affordability_pass_share": round(share, 4),
        "after_electricity": round(after_elec),
        "after_affordability": round(after_afford),
        "able_pool_any_account": round(after_afford * ACCOUNT_RATE),
        "able_pool_mobile_money_only": round(after_afford * MOMO_RATE),
    }


def main():
    rows = []
    for name, case in CASES.items():
        r = run(case)
        r = {"case": name, "variant": "central", **r}
        rows.append(r)
        print(name, r)
    # Sensitivities on the Mini case: funnel loose and strict thresholds,
    # and a harder CPI bridge for the unpublished 2026 inflation.
    mini = CASES["mini_lite"]
    for label, kw in [
        ("loose_thresholds", dict(kit_threshold=0.25, monthly_threshold=0.15)),
        ("strict_thresholds", dict(kit_threshold=0.10, monthly_threshold=0.05)),
        ("cpi_bridge_1.85", dict(bridge=1.85)),
        # Afrobarometer Round 10 counts 32 percent of Guinean households
        # connected, against the WDI access rate of 53.8 percent used for
        # every market in the main funnel. Consistency keeps 53.8 as the
        # central case; this variant shows the harsher reading.
        ("connected_households_32pct", dict(elec_rate=0.32)),
    ]:
        r = run(mini, **kw)
        rows.append({"case": "mini_lite", "variant": label, **r})
        print("mini_lite", label, r)
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
