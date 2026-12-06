"""Loop 6: team doubling model under the user's leadership assumptions.

Question: can the counted base of 161,902 subscribers in the five measured
markets double in 6 to 8 months if the constraints the earlier loops held
fixed are instead treated as leadership decisions?

Leadership assumptions (set by the user, 6 December 2026, stated openly):
L1. Kit supply is not a constraint.
L2. Money is not a constraint; subsidy is available.
L3. Capacity can be added where the plan requires it.
L4. A dedicated Africa focused team inside Starlink executes the plan.

Model structure, per market and month m = 1..12:
  S(m) = Organic(m) + EntryCohort(m) + WaitlistCohort(m)
  Organic(m) = Base * (1 + g)^m, g the observed recent monthly net rate
    from Loop 5 (Nigeria 3.34, Kenya 3.96, Ghana 9.80, Rwanda minus 0.95,
    Benin 5.60 percent). Net regulator counts, so base churn is inside g.
  EntryCohort: the priced pool lift from the engine at the Loop 1 cheapest
    doubling cut (eventual adds E = (pool ratio at cut minus 1) * Base,
    Nigeria at its only priced point, a 25 percent cut, pool lift 16
    percent). Under L4 the cohort converts on a team ramp R(m), the share
    of E converted by month m, instead of the borrowed entry simulation
    ramp used in Loop 5 (12.5 percent by month 6). Central R reaches
    50 percent at month 8. Churn is charged monthly on the cohort at the
    Kenya freeze analogue hazard (10.9 percent a year).
  WaitlistCohort: a stock release. Nigeria stock cap 50,000 (ASSUMPTION
    A1: public sources say tens of thousands only), release from month 2
    at 7,000 a month (ASSUMPTION A3: the 2025 reopening precedent ran at
    about 4,245 a month, 25,468 in six months, one observation). Kenya
    stock cap 15,000 (ASSUMPTION A6: seven waitlisted counties, no public
    stock figure), release from month 3 at 2,000 a month. Only a share of
    released households activate: the conversion factor is 90 percent in
    the central and fast cases, 70 percent under stress (ASSUMPTION A7:
    a deposit signals intent, but every month of waiting lets fibre and
    5G outdoor offers take a share of the queue, a loss the Nigeria
    market memo documents in direction and no source measures). A
    household that declines leaves the queue. Churn charged on the
    cohort at the same hazard. Rwanda takes no entry cohort: it is
    capped as a learning market, as in the Loop 5 plan.

Scenarios:
  central: as above.
  fast: team ramp reaches 50 percent at month 6 and 65 percent at month 8;
    waitlist release from month 1 (Nigeria) at 8,000 a month.
  slow stress: organic growth rates halved and cohort churn doubled to
    21.8 percent a year; ramps and paces as central.
  month6 stretch bound: not a plan. Waitlist pace 12,000 a month from
    month 1 and team ramp at 70 percent by month 6, both beyond every
    precedent on file. Printed only to show what month 6 would require.

All figures are model arithmetic on the stated inputs and labelled
assumptions, not measurements and not forecasts.
"""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "loop6"
BASE = {"Nigeria": 98642, "Kenya": 27616, "Ghana": 28612, "Rwanda": 3969, "Benin": 3063}
GROWTH = {"Nigeria": 0.0334, "Kenya": 0.0396, "Ghana": 0.0980, "Rwanda": -0.0095, "Benin": 0.0560}
# Eventual entry cohort adds E, from the engine pool lift at the Loop 1 cut
# (Loop 5 summary: eventual_lever_adds). Rwanda excluded by the cap.
EVENTUAL = {"Nigeria": 15750, "Kenya": 27597, "Ghana": 28617, "Rwanda": 0, "Benin": 3060}
CEILINGS = {"Nigeria": 321403, "Kenya": 204988, "Ghana": 80294, "Rwanda": 8386, "Benin": 39792}
CHURN = 0.109

# Team ramp R(m): share of eventual entry adds converted by month m.
RAMP_CENTRAL = {1: 0.02, 2: 0.06, 3: 0.12, 4: 0.20, 5: 0.28, 6: 0.36, 7: 0.43, 8: 0.50,
                9: 0.57, 10: 0.64, 11: 0.71, 12: 0.78}
RAMP_FAST = {1: 0.04, 2: 0.12, 3: 0.22, 4: 0.32, 5: 0.41, 6: 0.50, 7: 0.58, 8: 0.65,
             9: 0.72, 10: 0.78, 11: 0.84, 12: 0.90}
RAMP_STRETCH = {1: 0.08, 2: 0.22, 3: 0.36, 4: 0.48, 5: 0.59, 6: 0.70, 7: 0.78, 8: 0.85,
                9: 0.90, 10: 0.94, 11: 0.97, 12: 1.00}


def simulate(ramp, ng_start, ng_pace, ke_start, ke_pace, growth_scale=1.0,
             churn_annual=CHURN, ng_stock=50000, ke_stock=15000, months=12, conv=0.90):
    hazard = 1 - (1 - churn_annual) ** (1 / 12) if churn_annual > 0 else 0.0
    rows, totals = [], {}
    entry = {c: 0.0 for c in BASE}
    wait = {c: 0.0 for c in BASE}
    released = {"Nigeria": 0.0, "Kenya": 0.0}
    prev_share = 0.0
    for m in range(1, months + 1):
        share = ramp[m]
        total = 0.0
        for c in BASE:
            organic = BASE[c] * (1 + GROWTH[c] * growth_scale) ** m
            gross = EVENTUAL[c] * (share - prev_share)
            entry[c] = entry[c] * (1 - hazard) + gross
            pace = 0.0
            if c == "Nigeria" and m >= ng_start and released[c] < ng_stock:
                pace = min(ng_pace, ng_stock - released[c])
                released[c] += pace
            if c == "Kenya" and m >= ke_start and released[c] < ke_stock:
                pace = min(ke_pace, ke_stock - released[c])
                released[c] += pace
            wait[c] = wait[c] * (1 - hazard) + pace * conv
            s = organic + entry[c] + wait[c]
            total += s
            rows.append({"market": c, "month": m, "organic": round(organic),
                         "entry_cohort": round(entry[c]), "waitlist_cohort": round(wait[c]),
                         "total": round(s)})
        totals[m] = round(total)
        prev_share = share
    return rows, totals


def doubling_month(totals, target):
    for m in sorted(totals):
        if totals[m] >= target:
            return m
    return None


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    target = 2 * sum(BASE.values())
    print(f"Base {sum(BASE.values()):,}; target {target:,}")
    for label, months_needed in (("6 months", 6), ("7 months", 7), ("8 months", 8)):
        rate = 2 ** (1 / months_needed) - 1
        print(f"Compound net monthly growth needed to double in {label}: {100 * rate:.2f} percent")

    scenarios = {
        "central": dict(ramp=RAMP_CENTRAL, ng_start=2, ng_pace=7000, ke_start=3, ke_pace=2000),
        "fast": dict(ramp=RAMP_FAST, ng_start=1, ng_pace=8000, ke_start=2, ke_pace=2500),
        "central_conv80": dict(ramp=RAMP_CENTRAL, ng_start=2, ng_pace=7000, ke_start=3,
                               ke_pace=2000, conv=0.80),
        "central_conv50": dict(ramp=RAMP_CENTRAL, ng_start=2, ng_pace=7000, ke_start=3,
                               ke_pace=2000, conv=0.50),
        "slow_stress": dict(ramp=RAMP_CENTRAL, ng_start=2, ng_pace=7000, ke_start=3, ke_pace=2000,
                            growth_scale=0.5, churn_annual=2 * CHURN, conv=0.70),
        "nigeria_also_doubles": dict(ramp=RAMP_CENTRAL, ng_start=2, ng_pace=10500, ke_start=3,
                                     ke_pace=2000, ng_stock=75000),
        "month6_stretch_bound_not_a_plan": dict(ramp=RAMP_STRETCH, ng_start=1, ng_pace=12000,
                                                ke_start=2, ke_pace=3000),
    }
    summary = []
    all_rows = []
    for name, kw in scenarios.items():
        rows, totals = simulate(**kw)
        dm = doubling_month(totals, target)
        for r in rows:
            r["scenario"] = name
        all_rows.extend(rows)
        summary.append({"scenario": name, "month6_total": totals[6], "month7_total": totals[7],
                        "month8_total": totals[8], "doubling_month": dm if dm else "beyond 12"})
        print(f"{name}: month 6 {totals[6]:,}; month 7 {totals[7]:,}; month 8 {totals[8]:,}; "
              f"doubling month {dm}")
    with open(OUT / "team_doubling_monthly.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(all_rows[0].keys()))
        w.writeheader(); w.writerows(all_rows)
    with open(OUT / "team_doubling_summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0].keys()))
        w.writeheader(); w.writerows(summary)

    # Central scenario per market at months 6, 7, 8 against each market target
    rows, _ = simulate(**scenarios["central"])
    print("\nCentral scenario by market:")
    for c in BASE:
        line = {r["month"]: r for r in rows if r["market"] == c}
        print(f"{c}: base {BASE[c]:,}; m6 {line[6]['total']:,}; m7 {line[7]['total']:,}; "
              f"m8 {line[8]['total']:,}; own doubling target {2 * BASE[c]:,}; "
              f"central ceiling estimate {CEILINGS[c]:,}")


if __name__ == "__main__":
    main()
