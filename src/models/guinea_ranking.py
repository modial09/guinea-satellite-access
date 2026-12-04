"""Build the Guinea prefecture readiness ranking.

Purpose in plain words: Guinea has no Starlink licence and no Guinea price,
so nobody can forecast sales there. What the measured data can do is rank
the 34 prefectures by how ready each place looks for a shared satellite
access point, so that ground checks (visits, interviews, site surveys) go
to the most promising places first. This ranking is a shortlist for ground
checks. It is not a sales forecast.

Input: data/processed/guinea_demand_surface_by_prefecture.csv, built from
the Ookla speed test tiles for the third quarter of 2026 and the Meta and
CIESIN 2020 population grid. Guinea-Bissau data is never used here. The two
countries are different countries and their numbers are never mixed.

The four score components, each standardised to a 0 to 1 scale where 1 is
the strongest value among the 34 prefectures:

1. Market size. The population of the prefecture. More people means more
   possible customers within reach of one access point. Population spans
   about 108 thousand to about 1.98 million, so the logarithm of population
   is standardised instead of raw population. The logarithm keeps the one
   very large city, Conakry, from flattening every other prefecture to
   near zero. The order of prefectures inside this component is the same
   either way; only the spacing changes.

2. Existing connectivity presence. The share of the prefecture population
   living in tiles with measured speed test activity. A high share means
   people there already use connected devices and already run speed tests,
   so a new access service lands on habits that exist.

3. Unmet need. A push factor built from two parts, averaged:
   a. Low measured activity per person: tests per 1,000 people, reversed,
      so few tests per person scores high.
   b. Low average measured download speed, reversed, so slow speeds score
      high.
   The logic is that people who are poorly served today have a reason to
   switch. The honest warning: low activity can also mean low income and
   few devices, which point the other way. This component is ambiguous,
   which is why one weight variant removes it entirely and the stability
   of the ranking is reported with and without it. Six prefectures have
   no measured tests at all (Koubia, Koundara, Lelouma, Lola, Mali and
   Tougue). For them the speed part does not exist, so their unmet need
   score uses the activity part alone and is flagged in the output.

4. Current fixed activity. Fixed network tests per 1,000 people. Fixed
   tests are a sign that some households or businesses in the place
   already pay for a fixed connection, which is the closest measured
   cousin of paying for a shared satellite access point.

Able households: households are population divided by an average household
size of about 6 people. That household size is an estimate, flagged as
such in the scope document, not a measurement. The able share, the share
of households that could plausibly pay, is not measured for Guinea at
prefecture level, so three scenario assumptions are carried through:
2 percent, 4 percent and 7 percent of households. These are scenarios
pending the funnel model run for Guinea, never measurements. National
context from the scope document, section 7: electricity access is
53.8 percent (2024), account ownership is 36.0 percent of adults (Global
Findex 2024), mobile money account ownership is 25.8 percent, and
internet use is 33.3 percent (2024). Those national figures explain why
the able share scenarios are kept low; they are not used as prefecture
inputs because no prefecture level values exist.

Weight variants and stability: the score is a weighted average of the
components. Seven weight sets are run (equal weights, one heavy variant
per component, population plus presence only, and unmet need excluded).
For each variant the script reports the Spearman rank correlation against
the equal weight ranking and how many of the equal weight top 5 and top
10 places stay in that variant top 5 and top 10. Spearman rank
correlation is a number from minus 1 to 1 that says how similar two
rankings are: 1 means identical order, 0 means no relationship.

Machine learning: none is used. There is no Guinea adoption outcome to
validate against, because there has been no launch in Guinea. The one
candidate validation, the precommitted Guinea-Bissau out of sample test
in docs/PRECOMMITMENT.md, is underpowered: only 2 of the 39
Guinea-Bissau sectors meet the precommitted rule of at least 30 pooled
tests in both the pre window and the post window, against a line of 20
qualifying sectors set in advance. That count was recomputed from the
raw Ookla extracts for this build and matched. With no honest validation
available, a fitted model cannot be shown to beat this simple score, so
machine learning is dropped. The full reasoning is in
results/guinea/guinea_notes.md.

Outputs, in results/guinea/:
  guinea_ranking.csv: one row per prefecture with the components, the
    equal weight score and rank, the best and worst rank across all
    variants, and able households under the three scenarios.
  guinea_ranking_variants.csv: one row per prefecture per weight variant
    with the weights, the score and the rank, plus the stability of each
    variant against the equal weight ranking.

Run: .venv/bin/python src/models/guinea_ranking.py
"""
import os

import numpy as np
import pandas as pd
from scipy.stats import spearmanr

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
HOUSEHOLD_SIZE = 6.0  # estimate, flagged in the scope document, not a measurement
ABLE_SHARES = {"2pct": 0.02, "4pct": 0.04, "7pct": 0.07}  # scenario assumptions

COMPONENTS = ["market_size", "presence", "unmet_need", "fixed_activity"]

VARIANTS = {
    "equal_weights": {"market_size": 0.25, "presence": 0.25, "unmet_need": 0.25, "fixed_activity": 0.25},
    "population_heavy": {"market_size": 0.50, "presence": 1 / 6, "unmet_need": 1 / 6, "fixed_activity": 1 / 6},
    "presence_heavy": {"market_size": 1 / 6, "presence": 0.50, "unmet_need": 1 / 6, "fixed_activity": 1 / 6},
    "unmet_need_heavy": {"market_size": 1 / 6, "presence": 1 / 6, "unmet_need": 0.50, "fixed_activity": 1 / 6},
    "fixed_activity_heavy": {"market_size": 1 / 6, "presence": 1 / 6, "unmet_need": 1 / 6, "fixed_activity": 0.50},
    "population_and_presence_only": {"market_size": 0.50, "presence": 0.50, "unmet_need": 0.0, "fixed_activity": 0.0},
    "unmet_need_excluded": {"market_size": 1 / 3, "presence": 1 / 3, "unmet_need": 0.0, "fixed_activity": 1 / 3},
}


def minmax(series):
    """Standardise a series to a 0 to 1 scale using its own lowest and highest values."""
    lo, hi = series.min(), series.max()
    if hi == lo:
        return pd.Series(0.0, index=series.index)
    return (series - lo) / (hi - lo)


def main():
    src = pd.read_csv(os.path.join(ROOT, "data/processed/guinea_demand_surface_by_prefecture.csv"))
    assert len(src) == 34, f"expected 34 prefectures, found {len(src)}"
    df = src.copy()

    df["tests_fixed_per_1000_population"] = df.tests_fixed / df.population_grid_2020 * 1000.0

    # Component 1: market size, logarithm of population, standardised.
    df["component_market_size"] = minmax(np.log10(df.population_grid_2020))

    # Component 2: existing connectivity presence, standardised.
    df["component_presence"] = minmax(df.share_population_in_active_tiles)

    # Component 3: unmet need, the average of the activity part and the
    # speed part where speed exists. Both parts are reversed: low values
    # of the raw measure score high.
    activity_part = 1.0 - minmax(df.tests_per_1000_population)
    speed_part = 1.0 - minmax(df.avg_d_kbps_weighted)  # NaN where no tests exist
    df["component_unmet_need_activity_part"] = activity_part
    df["component_unmet_need_speed_part"] = speed_part
    df["speed_data_missing"] = df.avg_d_kbps_weighted.isna()
    df["component_unmet_need"] = pd.concat([activity_part, speed_part], axis=1).mean(axis=1, skipna=True)

    # Component 4: current fixed activity, standardised.
    df["component_fixed_activity"] = minmax(df.tests_fixed_per_1000_population)

    comp = df[["component_" + c for c in COMPONENTS]].copy()
    comp.columns = COMPONENTS

    # Score and rank every variant.
    long_rows = []
    rank_by_variant = {}
    for name, weights in VARIANTS.items():
        w = pd.Series(weights)
        assert abs(w.sum() - 1.0) < 1e-9, f"weights for {name} do not sum to 1"
        score = comp.mul(w, axis=1).sum(axis=1)
        rank = score.rank(ascending=False, method="min").astype(int)
        rank_by_variant[name] = rank
        for i in df.index:
            long_rows.append({
                "prefecture": df.at[i, "prefecture"],
                "variant": name,
                "weight_market_size": weights["market_size"],
                "weight_presence": weights["presence"],
                "weight_unmet_need": weights["unmet_need"],
                "weight_fixed_activity": weights["fixed_activity"],
                "score": round(float(score[i]), 6),
                "rank": int(rank[i]),
            })
    variants = pd.DataFrame(long_rows)

    # Stability of each variant against the equal weight ranking.
    eq_rank = rank_by_variant["equal_weights"]
    eq_top5 = set(df.loc[eq_rank <= 5, "prefecture"])
    eq_top10 = set(df.loc[eq_rank <= 10, "prefecture"])
    stability_rows = []
    for name, rank in rank_by_variant.items():
        rho, _ = spearmanr(eq_rank, rank)
        top5 = set(df.loc[rank <= 5, "prefecture"])
        top10 = set(df.loc[rank <= 10, "prefecture"])
        stability_rows.append({
            "variant": name,
            "spearman_rho_vs_equal_weights": round(float(rho), 4),
            "top5_overlap_with_equal_weights": len(eq_top5 & top5),
            "top10_overlap_with_equal_weights": len(eq_top10 & top10),
            "mean_absolute_rank_shift_vs_equal_weights": round(float((rank - eq_rank).abs().mean()), 2),
            "max_absolute_rank_shift_vs_equal_weights": int((rank - eq_rank).abs().max()),
        })
    stability = pd.DataFrame(stability_rows)
    variants = variants.merge(stability, on="variant", how="left")

    # Rank range across variants for the main table.
    rank_matrix = pd.DataFrame(rank_by_variant)
    df["rank_min_across_variants"] = rank_matrix.min(axis=1).astype(int)
    df["rank_max_across_variants"] = rank_matrix.max(axis=1).astype(int)
    df["rank_range_across_variants"] = df.rank_max_across_variants - df.rank_min_across_variants

    eq_score = comp.mul(pd.Series(VARIANTS["equal_weights"]), axis=1).sum(axis=1)
    df["score_equal_weights"] = eq_score.round(6)
    df["rank_equal_weights"] = eq_rank

    # Able households under the three scenario shares.
    df["households_estimate"] = (df.population_grid_2020 / HOUSEHOLD_SIZE).round(0)
    for label, share in ABLE_SHARES.items():
        df[f"able_households_{label}"] = (df.households_estimate * share).round(0).astype(int)

    out_cols = [
        "prefecture", "population_grid_2020", "households_estimate",
        "tests_total", "tests_per_1000_population", "tests_fixed_per_1000_population",
        "share_population_in_active_tiles", "avg_d_kbps_weighted", "speed_data_missing",
        "component_market_size", "component_presence",
        "component_unmet_need_activity_part", "component_unmet_need_speed_part",
        "component_unmet_need", "component_fixed_activity",
        "score_equal_weights", "rank_equal_weights",
        "rank_min_across_variants", "rank_max_across_variants", "rank_range_across_variants",
        "able_households_2pct", "able_households_4pct", "able_households_7pct",
    ]
    ranking = df[out_cols].sort_values("rank_equal_weights").reset_index(drop=True)
    for c in ["component_market_size", "component_presence", "component_unmet_need_activity_part",
              "component_unmet_need_speed_part", "component_unmet_need", "component_fixed_activity"]:
        ranking[c] = ranking[c].round(4)

    out_dir = os.path.join(ROOT, "results/guinea")
    os.makedirs(out_dir, exist_ok=True)
    ranking.to_csv(os.path.join(out_dir, "guinea_ranking.csv"), index=False)
    variants.sort_values(["variant", "rank"]).to_csv(
        os.path.join(out_dir, "guinea_ranking_variants.csv"), index=False)

    print("Top 10 under equal weights:")
    print(ranking.head(10)[["prefecture", "score_equal_weights", "rank_equal_weights",
                            "rank_min_across_variants", "rank_max_across_variants",
                            "able_households_4pct"]].to_string(index=False))
    print("\nStability against the equal weight ranking:")
    print(stability.to_string(index=False))
    print("\nPlaces that reach the top 5 in at least one variant:")
    top5_any = variants[variants["rank"] <= 5].groupby("prefecture")["variant"].apply(list)
    for pref, vs in top5_any.items():
        print(f"  {pref}: {len(vs)} of {len(VARIANTS)} variants ({', '.join(vs)})")
    print("\nPlaces that reach the top 10 in at least one variant:",
          int((variants[variants["rank"] <= 10].prefecture.nunique())))
    print("Total able households, 4 percent scenario:",
          f"{int(ranking.able_households_4pct.sum()):,}")
    print("Total able households, 2 percent scenario:",
          f"{int(ranking.able_households_2pct.sum()):,}")
    print("Total able households, 7 percent scenario:",
          f"{int(ranking.able_households_7pct.sum()):,}")


if __name__ == "__main__":
    main()
