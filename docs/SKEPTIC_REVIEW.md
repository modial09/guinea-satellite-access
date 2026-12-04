# Skeptic review, Team A

Written 2026-12-04 by the skeptic. Job: attack only. Every number below was recomputed from the CSV files in this repository with the repo Python (.venv/bin/python), or quoted from a named file. Terms are defined where they are first used. A log point is a difference on the natural log scale: an error of 0.7 log points means the prediction is off by about a factor of 2, because the adoption outcome is modelled in logs.

One file the brief named does not exist: data/inventory/SOURCES_TABLE.md is not in the repository. The closest files are data/raw/SOURCES.md and data/inventory/EXTRA_SOURCES.md, and both were read instead. Nothing below rests on the missing file.

## Attack 1. The metric conflict: 0.086 against 0.95 and 2.90

Verdict: sustained, on the labelling. Both sets of numbers are arithmetically correct. They do not measure the same thing, and the tournament presents its number in words that make it look about four to eleven times better than the comparable comparison number.

What each number measures, exactly:

1. The tournament number, 0.086, is a mean squared error. Mean squared error means: take each leave one country out prediction error on the log scale, square it, then average the squares. Its unit is squared log points, not log points. The tournament code proves this: src/models/tournament.py, function loocv_mse, appends (pred minus actual) squared and returns the mean, and the file header says the score is to "average the squared error on the log scale". TOURNAMENT_LOG.md also defines it that way in its "What the words mean" section. But best_five.md and the best five list in TOURNAMENT_LOG.md then call it "Leave one country out error 0.086 on the log scale", with no word "squared" attached, which invites a reader to compare it directly with a mean absolute error.
2. The comparison numbers, 0.95 and 2.90, are mean absolute errors. Mean absolute error means: take the absolute value of each log scale error, then average. Unit: log points. Source: comparison_loocv.csv, summarised in comparison_notes.md. The 0.95 is the access pair (electricity access plus internet use) fitted by ordinary least squares (OLS, the standard straight line fit with no shrinkage), sample without Zimbabwe, 4 countries. The 2.90 is the same predictor set and the same estimator, sample with Zimbabwe, 5 countries.

Recomputation from comparison_loocv.csv, outcome log adoption per million, sample without Zimbabwe, access pair:

| Estimator | Errors by held out country (log points) | Mean absolute error | Mean squared error | Root mean squared error |
|---|---|---|---|---|
| OLS | Nigeria 0.673, Rwanda minus 0.409, Kenya 0.689, Ghana minus 2.021 | 0.948 (reported as 0.95) | 1.295 | 1.138 |
| Ridge, shrinkage 10 (tournament variant C057) | Nigeria 0.049, Rwanda minus 0.539, Kenya 0.174, Ghana 0.144 | 0.227 (reported as 0.23) | 0.086 | 0.293 |

With Zimbabwe, access pair, OLS: errors minus 1.822, minus 1.133, 2.045, minus 6.879, 2.628; mean absolute error 2.901 (reported as 2.90), mean squared error 12.60. So the comparison file is internally correct.

The tournament variant C041 (electricity alone, ridge shrinkage 1, without Zimbabwe) is not in comparison_loocv.csv at all, because comparison.py never ran a single predictor electricity set. Recomputed by replicating the tournament code: errors minus 0.306, minus 0.073, minus 0.150, 0.473; mean absolute error 0.251, mean squared error 0.086, root mean squared error 0.294. Its 0.086 is the same kind of number as C057: a mean squared error.

So three separate differences are stacked inside the apparent conflict: a different metric (squared against absolute), a different estimator (ridge with heavy shrinkage against OLS), and a different sample (without Zimbabwe against with Zimbabwe). No one of the three numbers is wrong. The tournament presentation is wrong, because it strips the word "squared" at exactly the places a reader will lift the number from (best_five.md, the best five list, and the combined model paragraph).

One more defect in best_five.md: "a leave one country out error of 0.086 on the log scale, which means its typical prediction for a country it has not seen is off by a factor of about 1.34". The factor 1.34 is exp(0.293), that is, the exponential of the root mean squared error. It is not exp(0.086), which is 1.09. And a root mean squared error based factor is not a "typical" error in any case: the typical (mean absolute) error for C057 is 0.227 log points, a factor of about 1.25. The sentence reaches a roughly defensible factor by an indefensible route, and a reader who trusts the printed 0.086 cannot reproduce it.

Corrected wording RESULTS.md may use, and the only wording it may use for this result: "For the access pair (electricity access and internet use) fitted by ridge regression with shrinkage 10, on the four countries without Zimbabwe, the leave one country out mean squared error was 0.086 squared log points (root mean squared error 0.29 log points; mean absolute error 0.23 log points). The same predictor set fitted by ordinary least squares gave a mean absolute error of 0.95 log points without Zimbabwe and 2.90 log points with Zimbabwe. These figures describe four to five countries and are not a forecast accuracy for Guinea."

## Attack 2. The funnel sensitivity headline: "more sellers" first in every country

Verdict: sustained. The ranking is not informative as a ranking of fixes. It is an arithmetic identity produced by the chosen range endpoints, and the funnel builder's own disclosure understates how mechanical it is.

The funnel is multiplicative: each filter multiplies the surviving households by a rate. A fix that raises one filter from rate a to rate b multiplies the final pool by b divided by a, whatever the country. Recomputed from sensitivity.csv, the proportional lift of each fix:

1. More sellers raises seller access from the central 0.6 to the top of its labelled range, 0.8. Lift: 0.8 divided by 0.6 equals 1.3333, in every country, exactly. The recomputed ratios in sensitivity.csv are 1.3333 for Nigeria, Kenya, Ghana, Rwanda and Zimbabwe alike.
2. Assisted installation raises installation confidence from 0.7 to 0.9. Lift: 1.2857 in every country, exactly.
3. Full capacity lifts by 1.1765 to 1.30 depending on the country's central capacity rate.
4. Payment and instalments lifts vary by country because they interact with sourced rates and the income distribution. They range from 1.00 (instalments in Ghana) to about 1.30.

Because extra subscribers are computed as extra households times a country conversion rate that is constant within a country, the ranking of fixes inside a country is exactly the ranking of these lifts. "More sellers" wins everywhere because 1.3333 is the largest lift on the menu, and it is the largest because the seller range (0.4 to 0.8, central 0.6) was drawn widest relative to its central value. No data about sellers enters at any point: the funnel notes state there is no public source for seller access. The one apparent exception proves the rule: in the Guinea scenario, ranked by extra households, local mobile money payment beats more sellers, because Guinea's payment lift (account ownership 36.0 percent plus 15 points, a lift of about 1.42) happens to exceed 1.3333. The ranking tracks the size of the assumed jump, country by country, fix by fix. That is the whole content of the ranking.

Honest wording RESULTS.md must use if the sensitivity table is mentioned at all: "The sensitivity table is arithmetic on assumed jumps, not evidence about which fix matters most. Each fix was moved to the top of an assumed range, so the fix with the largest assumed jump (seller access, from 0.6 to 0.8, a one third lift to the pool) mechanically produces the largest gain in every country. The table shows how much the pool would grow if a stated change happened; it cannot rank real world fixes, because the seller and installation ranges are judgement calls with no public source." My recommendation is stronger: cut the ranking as a headline entirely and keep only the per fix arithmetic, labelled as above.

## Attack 3. Zimbabwe in the headline country set

Verdict: sustained. Zimbabwe should be removed from the headline country set and kept in an annex, clearly labelled as a category count. Its number is not a Starlink subscriber count: the panel and every notes file state it is the POTRAZ VSAT category, mostly Starlink but not Starlink only. VSAT means very small aperture terminal, the regulator's wider satellite terminal category.

The damage from keeping it in the headline set, in numbers:

1. Adoption: about 5,100 per million people, against 275 to 650 for the other four countries, a factor of about 8 to 19. One mislabelled count outweighs four correctly labelled ones in every average, ranking and fit it touches.
2. Comparison: for the access pair with OLS, the mean absolute leave one out error is 2.90 log points with Zimbabwe and 0.95 without it. The single predictor leader changes or ties when Zimbabwe is removed (comparison_notes.md says so itself). Headline claims that silently include Zimbabwe are claims about a counting category, not about Starlink adoption.
3. Funnel: Zimbabwe's conversion rate (actual subscribers divided by the central final pool) is 49.7 percent, against 3.4 percent to 12.2 percent for the other four. Either the pool is badly too small for Zimbabwe or the count is inflated by the wider category, and the study cannot separate the two. The funnel notes say this and then keep Zimbabwe in the headline table anyway.
4. Diffusion: the Zimbabwe verdict is "no measurable shortfall, and the test is weak", and part of the fitted growth may not be Starlink at all. Zimbabwe contributes no usable diffusion finding.

The cost of removing it: the comparison sample falls from 5 countries to 4, and to 3 for any set using kit price (Rwanda has no price). The funnel floor test loses its hardest case. Those are real costs, and they are smaller than the cost of keeping it: a headline set in which the largest adoption figure, the largest funnel conversion and the largest model errors are all driven by a count the study itself says is not the thing being studied. Compromise that is not acceptable: reporting "with and without Zimbabwe" in the body while letting a single headline number (a mean, a ranking, a best model) rest on the with Zimbabwe sample.

## Attack 4. The funnel low case falls below actual subscribers in Rwanda and Zimbabwe

Verdict: partly sustained. The failure is real, disclosed, and narrower than it first looks.

The numbers (funnel_ranges.csv): low case final pool 1,337 in Rwanda against 4,002 actual subscribers, and 16,245 in Zimbabwe against 86,488. The low case is not a confidence interval. It is a corner: every labelled assumption set at its harsh end at once (income adjustment 0.6, Gini 0.45, kit threshold 10 percent, monthly threshold 5 percent, and the low ends of the seller, capacity and installation ranges). A corner where all pessimistic choices coincide is expected to be extreme.

What it does invalidate:

1. The low case as a plausible lower bound for Rwanda and Zimbabwe. A bound that reality already exceeds is not a bound. RESULTS.md may not present the low to high range as the range of plausible pools for those two countries.
2. Any claim that the funnel's assumption set is jointly conservative in a harmless way. In Rwanda and Zimbabwe the joint harsh case is falsified, which means at least one harsh assumption is wrong for those countries, most plausibly the affordability stack, as the funnel notes say.

What it does not invalidate:

1. The central case. The floor test was defined on the central case, and the central case passes in all five observed countries (pools about 2 times to 29 times the actual counts). The central pools, and the conversion rates computed from them, stand or fall on their own assumptions, not on the corner case.
2. The sensitivity arithmetic, which is computed from the central case only.
3. The low case in Nigeria, Kenya and Ghana, where it stays above actual subscribers (245,225 against 98,642; 72,719 against 27,616; 36,769 against 22,706).

Credit where due: the funnel notes publish the failure, name the likely cause, and state the low case was kept unchanged rather than tuned to pass. That is the correct behaviour. The residual risk is downstream: any summary that quotes a low to high range without the Rwanda and Zimbabwe falsification attached converts a disclosed corner failure into a false bound.

## Attack 5. Diffusion ceilings on their fitting bounds

Verdict: partly sustained. The prose notes are clean. The structural risk in the CSV files is real.

Confirmed on bounds (diffusion_fits.csv, params_at_bound column): Ghana, both curves, ceiling 454,120, exactly the allowed upper bound of 20 times the largest count. Rwanda, both curves, ceiling 4,728, on the allowed lower bound of 1.05 times the largest count. Kenya, logistic full sample, ceiling 552,320 on its upper bound (the Kenya Bass ceiling of 38,715 is not on its ceiling bound; its copying parameter is on a bound instead).

Prose check: I searched diffusion_notes.md and every other results and docs markdown file for every ceiling number. Each ceiling in the notes appears inside a country section that carries the warning in the same passage, in the form "(with the standing warning above)", and the standing warning itself says ceilings fitted from 4 to 6 early points are unstable, are not measured market sizes, and must never be quoted without the warning. Ghana's section goes further and says a ceiling on its bound "is not an estimate". No bare ceiling quote was found in any markdown file, and no ceiling number appears in the tournament, funnel, comparison or Guinea files at all.

The flag: diffusion_fits.csv puts ceiling_estimate in its own column, separable from the ceiling_warning and params_at_bound columns by any sort, filter or copy. A reader who lifts the ceiling_estimate column alone gets 454,120 for Ghana with no warning and no bound flag attached. The warning travels with the row, not with the number. RESULTS.md must therefore never reproduce a ceiling value from the CSV without restating, in the same sentence, that the value sat on its fitting bound and is not an estimate of market size. For Ghana and Rwanda the honest treatment is to print no ceiling number at all.

## Attack 6. The readiness score failure: was the test fair?

Verdict: partly sustained. The failure is real and large. The test was not rigged to fail. But two fairness defects must be recorded, and the claim that the pass marks were fixed in advance is weaker than the Guinea-Bissau precommitment standard this project set for itself.

Evidence the failure is real: separation AUC 0.33 on full scores and 0.33 on leave one out scores, against a pass mark of 0.70. An AUC of 0.50 is a coin flip, so 0.33 is worse than chance, not a near miss. Timing rank correlation plus 0.42 on both versions, against a pass mark of minus 0.30 or stronger, so the sign is wrong, not just the size. The not launched countries average 0.50 against the launched average of minus 0.11, driven by South Africa (1.53) and Namibia (0.64) scoring high and never launching. No plausible reweighting of a test this far on the wrong side of both marks turns it into a pass, and the verdict in readiness_test.md reports the failure in full, as required.

Evidence against rigging: the score form (simple average of five standardised inputs, equal weights, at least four of five inputs required) and both pass marks are written in the header of src/models/comparison.py, the exclusions (launched rows with unverified dates) are stated before the test, and no outcome data enters the score. The code contains one asymmetry worth noting: the separation pass requires both the full and leave one out AUC, while the timing pass in code checks only the full sample correlation (time_pass is computed from rho_time alone). It changes nothing here, because both timing correlations are plus 0.42.

The two defects:

1. Precommitment strength. docs/PRECOMMITMENT.md, for the Guinea-Bissau test, was the first commit in this repository, before any model output existed. The readiness pass marks rest on a scope section dated the same day as the build (2026-12-04) and on the code header, and comparison.py and readiness_test.md first appear in the same commit (48ffa9b). There is no evidence the marks were moved after seeing results, and the failure is reported against the stated marks, but "fixed before running" for this test is an assertion in a same day document, not a timestamped precommitment of the standard the project itself set elsewhere.
2. One input is not pre launch for several countries. The readiness text says the five inputs are measured at each country's launch year. For account ownership that is not what the panel holds: the panel column account_ownership_pct_15plus_year is 2024 for Nigeria, Mozambique, Kenya, Malawi and Zambia, all of which launched in 2023, so their account ownership was measured the year after launch, not before or at it. Rwanda's account value is from 2017, six years before its launch. Annual launch year values for the other inputs are also full year averages for the launch year, so they are "at launch" at best, never strictly before. This does not rescue the score: account ownership is one of five equal inputs, the gap to both pass marks is large, and Findex account ownership is a slow moving national trait that a satellite launch does not plausibly move in a year. But RESULTS.md may not describe all five inputs as pre launch. The honest phrase is "public inputs measured at or near launch, with account ownership taken from the nearest Findex round (2024 for most countries, 2017 for Rwanda)".

## Attack 7. The Guinea ranking: places 2 to 10 score 0.40 to 0.49

Verdict: partly sustained. Publishing the ranking is defensible only in the exact form the Guinea notes give it: a queue for ground checks, with Conakry and Siguiri as the only firm places. Publishing it as an ordered list of ten, without that wording attached, is not defensible, and two files in this repository already do exactly that.

The numbers (guinea_ranking.csv): Conakry 0.823, then Siguiri 0.493, Faranah 0.448, Coyah 0.441, Kankan 0.440, Dubreka 0.437, Nzerekore 0.435, Gaoual 0.422, Labe 0.408, Boke 0.401. Places 3 to 7 are separated by gaps of 0.001 to 0.007, far below any plausible measurement error in inputs built from self selected speed tests and a 2020 population grid. Across the seven weight variants, Kankan runs from rank 3 to rank 10, Faranah from 3 to 8, and Gaoual from rank 2 to rank 24. Eight prefectures reach the top 5 under at least one variant and 14 reach the top 10. Six prefectures have no speed tests at all, so their low ranks mean "nothing measured", not "no demand".

The Guinea notes themselves state all of this correctly, including "the exact order of places 3 to 10 is not a finding, and no single rank below the top two should be quoted on its own", and every row of guinea_ranking.csv carries its best and worst rank across variants.

The defect is downstream. TOURNAMENT_LOG.md (combined model section) and best_five.md print the top 10 "in order: Conakry, Siguiri, Faranah, Coyah, Kankan, Dubreka, Nzerekore, Gaoual, Labe, Boke" with no softness warning in or near the sentence, and Gaoual, the single most unstable prefecture in the study (rank range 2 to 24), appears in that bare list at position 8. A reader of the tournament files alone receives a precise looking order that the Guinea file disowns.

Wording that must travel with the ranking wherever it appears, including in RESULTS.md: "Conakry is first under every weighting tried, and Siguiri is in the top five under every weighting. Places 3 to 10 score between 0.40 and 0.45 and change order under different weightings; they are a shortlist for ground checks, in no defensible precise order, not a launch order and not a sales forecast."

## Attack 8. A user hypothesis stated as a finding

Verdict: rejected, with one caution. I searched the results and docs files for the three hypotheses (weak distribution, weak localisation, price) and for finding language around them.

The funnel notes handle this correctly, and I quote the governing passage rather than an offence: "These are tests of the study hypotheses, not verdicts on them. The model is consistent with price being a heavy filter, because kit affordability is the largest share cut in both cases. It cannot test the weak distribution hypothesis directly, because seller access has no public source and enters only as a labelled range. It cannot test the weak localisation hypothesis at all, because no filter in this model measures language, trust or local support." The affordability inputs are likewise labelled "a labelled assumption, never a finding". No file states weak distribution or weak localisation as a finding, and none could: no model here measures either.

The caution: the sentence "The model is consistent with price being a heavy filter" is the one line in the results that sits closest to the line. It is accurate as written (the kit affordability filter is the largest share cut in the Nigeria and Guinea central cases, a fact about the model's own arithmetic), but if RESULTS.md shortens it to "price is a heavy filter" or "price is the main barrier", it becomes a hypothesis stated as a finding, because the size of that cut depends on assumed thresholds (15 percent and 10 percent of an assumed income distribution) that are labelled assumptions, not measurements. That shortened form is banned below.

Two nearby uses of the word "findings" were checked and cleared: the Guinea notes call Conakry first and Siguiri near the top "findings", which is a claim about ranking stability across weightings, not about any user hypothesis; and comparison_notes.md calls the instability of the predictor ranking "itself the finding", which is a claim about the data, not about distribution, localisation or price.

## Attack 9. Guinea and Guinea-Bissau conflation

Verdict: partly sustained. No numerical conflation was found in the data or the models. One blanket denial in the tournament files is false, and it is false in the direction that hides the one real cross country use.

Checked and clean: the panel keeps Guinea (GIN, not launched) and Guinea-Bissau (GNB, launched 2025-06-19) as separate rows throughout; the readiness test puts them in opposite groups and never merges them; the Guinea ranking uses Guinea data only and says so; the diffusion series contain neither country; the Ookla extraction keeps separate country polygons and files; code comments in funnel.py, comparison.py, diffusion.py, guinea_ranking.py and tournament.py all state the two are different countries. The funnel's Guinea scenario use of Guinea-Bissau launch prices (kit 400 dollars, monthly 63.16 dollars) is labelled in funnel_notes.md and in funnel_by_country.csv as "Scenario anchor only", with "Guinea has no licence and no price" attached. Labelled anchor use is not conflation.

The offence, quoted from best_five.md, "What to trust and what not to trust": "Guinea and Guinea-Bissau are separate countries; nothing from Guinea-Bissau is used as a Guinea number anywhere in this work." That second clause is false. The funnel Guinea scenario is built on Guinea-Bissau launch prices, so something from Guinea-Bissau is used in a Guinea number, as a labelled scenario anchor. TOURNAMENT_LOG.md carries the same sentence. The correct sentence is: "The only Guinea-Bissau figures used anywhere in this work are its launch prices, used as a labelled anchor for the Guinea funnel scenario, because Guinea has no price of its own." As written, the denial invites a reader to stop checking the one place where checking matters, and if RESULTS.md repeats it, the paper will contain a false statement about its own method.

## Attack 10. Em dashes and en dashes in files written tonight

Verdict: rejected. None found.

Method: every markdown, CSV and Python file under results/, docs/, data/ and src/, plus README.md, was scanned character by character for the em dash (U+2014) and the en dash (U+2013). Hits: zero, repo wide, excluding .venv and .git. The files use the word "to" for ranges and the word "minus" for negative pass marks, as required. This review file was written to the same rule and should be rescanned before RESULTS.md is assembled, because a single pasted character would change this verdict.

## What RESULTS.md may not say

1. It may not quote 0.086 as a leave one country out error in log points; 0.086 is a mean squared error in squared log points.
2. It may not say a model with error 0.086 is typically off by a factor of about 1.34 without stating that 1.34 comes from the root mean squared error of 0.29, and it may not present that factor as the typical error when the mean absolute error implies a factor of about 1.25.
3. It may not compare the tournament 0.086 with the comparison 0.95 or 2.90 as if they were the same metric, estimator or sample.
4. It may not say more sellers is the most effective fix, the top lever, or the first priority in any country.
5. It may not present the funnel sensitivity order as a ranking of real world fixes.
6. It may not quote Zimbabwe's adoption (about 5,100 per million), funnel conversion (49.7 percent) or diffusion growth as Starlink figures, and it may not include Zimbabwe in any headline average, ranking or best model without the VSAT category label in the same sentence.
7. It may not present the funnel low to high range as a plausible range for Rwanda or Zimbabwe, because actual subscribers already exceed the low case in both.
8. It may not quote any diffusion ceiling (including Ghana 454,120, Rwanda 4,728 and Kenya 552,320) as a market size or an estimate, and it may not quote a ceiling that sat on its fitting bound at all without saying so in the same sentence.
9. It may not say the readiness score almost passed, was inconclusive, or showed mixed results; it failed both tests, with AUC 0.33 against a 0.70 pass mark and timing correlation plus 0.42 against a pass mark of minus 0.30 or stronger.
10. It may not describe all five readiness inputs as pre launch; account ownership comes from the nearest Findex round, 2024 for most countries (after the 2023 launches) and 2017 for Rwanda.
11. It may not publish the Guinea prefectures as a ranked list in precise order below Conakry and Siguiri, and it may not quote any single rank from 3 to 10 on its own.
12. It may not present the Guinea ranking, or any Guinea funnel pool, as a sales forecast, a launch order or a Guinea market size.
13. It may not say price is the main barrier, or that price is a heavy filter, as a finding; it may say only that kit affordability is the largest share cut inside the funnel's own assumed thresholds.
14. It may not state weak distribution or weak localisation as a finding in either direction; no model in this study measures them.
15. It may not say nothing from Guinea-Bissau is used as a Guinea number anywhere in this work; Guinea-Bissau launch prices are the labelled anchor for the Guinea funnel scenario.
16. It may not quote a Guinea price, because none exists, and it may not present the Guinea-Bissau anchor prices (kit 400 dollars, monthly 63.16 dollars) without the words "Guinea-Bissau launch prices used as a scenario anchor" attached.
17. It may not forecast Guinea adoption from the comparison fits, whose own notes state the errors mean the models miss by multiples, not percentages.
18. It may not cite data/inventory/SOURCES_TABLE.md, which does not exist in this repository.
