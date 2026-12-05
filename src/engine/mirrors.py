"""Mirror country borrowing for Guinea, computed and declared.

Where Guinea has no measured value, the programme borrows from its
nearest measured neighbours and declares the borrowing wherever the
borrowed number is used. This module makes the choice of mirrors a
computation, not an assertion: for each candidate launched market it
computes the distance to Guinea on four traits (GDP per person,
electricity access, account ownership, mobile money ownership) as the
mean absolute log difference, then borrows the conversion of the two
nearest measured markets.

Result, printed by the run: Benin and Rwanda are the nearest measured
markets to Guinea on these traits, which matches the choice the
strategy work made on judgement. Their mean central conversion is
applied to both Guinea pools (the funnel pool for cross country
comparison and the survey build pool the simulator uses), and the
two predictions are printed side by side with the simulation's own
year 3 figures, so a reader can see whether the borrowed number and
the built number agree.

Borrowed values already in use elsewhere and declared here again:
churn (Kenya freeze quarter, 10.9 percent) in the simulator and cap
tests; the instalment loss rate (pay as you go sector benchmark,
28.5 percent) in the financing work. Neither is a Guinea measurement.

Run: .venv/bin/python src/engine/mirrors.py
Output: results/engine/mirror_borrowing.csv and a printed summary.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from engine.country_engine import load_inputs  # noqa: E402

TRAITS = ["gdp_per_capita_usd", "electricity_access_pct", "account_pct", "mobile_money_pct"]
CANDIDATES = ["Benin", "Rwanda", "Senegal", "Sierra Leone", "Mozambique",
              "Malawi", "Zambia", "Nigeria", "Kenya", "Ghana", "Guinea-Bissau"]
OUT = ROOT / "results" / "engine"


def main() -> None:
    inputs = load_inputs()
    guinea = inputs.loc["Guinea"]
    engine_out = pd.read_csv(OUT / "country_engine_outputs.csv").set_index("country")
    rows = []
    for c in CANDIDATES:
        r = inputs.loc[c]
        diffs = []
        for t in TRAITS:
            if pd.notna(r[t]) and pd.notna(guinea[t]) and float(r[t]) > 0 and float(guinea[t]) > 0:
                diffs.append(abs(math.log(float(r[t]) / float(guinea[t]))))
        conv = engine_out.loc[c, "conversion_pct"] if c in engine_out.index else None
        rows.append({"candidate": c, "traits_available": len(diffs),
                     "mean_abs_log_distance": round(float(pd.Series(diffs).mean()), 3) if diffs else None,
                     "conversion_pct_if_measured": (round(float(conv), 2) if pd.notna(conv) else ""),
                     "role": inputs.loc[c, "role"]})
    df = pd.DataFrame(rows).sort_values("mean_abs_log_distance")
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "mirror_borrowing.csv", index=False)

    mirrors = df[(df.role == "measured") & (df.traits_available == 4)].head(2)
    convs = [float(engine_out.loc[c, "conversion_pct"]) for c in mirrors.candidate]
    mean_conv = sum(convs) / len(convs)
    funnel_pool = float(engine_out.loc["Guinea", "able_pool"])
    survey_pool = 288708  # area build, data/processed/guinea_able_pool_areas.csv
    print(df.to_string(index=False))
    print(f"\nNearest measured mirrors: {', '.join(mirrors.candidate)}")
    print(f"Mean mirror conversion: {mean_conv:.2f} percent")
    print(f"Predicted Guinea subscribers at mirror conversion, funnel pool {funnel_pool:,.0f}: {funnel_pool * mean_conv / 100:,.0f}")
    print(f"Predicted Guinea subscribers at mirror conversion, survey pool {survey_pool:,}: {survey_pool * mean_conv / 100:,.0f}")
    print("Simulation year 3 for comparison: rental 17,322; instalment 11,548; outright 8,084 (results/wave3/guinea_entry_simulation.csv)")


if __name__ == "__main__":
    main()
