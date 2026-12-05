# Churn adjusted Guinea scenario: notes

Wave 5 bridging loops (Loop AB), 5 December 2026. Built to close question 5
of the skeptic pre read: the Wave 3 Guinea simulation carried no churn
term, and the rental recovery arithmetic took no account of early exit
inside its recovery window. Code: src/churn_adjusted_scenario.py.
Outputs: churn_adjusted_scenarios.csv and rental_recovery_churn.csv in
this folder. All figures are model arithmetic on the stated inputs, not
measurements.

## Method

The unadjusted simulation's year on year increases are held as gross
additions (the ramp the entry plan must still generate). Each year the
carried base loses the churn fraction before the year's additions land.
Revenue follows the Wave 3 file's own convention, verified against all
nine printed rows before use: yearly revenue equals the average of start
and end of year subscribers times the monthly price times 12. Area splits
are churned at the same rate as the total; no area level churn is
measured anywhere in the programme, so no area difference is invented.

Churn rates, all measured analogues already on file:

1. Nigeria analogue, 9.2 percent a year: Nigeria's base fell 9.2 percent
   during its documented nationwide sales halt window (regulator series,
   work log Loop B).
2. Kenya analogue, central, 10.9 percent a year: Kenya's base fell
   10.9 percent in one freeze quarter (regulator series, Loop B), applied
   once a year. This is the basis of the bound the strategy paper printed
   beside the rental figure before this rerun existed.
3. Kenya stress, 36.9 percent a year: the same quarterly fall compounded
   over four quarters. A stress case, labelled as such; no market on file
   lost its base at that pace for a full year.
4. Pay as you go completion proxy, for the recovery arithmetic only:
   collection of 71 to 72 percent of billed value (MAF Lab and Acumen,
   April 2026; GOGLA; Loop C), carried at the 71.5 percent midpoint as a
   factor on collected contribution, separate from leaving.

## Results: year 3 subscribers and three year cumulative revenue

Unadjusted: rental led 17,322 and 147.1 billion francs; instalment led
11,548 and 81.0 billion; outright led 8,084 and 61.3 billion.

Nigeria analogue (9.2 percent a year): rental 16,031 and 140.5 billion;
instalment 10,643 and 77.3 billion; outright 7,413 and 58.4 billion.
Losses of 7.5 to 8.3 percent.

Kenya central (10.9 percent a year): rental 15,800 and 139.3 billion;
instalment 10,481 and 76.7 billion; outright 7,293 and 57.8 billion.
Losses of 8.8 to 9.8 percent. Conakry rental led year 3: 5,905 against
6,474 unadjusted.

Kenya stress (36.9 percent a year): rental 12,576 and 121.8 billion;
instalment 8,206 and 67.0 billion; outright 5,624 and 50.2 billion.
Losses of 27.4 to 30.4 percent.

The ordering of the three scenarios survives every case: rental first,
instalments second, outright third, on both subscribers and revenue.

## The honest correction to the printed bound

The paper printed a bound from Loop X2: a base leaking at the Kenyan
rate once a year takes the year 3 counts down by a fifth or more. The
rerun's central case takes about 9 percent off, not a fifth. The bound
overstated the year 3 count effect because the ramp is back loaded:
most subscribers arrive in year 3 and have had little time to leave.
The bound is reached only in the stress case, or under the harsher
timing convention attacked below. Where churn truly bites is not the
year 3 count. It is the per kit recovery, next section. The paper now
prints the rerun in place of the bound.

## Attack: the other timing convention

Variant attacked: churn charged on the full year end base including the
current year's additions. Year 3 rental led then reads 14,556 (Nigeria
analogue), 14,078 (Kenya central) and 7,926 (stress); instalment led
9,664, 9,338 and 5,172; outright 6,731, 6,498 and 3,545. The ordering
survives this convention too. The cohort convention in the model was
kept because the variant charges a full year of churn to a subscriber
who joined during that year, while the simulation's endpoints are end
of year counts whose increases arrive through the year. The variant's
figures are recorded here so Wave 5 can see the model's soft edge: the
year 3 rental count under the Kenyan central rate is 15,800 on the
model convention and 14,078 on the harshest convention, with a middle
convention (the year's additions given half a year of churn exposure)
at 14,939. The convention band is therefore roughly 14,100 to 15,800,
and the paper prints the model convention figure with the rerun named,
not the band, because the ordering and the gate conclusions are the
same at every point in the band. The recovery arithmetic was also
recomputed by an independent monthly brute force summation: at the
Kenyan central hazard, expected 24 month contribution is 2,572,043
francs at a 22.5 percent margin (fails), 2,857,825 at 25.0 percent
(fails by about 2,175 francs) and 2,860,112 at 25.02 percent (passes),
confirming the break even line in the table above.

## Rental recovery with early exit inside the window

Kit cost carried per rental subscriber: 2,860,000 francs (Wave 3
threshold file). Monthly price on the rental pattern: 530,831 francs.
Expected paid months inside 24 months, and the margin after support
cost at which expected contribution inside 24 months covers the kit
cost:

- No churn: 24.00 paid months; break even margin 22.45 percent (the
  paper's printed gate, reproduced).
- Nigeria analogue: 21.91 paid months; break even 24.59 percent.
- Kenya central: 21.53 paid months; break even 25.02 percent. At the
  printed gate margin of 22.5 percent, expected 24 month contribution
  is 2,572,043 francs against the 2,860,000 kit cost: rental fails
  inside the window even though the margin gate passes. Survival
  weighted recovery at 22.5 percent takes 27.1 months.
- Kenya stress: 15.97 paid months; break even 33.73 percent. At a
  20 percent margin the most that can ever be collected from one kit is
  about 2,820,272 francs, below the kit cost: recovery never happens.
- Pay as you go collection alone, no churn: 17.16 paid months;
  break even 31.40 percent.
- Combined, Kenya central churn times the collection factor: 15.40
  paid months; break even 34.99 percent.

The kill line in the churn direction, at fixed margins: rental stops
recovering its kit cost inside 24 months once annual churn passes
about 0.2 percent at a 22.5 percent margin after support cost (the
printed gate has no churn headroom at all), about 10.8 percent at a
25 percent margin (just below the measured Kenyan rate), about
27.4 percent at a 30 percent margin, and about 49.5 percent at a
40 percent margin.

## What this changes and what it does not

It changes the rental gate: the decision figure Finance produces must
now be read against about 25 percent margin after support cost at the
measured Kenyan churn rate, not 22.5 percent, and against about
35 percent if payment completion also runs at the sector benchmark.
It does not change the scenario ordering, the instalment design (whose
subsidy is repaid in 2.6 to 6.5 months of contribution, a window short
enough that the same churn rates move its recovery by weeks, not by
the verdict), or any other recommendation. Churn with stated reasons
remains an input slot only Starlink holds; these are measured
analogues, not a Guinea churn measurement.
