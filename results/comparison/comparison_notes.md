# Comparison notes, country adoption and readiness

Built 2026-12-04 by src/models/comparison.py from data/inventory/panel.csv.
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
| kit price in months of GDP per person | 4 | -0.80 |
| months since launch | 5 | -0.80 |
| internet use pct | 5 | 0.80 |
| has Lite plan (1 yes, 0 no) | 4 | 0.77 |
| urban share pct | 5 | 0.30 |
| country specific pause days | 5 | -0.29 |
| electricity access pct | 5 | 0.20 |
| account ownership pct age 15 plus | 5 | -0.10 |

Without Zimbabwe (4 countries):

| Predictor | Countries with data | Rank correlation |
|---|---|---|
| has Lite plan (1 yes, 0 no) | 3 | 0.87 |
| months since launch | 4 | -0.80 |
| internet use pct | 4 | 0.80 |
| electricity access pct | 4 | 0.80 |
| account ownership pct age 15 plus | 4 | 0.80 |
| kit price in months of GDP per person | 3 | -0.50 |
| urban share pct | 4 | 0.40 |
| country specific pause days | 4 | 0.00 |

Strongest single predictors with Zimbabwe, by absolute rank
correlation: kit price in months of GDP per person at -0.80 on 4 countries; months since launch at -0.80 on 5 countries; internet use pct at 0.80 on 5 countries. Three predictors tie at the top, so
there is no single best predictor with Zimbabwe in the sample; any
report that named one would be inventing a ranking.
Strongest single predictor without Zimbabwe: has Lite plan (1 yes, 0 no) at 0.87 on 3 countries. That
leader rests on only 3 countries, because Rwanda has no Lite plan
value in the panel, and three other predictors (electricity access,
internet use and account ownership) sit just behind it at 0.80 on
4 countries. Treat the lead as fragile, not as a discovery.
Second view, log adoption per 100,000 households: strongest with
Zimbabwe is kit price in months of GDP per person at -1.00 on 4 countries; strongest without Zimbabwe is
kit price in months of GDP per person at -1.00 on 3 countries; internet use pct at 1.00 on 4 countries.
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
internet use, ordinary least squares): 2.90 with Zimbabwe
and 0.95 without Zimbabwe. For months since launch
alone, with Zimbabwe: 1.03. The full table for every
predictor set, estimator and outcome is in comparison_loocv.csv and
summarised here:

| Outcome | Sample | Predictor set | Estimator and penalty | Countries | Mean absolute error, log points |
|---|---|---|---|---|---|
| log_adoption_per_100k_households | with_zimbabwe | access_pair | ols  | 5 | 2.74 |
| log_adoption_per_100k_households | with_zimbabwe | access_pair | ridge 1.0 | 5 | 1.85 |
| log_adoption_per_100k_households | with_zimbabwe | access_pair | ridge 10.0 | 5 | 1.23 |
| log_adoption_per_100k_households | with_zimbabwe | context_four | ols  | 5 | 6.28 |
| log_adoption_per_100k_households | with_zimbabwe | context_four | ridge 1.0 | 5 | 2.82 |
| log_adoption_per_100k_households | with_zimbabwe | context_four | ridge 10.0 | 5 | 1.31 |
| log_adoption_per_100k_households | with_zimbabwe | offer_pair | ols  | 4 | 1.23 |
| log_adoption_per_100k_households | with_zimbabwe | offer_pair | ridge 1.0 | 4 | 1.16 |
| log_adoption_per_100k_households | with_zimbabwe | offer_pair | ridge 10.0 | 4 | 1.13 |
| log_adoption_per_100k_households | with_zimbabwe | price_and_time | ols  | 4 | 3.51 |
| log_adoption_per_100k_households | with_zimbabwe | price_and_time | ridge 1.0 | 4 | 1.02 |
| log_adoption_per_100k_households | with_zimbabwe | price_and_time | ridge 10.0 | 4 | 1.06 |
| log_adoption_per_100k_households | with_zimbabwe | price_only | ols  | 4 | 1.07 |
| log_adoption_per_100k_households | with_zimbabwe | price_only | ridge 1.0 | 4 | 0.96 |
| log_adoption_per_100k_households | with_zimbabwe | price_only | ridge 10.0 | 4 | 1.06 |
| log_adoption_per_100k_households | with_zimbabwe | time_only | ols  | 5 | 1.09 |
| log_adoption_per_100k_households | with_zimbabwe | time_only | ridge 1.0 | 5 | 1.03 |
| log_adoption_per_100k_households | with_zimbabwe | time_only | ridge 10.0 | 5 | 0.93 |
| log_adoption_per_100k_households | without_zimbabwe | access_pair | ols  | 4 | 1.06 |
| log_adoption_per_100k_households | without_zimbabwe | access_pair | ridge 1.0 | 4 | 0.60 |
| log_adoption_per_100k_households | without_zimbabwe | access_pair | ridge 10.0 | 4 | 0.21 |
| log_adoption_per_100k_households | without_zimbabwe | context_four | ols  | 4 | 0.43 |
| log_adoption_per_100k_households | without_zimbabwe | context_four | ridge 1.0 | 4 | 0.36 |
| log_adoption_per_100k_households | without_zimbabwe | context_four | ridge 10.0 | 4 | 0.19 |
| log_adoption_per_100k_households | without_zimbabwe | offer_pair | ols  | 3 | 0.21 |
| log_adoption_per_100k_households | without_zimbabwe | offer_pair | ridge 1.0 | 3 | 0.19 |
| log_adoption_per_100k_households | without_zimbabwe | offer_pair | ridge 10.0 | 3 | 0.18 |
| log_adoption_per_100k_households | without_zimbabwe | price_and_time | ols  | 3 | 0.16 |
| log_adoption_per_100k_households | without_zimbabwe | price_and_time | ridge 1.0 | 3 | 0.16 |
| log_adoption_per_100k_households | without_zimbabwe | price_and_time | ridge 10.0 | 3 | 0.15 |
| log_adoption_per_100k_households | without_zimbabwe | price_only | ols  | 3 | 0.07 |
| log_adoption_per_100k_households | without_zimbabwe | price_only | ridge 1.0 | 3 | 0.03 |
| log_adoption_per_100k_households | without_zimbabwe | price_only | ridge 10.0 | 3 | 0.14 |
| log_adoption_per_100k_households | without_zimbabwe | time_only | ols  | 4 | 0.25 |
| log_adoption_per_100k_households | without_zimbabwe | time_only | ridge 1.0 | 4 | 0.27 |
| log_adoption_per_100k_households | without_zimbabwe | time_only | ridge 10.0 | 4 | 0.29 |
| log_adoption_per_million | with_zimbabwe | access_pair | ols  | 5 | 2.90 |
| log_adoption_per_million | with_zimbabwe | access_pair | ridge 1.0 | 5 | 1.98 |
| log_adoption_per_million | with_zimbabwe | access_pair | ridge 10.0 | 5 | 1.28 |
| log_adoption_per_million | with_zimbabwe | context_four | ols  | 5 | 6.65 |
| log_adoption_per_million | with_zimbabwe | context_four | ridge 1.0 | 5 | 2.99 |
| log_adoption_per_million | with_zimbabwe | context_four | ridge 10.0 | 5 | 1.36 |
| log_adoption_per_million | with_zimbabwe | offer_pair | ols  | 4 | 1.22 |
| log_adoption_per_million | with_zimbabwe | offer_pair | ridge 1.0 | 4 | 1.20 |
| log_adoption_per_million | with_zimbabwe | offer_pair | ridge 10.0 | 4 | 1.17 |
| log_adoption_per_million | with_zimbabwe | price_and_time | ols  | 4 | 3.73 |
| log_adoption_per_million | with_zimbabwe | price_and_time | ridge 1.0 | 4 | 1.17 |
| log_adoption_per_million | with_zimbabwe | price_and_time | ridge 10.0 | 4 | 1.10 |
| log_adoption_per_million | with_zimbabwe | price_only | ols  | 4 | 1.22 |
| log_adoption_per_million | with_zimbabwe | price_only | ridge 1.0 | 4 | 1.10 |
| log_adoption_per_million | with_zimbabwe | price_only | ridge 10.0 | 4 | 1.09 |
| log_adoption_per_million | with_zimbabwe | time_only | ols  | 5 | 1.03 |
| log_adoption_per_million | with_zimbabwe | time_only | ridge 1.0 | 5 | 0.97 |
| log_adoption_per_million | with_zimbabwe | time_only | ridge 10.0 | 5 | 0.96 |
| log_adoption_per_million | without_zimbabwe | access_pair | ols  | 4 | 0.95 |
| log_adoption_per_million | without_zimbabwe | access_pair | ridge 1.0 | 4 | 0.52 |
| log_adoption_per_million | without_zimbabwe | access_pair | ridge 10.0 | 4 | 0.23 |
| log_adoption_per_million | without_zimbabwe | context_four | ols  | 4 | 0.31 |
| log_adoption_per_million | without_zimbabwe | context_four | ridge 1.0 | 4 | 0.25 |
| log_adoption_per_million | without_zimbabwe | context_four | ridge 10.0 | 4 | 0.20 |
| log_adoption_per_million | without_zimbabwe | offer_pair | ols  | 3 | 0.17 |
| log_adoption_per_million | without_zimbabwe | offer_pair | ridge 1.0 | 3 | 0.20 |
| log_adoption_per_million | without_zimbabwe | offer_pair | ridge 10.0 | 3 | 0.24 |
| log_adoption_per_million | without_zimbabwe | price_and_time | ols  | 3 | 0.23 |
| log_adoption_per_million | without_zimbabwe | price_and_time | ridge 1.0 | 3 | 0.22 |
| log_adoption_per_million | without_zimbabwe | price_and_time | ridge 10.0 | 3 | 0.21 |
| log_adoption_per_million | without_zimbabwe | price_only | ols  | 3 | 0.48 |
| log_adoption_per_million | without_zimbabwe | price_only | ridge 1.0 | 3 | 0.38 |
| log_adoption_per_million | without_zimbabwe | price_only | ridge 10.0 | 3 | 0.26 |
| log_adoption_per_million | without_zimbabwe | time_only | ols  | 4 | 0.40 |
| log_adoption_per_million | without_zimbabwe | time_only | ridge 1.0 | 4 | 0.31 |
| log_adoption_per_million | without_zimbabwe | time_only | ridge 10.0 | 4 | 0.25 |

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
