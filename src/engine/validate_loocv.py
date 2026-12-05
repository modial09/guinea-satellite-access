"""Leave one out backtest of the filter funnel: the formal test.

Design: docs/FUNNEL_LOOCV_DESIGN.md, written by a checker lane and
committed before this code was run in this form. The design's rules
govern; this docstring only summarises them.

Main test. Hide one of the five measured countries (Nigeria, Kenya,
Ghana, Rwanda, Benin). Learn exactly one number from the other four:
the geometric mean of their central case conversions (actual
subscribers divided by the funnel central pool). Predict the held out
country's subscribers as that number times its central pool. The
geometric mean is used because the scoring metric is log error: it is
the value that makes mean log error on the training countries zero,
and it weights countries equally instead of letting Nigeria's pool
dominate a pooled ratio.

Pass rule, all four conditions or the test fails:
1. Floor: the central pool is above actual subscribers in all five.
2. Band: at least four of five predictions inside a factor of 2.
3. Average accuracy: mean absolute log error at most 0.693.
4. No catastrophe: no prediction off by more than a factor of 3.
The bias (mean log error) is printed with the verdict; above 0.35 in
either direction it must be carried as a stated tilt in any later use.

Diagnostic only, no verdict: variant selection from the 108 variant
grid, tightness and the killed flag recomputed on the four training
countries only (the grid's printed tightness column uses all five
countries and using it inside a fold would leak the held out country;
it is banned by name in the design). An earlier manager run of this
diagnostic, with an arithmetic mean conversion, missed Nigeria by a
factor of 4.16; the diagnostic is kept so that result stays visible.

Counts and dates are each country's own latest: Nigeria 98,642 at
30 June 2026, Kenya 27,616 at 30 June 2026, Ghana 22,706 at
31 December 2025, Rwanda 3,969 (regulator named) at 30 June 2026,
Benin 3,063 at 30 September 2026. The test predicts each count at its
own date. It does not validate a forecast for a country whose pause
exposure is unknown, and it does not validate Guinea.

Run: .venv/bin/python src/engine/validate_loocv.py
Outputs: results/engine/loocv_validation.csv,
results/engine/VALIDATION.md
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "models"))
sys.path.insert(0, str(ROOT / "src"))
import funnel as F  # noqa: E402
from engine.country_engine import load_inputs, run_country  # noqa: E402

MEASURED = ["Nigeria", "Kenya", "Ghana", "Rwanda", "Benin"]
COUNT_DATES = {"Nigeria": "2026-06-30", "Kenya": "2026-06-30",
               "Ghana": "2025-12-31", "Rwanda": "2026-06-30",
               "Benin": "2026-09-30"}
OUT = ROOT / "results" / "engine"


def variant_grid():
    for burden in (0.10, 0.15, 0.20, 0.25):
        for monthly_t in (0.05, 0.10, 0.15):
            for adj in (0.6, 0.7, 0.8):
                for gini in (0.35, 0.40, 0.45):
                    yield (f"b{burden}_m{monthly_t}_a{adj}_g{gini}",
                           {**F.CENTRAL, "kit_threshold": burden,
                            "monthly_threshold": monthly_t,
                            "income_adjustment": adj, "gini": gini})


def main() -> None:
    inputs = load_inputs()
    actual = {c: float(inputs.loc[c, "subscribers_latest"]) for c in MEASURED}
    central_pools = {c: run_country(c, inputs)[F.STAGES[-1]] for c in MEASURED}
    central_conv = {c: actual[c] / central_pools[c] for c in MEASURED}

    pools: dict[str, dict[str, float]] = {}
    for name, case in variant_grid():
        pools[name] = {c: run_country(c, inputs, case=dict(case))[F.STAGES[-1]]
                       for c in MEASURED}

    rows = []
    for held in MEASURED:
        train = [c for c in MEASURED if c != held]
        scalar = math.exp(float(np.mean([math.log(central_conv[c]) for c in train])))
        pred = central_pools[held] * scalar
        # Diagnostic: variant selection, training countries only.
        best, best_score = None, None
        for name, cp in pools.items():
            if any(cp[c] <= actual[c] for c in train):
                continue
            score = float(np.mean([math.log(cp[c] / actual[c]) for c in train]))
            if best_score is None or score < best_score:
                best, best_score = name, score
        diag_conv = math.exp(float(np.mean(
            [math.log(actual[c] / pools[best][c]) for c in train])))
        pred_diag = pools[best][held] * diag_conv
        rows.append({
            "held_out_country": held,
            "count_date": COUNT_DATES[held],
            "actual_subscribers": int(actual[held]),
            "central_pool": round(central_pools[held]),
            "floor_pass": central_pools[held] > actual[held],
            "fold_scalar_pct": round(100 * scalar, 2),
            "predicted_subscribers": round(pred),
            "log_error": round(math.log(pred / actual[held]), 3),
            "abs_log_error": round(abs(math.log(pred / actual[held])), 3),
            "ratio": round(pred / actual[held], 3),
            "inside_factor_2": abs(math.log(pred / actual[held])) <= math.log(2),
            "diagnostic_variant": best,
            "diagnostic_predicted": round(pred_diag),
            "diagnostic_log_error": round(math.log(pred_diag / actual[held]), 3),
        })
    df = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "loocv_validation.csv", index=False)

    male = float(df.abs_log_error.mean())
    mle = float(df.log_error.mean())
    inside = int(df.inside_factor_2.sum())
    worst_ratio = float(max(df.ratio.max(), 1.0 / df.ratio.min()))
    cond = {"floor_all_five": bool(df.floor_pass.all()),
            "at_least_4_of_5_inside_factor_2": inside >= 4,
            "mean_abs_log_error_at_most_0.693": male <= 0.693,
            "no_fold_beyond_factor_3": worst_ratio <= 3.0}
    passed = all(cond.values())
    diag_male = float(df.diagnostic_log_error.abs().mean())
    tilt = abs(mle) > 0.35
    cond_lines = "\n".join(f"- {k.replace('_', ' ')}: {'met' if v else 'NOT MET'}"
                           for k, v in cond.items())
    note = f"""# Leave one out validation of the filter funnel: formal test

Run 5 December 2026, src/engine/validate_loocv.py, under the design
in docs/FUNNEL_LOOCV_DESIGN.md. One number is learned per fold: the
geometric mean of the other four countries' central case conversions.
Each count is predicted at its own latest date (Ghana 31 December
2025, Benin 30 September 2026, the others 30 June 2026).

Verdict: {"PASS" if passed else "FAIL"}, condition by condition:
{cond_lines}

Mean absolute log error {male:.3f}; mean log error (bias) {mle:+.3f}
{"(a tilt above the 0.35 reporting duty: any later use of the scalar must state it)" if tilt else "(inside the 0.35 reporting duty, no tilt statement required)"}.
Worst fold: {df.loc[df.abs_log_error.idxmax(), 'held_out_country']},
ratio {df.ratio[df.abs_log_error.idxmax()]:.2f}.

Diagnostic, no verdict attached: variant selection from the 108
variant grid, recomputed on training countries only, has a mean
absolute log error of {diag_male:.3f} against the main test's
{male:.3f}. {"It is worse than the frozen central case, so threshold selection is not adopted; an earlier manager run of the same diagnostic with an arithmetic mean conversion missed Nigeria by a factor of 4.16, and that result stands in the git history of this file." if diag_male >= male else "It beats the main test here; under the design this triggers a future version treating threshold selection as part of the model with fresh validation data. It does not change this verdict."}

What a pass means, and no more: on these five countries, at their own
count dates, one shared take up rate applied to the central funnel
pool predicted held out counts inside the stated band. It does not
validate the funnel's stage sizes, any single labelled assumption, or
Guinea, whose capacity, seller and installation stages are unmeasured
rather than measured. Applied to Guinea, the method is a tested
method on an untested market, and its Guinea output is quoted as a
range, never a point.

Full table: results/engine/loocv_validation.csv.
"""
    (OUT / "VALIDATION.md").write_text(note)
    print(df.to_string(index=False))
    print(note)


if __name__ == "__main__":
    main()
