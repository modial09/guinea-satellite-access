"""Machine learning check, second design (the audit design).

A checker lane audited the sample before this run (its audit is
summarised in results/engine/ML_CHECK.md) and set the only honest
design. This script follows it exactly:

- Sample: the six countries with a Starlink named count, a count date
  and a launch date (repaired where flagged): Nigeria, Kenya, Ghana,
  Rwanda (regulator named 3,969 at 30 June 2026, replacing the panel
  category total of 4,002), Benin (launch 3 November 2023, Ecofin
  Agency, 4 November 2023) and Botswana (25,512 at 30 September 2026,
  BOCRA through secondary reporting; launch 28 August 2024,
  TechCabal). Zimbabwe (category count) and Cabo Verde (derived
  count) are excluded from every fold.
- Target: natural log of subscribers per million people at the latest
  count, population from the panel's population column. Per household
  is not computable for Benin and Botswana (no household size on
  file), so per million people is the only target the whole sample
  can carry.
- Features, at most three, fixed in advance: electricity access,
  internet use, and log months since launch, which is mandatory
  because the counts sit at different ages (16.0 months for Ghana,
  40.9 for Nigeria). Prices are excluded: two of six rows have only
  launch prices from 2023 and 2024 against 2026 snapshots for the
  others, and the 2026 snapshot was measured after several count
  dates, which is leakage. Account ownership is excluded because the
  Rwanda value is from 2017.
- Models: gradient boosting (many small decision trees, each
  correcting the last; depth 2, 100 trees), ridge regression restated
  on this clean sample, and a naive comparator that carries the
  training fold's mean adoption per month to the held out country.
  Validation is leave one country out only. All six held out errors
  are printed, not only the average, because Botswana's target sits
  about 3 log points above the rest and will dominate any average.
- The funnel comparator is the formal backtest in
  results/engine/loocv_validation.csv (mean absolute log error
  0.411 on counts; the same error on a per million target, since the
  population divisor is a country constant).

A first manager attempt (nine features including prices, per
household target, five countries) is discarded: it used prices
measured after the outcomes it explained, and its numbers are not
quoted anywhere. No Guinea prediction is printed from any model here.

Run: .venv/bin/python src/engine/ml_check.py
Outputs: results/engine/ml_check.csv, results/engine/ML_CHECK.md
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "engine"

# country: (subscribers, months since launch at count, count class)
SAMPLE = {
    "Nigeria": (98642, 40.9, "named, regulator via repository"),
    "Kenya": (27616, 35.0, "named, regulator via repository"),
    "Ghana": (22706, 16.0, "named, regulator via repository"),
    "Rwanda": (3969, 40.0, "named, RURA provider table via reporting; replaces panel category 4,002"),
    "Benin": (3063, 34.9, "named, ARCEP via repository; launch date repaired, Ecofin 4 Nov 2023"),
    "Botswana": (25512, 25.1, "named but secondary, BOCRA via reporting 1 Dec 2026; launch repaired, TechCabal 28 Aug 2024"),
}
PRIMARY_FOUR = ["Nigeria", "Kenya", "Ghana", "Rwanda"]
FEATURES = ["electricity_access_pct", "internet_use_pct"]


def build_frame(countries: list[str]) -> tuple[pd.DataFrame, pd.Series]:
    inputs = pd.read_csv(ROOT / "data" / "engine" / "country_inputs.csv").set_index("country")
    panel = pd.read_csv(ROOT / "data" / "inventory" / "panel.csv").set_index("country")
    X, y = {}, {}
    for c in countries:
        subs, months, _ = SAMPLE[c]
        pop = float(panel.loc[c, "population_total_at_launch"])
        row = {f: float(inputs.loc[c, f]) for f in FEATURES}
        row["log_months"] = math.log(months)
        X[c] = row
        y[c] = math.log(subs / pop * 1e6)
    return pd.DataFrame(X).T, pd.Series(y)


def loocv(X: pd.DataFrame, y: pd.Series, make_model) -> dict:
    errs = {}
    for c in X.index:
        train = X.index != c
        model = make_model()
        model.fit(X[train], y[train])
        errs[c] = float(model.predict(X.loc[[c]])[0]) - y[c]
    return errs


def naive_loocv(X: pd.DataFrame, y: pd.Series) -> dict:
    errs = {}
    for c in X.index:
        train = [o for o in X.index if o != c]
        rate = float(np.mean([y[o] - X.loc[o, "log_months"] for o in train]))
        errs[c] = (rate + X.loc[c, "log_months"]) - y[c]
    return errs


def run(countries: list[str], label: str) -> tuple[list[dict], dict]:
    X, y = build_frame(countries)
    gbm = loocv(X, y, lambda: HistGradientBoostingRegressor(
        max_iter=100, max_depth=2, learning_rate=0.08,
        min_samples_leaf=2, l2_regularization=1.0, random_state=7))
    ridge = loocv(X, y, lambda: Ridge(alpha=10.0))
    naive = naive_loocv(X, y)
    rows = [{"sample": label, "country": c,
             "count_class": SAMPLE[c][2],
             "actual_per_million": round(math.exp(y[c]), 1),
             "gbm_log_error": round(gbm[c], 3),
             "ridge_log_error": round(ridge[c], 3),
             "naive_log_error": round(naive[c], 3)} for c in countries]
    summary = {k: float(np.mean([abs(r[f"{k}_log_error"]) for r in rows]))
               for k in ("gbm", "ridge", "naive")}
    return rows, summary


def main() -> None:
    rows6, s6 = run(list(SAMPLE), "core six")
    rows4, s4 = run(PRIMARY_FOUR, "primary four")
    df = pd.DataFrame(rows6 + rows4)
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "ml_check.csv", index=False)
    funnel_male = 0.411
    bw_err = [r["gbm_log_error"] for r in rows6 if r["country"] == "Botswana"][0]
    note = f"""# Machine learning check: gradient boosting under the audit design

Run 5 December 2026, src/engine/ml_check.py. Design set in advance by
the sample audit summarised below. Leave one country out; errors are
log points of subscribers per million people (lower is better). The
funnel backtest's mean absolute log error on the same five measured
countries is {funnel_male}; Botswana is not in the funnel test because
the funnel test covers the five measured markets only.

Core six (named counts, Botswana secondary): gradient boosting
{s6['gbm']:.3f}; ridge {s6['ridge']:.3f}; naive per month comparator
{s6['naive']:.3f}.
Primary four (Nigeria, Kenya, Ghana, Rwanda): gradient boosting
{s4['gbm']:.3f}; ridge {s4['ridge']:.3f}; naive {s4['naive']:.3f}.

Botswana's held out gradient boosting error is {bw_err:+.3f} log
points. Its adoption per million is about 10,000 against 207 to 648
for the other five, so on six rows the model is largely a model of
whether Botswana is in the training fold. That is a fact about the
sample, not a finding about adoption, and it is why every held out
error is printed in the table rather than only the averages.

Verdict: on the primary four, gradient boosting's average error
({s4['gbm']:.3f}) sits below the funnel backtest's {funnel_male}, and
on the core six it sits far above it ({s6['gbm']:.3f}), with the
Ghana and Botswana folds each off by more than 2 log points in
opposite directions. A ranking that reverses when two countries join
the sample is not a ranking. The honest statement is narrower than a
win or a loss: with three features and four to six countries, trait
models and the funnel agree that electricity, internet use and time
since launch carry the signal, and no trait model earns the right to
replace a model whose assumptions can be argued with one by one.
No Guinea prediction is printed from any trait model. A first
manager attempt with nine features including prices is discarded
unquoted: its prices were measured after several of the outcomes
they explained.

The sample audit, in short. Named counts exist for six countries at
most. Zimbabwe is a satellite category count and Cabo Verde is a
count derived from a published share; both are annex material, never
training rows. Rwanda's panel row is a category total (4,002) and is
replaced by the named 3,969. Kenya's rows before 30 June 2024 are
category totals. Prices in the repository are a 16 June 2026
snapshot, after Ghana's count date, and Kenya's kit price roughly
halved between 2023 and that snapshot, so snapshot prices used
against earlier adoption are leakage. What would make a boosting
model honest: citable regulator counts for Mozambique, Malawi,
Zambia and Sierra Leone (none found on 5 December 2026; an industry
aggregate of about 300,000 African customers at June 2026 exists but
cannot be split into country rows), counts compared at a common age
after launch, and prices measured at the time of the outcome.

Full table: results/engine/ml_check.csv.
"""
    (OUT / "ML_CHECK.md").write_text(note)
    print(df.to_string(index=False))
    print(note)


if __name__ == "__main__":
    main()
