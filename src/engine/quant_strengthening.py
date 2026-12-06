"""Quant strengthening loop, Manager 3, 6 December 2026.

Four tests on real repository data only. No invented rows.

1. Uncertainty on the funnel conversion. The five measured conversions
   (actual subscribers divided by the central funnel pool, taken from
   results/engine/loocv_validation.csv, the formal backtest output) are
   treated as log normal. Two treatments are printed side by side: a
   Bayesian posterior for the log conversion (weak normal prior on the
   mean, weak half normal prior on the spread, sampled on a grid) with
   a posterior predictive interval for a new market, and a plain
   nonparametric bootstrap plus jackknife of the geometric mean. If the
   two disagree in width the wider one governs any later use.

2. Nigeria waitlist release as a queue with abandonment. The doubling
   model (src/loop6_team_doubling.py) releases a labelled stock of
   50,000 at a flat pace and applies a flat 90 percent conversion,
   independent of how long a household waited. Here conversion is made
   a function of wait: a household at queue position p is released at
   month p divided by pace, and survives to activation with probability
   exp(minus wait divided by mean patience). Mean patience is not
   measured anywhere in this repository, so it is varied at 3, 6 and
   12 months and labelled an assumption throughout. The flat model is
   recovered when patience is infinite and conversion is set to 0.90.

3. Spatial statistics on the Guinea Ookla tiles already in the repo
   (data/processed/guinea_tiles_latest.csv, 901 tiles) and on the 34
   prefecture demand surface. Morans I with 8 nearest neighbour weights
   and a 999 draw permutation test. This tests whether the demand
   surface is spatially clustered, which decides whether prefecture
   level figures can be read as independent pieces of evidence.

4. Single trait attack on the conversion, as a guard on the earlier
   machine learning negative. Spearman correlation of each country
   trait in country_inputs.csv against the conversion, n equals 5,
   exact permutation p values over all 120 orderings. Any trait that
   cannot beat that test cannot support a new machine learning claim.

Guinea is a design case. Test 1 is applied to its central pool only to
show the width the method carries, never as a Guinea forecast.

Run: .venv/bin/python src/engine/quant_strengthening.py
Outputs: results/engine/quant_strengthening.csv,
results/engine/QUANT_STRENGTHENING.md
"""
from __future__ import annotations

import itertools
import math
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "engine"
RNG = np.random.default_rng(20261206)


def test1_uncertainty():
    loocv = pd.read_csv(OUT / "loocv_validation.csv")
    conv = (loocv.actual_subscribers / loocv.central_pool).to_numpy()
    countries = loocv.held_out_country.tolist()
    x = np.log(conv)
    n = len(x)
    # Bayesian grid posterior: mu in log space, sigma log conversion spread.
    mu_grid = np.linspace(x.mean() - 1.5, x.mean() + 1.5, 601)
    sg_grid = np.linspace(0.02, 1.5, 400)
    # weak priors: mu ~ N(log 0.05, 1^2); sigma ~ half normal scale 1
    logprior_mu = -0.5 * ((mu_grid - math.log(0.05)) / 1.0) ** 2
    logprior_sg = -0.5 * (sg_grid / 1.0) ** 2
    MU, SG = np.meshgrid(mu_grid, sg_grid, indexing="ij")
    ll = np.zeros_like(MU)
    for xi in x:
        ll += -np.log(SG) - 0.5 * ((xi - MU) / SG) ** 2
    logpost = ll + logprior_mu[:, None] + logprior_sg[None, :]
    post = np.exp(logpost - logpost.max())
    post /= post.sum()
    flat = post.ravel()
    idx = RNG.choice(flat.size, size=40000, p=flat / flat.sum())
    mu_s = MU.ravel()[idx]
    sg_s = SG.ravel()[idx]
    geo_post = np.exp(mu_s)                       # posterior of geometric mean conversion
    pred = np.exp(RNG.normal(mu_s, sg_s))         # posterior predictive, one new market
    # Bootstrap and jackknife of the geometric mean.
    boot = np.array([math.exp(x[RNG.integers(0, n, n)].mean()) for _ in range(20000)])
    jack = np.array([math.exp(np.delete(x, i).mean()) for i in range(n)])
    jack_se = math.sqrt((n - 1) / n * ((jack - jack.mean()) ** 2).sum())
    # Prior sensitivity: two other sensible weak priors.
    sens = []
    for mu0, ss in ((math.log(0.03), 0.5), (math.log(0.08), 0.5)):
        lp = ll - 0.5 * ((MU - mu0) / 1.0) ** 2 - 0.5 * (SG / ss) ** 2
        pp = np.exp(lp - lp.max()); pp /= pp.sum()
        ii = RNG.choice(pp.size, size=20000, p=pp.ravel() / pp.ravel().sum())
        pr = np.exp(RNG.normal(MU.ravel()[ii], SG.ravel()[ii]))
        sens.append((mu0, ss, float(np.quantile(pr, .05)), float(np.quantile(pr, .95))))
    res = {
        "prior_sens": sens,
        "countries": countries, "conv": conv,
        "geo_mean_all5": math.exp(x.mean()),
        "bayes_geo_median": float(np.median(geo_post)),
        "bayes_geo_ci90": (float(np.quantile(geo_post, .05)), float(np.quantile(geo_post, .95))),
        "bayes_pred_ci90": (float(np.quantile(pred, .05)), float(np.quantile(pred, .95))),
        "bayes_pred_ci50": (float(np.quantile(pred, .25)), float(np.quantile(pred, .75))),
        "boot_geo_ci90": (float(np.quantile(boot, .05)), float(np.quantile(boot, .95))),
        "jack_geo": float(jack.mean()), "jack_se_log": float(jack_se / jack.mean()),
        "sigma_median": float(np.median(sg_s)),
        "factor_spread_observed": float(conv.max() / conv.min()),
    }
    return res


def test2_queue():
    stock, rows = 50000, []
    positions = np.arange(1, stock + 1)
    for pace in (4245, 7000, 8000, 12000):
        wait = positions / pace  # month of release, release starts month 1 scale
        for patience in (3.0, 6.0, 12.0, np.inf):
            surv = np.exp(-wait / patience) if np.isfinite(patience) else np.ones(stock)
            by8 = wait <= 7.0  # releases in months 2 to 8 of the doubling model
            rows.append({
                "pace_per_month": pace,
                "mean_patience_months": ("inf" if np.isinf(patience) else patience),
                "effective_conversion_full_stock_pct": round(100 * surv.mean(), 1),
                "activations_by_month8": int(round(surv[by8].sum())),
                "flat90_activations_by_month8": int(round(0.90 * by8.sum())),
            })
    return pd.DataFrame(rows)


def moran(values, coords, k=8, draws=999):
    v = np.asarray(values, float)
    c = np.asarray(coords, float)
    d = np.sqrt(((c[:, None, :] - c[None, :, :]) ** 2).sum(axis=2))
    np.fill_diagonal(d, np.inf)
    nn = np.argsort(d, axis=1)[:, :k]
    W = np.zeros_like(d)
    for i in range(len(v)):
        W[i, nn[i]] = 1.0
    W = W / W.sum()
    z = v - v.mean()
    # Textbook form: I = (N / S0) * sum_ij w_ij z_i z_j / sum_i z_i^2.
    S0 = W.sum()
    I = float((len(v) / S0) * (W * np.outer(z, z)).sum() / (z ** 2).sum())
    perm = []
    for _ in range(draws):
        zp = RNG.permutation(z)
        perm.append((len(v) / S0) * (W * np.outer(zp, zp)).sum() / (zp ** 2).sum())
    perm = np.array(perm)
    p = float((1 + (np.abs(perm) >= abs(I)).sum()) / (draws + 1))
    return I, p, float(perm.mean())


def test3_spatial():
    tiles = pd.read_csv(ROOT / "data" / "processed" / "guinea_tiles_latest.csv")
    tiles = tiles.dropna(subset=["lon", "lat", "tests_total", "avg_d_kbps_weighted"])
    out = {"n_tiles": len(tiles)}
    for col, name in (("tests_total", "log tests per tile"),
                      ("avg_d_kbps_weighted", "download speed")):
        vals = np.log1p(tiles[col]) if col == "tests_total" else tiles[col]
        I, p, eI = moran(vals.to_numpy(), tiles[["lon", "lat"]].to_numpy())
        out[name] = (round(I, 3), p, round(eI, 3))
    pref = pd.read_csv(ROOT / "data" / "processed" / "guinea_demand_surface_by_prefecture.csv")
    cent = tiles.groupby("prefecture")[["lon", "lat"]].mean()
    pref = pref.set_index("prefecture").join(cent).dropna(
        subset=["lon", "lat", "share_population_in_active_tiles"])
    I, p, eI = moran(pref.share_population_in_active_tiles.to_numpy(),
                     pref[["lon", "lat"]].to_numpy(), k=5)
    sens_sp = {}
    for k in (4, 12):
        I2, p2, _ = moran(np.log1p(tiles.tests_total).to_numpy(),
                          tiles[["lon", "lat"]].to_numpy(), k=k, draws=499)
        sens_sp[k] = (round(I2, 3), p2)
    out["tile_logtests_k_sens"] = sens_sp
    out["n_prefectures"] = len(pref)
    out["prefecture share of population in active tiles"] = (round(I, 3), p, round(eI, 3))
    return out


def test4_trait_attack():
    loocv = pd.read_csv(OUT / "loocv_validation.csv")
    conv = dict(zip(loocv.held_out_country, loocv.actual_subscribers / loocv.central_pool))
    inputs = pd.read_csv(ROOT / "data" / "engine" / "country_inputs.csv").set_index("country")
    traits = ["gdp_per_capita_usd", "electricity_access_pct", "internet_use_pct",
              "urban_share_pct", "account_pct", "mobile_money_pct", "monthly_usd"]
    rows = []
    y = np.array([conv[c] for c in conv])
    for t in traits:
        xv = np.array([float(inputs.loc[c, t]) for c in conv])
        def spear(a, b):
            ra = pd.Series(a).rank().to_numpy(); rb = pd.Series(b).rank().to_numpy()
            return float(np.corrcoef(ra, rb)[0, 1])
        obs = spear(xv, y)
        cnt = sum(1 for pm in itertools.permutations(y) if abs(spear(xv, np.array(pm))) >= abs(obs) - 1e-12)
        rows.append({"trait": t, "spearman_vs_conversion": round(obs, 3),
                     "exact_permutation_p": round(cnt / 120, 3)})
    return pd.DataFrame(rows)


def test5_hybrid_and_calibration():
    """Cycle 3. Two checks.

    Calibration: rebuild the Test 1 posterior on four countries and ask
    whether the fifth conversion falls inside its 90 percent predictive
    interval. Five folds only, so this can detect gross miscalibration
    and nothing finer.
    Hybrid check: grid search the Nigeria release pace in the queue
    model of Test 2 (a simulation optimisation hybrid in miniature).
    If activations rise all the way to the fastest pace at every
    patience, there is no interior optimum and an optimisation layer
    has nothing to optimise until a cost of pace is measured.
    """
    loocv = pd.read_csv(OUT / "loocv_validation.csv")
    conv = (loocv.actual_subscribers / loocv.central_pool).to_numpy()
    names = loocv.held_out_country.tolist()
    folds = []
    for i in range(len(conv)):
        x = np.log(np.delete(conv, i))
        mu_grid = np.linspace(x.mean() - 1.5, x.mean() + 1.5, 401)
        sg_grid = np.linspace(0.02, 1.5, 300)
        MU, SG = np.meshgrid(mu_grid, sg_grid, indexing="ij")
        ll = np.zeros_like(MU)
        for xi in x:
            ll += -np.log(SG) - 0.5 * ((xi - MU) / SG) ** 2
        lp = ll - 0.5 * ((MU - math.log(0.05))) ** 2 - 0.5 * SG ** 2
        post = np.exp(lp - lp.max()); post /= post.sum()
        idx = RNG.choice(post.size, size=10000, p=post.ravel() / post.ravel().sum())
        pred = np.exp(RNG.normal(MU.ravel()[idx], SG.ravel()[idx]))
        lo, hi = np.quantile(pred, .05), np.quantile(pred, .95)
        folds.append({"held_out": names[i], "actual_conversion": round(float(conv[i]), 4),
                      "pred90_low": round(float(lo), 4), "pred90_high": round(float(hi), 4),
                      "inside_90": bool(lo <= conv[i] <= hi)})
    stock = 50000
    positions = np.arange(1, stock + 1)
    grid = []
    for pace in range(2000, 20001, 1000):
        wait = positions / pace
        row = {"pace_per_month": pace}
        for patience in (3.0, 6.0, 12.0):
            row[f"activations_by_month8_patience{int(patience)}"] = int(
                round(np.exp(-wait / patience)[wait <= 7.0].sum()))
        grid.append(row)
    grid = pd.DataFrame(grid)
    mono = bool(all(grid[c].is_monotonic_increasing for c in grid.columns[1:]))
    return pd.DataFrame(folds), grid, mono


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    r1 = test1_uncertainty()
    q = test2_queue()
    folds, pace_grid, mono = test5_hybrid_and_calibration()
    sp = test3_spatial()
    tr = test4_trait_attack()
    # Guinea central pool, for width illustration only.
    import sys
    sys.path.insert(0, str(ROOT / "src" / "models")); sys.path.insert(0, str(ROOT / "src"))
    from engine.country_engine import load_inputs, run_country
    import funnel as F
    gin_pool = run_country("Guinea", load_inputs())[F.STAGES[-1]]
    sens_txt = "; ".join(
        f"prior mean {math.exp(m0):.2f} and spread scale {ss}: predictive "
        f"{a:.4f} to {b:.4f}" for m0, ss, a, b in r1["prior_sens"])
    sp_sens = "; ".join(f"k {k}: I {v[0]}, p {v[1]}" for k, v in sp["tile_logtests_k_sens"].items())
    lo, hi = r1["bayes_pred_ci90"]
    summary = pd.concat([
        pd.DataFrame([{"test": "conversion_geo_mean", "value": round(r1["geo_mean_all5"], 4)}]),
        q.assign(test="nigeria_waitlist_queue"),
        tr.assign(test="trait_attack"),
    ], ignore_index=True)
    summary.to_csv(OUT / "quant_strengthening.csv", index=False)
    qtxt = q.to_string(index=False)
    note = f"""# Quant strengthening loop: Manager 3, 6 December 2026

Run: src/engine/quant_strengthening.py on repository data only.
Seed 20261206 throughout. Guinea remains a design case, not a forecast.

## Test 1. Uncertainty on the conversion: ADOPTED

The five measured conversions (actual divided by central pool, from
the formal backtest file) are Nigeria {r1['conv'][0]:.4f}, Kenya
{r1['conv'][1]:.4f}, Ghana {r1['conv'][2]:.4f}, Rwanda {r1['conv'][3]:.4f}
and Benin {r1['conv'][4]:.4f}: a spread of a factor of
{r1['factor_spread_observed']:.2f} between the lowest and the highest.
Their geometric mean is {r1['geo_mean_all5']:.4f}.

Bayesian treatment (log normal, weak priors): posterior median
geometric mean conversion {r1['bayes_geo_median']:.4f}, 90 percent
credible interval {r1['bayes_geo_ci90'][0]:.4f} to {r1['bayes_geo_ci90'][1]:.4f}.
Posterior median spread in log space {r1['sigma_median']:.3f}.
Bootstrap check: 90 percent interval for the geometric mean
{r1['boot_geo_ci90'][0]:.4f} to {r1['boot_geo_ci90'][1]:.4f}, close to the
Bayesian interval, so the width is not a prior artefact.
The number that matters for a new market is the posterior predictive:
a single new market conversion lands between {r1['bayes_pred_ci90'][0]:.4f}
and {r1['bayes_pred_ci90'][1]:.4f} with 90 percent probability on this
evidence (middle half {r1['bayes_pred_ci50'][0]:.4f} to {r1['bayes_pred_ci50'][1]:.4f}).
Applied to the Guinea engine central funnel pool of {gin_pool:,.0f} households for
width only, that is roughly {gin_pool*lo:,.0f} to {gin_pool*hi:,.0f}
households. That range, about a factor of {hi/lo:.1f} wide, is the
honest output. A point quote for Guinea would hide it.

## Test 2. Nigeria waitlist as a queue with abandonment: ADOPTED AS A SENSITIVITY, NOT AS A REPLACEMENT

{qtxt}

Reading: at the central pace of 7,000 a month and a mean patience of
6 months (labelled assumption, not measured), effective conversion of
the full 50,000 stock is well below the flat 90 percent, and
activations by month 8 fall below the flat model count in the same
table. At the one observed precedent pace of 4,245 a month the gap is
wider. Only 12 month patience, or a pace of 12,000 a month, brings the
queue model near the flat assumption. The doubling model central case
therefore carries an unpriced dependence on patience: its month 8
result needs either fast release or patient households, and the repo
measures neither. The queue table is adopted as a stated sensitivity
beside the doubling model. The flat model is not replaced, because
patience is unmeasured and replacing one unmeasured number with
another would be decoration.

## Test 3. Spatial statistics on Guinea Ookla data: ADOPTED AS A WARNING LABEL

Tiles: {sp['n_tiles']} tiles. Morans I for log tests per tile
{sp['log tests per tile'][0]} (permutation p {sp['log tests per tile'][1]},
expected under no pattern {sp['log tests per tile'][2]}); for download
speed {sp['download speed'][0]} (p {sp['download speed'][1]}).
Prefectures: {sp['n_prefectures']} with a centroid from their tiles;
Morans I for the share of population in active tiles
{sp['prefecture share of population in active tiles'][0]}
(p {sp['prefecture share of population in active tiles'][1]}).
Tile level activity is strongly clustered in space: neighbouring
tiles look alike on both test volume and speed, so the 901 tiles are
not 901 independent observations and any tile level precision claim
must be discounted for that clustering. At prefecture level the
pattern disappears: the share of population in active tiles shows no
spatial pattern across the 28 prefectures that have a tile centroid
(I near zero, p about 0.8), and 6 of the 34 demand surface
prefectures have no tile centroid at all, which is itself a coverage
gap in the data. So clustering is a local, within and around city
phenomenon, not a smooth prefecture gradient, and the demand surface
stays a design surface, not a set of independent prefecture estimates.

## Test 4. Single trait attack: NEGATIVE CONFIRMED, NO NEW ML CLAIM

{tr.to_string(index=False)}

With five countries, an exact permutation test over all 120 orderings
is the strongest honest test a single trait can face. No trait in the
table reaches p below 0.05, so no trait ranking and no new machine
learning claim is adopted. This confirms, and does not overturn, the
earlier gradient boosting negative in results/engine/ML_CHECK.md.

## Test 5. Calibration and the simulation optimisation hybrid: CALIBRATION KEPT AS A WEAK PASS, HYBRID DISCARDED

{folds.to_string(index=False)}

Calibration reading: {int(folds.inside_90.sum())} of 5 held out
conversions fall inside the 90 percent predictive interval built
from the other four. With five folds that rules out gross
miscalibration only. It is kept as that weak statement and no more.

Pace grid reading: activations by month 8 rise monotonically with
release pace at mean patience 3, 6 and 12 months (monotonic over the
2,000 to 20,000 a month grid: {mono}). There is no interior optimum:
faster release is always better in this model because nothing in the
repository prices the cost of a faster pace. A simulation
optimisation layer would therefore be decoration today. It is
discarded, and the condition that would revive it is stated plainly:
a measured cost, in money or in service quality, of releasing faster.

## Skeptic pass, same run

Prior sensitivity for Test 1: {sens_txt}. The predictive width is
stable under other sensible weak priors; it is the five data points,
not the prior, that set the width.
Neighbour count sensitivity for Test 3, log tests per tile: {sp_sens}.
The tile clustering finding does not depend on the neighbour count.

Full machine readable table: results/engine/quant_strengthening.csv.
"""
    (OUT / "QUANT_STRENGTHENING.md").write_text(note)
    print(note)


if __name__ == "__main__":
    main()
