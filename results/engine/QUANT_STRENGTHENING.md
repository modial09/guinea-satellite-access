# Quant strengthening loop: Manager 3, 6 December 2026

Run: src/engine/quant_strengthening.py on repository data only.
Seed 20261206 throughout. Guinea remains a design case, not a forecast.

## Test 1. Uncertainty on the conversion: ADOPTED

The five measured conversions (actual divided by central pool, from
the formal backtest file) are Nigeria 0.0350, Kenya
0.0344, Ghana 0.0749, Rwanda 0.0770
and Benin 0.0565: a spread of a factor of
2.24 between the lowest and the highest.
Their geometric mean is 0.0523.

Bayesian treatment (log normal, weak priors): posterior median
geometric mean conversion 0.0523, 90 percent
credible interval 0.0356 to 0.0765.
Posterior median spread in log space 0.473.
Bootstrap check: 90 percent interval for the geometric mean
0.0405 to 0.0676, close to the
Bayesian interval, so the width is not a prior artefact.
The number that matters for a new market is the posterior predictive:
a single new market conversion lands between 0.0196
and 0.1400 with 90 percent probability on this
evidence (middle half 0.0370 to 0.0737).
Applied to the Guinea engine central funnel pool of 85,253 households for
width only, that is roughly 1,667 to 11,939
households. That range, about a factor of 7.2 wide, is the
honest output. A point quote for Guinea would hide it.

## Test 2. Nigeria waitlist as a queue with abandonment: ADOPTED AS A SENSITIVITY, NOT AS A REPLACEMENT

 pace_per_month mean_patience_months  effective_conversion_full_stock_pct  activations_by_month8  flat90_activations_by_month8
           4245                  3.0                                 25.0                  11500                         26744
           4245                  6.0                                 43.8                  17538                         26744
           4245                 12.0                                 63.7                  22513                         26744
           4245                  inf                                100.0                  29715                         26744
           7000                  3.0                                 38.1                  18963                         44100
           7000                  6.0                                 58.5                  28921                         44100
           7000                 12.0                                 75.4                  37125                         44100
           7000                  inf                                100.0                  49000                         44100
           8000                  3.0                                 42.0                  21011                         45000
           8000                  6.0                                 62.1                  31062                         45000
           8000                 12.0                                 77.9                  38973                         45000
           8000                  inf                                100.0                  50000                         45000
          12000                  3.0                                 54.0                  27023                         45000
          12000                  6.0                                 72.1                  36046                         45000
          12000                 12.0                                 84.5                  42243                         45000
          12000                  inf                                100.0                  50000                         45000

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

Tiles: 901 tiles. Morans I for log tests per tile
0.222 (permutation p 0.001,
expected under no pattern -0.001); for download
speed 0.087 (p 0.001).
Prefectures: 28 with a centroid from their tiles;
Morans I for the share of population in active tiles
-0.018
(p 0.831).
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

                 trait  spearman_vs_conversion  exact_permutation_p
    gdp_per_capita_usd                    -0.3                0.683
electricity_access_pct                     0.1                0.950
      internet_use_pct                    -0.1                0.950
       urban_share_pct                    -0.3                0.683
           account_pct                    -0.7                0.233
      mobile_money_pct                    -0.6                0.350
           monthly_usd                     0.0                1.000

With five countries, an exact permutation test over all 120 orderings
is the strongest honest test a single trait can face. No trait in the
table reaches p below 0.05, so no trait ranking and no new machine
learning claim is adopted. This confirms, and does not overturn, the
earlier gradient boosting negative in results/engine/ML_CHECK.md.

## Test 5. Calibration and the simulation optimisation hybrid: CALIBRATION KEPT AS A WEAK PASS, HYBRID DISCARDED

held_out  actual_conversion  pred90_low  pred90_high  inside_90
 Nigeria             0.0350      0.0206       0.1605       True
   Kenya             0.0344      0.0211       0.1575       True
   Ghana             0.0749      0.0168       0.1382       True
  Rwanda             0.0770      0.0166       0.1326       True
   Benin             0.0565      0.0153       0.1604       True

Calibration reading: 5 of 5 held out
conversions fall inside the 90 percent predictive interval built
from the other four. With five folds that rules out gross
miscalibration only. It is kept as that weak statement and no more.

Pace grid reading: activations by month 8 rise monotonically with
release pace at mean patience 3, 6 and 12 months (monotonic over the
2,000 to 20,000 a month grid: True). There is no interior optimum:
faster release is always better in this model because nothing in the
repository prices the cost of a faster pace. A simulation
optimisation layer would therefore be decoration today. It is
discarded, and the condition that would revive it is stated plainly:
a measured cost, in money or in service quality, of releasing faster.

## Skeptic pass, same run

Prior sensitivity for Test 1: prior mean 0.03 and spread scale 0.5: predictive 0.0215 to 0.1196; prior mean 0.08 and spread scale 0.5: predictive 0.0227 to 0.1232. The predictive width is
stable under other sensible weak priors; it is the five data points,
not the prior, that set the width.
Neighbour count sensitivity for Test 3, log tests per tile: k 4: I 0.246, p 0.002; k 12: I 0.197, p 0.002.
The tile clustering finding does not depend on the neighbour count.

Full machine readable table: results/engine/quant_strengthening.csv.
