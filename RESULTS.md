# Results: why Starlink adoption in Africa is far below the size of the market

Written 4 December 2026, after the model tournament, the skeptic review
(docs/SKEPTIC_REVIEW.md) and the reproducibility and leakage audit
(docs/AUDIT.md). This summary follows the skeptic's rulings on what may
be claimed. Where a claim was cut, the cut is visible in section 8.

## The question

Starlink launched in Nigeria in January 2023. By 30 June 2026 the
Nigerian regulator counted 98,642 subscribers in a country of about
237 million people. One percent of the population would be about
2.4 million subscribers. This study asks where the missing subscribers
are lost, country by country, and which fixes would buy the most of
them back. Guinea, which has no licence and no price, is the worked
market the findings are aimed at.

## What the evidence is, and what it is not

Subscriber counts come from national regulators (Nigeria NCC, Kenya
Communications Authority, Ghana NCA, Rwanda RURA, Zimbabwe POTRAZ) and
exist for five countries only. Prices are Starlink order page snapshots
checked on 16 June 2026. Country indicators are World Bank and Findex
pulls dated 4 December 2026. The full inventory, with the coverage and
the excluded population of every dataset, is in
data/inventory/SOURCES_TABLE.md. Starlink's own activation, churn and
payment data are not public at any price; section 9 lists the fields
that would replace this study's proxies if the company ever supplied
them. Zimbabwe is treated separately throughout, in section 7, because
its published count is the POTRAZ VSAT category, which is mostly
Starlink but not Starlink only.

## Finding 1: in the two biggest paused markets, the subscriber record is stamped by supply halts

A growth curve is a formula that starts slow, speeds up as neighbours
copy neighbours, then levels off. Fitting two such curves (a logistic
curve and a Bass model, which separates a company push effect from a
copying effect) to the quarterly counts, and marking each quarter
against the documented pause calendar, gives these verdicts:

- Nigeria: mainly supply. Subscribers fell 9.2 percent during the
  documented nationwide sales halt of late 2024 to mid 2025 and
  rebounded after sales resumed. Confidence is modest: only two of six
  observations fall in open windows, so the verdict rests on timing.
- Kenya: mainly supply. Subscribers fell 10.9 percent during the
  Nairobi area sign up freeze of November 2024 to June 2025 and passed
  their pre freeze level by September 2025.
- Ghana: neither. No documented pause, no shortfall, subscribers
  roughly tripled in one year (7,696 at the end of 2024 to 22,706 at
  the end of 2025), and the logistic curve fits within 2.7 percent
  average error.
- Rwanda: mainly demand. The count is flat, then fell 10.8 percent in
  an open window with no documented pause. The last Rwandan point is
  labelled satellite subscriptions, not Starlink by name.
- Zimbabwe: not measurable from these curves; the two curves disagree
  by about 37 points on the same observation. See section 7.

Backtests (fit on early points, predict later points the fit never
saw): both curves underpredict Nigeria's last two counts by about
27 percent on average, because the training window ends inside the
sales halt and the curves learn a stopped market. Kenya's last two
counts are underpredicted by 13 to 17 percent. Ghana's thin backtest
(fit on three points, predict two) lands within 3.9 percent for the
logistic curve. Curve ceilings are not reported as numbers anywhere in
this study: several fits put the ceiling exactly on the edge of the
allowed range, which means the data do not determine it.

The plain reading: a subscriber count taken from Nigeria or Kenya in
2025 partly measures what Starlink was able or willing to sell in that
period. It does not only measure what the market wanted.

## Finding 2: the pool of households that clear every filter is far larger than the subscriber base

The funnel model passes each country's households through seven
filters in order: electricity access, kit affordability, monthly
affordability, payment access, seller access, capacity availability,
and installation confidence. Electricity, payment access and subscriber
counts are sourced rates. Affordability uses a lognormal income
distribution (a standard bell shaped curve for incomes, stretched so
that a few households earn much more than most) built from GDP per
person, household size and stated burden thresholds; those thresholds
are assumptions, varied across the tournament. Seller access, capacity
and installation confidence have no public source and are carried as
labelled ranges.

Central case results, latest regulator counts in brackets:

- Nigeria: 2,892,647 households clear all filters (98,642 subscribers
  at 30 June 2026). About 3.4 percent of the pool subscribes.
- Kenya: 798,450 households (27,616 subscribers at 30 June 2026).
  About 3.5 percent subscribes.
- Ghana: 547,334 households (22,706 subscribers at 31 December 2025).
  About 4.1 percent subscribes.
- Rwanda: 32,781 households (4,002 subscribers at 30 June 2026, the
  satellite labelled count). About 12.2 percent subscribes. Rwanda's
  prices in this model are median estimates from the other countries,
  because no Rwanda price was on file.
- Guinea scenario: 53,736 households clear all filters. Guinea has no
  licence and no subscribers; the scenario is priced with Guinea-Bissau
  launch prices used as a scenario anchor (kit 400 dollars, monthly
  63.16 dollars, Guinea-Bissau launch prices of 19 June 2025), because
  no Guinea price exists.

Electricity is the largest single cut in absolute terms: at the sourced
access rates (61.2 percent in Nigeria, 53.8 percent in Guinea, both
2024), it removes about 17.7 million Nigerian households and about
1.14 million Guinean households before price is even considered. Inside
the funnel's own assumed thresholds, kit affordability is the largest
share cut among households that remain (51.6 percent of survivors in
Nigeria, 68.4 percent in the Guinea scenario). That is a statement
about the model's thresholds, not a measured fact about buyers, and it
is worded that way on purpose.

The conversion gap is the finding. In Nigeria, Kenya and Ghana, only
about 3 to 4 percent of households that clear every filter, including
both affordability filters, actually subscribe. Whatever stops the
other 96 percent sits after affordability, in stages this study can
bound (seller access, capacity, installation confidence are ranges, not
measurements) but cannot separately identify from public data. No model
in this study measures distribution or localisation directly, and this
summary makes no claim about them in either direction.

One more funnel result with a clean shape: in Ghana, spreading the kit
cost over more months gains nothing in the model, because Ghana's
monthly plan cost is the binding affordability line, sitting above the
kit line. In the other countries the kit line binds. Which price hurts
is a country question, not a continent answer.

Per fix arithmetic (scenario arithmetic on assumed jumps, not a
ranking of real world fixes, following the skeptic's ruling): moving
any single assumed filter from its central value to its favourable
value lifts the final pool by a factor set by the assumed jump itself,
so the sizes say more about the assumptions than about the world. The
full table is in results/funnel/sensitivity.csv and is published as
arithmetic a reader can re-run with better assumptions, which is its
only honest use.

## Finding 3: no single country variable explains adoption, and the standard readiness score fails

Across the five regulator countries, the strongest single predictors of
adoption per million people tie with each other: kit price in months of
GDP per person (negative), months since launch (negative) and internet
use (positive). Without Zimbabwe the picture changes again, and the
cheaper Lite plan variable leads on only three countries, which the
comparison notes call fragile, not a discovery. With five countries,
and four once Zimbabwe is set aside, these are patterns to look at, not
proof, and no fit in this study is used to forecast Guinea.

The one error figure that may be quoted, in the skeptic's corrected
wording: for the access pair (electricity access and internet use)
fitted by ridge regression with shrinkage 10, on the four countries
without Zimbabwe, the leave one country out mean squared error was
0.086 squared log points (root mean squared error 0.29 log points;
mean absolute error 0.23 log points). The same predictor set fitted by
ordinary least squares gave a mean absolute error of 0.95 log points
without Zimbabwe and 2.90 log points with Zimbabwe. These figures
describe four to five countries and are not a forecast accuracy for
Guinea.

The readiness score (one score per country from income, electricity,
internet use, account ownership and urban share, built to the form
fixed in the scope document) failed both of its tests. It separates
launched from not launched countries with an AUC of 0.33 against a
pass mark of 0.70, worse than the 0.50 of a coin flip: South Africa
and Namibia, both not launched, score above most launched countries.
Among launched countries, higher scores go with later launches, a rank
correlation of plus 0.42 against a pass mark of minus 0.30 or
stronger. Two disclosures ride with this failure. The pass marks were
set in the scope document of 4 December 2026, not in a timestamped
precommitment of the kind this repository was founded on, so the test
is weaker discipline than the Guinea-Bissau test it replaces. And one
of the five inputs is not pre launch: account ownership comes from the
2024 Findex round for five countries that launched in 2023 (2017 for
Rwanda), so a fifth of the score for those countries uses information
from after launch, as the audit found. The failure is reported anyway,
because a score built from the standard public indicators does not
describe where this company actually went first, whichever way the
contamination cuts. Launch order tracks licensing and company choice
more than market readiness as publicly measured.

## Finding 4: Guinea, a ground check queue and a scenario pool, nothing more

The Guinea prefecture ranking exists to order ground checks, not to
forecast sales. Conakry ranks first under every weight variant tried,
by a wide margin, and Siguiri is in the top five under every variant.
The next group (Boke, Coyah, Dubreka, Faranah, Gaoual, Kankan, Labe
and Nzerekore, listed alphabetically) score close together, between
0.40 and 0.49 under equal weights, and their order changes when the
weights change; Gaoual alone runs from rank 2 to rank 24 across
variants. No precise order inside that group is claimed. Able
household scenario totals across all prefectures are 43,733 households
at a 2 percent able share, 87,460 at 4 percent and 153,062 at 7
percent, using a household size of 6.0 flagged as an estimate. Machine
learning was dropped for this ranking and the drop is documented in
results/guinea/guinea_notes.md: there is no Guinea outcome to validate
against, and the Guinea-Bissau sufficiency rule, recomputed from the
raw data during this build, again leaves only 2 of 39 sectors
qualifying, so that route cannot validate anything either.

## The tournament: 200 variants, honestly counted

Two hundred variants were run and logged in
results/tournament/tournament_results.csv: 120 funnel variants, 66
comparison variants (11 predictor sets times 3 estimators times with
and without Zimbabwe) and 14 Guinea ranking variants. The falsification
rule killed 15 of the 120 funnel variants, each because its final pool
fell below actual subscribers in at least one country, which is
impossible if the pool is meant to contain the subscribers. Killed
variants stay in the log with the killing country named.

The best five, one line each, are written for a non technical reader in
results/tournament/best_five.md. In brief: two funnel variants tie at
the top (with the monthly burden threshold at 5 percent, the monthly
line binds in every country, so the kit burden threshold stops
mattering); the two best comparison variants are the access pair and
electricity alone, both ridge fits without Zimbabwe; the best ranking
variant is equal weights. The combined model takes the winning settings
from each family: funnel tightness 1.851 on the log scale, with pools
of 2,058,054 households in Nigeria, 411,319 in Kenya, 211,147 in Ghana
and 13,979 in Rwanda, each above that country's actual subscribers;
the comparison error as quoted in Finding 3; Guinea ranking stability
0.877.

One disclosure the combined model inherits, found by the audit: the
tournament's funnel variants hold the capacity filter at 1.0 (always
open), while the main funnel uses documented open shares of about 0.81
for Nigeria and 0.77 for Kenya and a central 0.85 elsewhere. The
tournament pools are therefore larger than the main funnel's, its kill
rule is weaker, and its winning variant clears the Zimbabwe VSAT
category count of 86,488 (mostly Starlink but not Starlink only) by
only about 3.8 percent; at the main funnel's capacity value it would
not clear it. The combined model is reported with that weakness
attached, not repaired after the fact.

## Section 7: Zimbabwe, annexed

Zimbabwe's count is the POTRAZ VSAT category: 86,488 subscriptions at
31 March 2026, mostly Starlink but not Starlink only, never a pure
Starlink figure. It implies adoption of about 5,100 per million people
against 275 to 650 for the other four countries, a funnel conversion of
49.7 percent against 3.4 to 12.2 percent, and a growth pattern the two
diffusion curves cannot agree on. On the skeptic's ruling it is removed
from every headline set and kept here, labelled, because it is also the
hardest test the funnel floor rule faced: the central case pool of
173,959 households clears even this inflated count. Removing it costs
the comparison family one of five countries; keeping it in headlines
would cost more.

## Section 8: what was cut, and dead ends

- The funnel sensitivity ranking as a headline: cut by the skeptic as
  an arithmetic identity, kept only as per fix arithmetic.
- The funnel low case as a range for Rwanda and Zimbabwe: falsified,
  because actual subscribers already exceed it in both. The central
  case is untouched by this; the low case as a whole is too harsh,
  most likely in its combined affordability assumptions.
- Diffusion ceilings as numbers: not reported; several sit on their
  fitting bounds.
- Machine learning for the Guinea ranking: dropped, documented.
- The Guinea-Bissau out of sample test: remains underpowered (2 of 39
  sectors), recomputed and confirmed during this build.
- The ITU DataHub Guinea fixed broadband headline: not obtained (the
  ITU site returned access denied on 4 December 2026); the World Bank
  rate pulled instead is consistent with it and is labelled as
  consistency, not confirmation.
- A process failure of this build itself: data/inventory/
  SOURCES_TABLE.md was missing from the first Team A commit because a
  failed command upstream silently skipped its creation. The skeptic
  caught it; the file was restored the same night with its history
  noted inside it, not backdated.

## Section 9: what would change these answers

Every quantitative claim above rests on public proxies. The fields
that would replace them, all held only by Starlink, are the input
slots this study hands over: activations by area and month; active
terminals; churn with stated reasons; payment failures by method;
terminal supply and sold out periods by area; realised prices including
discounts and instalment uptake. The funnel's two widest ranges, seller
access and installation confidence, would collapse to measurements
with even a small field study; the instruments for that study are
designed in the scope document, section 7, and are post freeze work.

## Reproducibility

Every model script reruns end to end from the repo root with
.venv/bin/python src/models/<name>.py, and the audit verified that a
full rerun regenerates every results file byte for byte. The required
inputs are data/inventory/panel.csv (built by src/build_panel.py) and
data/processed/guinea_demand_surface_by_prefecture.csv. The audit
report is docs/AUDIT.md; its one failing check, the post launch
account ownership input in the readiness score, is disclosed in
Finding 3.
