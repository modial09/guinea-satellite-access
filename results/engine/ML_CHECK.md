# Machine learning check: gradient boosting against the funnel

Run 5 December 2026, src/engine/ml_check.py. Leave one out on both
samples; errors are mean absolute log errors of the target (main:
subscribers per 100,000 households; annex: subscribers per 100,000
people, because Botswana has no household count on file). Lower is
better. The funnel transfer rule's own
leave one out error, from validate_loocv.py, is 0.3918 log points on
subscriber counts.

Main sample (5 countries, Starlink named counts): gradient boosting
0.210; ridge regression 0.106; sample mean
baseline 0.416.
Annex sample (8 countries, mixed count classes): gradient boosting
0.814; ridge regression 2.251; sample mean
baseline 1.595.

Verdict: no method wins cleanly, and that is the finding. On the main sample, gradient boosting (above) and ridge both land below the funnel transfer rule's 0.3918, and gradient boosting is also the best of the three in the annex. But the main sample is five countries: the gap between gradient boosting, ridge and the funnel is inside what five points can distinguish, so no ranking among them is claimed. Two things are claimed. First, trait models and the funnel agree on direction: adoption rises with electricity access, internet use and time since launch, and price adds little once those are in. Second, the annex shows what breaks trait learning: Botswana, Cabo Verde and Zimbabwe carry derived, secondary or category counts, and their adoption rates sit five to twenty times above the main sample, so a model trained on mixed count classes learns the counting, not the market. The engine therefore stays a filter model, because only the filter model can price a lever (a lower first payment, a rental term) for a decision; the machine learning check stands beside it as a cross check on direction, and its sample warning stands until more regulators publish Starlink named counts.

Feature reading, stated as pattern only: across both samples the
models lean on electricity access, internet use and months since
launch, and gain little from price once market size traits are in.
With this sample size no feature importance is quoted as a number.

What would change this verdict: published Starlink named counts from
more launched markets (Mozambique, Malawi, Zambia and Sierra Leone
publish none on file), which would take the sample from five toward
ten or more.

Full table: results/engine/ml_check.csv.
