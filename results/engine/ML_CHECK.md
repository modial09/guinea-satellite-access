# Machine learning check: gradient boosting under the audit design

Run 5 December 2026, src/engine/ml_check.py. Design set in advance by
the sample audit summarised below. Leave one country out; errors are
log points of subscribers per million people (lower is better). The
funnel backtest's mean absolute log error on the same five measured
countries is 0.411; Botswana is not in the funnel test because
the funnel test covers the five measured markets only.

Core six (named counts, Botswana secondary): gradient boosting
1.193; ridge 1.522; naive per month comparator
1.421.
Primary four (Nigeria, Kenya, Ghana, Rwanda): gradient boosting
0.328; ridge 0.816; naive 0.697.

Botswana's held out gradient boosting error is -2.768 log
points. Its adoption per million is about 10,000 against 207 to 648
for the other five, so on six rows the model is largely a model of
whether Botswana is in the training fold. That is a fact about the
sample, not a finding about adoption, and it is why every held out
error is printed in the table rather than only the averages.

Verdict: on the primary four, gradient boosting's average error
(0.328) sits below the funnel backtest's 0.411, and
on the core six it sits far above it (1.193), with the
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
