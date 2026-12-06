"""Loop 4 empirical ramp test of the Loop 2 and Loop 3 scenario.

Replaces the borrowed Guinea entry ramp in src/loop2_combined_doubling.py
and src/loop3_horizon.py with ramp shapes read from the dated regulator
counts in data/inventory/subscribers.csv. Everything else is Loop 2 and
Loop 3 machinery held constant: same base (155,996), same organic rates,
same price lever cuts rerun on the engine, same churn hazard of 10.9
percent a year charged on new cohorts only.

How an observed episode becomes a ramp: a ramp here is the cumulative
share of the eventual lever stock converted by a month end. An episode
is expressed on the same scale by taking its net gain over six months
as a share of its starting base, on the stated normalisation that the
eventual lever stock for the four doubling markets equals the starting
base (a pool ratio of 2.000). Nigeria eventual stock is only 16.0
percent of its base on the priced lever, so a universal share applied
to every market is a simplification, printed in the Loop 4 note.

Observed episodes used (all from subscribers.csv):
- Fastest, Kenya surge: Starlink only 8,063 at 30 June 2024 to 16,786
  at 30 September 2024 to 19,146 at 31 December 2024. Gain over six
  months 137.5 percent of the starting base, front loaded: 108.2
  percent of base in the first quarter. Capped at 100 percent of the
  eventual stock, reached inside month 3.
- Benin earliest observed window (cross check): 1,013 at 30 June 2025
  to 2,215 at 31 December 2025, gain 118.7 percent of base, also above
  the cap when spread linearly over six months.
- Ghana fastest stretch (cross check): 12,718 at 30 June 2025 to
  16,435 at 30 September 2025 to 22,706 at 31 December 2025, gain 78.5
  percent of base in six months, back loaded.
- Slowest, Nigeria halt: 65,564 at 30 September 2024 to 59,509 at
  31 March 2025, a fall of 9.2 percent of base in six months while
  sales were suspended (pauses.csv). Spread linearly. A negative ramp
  is a net stock path, not a gross conversion curve: it means leaving
  ran ahead of joining. A zero floor variant is also run.
- Rwanda decline (cross check at month six only): 4,489 at 30 June
  2025 to 4,002 at 30 June 2026, a fall of 10.9 percent over twelve
  months, about 5.4 percent over six months spread linearly.

Outputs: results/loop4/empirical_ramp_monthly.csv and
results/loop4/empirical_ramp_summary.csv.
All figures are model arithmetic on the stated inputs.
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src" / "models"))
sys.path.insert(0, str(ROOT / "src"))
import funnel as F  # noqa: E402
from engine.country_engine import load_inputs, run_country  # noqa: E402

OUT = ROOT / "results" / "loop4"
MONTHS = 36
CHURN_CENTRAL = 0.109
HAZARD = 1 - (1 - CHURN_CENTRAL) ** (1 / 12)
MARKETS = {
    "Nigeria": (0.0334, 0.25),
    "Kenya": (0.0396, 0.648),
    "Ghana": (0.0944, 0.520),
    "Rwanda": (-0.0095, 0.515),
    "Benin": (0.0560, 0.651),
}
WAITLIST_RATE = 25468 / 6
WAITLIST_CENTRAL = {"start_month": 8, "stock": 50000}


def borrowed_shares():
    rows = list(csv.DictReader(open(ROOT / "results" / "wave3" / "guinea_entry_simulation.csv")))
    shapes = ("S1 rental led Mini (Kenya pattern: activation plus kit rent)",
              "S2 instalment led (Mini and Standard mix, Ghana EasyBuy shape)")
    shares = [0.0]
    for year in (1, 2, 3):
        vals = []
        for shape in shapes:
            y = {int(r["year"]): float(r["subscribers_end_of_year"])
                 for r in rows if r["scenario"] == shape}
            vals.append(y[year] / y[3])
        shares.append(sum(vals) / len(vals))
    return shares


SHARES = borrowed_shares()


def piecewise(month, points, cap=None):
    """Linear interpolation through (month, cumulative share) points,
    extended flat after the last point unless the last segment is
    extended by the caller through extra points."""
    if month <= points[0][0]:
        return points[0][1]
    for (m0, v0), (m1, v1) in zip(points, points[1:]):
        if month <= m1:
            v = v0 + (v1 - v0) * (month - m0) / (m1 - m0)
            return min(v, cap) if cap is not None else v
    return points[-1][1] if cap is None else min(points[-1][1], cap)


def ramp_fraction(month, kind):
    if kind == "borrowed":
        if month <= 36:
            year = (month - 1) // 12
            within = month - year * 12
            return SHARES[year] + (SHARES[year + 1] - SHARES[year]) * within / 12
        return 1.0
    if kind == "fast_kenya":
        return piecewise(month, [(0, 0.0), (3, 1.082), (6, 1.375), (36, 1.375)], cap=1.0)
    if kind == "fast_benin":
        return min(1.0, 1.187 * month / 6)
    if kind == "ghana":
        pts = [(0, 0.0), (3, 0.292), (6, 0.785)]
        if month <= 6:
            return piecewise(month, pts)
        return min(1.0, 0.785 + (0.785 - 0.292) / 3 * (month - 6))
    if kind == "slow_halt":
        return -0.092 * month / 6
    if kind == "slow_rwanda":
        return -0.1085 * month / 12
    if kind == "zero":
        return 0.0
    raise ValueError(kind)


def pool_ratio(country, inputs, cut):
    r = inputs.loc[country]
    base_pool = run_country(country, inputs)[F.STAGES[-1]]
    cut_pool = run_country(country, inputs,
                           monthly_usd=float(r["monthly_usd"]) * (1 - cut))[F.STAGES[-1]]
    return cut_pool / base_pool


def simulate(inputs, ramp, months=MONTHS, waitlist=None):
    eventual = {}
    for country, (g, cut) in MARKETS.items():
        base = float(inputs.loc[country, "subscribers_latest"])
        eventual[country] = (pool_ratio(country, inputs, cut) - 1) * base
    cohorts = {c: 0.0 for c in MARKETS}
    totals, cohort6 = [], None
    wl_cohort, wl_converted = 0.0, 0.0
    prev = 0.0
    rows = []
    for m in range(1, months + 1):
        frac = ramp_fraction(m, ramp)
        gross_share = frac - prev
        prev = frac
        total = 0.0
        for country, (g, cut) in MARKETS.items():
            base = float(inputs.loc[country, "subscribers_latest"])
            organic = base * (1 + g) ** m
            cohorts[country] = cohorts[country] * (1 - HAZARD) + eventual[country] * gross_share
            total += organic + cohorts[country]
            if m == 6:
                rows.append({"market": country, "ramp": ramp,
                             "organic_month6": round(organic),
                             "lever_cohort_month6": round(cohorts[country]),
                             "month6_total": round(organic + cohorts[country])})
        if waitlist is not None:
            add = 0.0
            if m >= waitlist["start_month"] and wl_converted < waitlist["stock"]:
                add = min(WAITLIST_RATE, waitlist["stock"] - wl_converted)
                wl_converted += add
            wl_cohort = wl_cohort * (1 - HAZARD) + add
            total += wl_cohort
        totals.append(total)
        if m == 6:
            cohort6 = sum(cohorts.values())
    return totals, rows, cohort6


def doubling_month(totals, target):
    for i, t in enumerate(totals, start=1):
        if t >= target:
            return i
    return None


def main():
    inputs = load_inputs()
    OUT.mkdir(parents=True, exist_ok=True)
    base_total = sum(float(inputs.loc[c, "subscribers_latest"]) for c in MARKETS)
    target = 2 * base_total
    print(f"Base {round(base_total):,}; target {round(target):,}")

    check, _, _ = simulate(inputs, "borrowed")
    print(f"Verification borrowed month 6: {round(check[5]):,} (Loop 2: 210,926)")
    assert abs(check[5] - 210926) < 5

    summary, monthly = [], []
    for ramp in ("borrowed", "fast_kenya", "fast_benin", "ghana", "slow_halt", "slow_rwanda", "zero"):
        totals, rows, cohort6 = simulate(inputs, ramp)
        monthly.extend(rows)
        wl_totals, _, _ = simulate(inputs, ramp, waitlist=WAITLIST_CENTRAL)
        summary.append({"ramp": ramp, "month6_total": round(totals[5]),
                        "lever_cohort_month6": round(cohort6),
                        "month12_total": round(totals[11]), "month13_total": round(totals[12]),
                        "month14_total": round(totals[13]),
                        "doubling_month_no_waitlist": doubling_month(totals, target) or "not by month 36",
                        "doubling_month_with_waitlist": doubling_month(wl_totals, target) or "not by month 36",
                        "month6_with_waitlist_note": "waitlist starts month 8, so month 6 is unchanged"})
        print(summary[-1])
    with open(OUT / "empirical_ramp_summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0].keys()))
        w.writeheader(); w.writerows(summary)
    with open(OUT / "empirical_ramp_monthly.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(monthly[0].keys()))
        w.writeheader(); w.writerows(monthly)


if __name__ == "__main__":
    main()
