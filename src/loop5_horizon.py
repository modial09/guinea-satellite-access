"""Loop 5 rerun of the Loop 3 horizon test, on the new Ghana count.

Wave 5 changes, and only these: Ghana base 28,612 at 31 March 2026 (NCA
Quarterly Statistical Bulletin Q1 2026, section 3.7), so the five market
base is 161,902 and the doubling target is 323,804; Ghana organic growth
9.80 percent a month, the trailing twelve month rate recomputed on the
Loop 1 method, replacing 9.44 percent. Outputs go to results/loop5 so
the Loop 3 outputs stay untouched. The month 6 verification below checks
against the Loop 5 combined run, not the Loop 2 figure.

Original Loop 3 header follows.

Loop 3 horizon test of the Loop 2 combined doubling scenario.

Extends src/loop2_combined_doubling.py from month 6 to month 24 on the
same base (155,996 subscribers across the five measured markets) and
the same doubling target (311,992), then adds a waitlist stock lever.

Machinery reused from Loop 2, unchanged:
- Organic growth at the Loop 1 recent window monthly rates (Nigeria
  3.34 percent, Kenya 3.96 percent, Ghana 9.44 percent, Rwanda a fall
  of 0.95 percent, Benin 5.60 percent). These are net regulator
  counts, so churn on the starting base is inside them.
- Price lever: the Loop 1 cheapest monthly cuts rerun on
  src/engine/country_engine.py (Nigeria 25 percent, the only priced
  Nigeria point; the doubling cuts in the other four markets). At a
  fixed conversion rate the eventual extra subscribers equal the pool
  lift times today subscriber count.
- Churn charged monthly on new cohorts only, at the programme
  central rate of 10.9 percent a year (monthly hazard about 0.00957).

What changes in Loop 3:
1. Horizon. Months 1 to 24 are simulated.
2. Ramp extension. Loop 2 used only the year 1 share of the entry
   simulation ramp (25 percent of the year 3 stock by month 12,
   spread linearly). Loop 3 reads the full shape from
   results/wave3/guinea_entry_simulation.csv through
   src/engine/simulator.py monthly_series logic: the average of the
   two shapes Loop 2 used reaches 25.00 percent of its year 3 stock
   at month 12 and 60.42 percent at month 24, then 100 percent at
   month 36. Monthly gross lever conversion in each year is the
   year share gain spread linearly across that year, exactly as the
   simulator spreads year ends across months.
3. Waitlist lever (Nigeria only, quantified). See WAITLIST below.

Ramp sensitivity variants:
- central: the full entry simulation shape above.
- slow linear: the year 1 pace continues unchanged (25 percent of
  the eventual stock per 12 months, full conversion at month 48).
- instant: the full pool lift converts in month 1. Labelled bound
  only, as in Loop 2, not an honest scenario.
- no lever: organic growth only.

Waitlist lever:
- Evidence. Nigeria holds a deposit waitlist described only as tens
  of thousands (Ecofin Agency, September 2025, carried in the repo).
  No exact stock exists in any source. Kenya has seven waitlisted
  counties since July 2026, with no stock size in any source, so
  Kenya is credited zero waitlist subscribers here and is flagged
  as unquantified upside, not as zero demand.
- Timing. Capacity reopening precedent is about seven to eight
  months (Nigeria November 2024 freeze to the June to July 2025
  reopening; Kenya first freeze November 2024 to June 2025). The
  central run therefore starts conversion in month 8, with month 7
  as the fast sensitivity.
- Rate. The fastest honest rate the record supports is the Nigeria
  post reopening gain of 25,468 net subscribers in the six months
  from 30 June 2025 to 31 December 2025, or 4,244.67 a month. That
  figure was a national net gain, not a measured waitlist only
  conversion count, so using the whole of it as incremental
  waitlist conversion is an upper bound, not a central expectation.
  It is also added on top of Nigeria organic growth, which double
  counts whatever ordinary growth sat inside that 2025 window.
  Both fences are printed in the Loop 3 note.
- Stock. Bounded, not read. Scenarios use 20,000 (the smallest
  plain reading of tens of thousands), 50,000 (a labelled mid bound
  assumption, not a source figure) and 90,000 (the largest plain
  reading below one hundred thousand). Conversion stops when the
  stock is used up. Churn is charged on the waitlist cohort at the
  same central hazard as the lever cohort.

Outputs: results/loop3/horizon_monthly.csv,
results/loop3/horizon_summary.csv, results/loop3/horizon_sensitivity.csv.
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

OUT = ROOT / "results" / "loop5"
HORIZON = 24
CHECKPOINTS = (9, 12, 18, 24)
CHURN_CENTRAL = 0.109
HAZARD = 1 - (1 - CHURN_CENTRAL) ** (1 / 12)

MARKETS = {
    "Nigeria": (0.0334, 0.25),
    "Kenya": (0.0396, 0.648),
    "Ghana": (0.0980, 0.520),   # Wave 5: 9.80 percent, trailing twelve months to March 2026
    "Rwanda": (-0.0095, 0.515),
    "Benin": (0.0560, 0.651),
}
CEILINGS = {
    "Nigeria": 321403, "Kenya": 204988, "Ghana": 80294,
    "Rwanda": 8386, "Benin": 39792,
}

WAITLIST_RATE = 25468 / 6  # Nigeria post reopening net gain, per month
WAITLIST_CENTRAL = {"start_month": 8, "stock": 50000}
WAITLIST_VARIANTS = {
    "waitlist central: start month 8, stock 50000 (labelled mid bound)": {"start_month": 8, "stock": 50000},
    "waitlist fast start: start month 7, stock 50000": {"start_month": 7, "stock": 50000},
    "waitlist low stock: start month 8, stock 20000": {"start_month": 8, "stock": 20000},
    "waitlist high stock: start month 8, stock 90000": {"start_month": 8, "stock": 90000},
}


def year_shares() -> list[float]:
    """Cumulative share of year 3 stock at months 0, 12, 24, 36.

    Average of the two entry simulation shapes Loop 2 used, read the
    same way src/engine/simulator.py monthly_series reads them.
    """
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


SHARES = year_shares()


def ramp_fraction(month: int, kind: str = "central") -> float:
    """Cumulative share of the eventual lever stock converted by a month end."""
    if kind == "instant":
        return 1.0
    if kind == "none":
        return 0.0
    if kind == "slow_linear":
        return min(1.0, SHARES[1] * month / 12)
    if month <= 36:
        year = (month - 1) // 12
        within = month - year * 12
        return SHARES[year] + (SHARES[year + 1] - SHARES[year]) * within / 12
    return 1.0


def pool_ratio(country, inputs, cut):
    r = inputs.loc[country]
    base_pool = run_country(country, inputs)[F.STAGES[-1]]
    cut_pool = run_country(country, inputs,
                           monthly_usd=float(r["monthly_usd"]) * (1 - cut))[F.STAGES[-1]]
    return cut_pool / base_pool


def simulate(inputs, months=HORIZON, ramp="central", growth_scale=1.0,
             churn_annual=CHURN_CENTRAL, ghana_rate=None):
    """Monthly totals without the waitlist lever. Returns (totals list,
    per market checkpoint dict, monthly rows). The waitlist cohort is
    layered on top by simulate_waitlist_totals."""
    hazard = 1 - (1 - churn_annual) ** (1 / 12) if churn_annual > 0 else 0.0
    eventual = {}
    for country, (g, cut) in MARKETS.items():
        base = float(inputs.loc[country, "subscribers_latest"])
        eventual[country] = (pool_ratio(country, inputs, cut) - 1) * base
    totals = []
    monthly_rows = []
    per_market = {c: {} for c in MARKETS}
    cohorts = {c: 0.0 for c in MARKETS}
    prev_frac = 0.0
    for m in range(1, months + 1):
        frac = ramp_fraction(m, ramp)
        gross_share = frac - prev_frac
        prev_frac = frac
        total = 0.0
        for country, (g, cut) in MARKETS.items():
            if country == "Ghana" and ghana_rate is not None:
                g = ghana_rate
            base = float(inputs.loc[country, "subscribers_latest"])
            organic = base * (1 + g * growth_scale) ** m
            cohorts[country] = cohorts[country] * (1 - hazard) + eventual[country] * gross_share
            market_total = organic + cohorts[country]
            total += market_total
            monthly_rows.append({"market": country, "month": m, "ramp": ramp,
                                 "organic_base": round(organic),
                                 "lever_cohort_after_churn": round(cohorts[country]),
                                 "total": round(market_total)})
            if m in CHECKPOINTS:
                per_market[country][m] = round(market_total)
        totals.append(total)
    return totals, per_market, monthly_rows


def simulate_waitlist_totals(inputs, months=HORIZON, **kw):
    """Reported series: baseline simulate plus a Nigeria waitlist cohort
    whose conversions in month m are inside the month m total."""
    waitlist = kw.pop("waitlist", None)
    base_totals, _, _ = simulate(inputs, months=months, **kw)
    if waitlist is None:
        return base_totals, [0.0] * months
    hazard = HAZARD
    cohort = 0.0
    converted = 0.0
    out, cohorts = [], []
    for m in range(1, months + 1):
        add = 0.0
        if m >= waitlist["start_month"] and converted < waitlist["stock"]:
            add = min(WAITLIST_RATE, waitlist["stock"] - converted)
            converted += add
        cohort = cohort * (1 - hazard) + add
        cohorts.append(cohort)
        out.append(base_totals[m - 1] + cohort)
    return out, cohorts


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
    print(f"Base total {round(base_total):,}; doubling target {round(target):,}")
    print(f"Entry simulation cumulative shares at months 12, 24, 36: "
          f"{SHARES[1]:.4f}, {SHARES[2]:.4f}, {SHARES[3]:.4f}")
    print(f"Waitlist rate per month: {WAITLIST_RATE:.2f}")

    central, _, monthly = simulate(inputs)
    print(f"Verification, month 6 central total: {round(central[5]):,} (Loop 5 combined: 222,772)")
    assert abs(central[5] - 222772) < 5, "month 6 does not reproduce the Loop 5 combined run"

    wl_totals, wl_cohorts = simulate_waitlist_totals(inputs, waitlist=WAITLIST_CENTRAL)

    # Monthly rows for the reported central runs, Nigeria waitlist included.
    rows = []
    _, _, central_rows = simulate(inputs)
    wl_by_month = {r["month"]: r for r in central_rows if r["market"] == "Nigeria"}
    for r in central_rows:
        wl = round(wl_cohorts[r["month"] - 1]) if r["market"] == "Nigeria" else 0
        rows.append({**r, "waitlist_cohort_after_churn": wl,
                     "total_with_waitlist": r["total"] + wl})
    with open(OUT / "horizon_monthly.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)

    summary = []
    for m in CHECKPOINTS:
        summary.append({"month": m, "combined_total_no_waitlist": round(central[m - 1]),
                        "combined_total_with_waitlist": round(wl_totals[m - 1]),
                        "waitlist_cohort_after_churn": round(wl_cohorts[m - 1]),
                        "doubling_target": round(target),
                        "gap_no_waitlist": round(target - central[m - 1]),
                        "gap_with_waitlist": round(target - wl_totals[m - 1])})
    summary.append({"month": "doubling_month", "combined_total_no_waitlist": doubling_month(central, target),
                    "combined_total_with_waitlist": doubling_month(wl_totals, target),
                    "waitlist_cohort_after_churn": "", "doubling_target": round(target),
                    "gap_no_waitlist": "", "gap_with_waitlist": ""})
    with open(OUT / "horizon_summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0].keys()))
        w.writeheader(); w.writerows(summary)
    for s in summary:
        print(s)

    sens = []

    def add(name, totals):
        sens.append({"scenario": name,
                     "month9_total": round(totals[8]), "month12_total": round(totals[11]),
                     "month18_total": round(totals[17]), "month24_total": round(totals[23]),
                     "doubling_month": doubling_month(totals, target) or "not by month 36"})

    # Sensitivity runs search to month 36 so a doubling month just past
    # the month 24 horizon is named rather than hidden. The checkpoint
    # totals printed are still months 9, 12, 18 and 24.
    central36, _, _ = simulate(inputs, months=36)
    wl36, _ = simulate_waitlist_totals(inputs, months=36, waitlist=WAITLIST_CENTRAL)
    add("central ramp, no waitlist", central36)
    add("central ramp, with waitlist central", wl36)
    for name, wl in WAITLIST_VARIANTS.items():
        if name.startswith("waitlist central"):
            continue
        t, _ = simulate_waitlist_totals(inputs, months=36, waitlist=wl)
        add(name, t)
    slow, _, _ = simulate(inputs, months=36, ramp="slow_linear")
    add("ramp sensitivity: slow linear ramp, no waitlist", slow)
    slow_wl, _ = simulate_waitlist_totals(inputs, months=36, ramp="slow_linear", waitlist=WAITLIST_CENTRAL)
    add("ramp sensitivity: slow linear ramp, with waitlist central", slow_wl)
    instant, _, _ = simulate(inputs, months=36, ramp="instant")
    add("bound only: instant lever conversion, no waitlist", instant)
    nolev, _, _ = simulate(inputs, months=36, ramp="none")
    add("organic only, no price lever, no waitlist", nolev)
    halved, _, _ = simulate(inputs, months=36, growth_scale=0.5)
    add("growth rates halved, central ramp, no waitlist", halved)
    halved_wl, _ = simulate_waitlist_totals(inputs, months=36, growth_scale=0.5, waitlist=WAITLIST_CENTRAL)
    add("growth rates halved, central ramp, with waitlist central", halved_wl)
    gh_half, _, _ = simulate(inputs, months=36, ghana_rate=MARKETS["Ghana"][0] / 2)
    add("Ghana growth rate halved only, central ramp, no waitlist", gh_half)
    churn2, _, _ = simulate(inputs, months=36, churn_annual=2 * CHURN_CENTRAL)
    add("churn doubled on new cohorts, central ramp, no waitlist", churn2)
    with open(OUT / "horizon_sensitivity.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(sens[0].keys()))
        w.writeheader(); w.writerows(sens)
    for s in sens:
        print(s)

    # Capacity flags at the checkpoints, central run.
    _, per_market, _ = simulate(inputs)
    for country in MARKETS:
        for m in CHECKPOINTS:
            if per_market[country][m] > CEILINGS[country]:
                print(f"Capacity flag: {country} month {m} total {per_market[country][m]:,} "
                      f"above central ceiling estimate {CEILINGS[country]:,}")


if __name__ == "__main__":
    main()
