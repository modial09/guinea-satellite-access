#!/usr/bin/env python3
"""Guinea's able pool by region and milieu: 15 cells from Table 1.

Why this file exists
--------------------
src/build_guinea_able_pool_areas.py splits the pool into Conakry,
other urban and rural. The same table it anchors on (World Bank
Guinea Poverty Assessment 2022, Table 1, EHCVM 2018/19) also prints
poverty incidence by region and milieu, the distribution of the poor
by region and milieu, and each region's urban population share. This
build uses all of it: eight regions, urban and rural cells (Conakry
is urban only), fifteen cells in all, so Wave 3 and Wave 4 can place
the pool on the same map as the HREA power bands and the Guinea
ranking.

Anchors and derivations, all from Table 1
------------------------------------------
Printed: poverty incidence by region and milieu; share of the poor
by region and milieu; urban population share by region; national
incidence 43.7 percent. Derived, and labelled derived: each region's
population share is its share of the poor times 43.7 divided by its
total incidence (the eight derived shares sum to 100.0 percent).
Each region's households split urban and rural by its printed urban
population share. Method otherwise identical to the area build: the
national lognormal shape (Gini 29.6) with each cell's mean solved to
its printed poverty incidence; WDI 2024 electricity access by milieu
(urban 93.6 percent, rural 29.4 percent, no regional series exists);
national Findex payment rates in every cell (no published split);
the national build's prices, thresholds, CPI bridge and uniform
household size of 6.0.

Fences
------
The fifteen cells sum to their own total, which sits close to but
not on the three area build's total, because Table 1's printed
numbers are rounded to one decimal and the two builds aggregate the
rounding differently; both sit above the national build for the two
reasons printed in build_guinea_able_pool_areas.py (electricity and
income covary by milieu; headcount calibration implies a national
mean about 8 percent above the quintile derived mean). The valid
use is the geography: which regions and milieux hold the pool. Small
cells (Labé urban holds 0.4 percent of the poor) carry wide error
from the printed rounding and are marked by their size in the file.
"""

import csv
import math
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "processed" / "guinea_able_pool_regions.csv"
ND = NormalDist()

HOUSEHOLDS = 2_459_131
HH_SIZE = 6.0
POVERTY_LINE_PC_YEAR = 5_006_362
GINI = 0.296
CPI_BRIDGE = 1.74
ACCOUNT_RATE = 0.360
MOMO_RATE = 0.258
NATIONAL_INCIDENCE = 0.437

CASES = {
    "mini_lite": {"kit_line": 3_448_162, "monthly": 397_831},
    "standard_residential": {"kit_line": 6_061_376, "monthly": 486_238},
}

# region: (incidence urban, incidence rural, incidence total,
#          share of poor total, urban population share)
# None marks a cell Table 1 does not have (Conakry has no rural area).
REGIONS = {
    "boke":       (0.264, 0.535, 0.464, 0.109, 0.262),
    "conakry":    (0.157, None,  0.157, 0.057, 1.000),
    "faranah":    (0.463, 0.689, 0.638, 0.131, 0.225),
    "kankan":     (0.161, 0.342, 0.305, 0.130, 0.206),
    "kindia":     (0.304, 0.758, 0.595, 0.202, 0.359),
    "labe":       (0.178, 0.724, 0.661, 0.143, 0.116),
    "mamou":      (0.212, 0.486, 0.447, 0.071, 0.141),
    "nzerekore":  (0.323, 0.499, 0.456, 0.157, 0.240),
}

ELEC = {"urban": 0.936, "rural": 0.294}


def sigma_from_gini(g):
    return math.sqrt(2) * ND.inv_cdf((1 + g) / 2)


SIGMA = sigma_from_gini(GINI)


def cell_mean_pc(headcount):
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
    line = max((kit_m / 12 + mon_m) / 0.15, mon_m / 0.10)
    share = pass_share(line, mean_pc_year)
    after = households * elec_rate * share
    return round(after * ACCOUNT_RATE), round(after * MOMO_RATE), round(share, 4)


def main():
    rows = []
    pop_check = 0.0
    for region, (inc_u, inc_r, inc_t, poor_share, urban_share) in REGIONS.items():
        pop_share = poor_share * NATIONAL_INCIDENCE / inc_t
        pop_check += pop_share
        cells = [("urban", inc_u, urban_share)]
        if inc_r is not None:
            cells.append(("rural", inc_r, 1 - urban_share))
        for milieu, incidence, milieu_share in cells:
            hh = HOUSEHOLDS * pop_share * milieu_share
            mean_pc = cell_mean_pc(incidence)
            for case_name, case in CASES.items():
                pool, pool_momo, share = run(case, mean_pc, hh, ELEC[milieu])
                row = {
                    "region": region,
                    "milieu": milieu,
                    "case": case_name,
                    "population_share_pct": round(pop_share * milieu_share * 100, 2),
                    "poverty_incidence_pct": round(incidence * 100, 1),
                    "implied_mean_consumption_gnf_pc_year_2019": round(mean_pc),
                    "households": round(hh),
                    "affordability_pass_share": share,
                    "able_pool_any_account": pool,
                    "able_pool_mobile_money_only": pool_momo,
                }
                rows.append(row)
                print(row)
    print("derived population shares sum to", round(pop_check * 100, 2), "percent")
    for case_name in CASES:
        total = sum(r["able_pool_any_account"] for r in rows if r["case"] == case_name)
        print(case_name, "fifteen cell sum, any account:", total)
    with open(OUT, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


if __name__ == "__main__":
    main()
