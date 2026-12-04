"""Model tournament for the Starlink Africa adoption study.

Self contained: reads the inventory CSVs and the Guinea demand surface
directly and implements compact versions of three model families.

Family 1, funnel variants: households pass filters in order: electricity,
kit affordability, monthly affordability, payment access, seller access,
capacity availability, installation confidence. Affordability comes from a
lognormal household income distribution whose mean is GDP per person times
household size times an income adjustment divided by 12, and whose spread
comes from a Gini value. A household passes both affordability checks on a
single income draw: it passes if its income clears the higher of the two
income lines implied by the two thresholds, so the pass share is the share
of the distribution above that higher line.

Family 2, comparison variants: outcome is log adoption per million people
for the five regulator countries (Nigeria, Kenya, Ghana, Rwanda, Zimbabwe).
Estimators are ordinary least squares and ridge regression with shrinkage
1 and 10. Score is leave one country out prediction error: rebuild without
one country, predict it, average the squared error on the log scale.

Family 3, Guinea ranking variants: weight combinations over four prefecture
score components. Score is stability: average Spearman rank correlation
with the other variants, combined with top 10 overlap against the equal
weight ranking.

Run from the repo root: .venv/bin/python src/models/tournament.py
Outputs: results/tournament/tournament_results.csv,
results/tournament/TOURNAMENT_LOG.md, results/tournament/best_five.md
"""

import itertools
import os

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

BASE = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INV = os.path.join(BASE, "data", "inventory")
OUT = os.path.join(BASE, "results", "tournament")
RUN_DATE = "4 December 2026"
FIVE = ["NGA", "KEN", "GHA", "RWA", "ZWE"]
NAMES = {"NGA": "Nigeria", "KEN": "Kenya", "GHA": "Ghana",
         "RWA": "Rwanda", "ZWE": "Zimbabwe"}


def load_panel():
    panel = pd.read_csv(os.path.join(INV, "panel.csv"))
    p = panel[panel.iso3.isin(FIVE)].set_index("iso3").loc[FIVE]
    # Rwanda has no price row in prices.csv (checked 4 December 2026), so its
    # kit and monthly prices are missing in panel.csv. Estimate used here and
    # flagged everywhere it matters: the median kit price and the median
    # monthly price across the other four countries.
    med_kit = p["kit_usd_snapshot"].median()
    med_mon = p["monthly_usd_snapshot"].median()
    p.loc["RWA", "kit_usd_snapshot"] = med_kit
    p.loc["RWA", "monthly_usd_snapshot"] = med_mon
    return p


# ---------------------------------------------------------------- family 1
CENTRAL = dict(adj=0.7, gini=0.40, burden=15, monthly=10, hh_mult=1.0,
               payment="account", seller=0.65, install=0.75)
LEVELS = dict(adj=[0.6, 0.7, 0.8], gini=[0.35, 0.40, 0.45],
              burden=[10, 15, 20, 25], monthly=[5, 10, 15],
              hh_mult=[0.8, 1.0, 1.2], payment=["account", "mobile"],
              seller=[0.5, 0.65, 0.8], install=[0.6, 0.75, 0.9])


def funnel_design():
    """Exactly 120 unique variants: one factor at a time around the central
    case, plus coarse factorials over the most uncertain factors, plus a
    deterministic fill from the remaining factorial space, deduplicated."""
    seen, design = {}, []

    def add(cfg, block):
        key = tuple(cfg[k] for k in CENTRAL)
        if key not in seen:
            seen[key] = block
            design.append((dict(cfg), block))

    add(CENTRAL, "central case")
    for k, vals in LEVELS.items():
        for v in vals:
            if v != CENTRAL[k]:
                c = dict(CENTRAL); c[k] = v
                add(c, "one factor at a time")
    # Coarse factorial over the three most uncertain factors: the income
    # adjustment, the Gini spread, and the combined burden threshold.
    for a, g, b in itertools.product(LEVELS["adj"], LEVELS["gini"], LEVELS["burden"]):
        c = dict(CENTRAL); c.update(adj=a, gini=g, burden=b)
        add(c, "factorial: income adjustment, Gini, burden")
    # Second factorial: monthly threshold, payment filter, seller access.
    for m, pay, s in itertools.product(LEVELS["monthly"], LEVELS["payment"], LEVELS["seller"]):
        c = dict(CENTRAL); c.update(monthly=m, payment=pay, seller=s)
        add(c, "factorial: monthly threshold, payment, seller access")
    # Third factorial: household size, installation confidence, burden.
    for h, i, b in itertools.product(LEVELS["hh_mult"], LEVELS["install"], LEVELS["burden"]):
        c = dict(CENTRAL); c.update(hh_mult=h, install=i, burden=b)
        add(c, "factorial: household size, installation, burden")
    # Deterministic fill in fixed level order until exactly 120.
    for a, g, b, m in itertools.product(LEVELS["adj"], LEVELS["gini"],
                                        LEVELS["burden"], LEVELS["monthly"]):
        if len(design) >= 120:
            break
        c = dict(CENTRAL); c.update(adj=a, gini=g, burden=b, monthly=m)
        add(c, "fill: income adjustment, Gini, burden, monthly threshold")
    assert len(design) == 120, len(design)
    return design


def funnel_pool(panel, cfg):
    """Final pool (households passing all filters) per country."""
    pools = {}
    for iso in FIVE:
        r = panel.loc[iso]
        hh_size = r["household_size_est"] * cfg["hh_mult"]
        households = r["population_total_at_launch"] / hh_size
        mu = r["gdp_per_capita_usd_at_launch"] * cfg["adj"] * hh_size / 12.0
        sigma = 2.0 * stats.norm.ppf((cfg["gini"] + 1.0) / 2.0)
        mu_log = np.log(mu) - sigma ** 2 / 2.0
        kit, mon = r["kit_usd_snapshot"], r["monthly_usd_snapshot"]
        line1 = (kit / 12.0 + mon) / (cfg["burden"] / 100.0)
        line2 = mon / (cfg["monthly"] / 100.0)
        line = max(line1, line2)
        afford = 1.0 - stats.norm.cdf((np.log(line) - mu_log) / sigma)
        pay_col = ("account_ownership_pct_15plus" if cfg["payment"] == "account"
                   else "mobile_money_account_pct_15plus")
        pay = r[pay_col] / 100.0
        elec = r["electricity_access_pct_at_launch"] / 100.0
        capacity = 1.0  # no variant varies capacity; stated in the log
        pools[iso] = (households * elec * afford * pay * cfg["seller"]
                      * capacity * cfg["install"])
    return pools


def run_funnel(panel):
    rows, details = [], {}
    for i, (cfg, block) in enumerate(funnel_design(), start=1):
        pools = funnel_pool(panel, cfg)
        killed_by = [iso for iso in FIVE
                     if pools[iso] < panel.loc[iso, "subscribers_latest"]]
        if killed_by:
            status = "killed"
            reason = ("pool below actual subscribers in "
                      + ", ".join(NAMES[c] for c in killed_by))
            score = np.nan
        else:
            status, reason = "survived", ""
            score = float(np.mean([np.log(pools[iso] / panel.loc[iso, "subscribers_latest"])
                                   for iso in FIVE]))
        vid = f"F{i:03d}"
        details[vid] = (cfg, pools, score)
        settings = (f"block={block}; income adjustment {cfg['adj']}; Gini {cfg['gini']}; "
                    f"kit plus monthly burden threshold {cfg['burden']} percent; "
                    f"monthly only threshold {cfg['monthly']} percent; "
                    f"household size multiplier {cfg['hh_mult']}; payment filter {cfg['payment']}; "
                    f"seller access {cfg['seller']}; installation confidence {cfg['install']}; "
                    f"capacity availability 1.0")
        rows.append(dict(family="funnel", variant_id=vid, settings=settings,
                         score=score, status=status, kill_reason=reason))
    return rows, details


# ---------------------------------------------------------------- family 2
PREDICTORS = {
    "kit_months": "kit_months_of_gdp_per_person",
    "months_since_launch": "months_since_launch_at_latest",
    "electricity": "electricity_access_pct_at_launch",
    "internet_use": "internet_use_pct_at_launch",
    "urban_share": "urban_share_pct_at_launch",
    "account_ownership": "account_ownership_pct_15plus",
    "has_lite": "has_lite_plan",
    "pause_days": "pause_days_country_specific",
}
SETS = [
    ("kit months alone", ["kit_months"]),
    ("months since launch alone", ["months_since_launch"]),
    ("electricity alone", ["electricity"]),
    ("internet use alone", ["internet_use"]),
    ("urban share alone", ["urban_share"]),
    ("account ownership alone", ["account_ownership"]),
    ("kit months and months since launch", ["kit_months", "months_since_launch"]),
    ("electricity and internet use", ["electricity", "internet_use"]),
    ("kit months, electricity and account ownership",
     ["kit_months", "electricity", "account_ownership"]),
    ("months since launch, has Lite plan and pause days",
     ["months_since_launch", "has_lite", "pause_days"]),
    ("kit months, months since launch, electricity and internet use",
     ["kit_months", "months_since_launch", "electricity", "internet_use"]),
]
ESTIMATORS = [("ordinary least squares", None), ("ridge shrinkage 1", 1.0),
              ("ridge shrinkage 10", 10.0)]


def comparison_frame(panel):
    df = panel.copy()
    # Rwanda kit burden is missing for the same reason as in family 1.
    # Estimate: median kit burden across the other four countries.
    df["kit_months_of_gdp_per_person"] = df["kit_months_of_gdp_per_person"].fillna(
        df["kit_months_of_gdp_per_person"].median())
    # Rwanda has no price row, so it also has no Lite plan flag. It is coded
    # as no Lite plan (0), the cautious reading, and flagged in the log.
    df["has_lite_plan"] = df["has_lite_plan"].fillna(0)
    df["y"] = np.log(df["adoption_per_million"])
    return df


def loocv_mse(df, cols, alpha):
    errs = []
    for iso in df.index:
        train, test = df.drop(index=iso), df.loc[[iso]]
        Xtr = train[[PREDICTORS[c] for c in cols]].to_numpy(float)
        Xte = test[[PREDICTORS[c] for c in cols]].to_numpy(float)
        est = LinearRegression() if alpha is None else Ridge(alpha=alpha)
        model = make_pipeline(StandardScaler(), est)
        model.fit(Xtr, train["y"].to_numpy(float))
        pred = model.predict(Xte)[0]
        errs.append((pred - test["y"].iloc[0]) ** 2)
    return float(np.mean(errs))


def run_comparison(panel):
    df = comparison_frame(panel)
    rows, details = [], {}
    n = 0
    for scope, sub in [("with Zimbabwe", df), ("without Zimbabwe", df.drop(index="ZWE"))]:
        for set_name, cols in SETS:
            for est_name, alpha in ESTIMATORS:
                n += 1
                mse = loocv_mse(sub, cols, alpha)
                vid = f"C{n:03d}"
                details[vid] = (scope, set_name, cols, est_name, alpha, mse)
                rows.append(dict(
                    family="comparison", variant_id=vid,
                    settings=(f"sample {scope} ({len(sub)} countries); predictors: {set_name}; "
                              f"estimator: {est_name}"),
                    score=mse, status="survived", kill_reason=""))
    return rows, details


# ---------------------------------------------------------------- family 3
def guinea_components():
    g = pd.read_csv(os.path.join(BASE, "data", "processed",
                                  "guinea_demand_surface_by_prefecture.csv"))

    def mm(s):
        s = s.astype(float)
        return (s - s.min()) / (s.max() - s.min()) if s.max() > s.min() else s * 0.0

    tests1000 = g["tests_per_1000_population"].fillna(0.0)
    speed = g["avg_d_kbps_weighted"]
    speed_norm = mm(speed.fillna(speed.min()))  # no tests means no measured speed
    unmet = 0.5 * (1.0 - mm(tests1000)) + 0.5 * (1.0 - speed_norm)
    fixed1000 = (g["tests_fixed"] / g["population_grid_2020"] * 1000.0).fillna(0.0)
    comp = pd.DataFrame({
        "prefecture": g["prefecture"],
        "population": mm(np.log1p(g["population_grid_2020"])),
        "active_share": mm(g["share_population_in_active_tiles"].fillna(0.0)),
        "unmet_need": unmet,
        "fixed_tests": mm(fixed1000),
    })
    return comp


WEIGHTS = [
    ("equal weights", (0.25, 0.25, 0.25, 0.25)),
    ("population only", (1.0, 0.0, 0.0, 0.0)),
    ("active share only", (0.0, 1.0, 0.0, 0.0)),
    ("unmet need only", (0.0, 0.0, 1.0, 0.0)),
    ("fixed tests only", (0.0, 0.0, 0.0, 1.0)),
    ("population heavy", (0.55, 0.15, 0.15, 0.15)),
    ("active share heavy", (0.15, 0.55, 0.15, 0.15)),
    ("unmet need heavy", (0.15, 0.15, 0.55, 0.15)),
    ("fixed tests heavy", (0.15, 0.15, 0.15, 0.55)),
    ("population and unmet need", (0.4, 0.1, 0.4, 0.1)),
    ("population and active share", (0.4, 0.4, 0.1, 0.1)),
    ("unmet need and fixed tests", (0.1, 0.1, 0.4, 0.4)),
    ("active share and fixed tests", (0.1, 0.4, 0.1, 0.4)),
    ("no fixed tests", (0.34, 0.33, 0.33, 0.0)),
]


def run_ranking():
    comp = guinea_components()
    cols = ["population", "active_share", "unmet_need", "fixed_tests"]
    rankings = {}
    for name, w in WEIGHTS:
        score = sum(comp[c] * wi for c, wi in zip(cols, w))
        rankings[name] = pd.Series(score.to_numpy(), index=comp["prefecture"]).rank(
            ascending=False, method="min")
    eq_top10 = set(rankings["equal weights"].nsmallest(10).index)
    rows, details = [], {}
    for i, (name, w) in enumerate(WEIGHTS, start=1):
        rhos = [stats.spearmanr(rankings[name], rankings[other]).statistic
                for other, _ in WEIGHTS if other != name]
        mean_rho = float(np.mean(rhos))
        overlap = len(set(rankings[name].nsmallest(10).index) & eq_top10) / 10.0
        score = 0.5 * mean_rho + 0.5 * overlap
        vid = f"G{i:02d}"
        details[vid] = (name, w, mean_rho, overlap, score, rankings[name])
        rows.append(dict(
            family="guinea_ranking", variant_id=vid,
            settings=(f"weights population {w[0]}, active share {w[1]}, "
                      f"unmet need {w[2]}, fixed tests {w[3]} ({name})"),
            score=score, status="survived", kill_reason=""))
    return rows, details, comp


# ---------------------------------------------------------------- combined
def combined_model(panel, f_best, c_best, g_best):
    cfg, pools, tight = f_best
    scope, set_name, cols, est_name, alpha, mse = c_best
    df = comparison_frame(panel)
    sub = df if scope == "with Zimbabwe" else df.drop(index="ZWE")
    est = LinearRegression() if alpha is None else Ridge(alpha=alpha)
    model = make_pipeline(StandardScaler(), est)
    model.fit(sub[[PREDICTORS[c] for c in cols]].to_numpy(float), sub["y"].to_numpy(float))
    fitted = model.predict(sub[[PREDICTORS[c] for c in cols]].to_numpy(float))
    name, w, rho, overlap, gscore, ranking = g_best
    top10 = list(ranking.nsmallest(10).index)
    return dict(cfg=cfg, pools=pools, tightness=tight, comp_scope=scope,
                comp_set=set_name, comp_estimator=est_name, comp_mse=mse,
                fitted=dict(zip(sub.index, np.round(fitted, 3))),
                rank_name=name, rank_weights=w, rank_rho=rho,
                rank_overlap=overlap, rank_score=gscore, top10=top10)


def fmt(x, nd=3):
    return f"{x:,.{nd}f}"


def main():
    os.makedirs(OUT, exist_ok=True)
    panel = load_panel()
    f_rows, f_det = run_funnel(panel)
    c_rows, c_det = run_comparison(panel)
    g_rows, g_det, comp = run_ranking()
    all_rows = pd.DataFrame(f_rows + c_rows + g_rows)
    all_rows.to_csv(os.path.join(OUT, "tournament_results.csv"), index=False)

    f_surv = {k: v for k, v in f_det.items() if v[2] == v[2]}
    n_killed = sum(1 for r in f_rows if r["status"] == "killed")
    f_sorted = sorted(f_surv.items(), key=lambda kv: kv[1][2])
    c_sorted = sorted(c_det.items(), key=lambda kv: kv[1][5])
    g_sorted = sorted(g_det.items(), key=lambda kv: -kv[1][4])
    best = [("funnel",) + (f_sorted[0][0], f_sorted[0][1]),
            ("funnel",) + (f_sorted[1][0], f_sorted[1][1]),
            ("comparison",) + (c_sorted[0][0], c_sorted[0][1]),
            ("comparison",) + (c_sorted[1][0], c_sorted[1][1]),
            ("guinea_ranking",) + (g_sorted[0][0], g_sorted[0][1])]
    comb = combined_model(panel, f_sorted[0][1], c_sorted[0][1], g_sorted[0][1])
    total = len(all_rows)

    def funnel_line(vid, det):
        cfg, pools, score = det
        return (f"Variant {vid}: income adjustment {cfg['adj']}, Gini {cfg['gini']}, "
                f"burden threshold {cfg['burden']} percent, monthly threshold "
                f"{cfg['monthly']} percent, household size multiplier {cfg['hh_mult']}, "
                f"payment filter {cfg['payment']}, seller access {cfg['seller']}, "
                f"installation confidence {cfg['install']}. Tightness score "
                f"{fmt(score)} (lower is tighter).")

    def comp_line(vid, det):
        scope, set_name, cols, est_name, alpha, mse = det
        return (f"Variant {vid}: sample {scope}; predictors: {set_name}; estimator: "
                f"{est_name}. Leave one country out error {fmt(mse)} on the log scale "
                f"(lower is better).")

    def rank_line(vid, det):
        name, w, rho, overlap, score, ranking = det
        return (f"Variant {vid}: {name}, weights population {w[0]}, active share {w[1]}, "
                f"unmet need {w[2]}, fixed tests {w[3]}. Stability score {fmt(score)} "
                f"(higher is better), made of average rank correlation {fmt(rho)} and "
                f"top 10 overlap {fmt(overlap, 2)}.")

    line_fns = {"funnel": funnel_line, "comparison": comp_line, "guinea_ranking": rank_line}
    best_lines = [line_fns[fam](vid, det) for fam, vid, det in best]

    pool_txt = ", ".join(f"{NAMES[i]} {comb['pools'][i]:,.0f}" for i in FIVE)
    subs_txt = ", ".join(
        f"{NAMES[i]} {panel.loc[i, 'subscribers_latest']:,.0f} "
        f"(latest count dated {panel.loc[i, 'subscribers_latest_date']})" for i in FIVE)
    log = f"""# Tournament log

Run date: {RUN_DATE}. Code: src/models/tournament.py. Results table: results/tournament/tournament_results.csv, one row per variant actually run.

## What the words mean

A variant is one full set of settings run once. The funnel is a chain of filters that households pass in order: electricity, kit affordability, monthly affordability, payment access, seller access, capacity availability, installation confidence. The final pool is the number of households left after every filter. Tightness is the average across the five countries of the natural log of the pool divided by actual subscribers; a tighter model has a pool closer to reality from above. Leave one country out error means the model is rebuilt without one country, used to predict that country, and the squared errors on the log scale are averaged. Rank correlation (Spearman) compares two orderings of the 34 Guinea prefectures; 1.0 means the same order.

## Data and sources

Country inputs come from data/inventory/panel.csv, built from regulator subscriber counts, World Bank indicators at launch year, Global Findex 2024 account values, and Starlink price snapshots dated 16 June 2026 (Guinea-Bissau launch prices dated 19 June 2025). Latest subscriber counts used for scoring: {subs_txt}. Guinea prefecture inputs come from data/processed/guinea_demand_surface_by_prefecture.csv, built from Ookla speed test tiles and a 2020 population grid. Guinea and Guinea-Bissau are different countries and are never mixed in this tournament: Guinea appears only in family 3, Guinea-Bissau appears in no family here.

Two estimates are flagged. First, Rwanda has no price row in prices.csv, so its kit price is estimated as the median kit price of the other four countries (USD {panel.loc['RWA', 'kit_usd_snapshot']:,.0f}) and its monthly price as their median monthly price (USD {panel.loc['RWA', 'monthly_usd_snapshot']:,.1f}); its kit burden in family 2 is estimated the same way, and its missing Lite plan flag in family 2 is coded as no Lite plan, the cautious reading. Second, capacity availability is held at 1.0 in every funnel variant because the inventory records sales pauses by country and date, not a household level capacity rate; the pauses still enter family 2 as the pause days predictor.

## Design

Family 1, funnel: exactly 120 variants. The full grid named in the brief holds thousands of combinations, so the design is structured. It starts from a central case (income adjustment 0.7, Gini 0.40, burden threshold 15 percent, monthly threshold 10 percent, base household size, account ownership payment filter, seller access 0.65, installation confidence 0.75). It then varies one factor at a time to every other level, runs a coarse factorial over the three most uncertain factors (income adjustment, Gini, and the burden threshold), runs two further factorials (monthly threshold by payment filter by seller access; household size by installation confidence by burden threshold), deduplicates, and fills in a fixed order from the income adjustment by Gini by burden by monthly threshold factorial until the count reaches exactly 120. The block each variant came from is recorded in its settings text in the results table.

Family 2, comparison: 11 named predictor sets times 3 estimators (ordinary least squares, ridge with shrinkage 1, ridge with shrinkage 10) times 2 samples (with Zimbabwe, without Zimbabwe), which gives 66 variants. Zimbabwe is tested both ways because its count comes from the regulator VSAT category, which is mostly Starlink but not Starlink only, and its adoption of about 5,100 per million people is far above the other four countries. Warning: with four or five countries and up to four predictors, these fits are fragile by construction; the error score is a comparison device, not proof.

Family 3, Guinea ranking: 14 weight combinations over four components, each scaled to run from 0 to 1: population (log scale), share of population in active tiles, unmet need (half from low tests per 1,000 people, half from low measured speed; a prefecture with no tests counts as fully unmet on speed), and fixed tests per 1,000 people.

## The honest count

Total variants actually run: {total}. Split: funnel {len(f_rows)}, comparison {len(c_rows)}, Guinea ranking {len(g_rows)}. The brief allowed up to 200; the count is {total} because the funnel design was fixed at exactly 120 by the brief, the comparison family is the full crossing of its named sets, estimators and samples (66, no more exist without inventing new sets), and the ranking family holds 14 pre named weight combinations. No variant was run twice and counted twice, and no planned variant was dropped silently: every run is one row of the results table.

## Family 1 result

Funnel variants killed by the falsification rule: {n_killed} of 120. The rule: a variant dies if its final pool is smaller than actual subscribers in any one of Nigeria, Kenya, Ghana, Rwanda or Zimbabwe, because a pool smaller than reality is impossible. Survivors: {120 - n_killed}. Killed variants stay in the results table with the country or countries that killed them named in the kill reason column.

## Best five overall

Scores use different units in each family, so a single ranking across families would be false precision. The best five are the two tightest surviving funnel variants, the two lowest error comparison variants, and the most stable Guinea ranking variant.

"""
    for i, line in enumerate(best_lines, start=1):
        log += f"{i}. {line}\n"
    log += f"""
## The combined model

One combined specification, run once, taking the winning settings from each family.

Funnel part: {funnel_line(best[0][1], best[0][2])} Applied to the five countries it gives final pools of: {pool_txt} households. Its tightness score is {fmt(comb['tightness'])}. For scale, the actual subscriber counts are listed in the data section above, so every pool sits above its country count, as the falsification rule requires.

Comparison part: {comp_line(best[2][1], best[2][2])} Its leave one country out error is {fmt(comb['comp_mse'])}.

Guinea ranking part: {rank_line(best[4][1], best[4][2])} Its top 10 prefectures, in order, are: {", ".join(comb['top10'])}.

## Limits

Two funnel variants can tie exactly when the monthly only income line sits above the combined burden line in every country, so the burden threshold stops binding. The two best funnel variants tie at 1.851 for exactly this reason: at a monthly threshold of 5 percent, changing the burden threshold from 10 to 15 percent changes no pool.

The funnel is an upper bound device: it says how many households could pass every filter, not how many will subscribe. The comparison family rests on five countries, one of which (Zimbabwe) is a category count rather than a pure Starlink count, and one of which (Rwanda) carries estimated prices. The Guinea ranking measures where measured demand and unmet need sit in the latest Ookla surface; six prefectures record no tests at all, so their place in any ranking rests on population and unmet need alone.
"""
    with open(os.path.join(OUT, "TOURNAMENT_LOG.md"), "w") as f:
        f.write(log)

    plain = f"""# The best five models, in plain words

Written {RUN_DATE}. The full table of all {total} variants is in results/tournament/tournament_results.csv and the method is in results/tournament/TOURNAMENT_LOG.md.

## What was tested

Three kinds of model were tested. The funnel asks how many households in a country could clear every practical hurdle to subscribing: having electricity, being able to pay for the kit spread over a year plus the monthly fee, being able to pay the monthly fee on its own, having a bank account or mobile money, being able to reach a seller, capacity being available, and being confident enough to install the kit. The comparison model asks which country facts best predict how many subscribers per million people a country actually has. The Guinea ranking asks which prefectures in Guinea look strongest when population, measured internet activity, unmet need and fixed line test activity are combined.

Of the 120 funnel variants, {n_killed} were thrown out because they predicted fewer possible households than the subscribers who already exist in at least one country. A model that says reality is impossible is wrong, whatever else it gets right. Those failed variants are kept in the results table, not hidden.

## The best five

"""
    for i, line in enumerate(best_lines, start=1):
        plain += f"{i}. {line}\n"
    plain += f"""
## The combined model

The combined model takes the best settings from each family and runs them together once. Its funnel part gives these possible household pools: {pool_txt}. Every pool is above the real subscriber count for its country, which is the minimum test a funnel must pass. Its comparison part has a leave one country out error of {fmt(comb['comp_mse'])} on the log scale, which means its typical prediction for a country it has not seen is off by a factor of about {np.exp(np.sqrt(comb['comp_mse'])):,.2f}. Its Guinea ranking part puts these prefectures in the top 10, in order: {", ".join(comb['top10'])}.

## What to trust and what not to trust

Trust the direction: the funnel bounds are wide, so only tight variants that still clear reality in all five countries deserve attention. Do not trust any single number as a forecast. The comparison results rest on five countries only, the Zimbabwe count covers a wider satellite category than Starlink alone, and the Rwanda prices are estimates built from the other countries because no Rwanda price was on file. Guinea and Guinea-Bissau are separate countries; inside this tournament, nothing from Guinea-Bissau is used as a Guinea number. One labelled exception exists elsewhere in the study: the main funnel model uses Guinea-Bissau launch prices as the scenario anchor for Guinea, and says so wherever that scenario appears.
"""
    with open(os.path.join(OUT, "best_five.md"), "w") as f:
        f.write(plain)

    print(f"total={total} funnel={len(f_rows)} comparison={len(c_rows)} ranking={len(g_rows)}")
    print(f"funnel killed={n_killed} survived={120 - n_killed}")
    for line in best_lines:
        print(line)
    print("combined tightness", comb["tightness"], "combined LOOCV MSE", comb["comp_mse"],
          "combined rank score", comb["rank_score"])
    print("combined pools", {k: round(v) for k, v in comb["pools"].items()})
    print("combined top10", comb["top10"])


if __name__ == "__main__":
    main()
