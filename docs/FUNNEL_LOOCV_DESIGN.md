# Leave one out backtest design for the filter funnel

## 1. Purpose in plain English

This document designs a new test. It does not run the test, and it does not report a test result.

The question is simple. Take the five observed countries in the Wave 3 unified funnel, which are Nigeria, Kenya, Ghana, Rwanda and Benin. Hide one country. Learn one single number from the other four countries only. Use that number to predict the subscriber count of the hidden country. Repeat five times, once with each country hidden. If the predictions land close to the real counts, the funnel plus that one number transfers across countries. If they do not, the design of the funnel or of the number must change, and the change must be named.

Source for the country set and for every funnel number used below: results/wave3/unified_funnel_central.csv and src/models/wave3.py, run date 5 December 2026 as stated in the header of src/models/wave3.py. Source for the funnel method: src/models/funnel.py.

## 2. What the funnel is, and what it is not

The funnel in src/models/funnel.py passes the households of a country through seven filters in a fixed order:

1. Electricity access, a sourced panel rate.
2. Kit affordability, a labelled assumption.
3. Monthly affordability, a labelled assumption.
4. Payment access, a sourced Findex rate.
5. Seller access, a labelled value with no public source. Central value 0.6, stated range 0.4 to 0.8.
6. Capacity availability. In the Wave 3 rebuild this is the open share from pause exposure data, not the older pauses file method.
7. Installation confidence, a labelled value with no public source. Central value 0.7, stated range 0.5 to 0.9.

The central case in src/models/funnel.py also fixes these labelled assumptions: income adjustment 0.7, Gini 0.40, kit threshold 0.15, monthly threshold 0.10, and the kit cost spread over 12 months. None of these values was fitted to subscriber data. They are stated assumptions, chosen before the counts are compared.

The output of the funnel is a final pool. The code itself states that the pool is an upper bound count of households that could buy and use the service. It is not a forecast of sales.

The only check the funnel code itself applies today is a floor test: the final pool must be larger than actual subscribers in every observed country. That test is weak. A pool that is 30 times the real count passes it, and a pool that is 1.1 times the real count also passes it. The floor test can catch a filter that is far too harsh. It cannot show that the pool is the right size.

The new test in this document exists to test size, not only the floor.

## 3. The observed facts the test is built on

All values in this section come from results/wave3/unified_funnel_central.csv, Wave 3 run dated 5 December 2026 in src/models/wave3.py.

1. Nigeria: final pool 2,819,438 households, actual subscribers 98,642, conversion 3.50 percent, capacity open share used 0.786, price basis panel snapshot checked 16 June 2026.
2. Kenya: final pool 802,809 households, actual subscribers 27,616, conversion 3.44 percent, capacity open share used 0.778, price basis panel snapshot checked 16 June 2026.
3. Ghana: final pool 303,288 households, actual subscribers 22,706, conversion 7.49 percent, capacity open share used 0.471, price basis panel snapshot checked 16 June 2026.
4. Rwanda: final pool 51,554 households, actual subscribers 3,969, conversion 7.70 percent, capacity open share used 1.0, price basis real June 2026 prices from Wave 1 Loop B as stated in src/models/wave3.py. The subscriber count of 3,969 is the Starlink named count from the Rwanda regulator for June 2026, chosen in src/models/wave3.py over a category count of 4,002.
5. Benin: final pool 54,225 households, actual subscribers 3,063, conversion 5.65 percent, capacity open share used 1.0. Flagged inputs, stated in the header of src/models/wave3.py: household size 4.8 is an estimate, launch prices of CFA 400,000 for the kit and CFA 30,000 monthly come from Agence Ecofin launch reporting of November 2023 and are converted at a flagged rate of 600 CFA per US dollar, and the subscriber count of 3,063 is dated 30 September 2026 in src/models/wave3.py.

Conversion here means actual subscribers divided by the central case final pool, times 100. Across the five countries it runs from 3.44 percent in Kenya to 7.70 percent in Rwanda. The ratio of the highest to the lowest is about 2.24. That spread is the core difficulty the test must face honestly: any single take up number applied to all five countries starts with a spread of more than a factor of two to explain.

Dates warning, flagged: the central file does not print a subscriber date for each country. src/models/funnel.py states that the latest subscriber dates in the panel run from 31 December 2025 to 30 June 2026 depending on country, and src/models/wave3.py gives Benin a later date of 30 September 2026. So the five real counts are not measured on one common date. Before any run, the runner must print the exact subscriber date for each country from the panel and from the subscribers file, next to each prediction. A prediction in this test means a prediction of that country count at its own latest date, with its own time since launch inside that count. The test does not predict a count at a shared calendar date, and no result may be quoted as if it did.

Zimbabwe is excluded from this test, by design. In the central file Zimbabwe shows a final pool of 173,959 against 86,488 counted, a conversion of 49.72 percent, and the file labels that count a VSAT category count, annexed only. It is not a Starlink named count, so it is not the same kind of target as the other five. Including it would test the category definition, not the funnel.

Guinea is also excluded. Guinea has no licence, no official price and no subscriber count in the sources read, so there is nothing to predict against. Guinea is the country the validated method would later be applied to, never a validation country.

## 4. What the existing comparison leave one out work actually validates

This section matters because the repo already contains files with leave one out in the name, and the new test must not be confused with them, quoted as them, or added to them.

File results/comparison/comparison_loocv.csv holds leave one out results for regression models. Reading its columns and rows:

1. The outcome is log adoption, in two forms: log adoption per million people, and log adoption per 100,000 households.
2. The estimators are ordinary least squares and ridge regression, with ridge alpha values of 1.0 and 10.0 where ridge is used.
3. The specifications are named time only, price only, access pair, context four, price and time, and offer pair. These are sets of regression predictors, not funnel filters.
4. The held out countries in that file are coded NGA, RWA, KEN, GHA and ZWE. Benin is not in that file. Zimbabwe is.
5. The training size per fold is 4 countries in the samples that include Zimbabwe, and 2 to 3 countries in several specifications without Zimbabwe, as printed in its own training count column.
6. Nothing in that file runs the seven filter funnel. Nothing in it predicts subscribers from a funnel pool. Nothing in it calibrates a funnel take up rate.

File results/wave3/comparison_wave3_loocv.csv is a summary of the same kind of work, rebuilt for Wave 3. It reports, for samples of 7 or 8 countries, ridge regression with alpha 1.0 and 10.0, predictor sets named access pair, access pair plus pause, and pause only, and leave one out mean absolute error in log points between 0.905 and 1.389 across its 12 rows. Its own basis column states, in every row, that this is pattern description on 7 to 8 countries, not proof.

Conclusion, stated plainly: the existing leave one out files validate, weakly and by their own label only as pattern description, whether a small ridge regression on country level predictors can predict log adoption per head for a held out country. They say nothing about whether the filter funnel pool is the right size, and nothing about what share of a funnel pool becomes subscribers. A pass or a fail in those files is not a pass or a fail for the funnel. The new test must live in its own file, with its own name, and any report must name which of the two tests it is quoting.

One useful lesson is borrowed from those files and nothing more: they score error in log points. Log error is the right scale here too, because the counts differ by more than a factor of 30 between Nigeria at 98,642 subscribers and Benin at 3,063 subscribers, both from the central file cited above. A plain percentage error scale and a log scale are both reported in the new test, defined in section 8, so the two bodies of work stay comparable without being merged.

## 5. Design overview: the five folds

The test has exactly five folds. In each fold, one country is the held out country and the other four are the training countries.

Fold 1: train on Kenya, Ghana, Rwanda and Benin. Predict Nigeria.
Fold 2: train on Nigeria, Ghana, Rwanda and Benin. Predict Kenya.
Fold 3: train on Nigeria, Kenya, Rwanda and Benin. Predict Ghana.
Fold 4: train on Nigeria, Kenya, Ghana and Benin. Predict Rwanda.
Fold 5: train on Nigeria, Kenya, Ghana and Rwanda. Predict Benin.

There is no sixth fold, no random split, and no repeated run with a different seed. The funnel has no random element. Running the same fold twice must give the same number, and any difference between two runs of the same fold is a code or data change that must be named.

## 6. What is calibrated on the four training countries

This is the heart of the design, so it is stated as an exact list. Only item 1 is calibrated for the pass or fail judgement. Item 2 is a diagnostic only. Everything else is frozen.

### 6.1 The one calibrated number: a single global take up scalar

For each training country, compute its observed conversion under the central case: actual subscribers divided by the central case final pool, using the values in the central file or an exact rerun of the same code.

Then compute the take up scalar for the fold as the geometric mean of the four training conversions. In words: take the natural log of each of the four conversions, average the four logs, then exponentiate. In symbols, with c for conversion and T for the set of four training countries: scalar equals exp of the mean over T of log of c.

Why the geometric mean, stated in advance so it cannot be swapped after seeing results:

1. The scoring metric is log error, section 8. The geometric mean is the value that makes the average log error on the training countries exactly zero. The estimator and the metric use the same scale.
2. It gives each country equal weight. An arithmetic pooled scalar, total training subscribers divided by total training pools, would be dominated by Nigeria, whose pool of 2,819,438 is more than 50 times the Rwanda pool of 51,554, both from the central file cited in section 3. A pooled scalar would mostly test Nigeria against itself.
3. It is one number with no free choices left: no weights, no trimming, no country adjustments.

That scalar is the only thing learned from the training countries for the main test. It has one degree of freedom per fold, learned from four countries.

### 6.2 Diagnostic only: threshold selection from the existing grid

File results/wave3/unified_funnel_grid.csv, from the same Wave 3 run dated 5 December 2026, holds 108 variants of the funnel. The grid varies four labelled assumptions: kit threshold at 0.10, 0.15, 0.20 and 0.25; monthly threshold at 0.05, 0.10 and 0.15; income adjustment at 0.6, 0.7 and 0.8; and Gini at 0.35, 0.40 and 0.45. Seller access and installation confidence are not varied in this grid. Each row prints the final pool for each of the five countries, a tightness value defined as the mean across the five countries of log of pool divided by subscribers, and a killed flag that is true if any pool falls below that country subscriber count. In the file as read, no row is flagged killed.

As a diagnostic, for each fold the runner may also do this: among the 108 variants, keep only the variants that are not killed on the four training countries, meaning every training pool stays above its training subscriber count. Among those, select the single variant with the lowest tightness recomputed on the four training countries only. Then compute that variant own geometric mean training conversion exactly as in section 6.1, and predict the held out country from that variant pool for the held out country.

Rules for the diagnostic:

1. It carries no pass or fail judgement. The pass rule in section 9 applies to the central case scalar test only.
2. Its results are reported beside the main results, never instead of them, and never averaged with them.
3. It exists to answer one question: would choosing thresholds on the training countries have done better or worse than keeping the central thresholds? With 108 variants and only four training countries, a good diagnostic result is weak evidence, because the selection itself can fit noise. If the diagnostic does much better than the main test, the correct conclusion is that threshold choice matters and needs more countries or a later test date, not that the selected thresholds are validated.
4. The grid tightness column in the file was computed on all five countries. Using that printed column to select a variant inside a fold would leak the held out country into the selection. The runner must recompute tightness and the killed flag on the four training countries only, for every fold. This is the single easiest leak to commit in this test, and it is banned by name.

### 6.3 What is frozen and must not be calibrated

The following are held at their central case values in every fold of the main test, and are not adjusted per fold, per country, or after seeing any result:

1. All seven filter definitions and their order, as in src/models/funnel.py.
2. Income adjustment 0.7, Gini 0.40, kit threshold 0.15, monthly threshold 0.10, kit cost spread over 12 months, payment basis account ownership, seller access 0.6, installation confidence 0.7.
3. Each country own sourced inputs: households, electricity access, GDP per person, household size, Findex payment rates, and prices, exactly as used for the central file.
4. Each country capacity open share as printed in the central file: Nigeria 0.786, Kenya 0.778, Ghana 0.471, Rwanda 1.0, Benin 1.0. Note the asymmetry and keep it visible: the held out country capacity share is that country own pause exposure input, computed from its own pause history, not from its subscriber count. Using it is not leakage, because it does not use the target. But it does mean the test validates the funnel given measured pause exposure. It does not validate a forecast for a country whose future pause exposure is unknown, such as Guinea. That limit must be printed with any result.
5. The subscriber counts and dates of the training countries, used only through the scalar in section 6.1.

The held out country subscriber count is used once, at scoring time, and nowhere else: not in the scalar, not in variant selection, not in any input, and not in choosing the error band.

## 7. What is predicted for the held out country

For the held out country, the test predicts exactly three things, printed before the real count is compared:

1. Predicted subscribers: the fold take up scalar from section 6.1, multiplied by the held out country central case final pool. The pool is computed from that country own inputs under the frozen central case.
2. Predicted conversion: the fold take up scalar itself, stated as a percent. This is the same for the pool prediction by construction, and printing it makes clear that the test claims one shared take up rate, not a country specific one.
3. A prediction band: predicted subscribers divided by 2, to predicted subscribers times 2. The band is fixed in advance in section 8. It is not widened or narrowed per fold.

Nothing else is predicted. In particular, the test does not predict stage by stage counts for the held out country as a claim, does not predict a growth path or a date by which a count will be reached, and does not predict Guinea.

Worked form of the prediction, with invented round numbers used only to show the arithmetic and flagged as invented: if the four training conversions were 4, 5, 6 and 7 percent, the scalar would be the geometric mean of those four values, about 5.4 percent, and a held out pool of 100,000 households would give a prediction of about 5,400 subscribers, with a band of about 2,700 to 10,800. These round numbers are an arithmetic illustration only. They are not data.

## 8. Exact metrics and the error band stated in advance

For each fold, with P for predicted subscribers and A for actual subscribers of the held out country, the runner reports all of the following. No metric may be dropped after the run.

1. Log error: log of P divided by A, using the natural log. Positive means the prediction was too high. Negative means too low.
2. Absolute log error: the absolute value of the log error.
3. Ratio: P divided by A. A ratio of 1.0 is exact. A ratio of 2.0 means double the real count. A ratio of 0.5 means half the real count.
4. Ratio band result: inside the band if the ratio is at least 0.50 and at most 2.00. This is the same statement as absolute log error at most 0.693, since log of 2 is 0.693 to three decimal places. One fold is scored on this band, fold by fold.
5. Percent error: P minus A, divided by A, times 100. Reported for readers who think in percent, never used for the pass rule, because percent error treats a prediction of double and a prediction of half unevenly.
6. Floor result: pass if the held out central case final pool is above the held out actual subscribers, before the scalar is applied. This repeats the existing floor test inside each fold so a floor failure cannot hide inside an averaged score.

Across the five folds, the runner reports all of the following:

1. Mean absolute log error, shortened to MALE: the mean of the five absolute log errors.
2. Median absolute log error.
3. Mean log error, with its sign kept. This is the bias measure. A mean log error far from zero means the scalar is systematically too high or too low across countries, even if individual folds pass.
4. The count of folds inside the ratio band, out of five.
5. The worst fold, named by country, with its ratio.
6. The floor result for each fold, named by country.

Why the band is a factor of two, stated in advance: the decision this engine supports is an order of magnitude planning decision, namely whether a market pool supports entry work at all, and a factor of two is the widest error that still separates a pool that plainly supports entry from one that plainly does not. A tighter band, such as a factor of 1.5, would demand more agreement than the observed conversion spread already allows: the five central conversions in section 3 span a ratio of about 2.24 from lowest to highest, so even a perfect shared scalar fitted to all five at once could not place every country inside a factor of 1.5 of its real count. A wider band, such as a factor of three, would pass almost any shared scalar and would test almost nothing. The factor of two band sits between those two failures: it is reachable only if the transfer is real, and it is failable, as the next paragraph shows.

Feasibility note, flagged as a desk check and not a test result: applying the section 6.1 scalar formula by hand to the central file numbers in section 3 gives fold ratios between about 0.62 and about 1.69, and a mean absolute log error of about 0.41. That arithmetic uses only numbers already printed in the central file, and it shows the recommended pass rule below is neither impossible nor automatic. It is not the formal run, it was not produced by test code, and it must not be quoted as a validation result. The formal result is whatever the committed test code produces after this design is committed.

## 9. The pre committed pass rule recommended

Recommendation: commit to this rule, in writing, in the repo, before any test code is run on real counts.

The funnel backtest PASSES if and only if all four conditions hold:

1. Floor: the central case final pool is above actual subscribers in all five folds.
2. Band: at least four of the five folds fall inside the ratio band of 0.50 to 2.00, as defined in section 8.
3. Average accuracy: the mean absolute log error across the five folds is at most 0.693, the log of two.
4. No catastrophe: no single fold has a ratio below 0.33 or above 3.00. In log terms, no absolute log error above about 1.10.

If any one condition fails, the test FAILS. There is no partial pass grade, no pass with caveats grade, and no averaging away of a failed condition. A fail is a result, and section 10 states what a fail forces.

Two further reporting duties attach to either outcome:

1. The bias measure, mean log error, is printed next to the verdict in the same table. If the test passes but the mean log error is above 0.35 or below minus 0.35, the report must state that the scalar carries a systematic tilt of at least about 40 percent in one direction, since exp of 0.35 is about 1.42, and any Guinea use of the scalar must carry that tilt as a stated correction risk. This duty does not change the verdict. It stops a passing verdict from being quoted as unbiased.
2. The Benin and Rwanda folds are always reported with their input flags from section 3 attached: Benin on flagged price and household size estimates, Rwanda on the regulator named count choice. A reader must be able to see which folds rest on flagged inputs without opening another file.

Why at least four of five folds, and not five of five: with five countries, one country can fail for a country specific reason that the funnel never claimed to model, such as a long capacity pause measured with error, and a five of five rule would let one such case erase four transfers that worked. Why not three of five: a scalar that misses the band in two of five countries is not transferring, it is averaging. Four of five is the line where the shared scalar is doing real work and one named exception is allowed, provided the exception is investigated under section 10 and not silently dropped. Dropping the failed fold and re quoting the test on four countries is banned. The verdict always covers all five folds.

## 10. How a failure forces a design revision

A failure is not a prompt to adjust the scalar and rerun until it passes. Each failure type forces a named revision, and any revised design is a new version that cannot be validated on the same five counts it was revised against. That last sentence is the rule that keeps the test honest, so it is stated first and applies to every case below.

Case A: floor failure in any fold. Meaning: a filter, or the stack of filters, is too harsh for that country, because households that did subscribe were filtered out. Forced revision: identify the earliest filter stage at which the held out country pool, stage by stage, falls closest to or below a plausible path to its real count, and write down which labelled assumption at that stage is the suspect, in the manner src/models/funnel.py already requires for its own floor test. The funnel structure or that assumption must change in a new version. Simply raising seller access or installation confidence until the floor passes is tuning to the test and is banned as a validation claim, though it may be shown as labelled scenario arithmetic.

Case B: band failure in two or more folds, or a catastrophe in any fold. Meaning: one shared take up rate does not transfer across these markets. Forced revision: the single scalar design is abandoned. The replacement design must state, in advance, what country level information splits the take up rate, for example measured pause exposure or a payment access split, and that replacement is a different model with more than one calibrated quantity. It then needs its own pre committed test, and because the five counts here were already used to reveal the failure, the replacement cannot claim these same five counts as clean validation. It needs a new held out source: a later subscriber count date for these countries, or a further observed country with a Starlink named count.

Case C: band failure in exactly one fold, with the other conditions met apart from condition 2. Meaning: the scalar transfers except for one named country. Forced revision: a written investigation of that one country, in a fixed order. First, its input flags and data quality, including whether its count is a named count or a category count and whether its prices are measured or estimated. Second, its capacity open share, since Ghana at 0.471 in the central file shows how far a measured pause can move a pool. Third, a named market fact that the funnel does not contain, with a source and a date, or an explicit statement that none was found. Only after those three steps may a design change be proposed, and the change must be structural, meaning a filter added, removed, or redefined, not a country specific multiplier. A country specific multiplier fitted to the failed fold is the failure memorised, not repaired.

Case D: the test passes on accuracy but the bias duty in section 9 triggers. Meaning: the scalar transfers in spread but is tilted. Forced revision: none to the funnel. The revision is to the claim: any later use of the scalar, including for Guinea, must state the direction and size of the tilt and must present the Guinea pool result as a range that reflects it. Quoting the passing verdict without the tilt statement is a reporting failure, treated the same as a failed test.

Case E: the diagnostic in section 6.2 beats the main test by a wide margin, defined in advance as a diagnostic mean absolute log error at least 0.20 lower than the main test mean absolute log error. Meaning: threshold choice, not the take up rate, is where the error lives. Forced revision: the next design version must treat threshold selection as part of the model, with its own pre committed selection rule and its own fresh validation data. The current test verdict stands as reported. It may not be replaced by the diagnostic result.

In every case, the revision, the reason for it, and the identity of the fold or folds that forced it are written into the test report. A silent edit to src/models/funnel.py, to the grid, or to any input file after the run invalidates the run. Inputs are identified in the report by file name and, where the tooling allows, by file hash or by the git commit of the repo at run time.

## 11. Leakage controls and run protocol

The runner follows these steps in this order. The order is part of the design.

Step 1. Commit this design, or a successor version of it that keeps section 9 intact, to the repo. Record the commit identifier in the test report.
Step 2. Freeze the inputs: the panel, the subscribers file, the pause exposure file, src/models/funnel.py and src/models/wave3.py, at the versions used for the central file. Record how each input is identified.
Step 3. Write the test code so that, for each fold, the held out country subscriber count is read only inside the scoring function, after the prediction and the band have been computed and written to a predictions file. The predictions file is written before the scoring file in program order.
Step 4. Run all five folds in one run. No fold may be rerun alone with changed settings.
Step 5. Write one results file with one row per fold, holding: held out country, the four training countries, the fold scalar, the held out pool, predicted subscribers, the band low and high, actual subscribers, the actual subscriber date, log error, absolute log error, ratio, percent error, band result, and floor result. Write one summary block holding the section 8 summary metrics and the section 9 verdict, condition by condition.
Step 6. Name the output so it cannot be confused with the regression work: funnel_loocv is an acceptable name stem. The names comparison_loocv and comparison_wave3_loocv are already taken by the regression files described in section 4 and must not be reused or overwritten.
Step 7. In the report, state in one sentence which test each quoted number comes from: the funnel leave one out backtest of this design, or the ridge regression leave one out work of section 4. A number quoted without that sentence is a reporting defect.

Specific leaks, each banned by name:

1. Selecting the grid variant, the error band, the scalar formula, or the pass rule after seeing any fold result.
2. Using the printed grid tightness column, which was computed on all five countries, for fold level selection. See section 6.2.
3. Using Zimbabwe category counts to widen the band or to add a fold.
4. Replacing a held out country count with a later or earlier count because the result looks better. The count is the latest count in the frozen inputs, with its date printed.
5. Excluding Benin or Rwanda after the run on the grounds that their inputs are flagged. The flags were known before the run and are handled by reporting, section 9, not by exclusion.
6. Calibrating seller access or installation confidence per country. They have no public source, so any per country value would be fitted to the target it claims to predict.

## 12. Limits of what a pass would mean

Even a clean pass under section 9 means only this: on these five countries, at their own latest count dates in the frozen inputs, a single geometric mean take up rate applied to the central case funnel pool predicted a held out country subscriber count within a factor of two in at least four cases out of five, with the stated average accuracy. It does not mean the funnel stage counts are correct. It does not mean any single labelled assumption is correct, since wrong assumptions can offset each other inside one pool number. It does not validate the Guinea pool, the Guinea price anchor, or any Guinea conversion claim, because Guinea differs from all five test countries in the one way that matters most here: it has no licence and no launch, so its capacity, seller and installation stages are unmeasured rather than measured. A pass licenses one sentence about Guinea and no more: that the funnel plus scalar method has predicted held out launched markets within the stated band, so applying the same method to Guinea is a tested method applied to an untested market, with the Guinea result quoted as a range, never as a point.

A fail means the method may not be applied to Guinea as a prediction at all, until a revised design passes a fresh test of the kind described in section 10. Under a fail, Guinea numbers may still be shown, but only as funnel pool arithmetic under labelled assumptions, with no take up scalar attached.

Sample size limit, stated plainly: five folds is a small test. The pass rule is a decision rule for this programme, not a statistical proof, and no confidence interval, significance statement, or probability claim may be attached to the verdict. The existing regression files make the same point in their own basis column, pattern description, not proof, and this test inherits that honesty even though its design is stricter.

## 13. Summary for the manager

1. The existing leave one out files test a ridge regression on log adoption per head. They do not test the funnel, and their results must never be quoted as funnel validation.
2. The new test hides one of Nigeria, Kenya, Ghana, Rwanda and Benin at a time, learns exactly one number from the other four, the geometric mean of their central case conversions, and predicts the hidden country subscribers as that number times its central case final pool.
3. Threshold choice from the 108 variant grid is a diagnostic only, recomputed on training countries only, with no verdict attached.
4. Metrics: per fold log error, absolute log error, ratio, percent error and floor result; across folds, mean and median absolute log error, mean log error for bias, folds inside the band, and the named worst fold.
5. Recommended pass rule, to be committed before any run: floor passes in all five folds, at least four of five folds inside the ratio band of 0.50 to 2.00, mean absolute log error at most 0.693, and no fold outside the ratio range of 0.33 to 3.00. All four conditions, or the test fails.
6. Any failure forces a named structural revision under section 10, and a revised design needs fresh validation data. Retuning on the same five counts and re quoting them as validation is banned.
