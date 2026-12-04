# Readiness score test

Built 2026-12-04 by src/models/comparison.py. Test design from scope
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
| Cabo Verde (CPV) | 2024-12-31 | 1.74 | 2.05 | 4 of 5 |
| Ghana (GHA) | 2024-08-31 | 0.95 | 1.04 | 5 of 5 |
| Senegal (SEN) | 2026-02-04 | 0.61 | 0.65 | 5 of 5 |
| Nigeria (NGA) | 2023-01-31 | 0.17 | 0.19 | 5 of 5 |
| Kenya (KEN) | 2023-07-31 | 0.12 | 0.16 | 5 of 5 |
| Zimbabwe (ZWE) | 2024-09-30 | -0.22 | -0.24 | 5 of 5 |
| Zambia (ZMB) | 2023-10-31 | -0.35 | -0.38 | 5 of 5 |
| Guinea-Bissau (GNB) | 2025-06-19 | -0.52 | -0.55 | 4 of 5 |
| Rwanda (RWA) | 2023-02-28 | -0.64 | -0.69 | 5 of 5 |
| Sierra Leone (SLE) | 2024-06-30 | -0.84 | -0.92 | 5 of 5 |
| Mozambique (MOZ) | 2023-06-30 | -0.89 | -0.95 | 5 of 5 |
| Malawi (MWI) | 2023-07-31 | -1.38 | -1.61 | 5 of 5 |

Not launched countries:

| Country | Launch date | Score | Leave one out score | Inputs used |
|---|---|---|---|---|
| South Africa (ZAF) | no launch | 1.53 | 1.82 | 5 of 5 |
| Namibia (NAM) | no launch | 0.64 | 0.69 | 5 of 5 |
| Guinea (GIN) | no launch | -0.66 | -0.73 | 5 of 5 |

Average score, launched countries: -0.11.
Average score, not launched countries: 0.50.

## Results

Separation: AUC 0.33 on full sample scores and
0.33 on leave one out scores. This test failed
against the 0.70 pass mark.

Timing: rank correlation 0.42 on full sample
scores and 0.42 on leave one out scores,
against a pass mark of minus 0.30 or stronger. This test failed.

## Verdict

The readiness score FAILED its test.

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
