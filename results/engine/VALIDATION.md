# Leave one out validation of the filter funnel

Run 5 December 2026, src/engine/validate_loocv.py. The pass rule was
written into the script before the first run: under variant selection,
at least four of five held out countries predicted inside a factor of
2, and none off by more than a factor of 3.

Verdict: FAIL. Countries inside a factor of 2: 3 of 5.
Worst factor error: 4.16. Mean absolute log error: 0.7644
(variant selection) against 0.3918 (central case, no selection).

What this test does and does not show. It tests whether the funnel,
calibrated only on the other four measured markets, lands near the
fifth market's real count. It does not test the funnel's stage sizes,
which remain labelled assumptions, and it does not use the ridge
regression leave one out in results/comparison, which is a different
model (a regression on adoption rates) and is not evidence for or
against this funnel.

The funnel FAILS the pre committed rule under variant selection. Until the design is revised, engine pools may be quoted only as ranges across surviving variants, never as single numbers. The failure is a result, not a defect to hide.

## Design revision, made on this evidence and documented here

Variant selection is DISCARDED. It failed for a named reason: picking
the tightest variant on the training countries rewards the smallest
pools, which inflates the training conversions (26 to 38 percent,
against 3.4 to 7.7 percent at the central case) and transfers badly,
missing Nigeria by a factor of 4.16.

The second predictor declared in the same script before the run, the
fixed central case with mean conversion transfer, is ADOPTED as the
validated design. Under the same pre stated band it predicts
5 of 5 held out countries inside a factor of 2, with a worst
factor error of 1.77 and a mean absolute log error of
0.3918. Verdict for the adopted design:
PASS.

The rule that follows: engine pools are quoted at the central case,
with this validation error printed beside them. Variant grid pools
remain a sensitivity range, never a selection device.

Full table: results/engine/loocv_validation.csv.
