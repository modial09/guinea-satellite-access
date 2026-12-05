# Leave one out validation of the filter funnel: formal test

Run 5 December 2026, src/engine/validate_loocv.py, under the design
in docs/FUNNEL_LOOCV_DESIGN.md. One number is learned per fold: the
geometric mean of the other four countries' central case conversions.
Each count is predicted at its own latest date (Ghana 31 December
2025, Benin 30 September 2026, the others 30 June 2026).

Verdict: PASS, condition by condition:
- floor all five: met
- at least 4 of 5 inside factor 2: met
- mean abs log error at most 0.693: met
- no fold beyond factor 3: met

Mean absolute log error 0.411; mean log error (bias) +0.000
(inside the 0.35 reporting duty, no tilt statement required).
Worst fold: Kenya,
ratio 1.69.

Diagnostic, no verdict attached: variant selection from the 108
variant grid, recomputed on training countries only, has a mean
absolute log error of 0.729 against the main test's
0.411. It is worse than the frozen central case, so threshold selection is not adopted; an earlier manager run of the same diagnostic with an arithmetic mean conversion missed Nigeria by a factor of 4.16, and that result stands in the git history of this file.

What a pass means, and no more: on these five countries, at their own
count dates, one shared take up rate applied to the central funnel
pool predicted held out counts inside the stated band. It does not
validate the funnel's stage sizes, any single labelled assumption, or
Guinea, whose capacity, seller and installation stages are unmeasured
rather than measured. Applied to Guinea, the method is a tested
method on an untested market, and its Guinea output is quoted as a
range, never a point.

Full table: results/engine/loocv_validation.csv.
