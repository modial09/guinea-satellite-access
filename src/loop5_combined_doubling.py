"""Loop 5 rerun of the Loop 2 combined doubling scenario, on the new Ghana count.

Wave 5 changes, and only these: Ghana base 28,612 at 31 March 2026 (NCA
Quarterly Statistical Bulletin Q1 2026, section 3.7) in
data/engine/country_inputs.csv, so the five market base is 161,902 and
the doubling target is 323,804; Ghana organic growth 9.80 percent a
month, the trailing twelve month rate recomputed on the Loop 1 method
(9,316 at March 2025 to 28,612 at March 2026), replacing 9.44 percent.
Outputs go to results/loop5 so the Loop 2 outputs stay untouched.

Original Loop 2 header follows.

Loop 2 combined doubling scenario for the five measured markets.

Question: does the gap between organic growth (about 202,000 at month six)
and a doubling of the latest total (about 312,000) close when the pricing
economist cheapest lever (a monthly price cut) is added, with churn charged?

Machinery used, all from this repo:
- Pools and conversion: src/engine/country_engine.py run_country on
  data/engine/country_inputs.csv, the same engine the pricing economist
  used in Loop 1. At a fixed conversion rate, extra subscribers from a
  price cut equal the pool lift times today's subscriber count.
- Lever cuts (Loop 1 pricing economist, smallest monthly cut at which the
  pool doubles): Rwanda 51.5 percent, Benin 65.1 percent, Kenya 64.8
  percent, Ghana 52.0 percent. Nigeria has no doubling cut: no single lever
  doubles its pool, and only the recorded 25 percent monthly cut from
  results/wave3/price_response_model.csv (pool lift 16.0 percent) is
  priced for Nigeria, so that is the Nigeria lever used here.
- Organic growth: Loop 1 growth analyst recent window monthly rates,
  computed from data/inventory/subscribers.csv: Nigeria 3.34 percent,
  Kenya 3.96 percent, Ghana 9.44 percent in Loop 2 (9.80 percent in this Wave 5 rerun), Rwanda minus 0.95 percent,
  Benin 5.60 percent per month. These are net regulator counts, so churn
  on the starting base is already inside them and is not charged twice.
- Time shape for the new pool: the funnel is a stock model with no clock
  (Loop 1 pricing economist, assumption 3). The only ramp in the repo
  machinery is the entry simulation read by src/engine/simulator.py
  (results/wave3/guinea_entry_simulation.csv): its shapes reach 25
  percent of their year 3 stock at the end of year 1, and the simulator
  spreads each year linearly across months (monthly_series). So a new
  pool converts linearly and reaches 25 percent of its eventual stock in
  month 12, which is 12.5 percent in month 6. Instant conversion of the
  whole pool lift is printed only as a labelled upper bound.
- Churn: charged monthly on the new lever cohort only, at the programme
  central rate from src/churn_adjusted_scenario.py, the Kenya freeze
  analogue of 10.9 percent a year, monthly hazard h = 1 - (1 - c)^(1/12),
  the same hazard src/engine/simulator.py carries as HAZARD = 0.00957.

Outputs: results/loop2/combined_doubling_monthly.csv,
results/loop2/combined_doubling_summary.csv,
results/loop2/combined_doubling_sensitivity.csv.
All figures are model arithmetic on the stated inputs, not measurements.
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
MONTHS = 6
CHURN_CENTRAL = 0.109  # Kenya freeze analogue, src/churn_adjusted_scenario.py

# market: (growth analyst recent monthly rate, economist monthly cut or None)
MARKETS = {
    "Nigeria": (0.0334, 0.25),   # 25 percent cut is the only priced Nigeria point
    "Kenya": (0.0396, 0.648),
    "Ghana": (0.0980, 0.520),   # Wave 5: 9.80 percent, trailing twelve months to March 2026
    "Rwanda": (-0.0095, 0.515),
    "Benin": (0.0560, 0.651),
}
CEILINGS = {  # central capacity ceiling estimates, results/engine/country_engine_outputs.csv
    "Nigeria": 321403, "Kenya": 204988, "Ghana": 80294, "Rwanda": 8386, "Benin": 39792,
}


def ramp_year1_share() -> float:
    """Share of year 3 stock reached at end of year 1, entry simulation."""
    rows = list(csv.DictReader(open(ROOT / "results" / "wave3" / "guinea_entry_simulation.csv")))
    shares = []
    for shape in ("S1 rental led Mini (Kenya pattern: activation plus kit rent)",
                  "S2 instalment led (Mini and Standard mix, Ghana EasyBuy shape)"):
        y = {int(r["year"]): float(r["subscribers_end_of_year"]) for r in rows if r["scenario"] == shape}
        shares.append(y[1] / y[3])
    return sum(shares) / len(shares)


def pool_ratio(country, inputs, cut):
    r = inputs.loc[country]
    base = run_country(country, inputs)[F.STAGES[-1]]
    cut_pool = run_country(country, inputs, monthly_usd=float(r["monthly_usd"]) * (1 - cut))[F.STAGES[-1]]
    return base, cut_pool / base


def simulate(inputs, growth_scale=1.0, churn_annual=CHURN_CENTRAL, lever="full"):
    """Returns (month six total, per market dict). Lever adds convert on the
    repo ramp; churn is charged monthly on the lever cohort only."""
    share = ramp_year1_share()
    hazard = 1 - (1 - churn_annual) ** (1 / 12) if churn_annual > 0 else 0.0
    per_market, monthly_rows = {}, []
    total = 0.0
    for country, (g, cut) in MARKETS.items():
        base = float(inputs.loc[country, "subscribers_latest"])
        use_cut = cut if lever == "full" else cut / 2
        _, ratio = pool_ratio(country, inputs, use_cut)
        eventual_adds = (ratio - 1) * base
        gross_per_month = eventual_adds * share / 12  # linear within year 1
        organic, cohort = base, 0.0
        for m in range(1, MONTHS + 1):
            organic = base * (1 + g * growth_scale) ** m
            cohort = cohort * (1 - hazard) + gross_per_month
            monthly_rows.append({"market": country, "month": m,
                                 "scenario": f"growthx{growth_scale}_churn{churn_annual}_{lever}",
                                 "organic_base": round(organic),
                                 "lever_cohort_after_churn": round(cohort),
                                 "total": round(organic + cohort)})
        per_market[country] = {"base": round(base), "pool_ratio_at_cut": round(ratio, 4),
                               "cut_pct": round(100 * use_cut, 1),
                               "eventual_lever_adds": round(eventual_adds),
                               "organic_month6": round(organic),
                               "lever_cohort_month6": round(cohort),
                               "month6_total": round(organic + cohort),
                               "doubling_target": round(2 * base),
                               "central_capacity_ceiling_estimate": CEILINGS[country]}
        total += organic + cohort
    return total, per_market, monthly_rows


def main():
    inputs = load_inputs()
    OUT.mkdir(parents=True, exist_ok=True)
    share = ramp_year1_share()
    print(f"Ramp year 1 share of year 3 stock (entry simulation): {share:.4f}")
    print(f"Share of eventual lever stock converted by month 6: {share / 2:.4f}")

    # Verification of the economist lever points on the engine itself
    for country, (_, cut) in MARKETS.items():
        pool, ratio = pool_ratio(country, inputs, cut)
        print(f"{country}: pool {round(pool):,}, pool ratio at {cut:.3f} monthly cut = {ratio:.3f}")
    _, ratio_ng_free = pool_ratio("Nigeria", inputs, 1.0)
    print(f"Nigeria pool ratio at a 100 percent monthly cut (free service): {ratio_ng_free:.3f}")

    central_total, central, monthly = simulate(inputs)
    base_total = sum(v["base"] for v in central.values())
    print(f"Base total {base_total:,}; month six combined total {round(central_total):,}; "
          f"target {2 * base_total:,}; reached: {central_total >= 2 * base_total}")

    rows = [{"market": c, **v} for c, v in central.items()]
    with open(OUT / "combined_doubling_summary.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    with open(OUT / "combined_doubling_monthly.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(monthly[0].keys()))
        w.writeheader(); w.writerows(monthly)

    sens = []
    def add(name, **kw):
        t, pm, _ = simulate(inputs, **kw)
        sens.append({"scenario": name, "month6_total": round(t),
                     "gap_to_doubling_target": round(2 * base_total - t),
                     "target_reached": "yes" if t >= 2 * base_total else "no"})
        return pm
    add("central: observed growth, Kenya central churn, full lever cuts")
    add("growth rates halved", growth_scale=0.5)
    add("churn doubled to 21.8 percent a year", churn_annual=2 * CHURN_CENTRAL)
    add("price lever at half strength (half cuts, engine rerun)", lever="half")
    # Labelled bounds, not honest scenarios
    organic_only = sum(v["organic_month6"] for v in central.values())
    instant = organic_only + sum(v["eventual_lever_adds"] for v in central.values())
    sens.append({"scenario": "bound only: instant conversion of the full pool lift, no time shape, no cohort churn",
                 "month6_total": round(instant), "gap_to_doubling_target": round(2 * base_total - instant),
                 "target_reached": "yes" if instant >= 2 * base_total else "no"})
    with open(OUT / "combined_doubling_sensitivity.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(sens[0].keys()))
        w.writeheader(); w.writerows(sens)
    for s in sens:
        print(s)


if __name__ == "__main__":
    main()
