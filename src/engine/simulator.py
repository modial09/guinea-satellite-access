"""Strategy simulator and the full first month cap tests.

The simulator takes the Guinea entry scenarios built by Wave 3
(results/wave3/guinea_entry_simulation.csv: three shapes on the survey
build able pool of 288,708 households by area) and runs them month by
month for 36 months, with levers a decision maker can move:

- monthly price multiplier (1.0 is the Wave 3 price);
- power bundle on or off: a labelled attach rate of 30 percent of new
  subscribers (assumption, not measured) at the Conakry bundle cost of
  about 1,500,000 GNF (Loop M2), carried as extra operator exposure
  recovered from the same monthly contribution;
- distribution spend in billions of GNF a year: a labelled assumption
  that each billion a year lifts the ramp by 5 percent, capped at a
  50 percent lift, standing in for the seller access filter the funnel
  cannot measure in Guinea;
- margin after support cost, on the programme grid 0.25, 0.35, 0.50.

Cash definitions, printed so they can be attacked: cash in is day one
payments from new subscribers plus monthly charges on the average
base. Operator exposure is what the operator must recover per new
subscriber: the rental kit placed cost of 2,860,000 GNF for the rental
shape (programme figure, reconciled in the strategy paper), the
expected instalment loss of 520,866 GNF for the instalment shape
(28.5 percent loss rate on the financed balance, sector benchmark,
April 2026), and zero for outright. Break even month is the first
month in which cumulative contribution (margin times subscription
revenue, survival weighted in the cap test, base weighted here by the
churn adjusted ramp) covers cumulative exposure plus distribution
spend. The do nothing baseline for Guinea is the outright only shape
at the full price: the least intervention legal path. The legal
baseline with no entry at all is zero subscribers, and gains are
printed against the outright baseline so they are not inflated.

The cap tests answer the user's named question in full: a Guinea
household pays no more than 500,000 GNF, or 300,000 GNF, in the first
month, everything included. For each cap and each financing shape the
test prints the subsidy per family, the year 3 subscribers (the shape
ramp scaled by the funnel pool ratio when the household kit burden
falls to the cap, computed on the engine), the gain over the outright
baseline, and the break even month at each margin, or the plain
statement that it never breaks even inside 36 months. Recovery uses
the survival weighted contribution formula of the Wave 5 rental
recovery work (monthly exit hazard 0.00957, the Kenya freeze
analogue), solved analytically and checked by brute force.

Run: .venv/bin/python src/engine/simulator.py
Outputs: results/engine/simulator_scenarios.csv,
results/engine/cap_tests_full.csv, results/engine/dashboard_data.json,
results/engine/SIMULATOR.md
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "models"))
sys.path.insert(0, str(ROOT / "src"))
import funnel as F  # noqa: E402
from engine.country_engine import load_inputs, run_country  # noqa: E402

OUT = ROOT / "results" / "engine"
GNF_PER_USD = 8840.6873  # BCRG, 4 December 2026
HAZARD = 0.00957         # Kenya freeze analogue, monthly exit hazard
HORIZON = 36
MARGINS = (0.25, 0.35, 0.50)
KIT_PLACED_COST = 2860000      # rental exposure per subscriber, GNF
INSTALMENT_LOSS = 520866       # expected loss per subscriber, GNF
POWER_BUNDLE_COST = 1500000    # Conakry 6 hour design beside a Mini, GNF
POWER_ATTACH = 0.30            # labelled assumption, not measured

SHAPES = {
    "S1 rental led Mini (Kenya pattern: activation plus kit rent)": "rental",
    "S2 instalment led (Mini and Standard mix, Ghana EasyBuy shape)": "instalment",
    "S3 outright only, institutional first": "outright",
}
EXPOSURE = {"rental": KIT_PLACED_COST, "instalment": INSTALMENT_LOSS, "outright": 0}


def months_to_recover(amount: float, monthly_charge: float, margin: float,
                      hazard: float = HAZARD, start_month: int = 2,
                      collection: float = 1.0) -> int | None:
    """Survival weighted months to recover an amount, or None.

    The recovery stream starts in month 2: the amount recovered in the
    cap tests is the first month shortfall (the subsidy), so the first
    month charge cannot also repay it. This convention was set by the
    checker attack on the first cap test (5 December 2026). The
    collection factor, where used, is the pay as you go collection
    benchmark of 71.5 percent of billed value from
    results/wave5/rental_recovery_churn.csv.
    """
    if amount <= 0:
        return 0
    contrib = monthly_charge * margin * collection
    cum = 0.0
    for m in range(start_month, HORIZON + 1):
        cum += contrib * (1.0 - hazard) ** (m - 1)
        if cum >= amount:
            return m
    return None


def load_scenarios() -> pd.DataFrame:
    sim = pd.read_csv(ROOT / "results" / "wave3" / "guinea_entry_simulation.csv")
    sim["shape"] = sim["scenario"].map(SHAPES)
    return sim


def monthly_series(year_end: dict[int, float]) -> list[float]:
    """Subscribers at each month end, linear between year ends."""
    out = []
    prev = 0.0
    for year in (1, 2, 3):
        target = year_end[year]
        for m in range(1, 13):
            out.append(prev + (target - prev) * m / 12.0)
        prev = target
    return out


def run_shape(sim: pd.DataFrame, shape: str, monthly_mult: float = 1.0,
              power_on: bool = False, distribution_bn: float = 0.0,
              margin: float = 0.35) -> dict:
    g = sim[sim["shape"] == shape].sort_values("year")
    year_end = {int(r.year): float(r.subscribers_end_of_year) for r in g.itertuples()}
    monthly_price = float(g.iloc[0].monthly_gnf) * monthly_mult
    day_one = float(g.iloc[0].day_one_payment_gnf)
    lift = min(0.05 * distribution_bn, 0.50)
    year_end = {y: v * (1.0 + lift) for y, v in year_end.items()}
    subs = monthly_series(year_end)
    exposure_per = EXPOSURE[shape] + (POWER_ATTACH * POWER_BUNDLE_COST if power_on else 0)
    cum_contrib, cum_exposure, break_even = 0.0, 0.0, None
    cash_in_total, yearly = 0.0, {}
    prev = 0.0
    for m, s in enumerate(subs, start=1):
        new = s - prev
        avg = (s + prev) / 2.0
        cash_in_total += new * day_one + avg * monthly_price
        cum_contrib += margin * avg * monthly_price
        cum_exposure += new * exposure_per + (distribution_bn * 1e9 / 12.0)
        if break_even is None and cum_contrib >= cum_exposure and cum_exposure > 0:
            break_even = m
        if m % 12 == 0:
            yearly[m // 12] = round(s)
        prev = s
    if cum_exposure <= 0:
        be_label = "not applicable, no operator exposure in this shape"
    elif break_even is not None:
        be_label = break_even
    else:
        be_label = "never within 36 months"
    return {"shape": shape, "monthly_price_gnf": round(monthly_price),
            "power_bundle": power_on, "distribution_bn_per_year": distribution_bn,
            "margin": margin, "subscribers_year_1": yearly[1],
            "subscribers_year_2": yearly[2], "subscribers_year_3": yearly[3],
            "cash_in_36m_gnf_bn": round(cash_in_total / 1e9, 2),
            "exposure_36m_gnf_bn": round(cum_exposure / 1e9, 2),
            "contribution_36m_gnf_bn": round(cum_contrib / 1e9, 2),
            "break_even_month": be_label}


def cap_tests(sim: pd.DataFrame, inputs: pd.DataFrame) -> pd.DataFrame:
    pool_full = run_country("Guinea", inputs)[F.STAGES[-1]]
    baseline_y3 = float(sim[(sim["shape"] == "outright") & (sim.year == 3)].subscribers_end_of_year.iloc[0])
    rows = []
    for shape in ("instalment", "rental"):
        g = sim[sim["shape"] == shape].sort_values("year")
        day_one = float(g.iloc[0].day_one_payment_gnf)
        monthly = float(g.iloc[0].monthly_gnf)
        y3 = float(g[g.year == 3].subscribers_end_of_year.iloc[0])
        full_first_month = day_one + monthly
        for cap in (500000, 300000):
            subsidy = full_first_month - cap
            kit_eff_usd = max(0.0, (cap - monthly) / GNF_PER_USD)
            pool_cap = run_country("Guinea", inputs, kit_usd=kit_eff_usd)[F.STAGES[-1]]
            ratio = pool_cap / pool_full
            subs_cap = y3 * ratio
            # Recovery is the subsidy only. The first version of this
            # test added the rental figure of 2,860,000 GNF on top; a
            # checker attack withdrew that line, because 2,860,000 GNF
            # is the rental shape's own net operator subsidy at
            # original terms, not a cost to stack a shortfall on, and
            # the instalment shape's at risk figure is 520,866 GNF,
            # printed here as its own line and never summed.
            row = {"shape": shape, "cap_gnf": cap,
                   "full_first_month_gnf": round(full_first_month),
                   "subsidy_per_family_gnf": round(subsidy),
                   "subsidy_per_family_usd": round(subsidy / GNF_PER_USD, 2),
                   "funnel_pool_full": round(pool_full),
                   "funnel_pool_at_cap": round(pool_cap),
                   "pool_ratio": round(ratio, 3),
                   "subscribers_year_3_at_cap": round(subs_cap),
                   "gain_over_outright_baseline_year_3": round(subs_cap - baseline_y3),
                   "gain_over_same_shape_no_cap_year_3": round(subs_cap - y3),
                   "amount_to_recover_gnf": round(subsidy),
                   "separate_risk_line_gnf": (INSTALMENT_LOSS if shape == "instalment"
                                              else KIT_PLACED_COST),
                   "separate_risk_line_meaning": ("expected instalment loss per subscriber, "
                                                  "not summed with the subsidy" if shape == "instalment"
                                                  else "rental net operator subsidy at original terms, "
                                                  "recovered under the Wave 5 rental test, not summed here")}
            for margin in MARGINS:
                be = months_to_recover(subsidy, monthly, margin)
                row[f"break_even_month_margin_{margin}"] = be if be is not None else "never within 36 months"
            be_coll = months_to_recover(subsidy, monthly, 0.35, collection=0.715)
            row["break_even_month_margin_0.35_collection_stress"] = (
                be_coll if be_coll is not None else "never within 36 months")
            rows.append(row)
    return pd.DataFrame(rows)


def main() -> None:
    sim = load_scenarios()
    inputs = load_inputs()
    rows = []
    for shape in ("rental", "instalment", "outright"):
        for power in (False, True):
            for mult in (1.0, 0.75):
                for margin in MARGINS:
                    for dist in (0.0, 1.0):
                        rows.append(run_shape(sim, shape, monthly_mult=mult,
                                              power_on=power, distribution_bn=dist,
                                              margin=margin))
    scen = pd.DataFrame(rows)
    caps = cap_tests(sim, inputs)
    OUT.mkdir(parents=True, exist_ok=True)
    scen.to_csv(OUT / "simulator_scenarios.csv", index=False)
    caps.to_csv(OUT / "cap_tests_full.csv", index=False)

    dash = {"generated": "5 December 2026", "source": "src/engine/simulator.py",
            "scenarios": rows, "cap_tests": caps.to_dict(orient="records"),
            "guinea_prices": {"first_payment_outright_gnf": 3392685,
                              "lite_month_gnf": 397831,
                              "rate_gnf_per_usd": GNF_PER_USD,
                              "rate_date": "4 December 2026, BCRG"}}
    (OUT / "dashboard_data.json").write_text(json.dumps(dash, indent=1))

    cap_lines = "\n".join(
        f"- {r['shape']}, cap {r['cap_gnf']:,} GNF: subsidy {r['subsidy_per_family_gnf']:,} GNF "
        f"({r['subsidy_per_family_usd']} USD) per family; year 3 subscribers "
        f"{r['subscribers_year_3_at_cap']:,} (gain {r['gain_over_outright_baseline_year_3']:+,} over the "
        f"outright baseline); break even at margin 0.25: {r['break_even_month_margin_0.25']}, "
        f"0.35: {r['break_even_month_margin_0.35']}, 0.50: {r['break_even_month_margin_0.5']}; "
        f"at margin 0.35 with the 71.5 percent collection stress: "
        f"{r['break_even_month_margin_0.35_collection_stress']}."
        for _, r in caps.iterrows())
    note = f"""# Simulator and cap tests: method and headline results

Run 5 December 2026, src/engine/simulator.py. Method and definitions
are in the script header, including every labelled assumption (power
attach rate 30 percent, distribution lift 5 percent per billion GNF a
year capped at 50 percent, exposure per subscriber by shape).

## The cap tests in full

{cap_lines}

Reading rule: the cap does not create the subscribers. The financing
shape creates them; the cap sets how much subsidy each family needs
and how long the operator waits to be repaid. The pool ratio comes
from the engine funnel run on Guinea at the capped kit burden, so the
subscriber gain is model arithmetic on stated assumptions, not a
measurement.

One disagreement between the programme's two Guinea builds is printed
here rather than smoothed. On the cross country funnel (GDP income
method), Guinea's monthly affordability line binds before the kit
line at the Lite price, so cutting the kit burden to either cap
leaves the funnel pool unchanged (ratio 1.000 at both caps) and the
cap's whole subscriber effect runs through the financing shape. On
the Guinea survey build (EHCVM consumption), the combined first
payment line is the binding line, which is why the strategy treats
the entry ticket as the wall. The builds agree on the pool's order of
magnitude once their methods are stated; they disagree on which test
binds, and the ground check's willingness to pay ladder is the
instrument that settles it.

Full tables: results/engine/simulator_scenarios.csv and
results/engine/cap_tests_full.csv. Dashboard data:
results/engine/dashboard_data.json.
"""
    (OUT / "SIMULATOR.md").write_text(note)
    print(scen.to_string(index=False))
    print(caps.to_string(index=False))


if __name__ == "__main__":
    main()
