"""Churn adjusted rerun of the Guinea entry simulation (Wave 5 bridging loops, Loop AB).

Built to close skeptic pre read question 5: the Wave 3 Guinea simulation
(results/wave3/guinea_entry_simulation.csv) carries no churn term, and the
rental recovery arithmetic in results/wave3/unit_economics_thresholds.csv
takes no account of early exit inside the recovery window.

Method
------
1. Scenario bases. The unadjusted simulation's year on year increases are
   held as gross additions (the ramp the entry plan must still generate).
   Each year the carried base loses a churn fraction before the year's
   additions land: B_t = B_{t-1} * (1 - c) + A_t, where A_t is the
   unadjusted increase in year t. Area splits (Conakry, other urban, rural)
   are churned on the same rate; no area level churn is measured anywhere
   in the programme, so no area difference is invented.
2. Revenue. The Wave 3 file's own convention, verified against all nine
   printed rows before use: yearly subscription revenue equals the average
   of start and end of year subscribers times the monthly price times 12.
   The churn adjusted revenue uses the churn adjusted endpoints.
3. Churn rates, all measured analogues already on file, none invented:
   - Nigeria analogue: 9.2 percent a year. Nigeria's subscriber base fell
     9.2 percent during its documented sales halt window (regulator series,
     work log Loop B).
   - Kenya analogue, central: 10.9 percent a year. Kenya's base fell
     10.9 percent in one freeze quarter (regulator series, work log
     Loop B); applied once a year, which is the basis of the bound the
     strategy paper already prints beside the rental figure.
   - Kenya stress: the same 10.9 percent quarterly fall compounded over
     four quarters, an annual loss of 1 - (1 - 0.109)^4 = 36.9 percent.
     This is a stress case, labelled as such; no market on file lost its
     base at that pace for a full year.
4. Rental recovery with early exit. The operator carries a kit cost of
   2,860,000 GNF per rental subscriber (Wave 3 threshold file) and collects
   a monthly contribution of margin times 530,831 GNF (the rental led
   scenario's monthly figure, Wave 3 simulation). A monthly exit hazard h
   is derived from each annual churn rate, h = 1 - (1 - c)^(1/12).
   Expected full paid months inside a T month window are
   sum_{k=0}^{T-1} (1 - h)^k = (1 - (1 - h)^T) / h.
   Expected contribution inside 24 months is the monthly contribution
   times that figure. The break even margin after support cost is the
   margin at which expected 24 month contribution equals the kit cost.
   A separate line applies the pay as you go payment completion benchmark
   (collection 71 to 72 percent of billed value, MAF Lab and Acumen,
   April 2026; GOGLA; work log Loop C) as a factor on collected
   contribution, with no churn, to separate leaving from not paying.

Outputs: results/wave5/churn_adjusted_scenarios.csv and
results/wave5/rental_recovery_churn.csv. All figures are model arithmetic
on the stated inputs, not measurements.
"""

import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SIM_PATH = os.path.join(ROOT, "results", "wave3", "guinea_entry_simulation.csv")
OUT_DIR = os.path.join(ROOT, "results", "wave5")
os.makedirs(OUT_DIR, exist_ok=True)

KIT_COST_RENTAL = 2_860_000  # GNF, Wave 3 unit_economics_thresholds.csv
RENTAL_MONTHLY = 530_831     # GNF, Wave 3 guinea_entry_simulation.csv S1

CHURN_CASES = {
    "nigeria_halt_analogue_9p2pct_a_year": 0.092,
    "kenya_freeze_analogue_10p9pct_a_year_central": 0.109,
    "kenya_freeze_quarterly_compounded_stress_36p9pct_a_year": 1 - (1 - 0.109) ** 4,
}


def load_simulation():
    scenarios = {}
    with open(SIM_PATH, newline="") as f:
        for row in csv.DictReader(f):
            name = row["scenario"]
            scenarios.setdefault(name, {})[int(row["year"])] = row
    return scenarios


def churn_path(endpoints, churn):
    """endpoints: {year: unadjusted end of year subscribers}.
    Returns {year: churn adjusted end of year subscribers}."""
    adjusted = {}
    prev_unadj = 0
    prev_adj = 0.0
    for year in sorted(endpoints):
        gross_adds = endpoints[year] - prev_unadj
        prev_adj = prev_adj * (1 - churn) + gross_adds
        adjusted[year] = prev_adj
        prev_unadj = endpoints[year]
    return adjusted


def main():
    sim = load_simulation()

    # --- Part 1: churn adjusted scenario bases and revenue ---
    rows = []
    for name, years in sim.items():
        monthly = float(years[1]["monthly_gnf"])
        totals = {y: float(years[y]["subscribers_end_of_year"]) for y in years}
        areas = {
            area: {y: float(years[y][area]) for y in years}
            for area in ("conakry", "other_urban", "rural")
        }
        for case, churn in CHURN_CASES.items():
            adj = churn_path(totals, churn)
            adj_areas = {a: churn_path(v, churn) for a, v in areas.items()}
            cum_revenue = 0.0
            for year in sorted(years):
                start = adj[year - 1] if year > 1 else 0.0
                revenue = (start + adj[year]) / 2 * monthly * 12
                cum_revenue += revenue
                rows.append({
                    "scenario": name,
                    "churn_case": case,
                    "annual_churn_rate": round(churn, 4),
                    "year": year,
                    "subscribers_end_of_year_unadjusted": int(totals[year]),
                    "subscribers_end_of_year_churn_adjusted": round(adj[year]),
                    "conakry_churn_adjusted": round(adj_areas["conakry"][year]),
                    "other_urban_churn_adjusted": round(adj_areas["other_urban"][year]),
                    "rural_churn_adjusted": round(adj_areas["rural"][year]),
                    "subscription_revenue_gnf_bn": round(revenue / 1e9, 2),
                    "cumulative_revenue_gnf_bn": round(cum_revenue / 1e9, 2),
                    "year3_loss_share_pct": (
                        round(100 * (1 - adj[3] / totals[3]), 1) if year == 3 else ""
                    ),
                })
    out1 = os.path.join(OUT_DIR, "churn_adjusted_scenarios.csv")
    with open(out1, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)

    # --- Part 2: rental recovery with early exit inside the window ---
    rec_rows = []
    margins = [0.20, 0.225, 0.25, 0.30, 0.40, 0.50]
    cases = {"no_churn_reference": 0.0}
    cases.update(CHURN_CASES)
    for case, churn in cases.items():
        h = 1 - (1 - churn) ** (1 / 12) if churn > 0 else 0.0
        if h > 0:
            paid_months_24 = (1 - (1 - h) ** 24) / h
        else:
            paid_months_24 = 24.0
        breakeven_margin = KIT_COST_RENTAL / (RENTAL_MONTHLY * paid_months_24)
        for m in margins:
            monthly_contribution = m * RENTAL_MONTHLY
            expected_24 = monthly_contribution * paid_months_24
            # months to recover under survival weighting, if ever
            if monthly_contribution <= 0:
                months = ""
            elif h == 0:
                months = KIT_COST_RENTAL / monthly_contribution
            else:
                asymptote = monthly_contribution / h
                if asymptote <= KIT_COST_RENTAL:
                    months = "never"
                else:
                    import math
                    months = math.log(1 - KIT_COST_RENTAL * h / monthly_contribution) / math.log(1 - h)
            rec_rows.append({
                "churn_case": case,
                "annual_churn_rate": round(churn, 4),
                "monthly_exit_hazard": round(h, 5),
                "expected_paid_months_in_24": round(paid_months_24, 2),
                "margin_after_support_cost": m,
                "expected_contribution_24mo_gnf": round(expected_24),
                "recovers_kit_cost_in_24mo": "yes" if expected_24 >= KIT_COST_RENTAL else "no",
                "months_to_recover_survival_weighted": (
                    round(months, 1) if isinstance(months, float) else months
                ),
                "breakeven_margin_after_support_cost_24mo": round(breakeven_margin, 4),
            })
    # PAYG payment completion line, no churn: collected contribution is the
    # billed contribution times the collection benchmark midpoint 0.715.
    for m in margins:
        eff_months = 24 * 0.715
        expected = m * RENTAL_MONTHLY * eff_months
        rec_rows.append({
            "churn_case": "payg_collection_benchmark_71p5pct_no_churn",
            "annual_churn_rate": 0.0,
            "monthly_exit_hazard": 0.0,
            "expected_paid_months_in_24": round(eff_months, 2),
            "margin_after_support_cost": m,
            "expected_contribution_24mo_gnf": round(expected),
            "recovers_kit_cost_in_24mo": "yes" if expected >= KIT_COST_RENTAL else "no",
            "months_to_recover_survival_weighted": round((KIT_COST_RENTAL / (m * RENTAL_MONTHLY)) / 0.715, 1),
            "breakeven_margin_after_support_cost_24mo": round(KIT_COST_RENTAL / (RENTAL_MONTHLY * eff_months), 4),
        })
    # Combined attack line: Kenya central churn and the PAYG collection
    # factor together (leaving early and not paying are separate leaks;
    # the programme has no evidence they overlap, so both are applied).
    churn_c = CHURN_CASES["kenya_freeze_analogue_10p9pct_a_year_central"]
    h_c = 1 - (1 - churn_c) ** (1 / 12)
    paid_combined = ((1 - (1 - h_c) ** 24) / h_c) * 0.715
    for m in margins:
        expected = m * RENTAL_MONTHLY * paid_combined
        rec_rows.append({
            "churn_case": "combined_kenya_central_churn_times_payg_collection",
            "annual_churn_rate": round(churn_c, 4),
            "monthly_exit_hazard": round(h_c, 5),
            "expected_paid_months_in_24": round(paid_combined, 2),
            "margin_after_support_cost": m,
            "expected_contribution_24mo_gnf": round(expected),
            "recovers_kit_cost_in_24mo": "yes" if expected >= KIT_COST_RENTAL else "no",
            "months_to_recover_survival_weighted": "see notes",
            "breakeven_margin_after_support_cost_24mo": round(KIT_COST_RENTAL / (RENTAL_MONTHLY * paid_combined), 4),
        })
    out2 = os.path.join(OUT_DIR, "rental_recovery_churn.csv")
    with open(out2, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rec_rows[0].keys()))
        w.writeheader()
        w.writerows(rec_rows)

    # Console summary for the work log
    for r in rows:
        if r["year"] == 3:
            print(r["scenario"][:44], "|", r["churn_case"], "| year3 adj:",
                  r["subscribers_end_of_year_churn_adjusted"], "| loss:",
                  r["year3_loss_share_pct"], "% | cum rev bn:", r["cumulative_revenue_gnf_bn"])
    seen = set()
    for r in rec_rows:
        key = (r["churn_case"], r["breakeven_margin_after_support_cost_24mo"], r["expected_paid_months_in_24"])
        if key not in seen:
            seen.add(key)
            print("RECOVERY", key[0], "| paid months in 24:", key[2], "| breakeven margin:", key[1])


if __name__ == "__main__":
    main()
