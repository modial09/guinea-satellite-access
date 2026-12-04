#!/usr/bin/env python3
"""Guinea's able pool split by area: Conakry, other urban, rural.

Why this file exists
--------------------
src/build_guinea_able_pool.py computes Guinea's able pool on one
national consumption distribution. Loops O closed by naming the open
item: the pool is certainly Conakry concentrated, but no area level
split was built. This build splits it, using only published anchors
from the same EHCVM 2018/19 evidence, and prints its fences with the
numbers.

Area anchors, all from the World Bank Guinea Poverty Assessment
(2022), Table 1 (poverty incidence, distribution of the poor, and
urban population share, 2018, staff calculations on EHCVM 2018/19):

  * National poverty incidence 43.7 percent at the national line of
    5,006,362 GNF per person per year; urban 22.4, rural 55.4.
  * Urban population share 35.4 percent, rural 64.6 percent.
  * Conakry: poverty incidence 15.7 percent, share of the poor
    5.7 percent, 100 percent urban. Its population share is therefore
    derived, not printed: 0.057 x 0.437 / 0.157 = 15.9 percent.
  * Other urban is the residual: population share 35.4 - 15.9 = 19.5
    percent; share of the poor 18.2 - 5.7 = 12.5 percent; implied
    poverty incidence 0.125 x 0.437 / 0.195 = 28.0 percent. Check: the
    population weighted urban incidence, (15.9 x 15.7 + 19.5 x 28.0)
    / 35.4, returns 22.5 percent against the printed 22.4.

Method
------
Each area gets the same lognormal shape as the national build (sigma
from the national Gini of 29.6, WDI 2018), and its mean is solved so
that the share of people below the national poverty line equals the
area's published poverty incidence. The funnel then runs area by
area, identical to build_guinea_able_pool.py except:

  * Households per area: the national 2,459,131 households split by
    population share, which keeps the national build's flagged
    assumption of a uniform household size of 6.0. Conakry households
    are smaller in reality, so Conakry's household count, and pool,
    are understated on this account.
  * Electricity filter: WDI 2024 access by area from the repo's Wave 2
    pull (urban 93.6 percent, rural 29.4 percent), applied to both
    urban areas. WDI publishes no Conakry only rate; Afrobarometer
    Round 10 counts 68 percent of Conakry households connected against
    32 percent nationally, a connection measure, not the WDI access
    measure, so it is not mixed in here.
  * Payment filter: the national Findex rates (any account 36.0
    percent, mobile money 25.8 percent, 2024) applied to every area.
    Findex publishes no Guinea area split in the panel, so this
    understates urban payment access and overstates rural; the split
    of the pool is therefore, if anything, less urban than the truth
    on this filter, and more urban on the electricity filter, where
    the national build's single 53.8 percent rate hid the fact that
    electricity and income rise together in towns.

Reconciliation fence, printed in the output: the area pools do not
sum to the national build's 240,716 (Mini on Lite, any account). Two
named reasons. First, the area electricity rates let income and
electricity covary, which the single national rate cannot; that
raises the total. Second, headcount calibration with one common
sigma implies a national mean of about 6.6 million GNF per person
per year, about 8 percent above the 6.11 million the national build
derives from the quintile shares, because within area inequality is
not in fact identical across areas. The valid use of this file is
the split (shares of the pool by area) and the area levels read as
their own build; the national build remains the programme's headline
pool, and Wave 3 should print both with this note.
"""

import csv
import math
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "processed" / "guinea_able_pool_areas.csv"
ND = NormalDist()

HOUSEHOLDS = 2_459_131          # panel.csv GIN: pop 14,754,785 (2024) / size 6.0
HH_SIZE = 6.0
POVERTY_LINE_PC_YEAR = 5_006_362  # GNF per person per year, 2018/19
GINI = 0.296                    # WDI 2018, same as the national build
CPI_BRIDGE = 1.74               # same bridge as the national build
ACCOUNT_RATE = 0.360            # Findex 2024 any account, national
MOMO_RATE = 0.258               # Findex 2024 mobile money, national

CASES = {
    "mini_lite": {"kit_line": 3_448_162, "monthly": 397_831},
    "standard_residential": {"kit_line": 6_061_376, "monthly": 486_238},
}

# name, population share, poverty incidence, electricity access (WDI 2024)
AREAS = [
    ("conakry",     0.057 * 0.437 / 0.157, 0.157, 0.936),
    ("other_urban", 0.354 - 0.057 * 0.437 / 0.157,
     (0.182 - 0.057) * 0.437 / (0.354 - 0.057 * 0.437 / 0.157), 0.936),
    ("rural",       0.646, 0.554, 0.294),
]


def sigma_from_gini(g):
    return math.sqrt(2) * ND.inv_cdf((1 + g) / 2)


SIGMA = sigma_from_gini(GINI)


def area_mean_pc(headcount):
    """Mean per person consumption whose lognormal puts exactly the
    published headcount share below the poverty line."""
    mu = math.log(POVERTY_LINE_PC_YEAR) - SIGMA * ND.inv_cdf(headcount)
    return math.exp(mu + SIGMA ** 2 / 2)


def pass_share(monthly_hh_line, mean_pc_year):
    mu_pc = math.log(mean_pc_year) - SIGMA ** 2 / 2
    mu_hh_month = mu_pc + math.log(HH_SIZE / 12)
    z = (math.log(monthly_hh_line) - mu_hh_month) / SIGMA
    return 1 - ND.cdf(z)


def run(case, mean_pc_year, households, elec_rate):
    kit_m = case["kit_line"] / CPI_BRIDGE
    mon_m = case["monthly"] / CPI_BRIDGE
    kit_line_hh = (kit_m / 12 + mon_m) / 0.15
    mon_line_hh = mon_m / 0.10
    line = max(kit_line_hh, mon_line_hh)
    share = pass_share(line, mean_pc_year)
    after_afford = households * elec_rate * share
    return {
        "binding_line_gnf_2019_per_month": round(line),
        "affordability_pass_share": round(share, 4),
        "after_electricity_and_affordability": round(after_afford),
        "able_pool_any_account": round(after_afford * ACCOUNT_RATE),
        "able_pool_mobile_money_only": round(after_afford * MOMO_RATE),
    }


def main():
    rows = []
    implied_national_mean = 0.0
    for name, pop_share, headcount, elec in AREAS:
        mean_pc = area_mean_pc(headcount)
        implied_national_mean += pop_share * mean_pc
        hh = HOUSEHOLDS * pop_share
        for case_name, case in CASES.items():
            r = run(case, mean_pc, hh, elec)
            row = {
                "area": name,
                "case": case_name,
                "population_share_pct": round(pop_share * 100, 2),
                "poverty_incidence_pct": round(headcount * 100, 2),
                "implied_mean_consumption_gnf_pc_year_2019": round(mean_pc),
                "households": round(hh),
                "electricity_access_pct": round(elec * 100, 1),
                **r,
            }
            rows.append(row)
            print(row)
    print("implied national mean (GNF per person per year):",
          round(implied_national_mean),
          "against 6,110,000 in the national build")
    for case_name in CASES:
        total = sum(r["able_pool_any_account"] for r in rows
                    if r["case"] == case_name)
        total_momo = sum(r["able_pool_mobile_money_only"] for r in rows
                         if r["case"] == case_name)
        print(case_name, "area sum, any account:", total,
              "| mobile money only:", total_momo)
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
