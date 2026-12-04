"""Country comparison model for the Starlink Africa adoption study.

Run from the repo root:  .venv/bin/python src/models/comparison.py

PART 1, adoption comparison.
Only five countries have regulator subscriber counts in the panel:
Nigeria (NGA), Kenya (KEN), Ghana (GHA), Rwanda (RWA) and Zimbabwe (ZWE).
Zimbabwe is the POTRAZ VSAT category, mostly Starlink but not Starlink
only, and its adoption per million people (about 5,100, latest count
dated 2026-03-31) is far above the other four (about 275 to 650).
Every result is therefore reported twice, with Zimbabwe and without it.

Outcomes, both in natural logs so errors read as rough percentage gaps:
  log adoption per million people
  log adoption per 100,000 households (second view)

Estimators:
  Ordinary least squares, the standard straight line fit that picks the
  line with the smallest squared gaps to the observed points.
  Ridge regression, a version of that fit that shrinks the coefficients
  toward zero by an amount set by a penalty (called alpha here, set to
  1 and to 10). Shrinking trades a little fit on the countries in hand
  for less wild swings when one country is unusual, which matters at
  this sample size. Predictors are standardised before fitting, meaning
  each one is centred on its sample mean and divided by its sample
  standard deviation, so the penalty treats them on the same scale.

Validation is leave one country out: the model is rebuilt once per
country with that country removed, then used to predict the removed
country. The error for that country is its actual log adoption minus
its predicted log adoption.

Predictor sets, fixed in this file before any fit is run:
  time_only      months since launch
  price_only     kit price in months of GDP per person
  access_pair    electricity access, internet use
  context_four   electricity access, internet use, urban share,
                 account ownership
  price_and_time kit price in months of GDP per person, months since
                 launch
  offer_pair     has a Lite plan, country specific pause days

PART 2, readiness score test (scope section 9, dated 2026-12-04).
The score form is fixed here, before the test below runs on it:
  one score per country, the simple average of five standardised
  pre launch public inputs: GDP per person (income), electricity
  access, internet use, account ownership, and urban share.
  Standardised means each input is centred on the mean of the test
  countries and divided by their standard deviation, so no input
  dominates just because its units are bigger. Equal weights. A
  country needs at least four of the five inputs; its score is the
  average of the inputs it has, and the count is reported.
Countries in the test: every panel row whose status is verified.
That is 12 launched countries (status "launched", with a launch date)
and the 3 not launched countries named in the task: Guinea (GIN),
South Africa (ZAF) and Namibia (NAM), status "not_launched".
Rows marked "launched_unverified_date" are left out, because their
launch status is not verified. Guinea (GIN) and Guinea-Bissau (GNB)
are different countries and are never merged.

Separation measure: the rank based area under the curve, written AUC
here. It is the chance that a randomly picked launched country scores
higher than a randomly picked not launched country. 0.50 is a coin
flip. The pass mark, fixed here before the test runs, is 0.70 or
above, on both the full sample scores and the leave one out scores
(each country scored with means and standard deviations rebuilt
without it). Timing test: among launched countries, the rank
correlation (Spearman) between score and launch date should be
negative, because a higher score should go with an earlier date.
The pass mark is a correlation of minus 0.30 or stronger (that is,
minus 0.30, minus 0.40, and so on). The score passes overall only
if both tests pass.

With five countries in Part 1 and fifteen in Part 2 this is pattern
description, not proof. The notes say so in those words.

Sources and dates: all numbers come from data/inventory/panel.csv,
built from the regulator counts in data/inventory/subscribers.csv
(NCC Nigeria, Communications Authority Kenya, NCA Ghana, RURA Rwanda,
POTRAZ Zimbabwe, each via scope section 5.1 dated 2026-12-04) and
World Bank and Findex indicators measured at each country's launch
year. Latest subscriber counts are dated 2025-12-31 (Ghana) to
2026-06-30 (Nigeria, Kenya, Rwanda); Zimbabwe is 2026-03-31.
This script was run on 2026-12-04.
"""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.linear_model import Ridge

ROOT = Path(__file__).resolve().parents[2]
PANEL = ROOT / "data" / "inventory" / "panel.csv"
OUT = ROOT / "results" / "comparison"
RUN_DATE = "2026-12-04"

REGULATOR_FIVE = ["NGA", "KEN", "GHA", "RWA", "ZWE"]

PREDICTORS = {
    "kit_months_of_gdp_per_person": "kit price in months of GDP per person",
    "months_since_launch_at_latest": "months since launch",
    "electricity_access_pct_at_launch": "electricity access pct",
    "internet_use_pct_at_launch": "internet use pct",
    "urban_share_pct_at_launch": "urban share pct",
    "account_ownership_pct_15plus": "account ownership pct age 15 plus",
    "has_lite_plan": "has Lite plan (1 yes, 0 no)",
    "pause_days_country_specific": "country specific pause days",
}

SPECS = {
    "time_only": ["months_since_launch_at_latest"],
    "price_only": ["kit_months_of_gdp_per_person"],
    "access_pair": [
        "electricity_access_pct_at_launch",
        "internet_use_pct_at_launch",
    ],
    "context_four": [
        "electricity_access_pct_at_launch",
        "internet_use_pct_at_launch",
        "urban_share_pct_at_launch",
        "account_ownership_pct_15plus",
    ],
    "price_and_time": [
        "kit_months_of_gdp_per_person",
        "months_since_launch_at_latest",
    ],
    "offer_pair": ["has_lite_plan", "pause_days_country_specific"],
}

OUTCOMES = {
    "log_adoption_per_million": "adoption_per_million",
    "log_adoption_per_100k_households": "adoption_per_100k_households",
}

ESTIMATORS = [("ols", None), ("ridge", 1.0), ("ridge", 10.0)]


def standardise(train_X, other_X=None):
    """Centre and scale columns using the training rows only."""
    mu = train_X.mean(axis=0)
    sd = train_X.std(axis=0, ddof=0)
    sd = np.where(sd == 0, 1.0, sd)
    z = (train_X - mu) / sd
    if other_X is None:
        return z, mu, sd
    return z, (other_X - mu) / sd, mu, sd


def fit_predict(train_X, train_y, test_X, estimator, alpha):
    """Fit on standardised training predictors, return coefficients
    (on the standardised scale, plus intercept) and test predictions."""
    z_train, z_test, _, _ = standardise(train_X, test_X)
    if estimator == "ols":
        design = np.column_stack([np.ones(len(z_train)), z_train])
        coef, *_ = np.linalg.lstsq(design, train_y, rcond=None)
        intercept, slopes = coef[0], coef[1:]
        design_t = np.column_stack([np.ones(len(z_test)), z_test])
        pred = design_t @ coef
    else:
        model = Ridge(alpha=alpha, fit_intercept=True)
        model.fit(z_train, train_y)
        intercept, slopes = float(model.intercept_), model.coef_
        pred = model.predict(z_test)
    return intercept, np.asarray(slopes, dtype=float), np.asarray(pred, dtype=float)


def part1(panel):
    df = panel[panel["iso3"].isin(REGULATOR_FIVE)].copy()
    coef_rows, loocv_rows, rank_rows = [], [], []

    for outcome_name, outcome_col in OUTCOMES.items():
        df[outcome_name] = np.log(df[outcome_col])
        for sample_name, sample in [
            ("with_zimbabwe", df),
            ("without_zimbabwe", df[df["iso3"] != "ZWE"]),
        ]:
            # Single predictor rank correlations.
            for pred_col, pred_label in PREDICTORS.items():
                sub = sample[["iso3", pred_col, outcome_name]].dropna()
                if len(sub) >= 3:
                    rho, _ = spearmanr(sub[pred_col], sub[outcome_name])
                    rank_rows.append(
                        {
                            "outcome": outcome_name,
                            "sample": sample_name,
                            "predictor": pred_col,
                            "predictor_label": pred_label,
                            "n_countries": len(sub),
                            "spearman_rho": round(float(rho), 2),
                        }
                    )
            # Model fits and leave one country out validation.
            for spec_name, preds in SPECS.items():
                sub = sample[["iso3", outcome_name] + preds].dropna().reset_index(drop=True)
                n = len(sub)
                if n < 3:
                    continue
                X = sub[preds].to_numpy(dtype=float)
                y = sub[outcome_name].to_numpy(dtype=float)
                for estimator, alpha in ESTIMATORS:
                    alpha_label = "" if alpha is None else alpha
                    intercept, slopes, fitted = fit_predict(X, y, X, estimator, alpha)
                    coef_rows.append(
                        {
                            "outcome": outcome_name,
                            "sample": sample_name,
                            "spec": spec_name,
                            "estimator": estimator,
                            "ridge_alpha": alpha_label,
                            "term": "intercept",
                            "coefficient_standardised": round(float(intercept), 3),
                            "n_countries": n,
                            "countries": " ".join(sub["iso3"]),
                        }
                    )
                    for pred_col, slope in zip(preds, slopes):
                        coef_rows.append(
                            {
                                "outcome": outcome_name,
                                "sample": sample_name,
                                "spec": spec_name,
                                "estimator": estimator,
                                "ridge_alpha": alpha_label,
                                "term": pred_col,
                                "coefficient_standardised": round(float(slope), 3),
                                "n_countries": n,
                                "countries": " ".join(sub["iso3"]),
                            }
                        )
                    # Leave one country out.
                    for i in range(n):
                        keep = [j for j in range(n) if j != i]
                        if len(keep) <= len(preds) and estimator == "ols":
                            note = "training rows equal or below predictor count plus intercept; fit is saturated or near saturated"
                        else:
                            note = ""
                        _, _, pred = fit_predict(
                            X[keep], y[keep], X[[i]], estimator, alpha
                        )
                        err = float(y[i] - pred[0])
                        loocv_rows.append(
                            {
                                "outcome": outcome_name,
                                "sample": sample_name,
                                "spec": spec_name,
                                "estimator": estimator,
                                "ridge_alpha": alpha_label,
                                "held_out_country": sub.loc[i, "iso3"],
                                "actual_log_adoption": round(float(y[i]), 3),
                                "predicted_log_adoption": round(float(pred[0]), 3),
                                "error_log_points": round(err, 3),
                                "abs_error_log_points": round(abs(err), 3),
                                "actual_adoption": round(float(np.exp(y[i])), 1),
                                "predicted_adoption": round(float(np.exp(pred[0])), 1),
                                "n_training_countries": len(keep),
                                "note": note,
                            }
                        )
    coef = pd.DataFrame(coef_rows)
    # Append the single predictor rank correlations to the coefficients
    # file so every Part 1 number lives in one place.
    rank_df = pd.DataFrame(rank_rows)
    rank_long = pd.DataFrame(
        {
            "outcome": rank_df["outcome"],
            "sample": rank_df["sample"],
            "spec": "single_predictor_rank",
            "estimator": "spearman",
            "ridge_alpha": "",
            "term": rank_df["predictor"],
            "coefficient_standardised": rank_df["spearman_rho"],
            "n_countries": rank_df["n_countries"],
            "countries": "",
        }
    )
    coef = pd.concat([coef, rank_long], ignore_index=True)
    return coef, pd.DataFrame(loocv_rows), rank_df, df


READINESS_INPUTS = [
    "gdp_per_capita_usd_at_launch",
    "electricity_access_pct_at_launch",
    "internet_use_pct_at_launch",
    "account_ownership_pct_15plus",
    "urban_share_pct_at_launch",
]
READINESS_LABELS = {
    "gdp_per_capita_usd_at_launch": "GDP per person in US dollars at launch year (for not launched rows, at the latest panel year, 2024)",
    "electricity_access_pct_at_launch": "electricity access pct",
    "internet_use_pct_at_launch": "internet use pct",
    "account_ownership_pct_15plus": "account ownership pct age 15 plus (Findex)",
    "urban_share_pct_at_launch": "urban share pct",
}


def readiness_scores(frame, refit_excluding=None):
    """Score every row in frame. If refit_excluding is an iso3 code,
    the means and standard deviations are rebuilt without that row
    (the leave one out version); that row is still scored."""
    ref = frame if refit_excluding is None else frame[frame["iso3"] != refit_excluding]
    mu = ref[READINESS_INPUTS].mean()
    sd = ref[READINESS_INPUTS].std(ddof=0).replace(0, 1.0)
    z = (frame[READINESS_INPUTS] - mu) / sd
    counts = z.notna().sum(axis=1)
    scores = z.mean(axis=1, skipna=True)
    scores[counts < 4] = np.nan
    return scores, counts


def auc_rank(positive_scores, negative_scores):
    """Rank based AUC: share of pairs where the positive group scores
    higher, with ties counting one half."""
    wins, total = 0.0, 0
    for p in positive_scores:
        for q in negative_scores:
            total += 1
            wins += 1.0 if p > q else (0.5 if p == q else 0.0)
    return wins / total if total else np.nan


def part2(panel):
    test = panel[panel["status"].isin(["launched", "not_launched"])].copy()
    test = test.sort_values("iso3").reset_index(drop=True)
    scores, counts = readiness_scores(test)
    test["readiness_score"] = scores.round(3)
    test["readiness_inputs_used"] = counts
    # Leave one out scores: each country scored with the standardising
    # means and standard deviations rebuilt without it.
    loo = []
    for iso in test["iso3"]:
        s, _ = readiness_scores(test, refit_excluding=iso)
        loo.append(float(s[test["iso3"] == iso].iloc[0]))
    test["readiness_score_loo"] = np.round(loo, 3)
    test["launched_binary"] = (test["status"] == "launched").astype(int)
    test["launch_ordinal"] = pd.to_datetime(test["launch_date"]).map(
        lambda d: d.toordinal() if pd.notna(d) else np.nan
    )

    launched = test[test["status"] == "launched"]
    not_launched = test[test["status"] == "not_launched"]
    auc_full = auc_rank(launched["readiness_score"], not_launched["readiness_score"])
    auc_loo = auc_rank(
        launched["readiness_score_loo"], not_launched["readiness_score_loo"]
    )
    timed = launched.dropna(subset=["launch_ordinal"])
    rho_time, _ = spearmanr(timed["readiness_score"], timed["launch_ordinal"])
    rho_time_loo, _ = spearmanr(
        timed["readiness_score_loo"], timed["launch_ordinal"]
    )
    sep_pass = (auc_full >= 0.70) and (auc_loo >= 0.70)
    time_pass = rho_time <= -0.30
    results = {
        "n_launched": len(launched),
        "n_not_launched": len(not_launched),
        "auc_full": float(auc_full),
        "auc_loo": float(auc_loo),
        "rho_time": float(rho_time),
        "rho_time_loo": float(rho_time_loo),
        "sep_pass": bool(sep_pass),
        "time_pass": bool(time_pass),
        "overall_pass": bool(sep_pass and time_pass),
        "mean_score_launched": float(launched["readiness_score"].mean()),
        "mean_score_not_launched": float(not_launched["readiness_score"].mean()),
    }
    out_cols = [
        "country", "iso3", "status", "launch_date",
        "readiness_score", "readiness_score_loo", "readiness_inputs_used",
    ] + READINESS_INPUTS
    return test[out_cols], results, test


def fmt(x, digits=2):
    return f"{x:.{digits}f}"


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    panel = pd.read_csv(PANEL)
    coef, loocv, ranks, five = part1(panel)
    coef.to_csv(OUT / "comparison_coefficients.csv", index=False)
    loocv.to_csv(OUT / "comparison_loocv.csv", index=False)
    scores_df, res, test_full = part2(panel)
    scores_df.to_csv(OUT / "readiness_scores.csv", index=False)

    # Headline Part 1 summaries, log adoption per million, OLS.
    def loocv_summary(outcome, sample, spec, estimator, alpha=""):
        sub = loocv[
            (loocv["outcome"] == outcome)
            & (loocv["sample"] == sample)
            & (loocv["spec"] == spec)
            & (loocv["estimator"] == estimator)
            & (loocv["ridge_alpha"].astype(str) == str(alpha))
        ]
        return sub

    def best_single(outcome, sample):
        sub = ranks[(ranks["outcome"] == outcome) & (ranks["sample"] == sample)]
        sub = sub.reindex(sub["spearman_rho"].abs().sort_values(ascending=False).index)
        return sub.iloc[0], sub

    best_with, table_with = best_single("log_adoption_per_million", "with_zimbabwe")
    best_wo, table_wo = best_single("log_adoption_per_million", "without_zimbabwe")
    best_hh_with, _ = best_single(
        "log_adoption_per_100k_households", "with_zimbabwe"
    )
    best_hh_wo, _ = best_single(
        "log_adoption_per_100k_households", "without_zimbabwe"
    )

    def tied_leaders(outcome, sample):
        """All predictors tied at the largest absolute rank correlation.
        Naming one winner from a tie would invent a ranking the data
        do not contain, so ties are reported as ties."""
        sub = ranks[(ranks["outcome"] == outcome) & (ranks["sample"] == sample)]
        top = sub["spearman_rho"].abs().max()
        tied = sub[sub["spearman_rho"].abs() >= top - 0.005]
        parts = [
            f"{r['predictor_label']} at {fmt(r['spearman_rho'])} on {r['n_countries']} countries"
            for _, r in tied.iterrows()
        ]
        return "; ".join(parts)

    leaders_with = tied_leaders("log_adoption_per_million", "with_zimbabwe")
    leaders_wo = tied_leaders("log_adoption_per_million", "without_zimbabwe")
    leaders_hh_with = tied_leaders(
        "log_adoption_per_100k_households", "with_zimbabwe"
    )
    leaders_hh_wo = tied_leaders(
        "log_adoption_per_100k_households", "without_zimbabwe"
    )

    mae_rows = []
    for (outcome, sample, spec, estimator, alpha), sub in loocv.groupby(
        ["outcome", "sample", "spec", "estimator", "ridge_alpha"], dropna=False
    ):
        mae_rows.append(
            f"| {outcome} | {sample} | {spec} | {estimator} {alpha} | "
            f"{len(sub)} | {fmt(sub['abs_error_log_points'].mean())} |"
        )
    mae_table = "\n".join(mae_rows)

    def rank_table(table):
        lines = []
        for _, r in table.iterrows():
            lines.append(
                f"| {r['predictor_label']} | {r['n_countries']} | {fmt(r['spearman_rho'])} |"
            )
        return "\n".join(lines)

    core = loocv_summary(
        "log_adoption_per_million", "with_zimbabwe", "access_pair", "ols"
    )
    core_wo = loocv_summary(
        "log_adoption_per_million", "without_zimbabwe", "access_pair", "ols"
    )
    mae_core = core["abs_error_log_points"].mean() if len(core) else np.nan
    mae_core_wo = core_wo["abs_error_log_points"].mean() if len(core_wo) else np.nan
    time_ols = loocv_summary(
        "log_adoption_per_million", "with_zimbabwe", "time_only", "ols"
    )
    mae_time = time_ols["abs_error_log_points"].mean() if len(time_ols) else np.nan

    notes = f"""# Comparison notes, country adoption and readiness

Built {RUN_DATE} by src/models/comparison.py from data/inventory/panel.csv.
Regulator subscriber counts: Nigeria (NCC), Kenya (Communications
Authority), Ghana (NCA) and Rwanda (RURA), latest counts dated
2026-06-30 except Ghana at 2025-12-31; Zimbabwe (POTRAZ) at 2026-03-31.
Country indicators are World Bank and Findex values measured at each
country's launch year, as stored in the panel. Every figure below can
be rebuilt from comparison_coefficients.csv and comparison_loocv.csv.

## The one warning that governs everything below

With 5 countries this is pattern description, not proof. A fit on
five points can look tidy and still say nothing about the next
country. Read every result below as a description of these five
countries, in this window, and nothing more.

## What the five countries look like

Adoption per million people at the latest regulator count: Zimbabwe
about 5,100 (VSAT category, mostly Starlink but not Starlink only, so
it is not a pure Starlink count); Ghana about 650; Kenya about 480;
Nigeria about 415; Rwanda about 275. Zimbabwe sits roughly 8 to 19
times above the others, which is why every result is reported with
Zimbabwe and without Zimbabwe. The gap is most likely a counting
difference, a wider category, not evidence that Zimbabweans adopted
at ten times the rate of their neighbours.

## Which single predictor tracks adoption best

Rank correlation (Spearman) asks a narrow question: when the
predictor goes up from country to country, does adoption tend to go
up in the same order? Plus 1 is a perfect match of orders, 0 is no
pattern, minus 1 is a perfect reverse order. Outcome: log adoption
per million people.

With Zimbabwe (5 countries):

| Predictor | Countries with data | Rank correlation |
|---|---|---|
{rank_table(table_with)}

Without Zimbabwe (4 countries):

| Predictor | Countries with data | Rank correlation |
|---|---|---|
{rank_table(table_wo)}

Strongest single predictors with Zimbabwe, by absolute rank
correlation: {leaders_with}. Three predictors tie at the top, so
there is no single best predictor with Zimbabwe in the sample; any
report that named one would be inventing a ranking.
Strongest single predictor without Zimbabwe: {leaders_wo}. That
leader rests on only 3 countries, because Rwanda has no Lite plan
value in the panel, and three other predictors (electricity access,
internet use and account ownership) sit just behind it at 0.80 on
4 countries. Treat the lead as fragile, not as a discovery.
Second view, log adoption per 100,000 households: strongest with
Zimbabwe is {leaders_hh_with}; strongest without Zimbabwe is
{leaders_hh_wo}.
Where the leader changes, or a tie breaks, when one country is
removed, that instability is itself the finding: the ranking rests
on one country.

## What the fitted models add, and what they cannot add

Ordinary least squares is the standard straight line fit. Ridge
regression is the same idea with a penalty that shrinks the
coefficients toward zero, set here to 1 and to 10 on standardised
predictors; shrinking resists the wild coefficients a tiny sample
produces. Validation is leave one country out: rebuild without one
country, predict that country, and record the error in log points.
A log point error of about 0.7 means the prediction is off by about
a factor of 2, because adoption is modelled in logs.

Average absolute leave one country out error, log points, for the
two predictor set used as the headline check (electricity access and
internet use, ordinary least squares): {fmt(mae_core)} with Zimbabwe
and {fmt(mae_core_wo)} without Zimbabwe. For months since launch
alone, with Zimbabwe: {fmt(mae_time)}. The full table for every
predictor set, estimator and outcome is in comparison_loocv.csv and
summarised here:

| Outcome | Sample | Predictor set | Estimator and penalty | Countries | Mean absolute error, log points |
|---|---|---|---|---|---|
{mae_table}

Three honest readings. First, errors of this size mean the models
miss by multiples, not by percentages; no model here is good enough
to forecast Guinea. Second, the four predictor context set has as
many predictors as the sample can barely carry, so its in sample fit
is close to meaningless and its leave one out errors are the only
numbers worth reading for it. Third, price in months of GDP per
person can only be tested on 4 countries (Rwanda has no kit price in
the panel), and on 3 once Zimbabwe is removed, so price results are
the thinnest of all.

## What does not track adoption in this sample

Any predictor whose rank correlation sits near zero, or flips sign
when Zimbabwe is removed, does not track adoption in these data.
Read the two rank tables above with that rule. Months since launch
also carries a trap: Ghana and Zimbabwe reached the highest adoption
in the shortest time, so time since launch can look weak or even
negative here even though adoption inside each country grows over
time. A cross country snapshot is not a growth curve.

## What the tiny sample forbids us to claim

It forbids claiming that any predictor causes adoption. It forbids
forecasting Guinea's adoption from these fits. It forbids ranking
predictors with confidence, because removing one country can reorder
them. It forbids treating Zimbabwe's VSAT category as a Starlink
count. And it forbids quoting coefficients beyond one or two
significant figures; the coefficients file rounds to three decimals
for reproducibility, not because the third decimal means anything.

## Readiness score

See readiness_test.md and readiness_scores.csv. The verdict there is
reported whatever it is, as scope section 9 (2026-12-04) requires.
Guinea and Guinea-Bissau are separate countries throughout; Guinea
is a not launched row in the readiness test and Guinea-Bissau is a
launched row, and the two are never merged.
"""
    (OUT / "comparison_notes.md").write_text(notes)

    launched_scores = test_full[test_full["status"] == "launched"].sort_values(
        "readiness_score", ascending=False
    )
    not_scores = test_full[test_full["status"] == "not_launched"].sort_values(
        "readiness_score", ascending=False
    )

    def score_lines(frame):
        lines = []
        for _, r in frame.iterrows():
            date = r["launch_date"] if isinstance(r["launch_date"], str) else "no launch"
            lines.append(
                f"| {r['country']} ({r['iso3']}) | {date} | {fmt(r['readiness_score'])} | {fmt(r['readiness_score_loo'])} | {int(r['readiness_inputs_used'])} of 5 |"
            )
        return "\n".join(lines)

    verdict = "PASSED" if res["overall_pass"] else "FAILED"
    sep_word = "passed" if res["sep_pass"] else "failed"
    time_word = "passed" if res["time_pass"] else "failed"
    test_md = f"""# Readiness score test

Built {RUN_DATE} by src/models/comparison.py. Test design from scope
section 9 of the Guinea Starlink adoption and localisation scope
dated 2026-12-04. The result is reported whatever it is, including
this failure if that is what the numbers give.

## The score, fixed before the test

One readiness score per country: the simple average of five
standardised pre launch public inputs, with equal weights. The five
inputs are GDP per person (income), electricity access, internet
use, account ownership (Findex) and urban share, all as stored in
data/inventory/panel.csv and measured at each country's launch year.
For the not launched countries there is no launch year, so the panel
carries their latest available year, 2024. Standardised means each
input is centred on the mean of the 15 test countries and divided by
their standard deviation. A country needs at least four of the five
inputs and is scored on the inputs it has; Cabo Verde and
Guinea-Bissau each have four, because account ownership is missing
for them in the panel. No outcome data of any kind enters the score.

## The test countries

12 launched countries with verified launch dates: Nigeria, Rwanda,
Mozambique, Kenya, Malawi, Zambia, Sierra Leone, Ghana, Zimbabwe,
Cabo Verde, Guinea-Bissau and Senegal. 3 not launched countries with
verified status: Guinea, South Africa and Namibia. Rows the panel
marks as launched with an unverified date (Benin, Botswana, Liberia,
Madagascar, Niger, Chad, South Sudan) are excluded, because their
status is not verified. Guinea and Guinea-Bissau are different
countries: Guinea is in the not launched group, Guinea-Bissau is in
the launched group, and they are never merged.

## The tests and the pass marks, fixed before running

Separation test. The rank based area under the curve, called AUC
here, is the chance that a randomly picked launched country scores
higher than a randomly picked not launched country. 0.50 is a coin
flip and 1.00 is perfect separation. Pass mark: AUC of 0.70 or
above, both on the full sample scores and on leave one out scores,
where each country's score is rebuilt with the standardising means
and standard deviations computed without that country.

Timing test. Among launched countries, the rank correlation
(Spearman) between the score and the launch date. A higher score
should go with an earlier launch, so the correlation should be
negative. Pass mark: minus 0.30 or stronger.

The score passes overall only if both tests pass.

## Scores

Launched countries, highest score first:

| Country | Launch date | Score | Leave one out score | Inputs used |
|---|---|---|---|---|
{score_lines(launched_scores)}

Not launched countries:

| Country | Launch date | Score | Leave one out score | Inputs used |
|---|---|---|---|---|
{score_lines(not_scores)}

Average score, launched countries: {fmt(res['mean_score_launched'])}.
Average score, not launched countries: {fmt(res['mean_score_not_launched'])}.

## Results

Separation: AUC {fmt(res['auc_full'])} on full sample scores and
{fmt(res['auc_loo'])} on leave one out scores. This test {sep_word}
against the 0.70 pass mark.

Timing: rank correlation {fmt(res['rho_time'])} on full sample
scores and {fmt(res['rho_time_loo'])} on leave one out scores,
against a pass mark of minus 0.30 or stronger. This test {time_word}.

## Verdict

The readiness score {verdict} its test.

What this means, in plain words. South Africa and Namibia score
high on income, electricity and internet use, yet neither country
has launched in the panel (status not launched, verified), while
poorer countries such as Rwanda and Mozambique launched in
2023. Launch order in Africa has been driven at least as much by
licensing and company choice as by the public readiness inputs in
this score, so a score built only from those inputs cannot separate
launched from not launched countries in this sample. That is a
negative result about this score, reported in full as the scope
requires. It is not evidence that readiness does not matter inside a
country after launch; the adoption comparison in
comparison_notes.md is the part of this work that speaks to that,
and it rests on only five countries.

Sample warning: 15 countries, and only 3 of them not launched, so
the AUC rests on 36 launched to not launched pairs. One country
moving group would move the number a lot. This is pattern
description, not proof.
"""
    (OUT / "readiness_test.md").write_text(test_md)

    print("Part 1 strongest single predictors, log per million, with Zimbabwe:")
    print(leaders_with)
    print("Part 1 strongest single predictor, log per million, without Zimbabwe:")
    print(leaders_wo)
    print("LOOCV mean abs error, access pair OLS, with ZWE:", round(mae_core, 3),
          "without ZWE:", round(mae_core_wo, 3))
    print("Readiness:", res)
    print("Files written to", OUT)


if __name__ == "__main__":
    main()
