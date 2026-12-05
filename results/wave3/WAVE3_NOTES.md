# Wave 3 results note: the model rebuild, 5 December 2026

Working paper under the overnight programme charter. Nothing here is
final before the 08:12 gate. Code: src/models/wave3.py, rerunnable end
to end from the repo root. Every number below is dated 5 December 2026
and carries its basis.

SUPERSESSION, Loops T, 5 December 2026: the Rwanda and Benin
central conversions printed in the body of this note (9.13 and
6.65 percent) are superseded. The corrected centrals are Rwanda
7.76 and Benin 5.65 percent. See the correction section at the
end of this note before quoting any number from it.

SECOND SUPERSESSION, bridge loops into Wave 5, 5 December 2026:
the Rwanda central of 7.76 percent in the Loops T correction is
itself superseded. It was computed on 4,002 subscribers, the June
2026 point the source file labels satellite subscriptions, not
Starlink by name. RURA's own June 2026 count names 3,969 Starlink
subscriptions, and on the pool of 51,554 that gives 7.70 percent.
The correction now lives in the model input (an override in
src/models/wave3.py), not only in the output file, and the
regenerated unified_funnel_central.csv carries 3,969 and
7.70 percent. The only quotable Rwanda central is 7.70 percent.
Benin 5.65 percent is unchanged.

## 1. One funnel now, with the capacity filter honestly set

The old tournament held the capacity filter at 1.0 (always open) in
all 120 funnel variants while the main funnel used documented open
shares. That made the tournament winner a different model from the
main funnel, and its winning pool cleared Zimbabwe's inflated VSAT
category count by only about 3.8 percent. The unified rerun runs one
grid of 108 variants through the main funnel code itself, with the
capacity filter set per country from pause_exposure.csv (open share
equals 1 minus capacity pause exposure): Nigeria 0.786, Kenya 0.778,
Ghana 0.471, Rwanda 1.0, Benin 1.0. Only 4 of 108 variants die on the
falsification rule (pool below actual subscribers somewhere), against
15 of 120 in the old tournament, because the honest capacity filter
shrinks pools toward reality instead of inflating them. The tightest
surviving variant (kit burden 10 percent, monthly threshold 5 percent,
income adjustment 0.6, Gini 0.40) has tightness 1.279 on the log
scale, against 1.851 for the old capacity blind winner. The two
models are now one model, and the old winner is retired (section 8).

Central case conversion, unified funnel (unified_funnel_central.csv):
Nigeria 3.50 percent, Kenya 3.44 percent, Ghana 7.49 percent,
Rwanda 9.13 percent, Benin 6.65 percent. Two of these moved for
reasons that are findings, not noise. Ghana's conversion nearly
doubled against the old 4.1 percent because its pool now carries the
Greater Accra pause: the same subscribers against a smaller honest
pool. Rwanda's fell from 12.2 percent because it is now priced with
its real June 2026 prices instead of borrowed medians, and its
capacity is no longer docked for a pause it never had.

Attack on the new inputs, run before believing them: Benin's flagged
estimates (household size 4.5 to 5.2, exchange rate 550 to 650 CFA per
USD) move its conversion between 5.2 and 8.8 percent; Rwanda's
flagged exchange rate (1,300 to 1,600 RWF per USD) moves its
conversion between 7.4 and 11.8 percent. The robust statement across
all attacks: the two reference cases (no documented pause) convert
at roughly 5 to 12 percent, the paused giants at about 3.5 percent.
And one attack bit inside the build itself: Zimbabwe's pause
exposure of 0.947 is an open ended upper bound, and used as a
capacity share it cut the Zimbabwe pool below its own subscriber
count, which is impossible. Upper bound exposures are not capacity
shares; Zimbabwe keeps the labelled 0.85 undocumented value and stays
annexed. Botswana has the same disease and stays out of the funnel.

## 2. Price response, country by country

Event readings (price_response_events.csv). No clean price elasticity
exists in this data, and the file says why per event: Kenya's August
2024 package (kit promotion, rental launch, cheap 50 GB plan in one
season) doubled the base in a quarter, with the pieces inseparable;
Nigeria's October 2024 rise was reversed by the regulator inside the
sales halt, and its approved May 2025 rise landed inside the
reopening. The one clean reading is a control style one: Kenya's
base fell 10.9 percent in a freeze quarter with no price move at all.

Model arithmetic (price_response_model.csv, labelled assumptions,
not measured elasticities): a 25 percent monthly price cut lifts the
pool by 44.0 percent in Ghana, 38.8 in Rwanda, 30.2 in Kenya, 29.5 in
Benin and 16.0 in Nigeria; a 25 percent kit cut lifts it by 33.4
percent in Benin, 28.2 in Rwanda, 15.8 in Kenya, 13.6 in Nigeria and
0.0 in Ghana. Ghana's zero is the old finding reproduced in the new
model: in Ghana the monthly line binds, so the kit line does not
matter until the monthly price moves. Which price hurts is a country
question; Wave 3 confirms it on the rebuilt model.

## 3. The conversion gap, staged and bounded

conversion_gap_stages.csv prints every stage public data can size:
fibre overlap in the three capitals (bounded, flagged estimates),
pause exposure (measured), churn (lower bound measured at 9 to 11
percent of the base in bad quarters), the Nigerian waitlist stock
(tens of thousands of deposits, bounded), and Guinea's seller count
(9 to 10 advertised sellers, all in Conakry, a floor). The remainder,
trust, account ownership value, installation confidence and simple
preference, is bounded as one bundle and never split: after the
measured stages, central conversion of 3.4 to 9.1 percent across the
six observed markets is what the bundle has to explain, and any exact
percentage split would be invented.

## 4. Unit economics: threshold tables, no single margin

unit_economics_thresholds.csv replaces every single margin
assumption. It prints, per Guinea variant, the months of subscription
contribution needed to recover the operator subsidy at gross margins
of 20, 30, 40 and 50 percent. The Mini instalment at the measured
PAYGo loss rate of 28.5 percent recovers in 2.6 to 6.5 months across
the whole margin grid, so that recommendation survives any margin in
the grid. The rental variant's recovery runs off the table at low
margins (its subsidy is the kit itself), which is the honest price
of the only variant that makes day one genuinely small.
unit_economics_empty_slots.csv names the six empty slots (margin,
churn, acquisition cost, support cost, negotiated spectrum heading,
homologation classification) with the owner of each. The strategy
file's unverified 50 percent margin is used nowhere in Wave 3.

## 5. Readiness test: rerun clean, failed again, retired

The form was frozen in writing and committed before the rerun
(readiness_frozen_form.md, commit fba9a5e). Account ownership is now
the latest Findex round strictly before each launch year (2021 round
for the 2023 launchers, 2017 for Rwanda). Result:
separation AUC 0.333 against the 0.70 pass mark; timing correlation
plus 0.420 against minus 0.30 or stronger. The clean rerun reproduces
the contaminated test's failure almost exactly, which settles the
question the contamination left open: the failure was never the
input's fault. The readiness score is retired. No third version is
to be built. The finding the two failures together support stands:
launch order tracks licensing and company choice more than market
readiness as publicly measured.

## 6. Growth curves, pause aware: they survive as timing, not levels

diffusion_pause_aware_fits.csv. Kenya, refitted on Starlink only
points with open windows only, improves where it matters: the
backtest error on the last two counts falls from 13 to 17 percent
(old build, category contaminated points, all windows) to 6.1 to
6.7 percent. That is quotable as a backtest, with its basis printed.
Nigeria has only 3 open points, so its fits run on all points and
stay weak (open point error about 30 percent). Ghana's logistic
ceiling fits at 6.6 billion, an absurdity the ceiling warning exists
for: with 2 open points of 5, Ghana's curves are a timing argument
only. Benin's logistic fits its six published counts within 1.9
percent, but time there runs from the first published count, not
from launch, so it describes the reported series, not the market's
first 18 months. Q8's answer: the curves survive pause aware
training as a timing and backtest instrument for Kenya, and stay a
timing argument only everywhere else. Ceilings are not quoted.

## 7. Guinea entry simulation, three scenarios

guinea_entry_simulation.csv, on the Loop P1 able pool of about
288,700 households (Mini on Lite, any account). Subscribers at the
end of year 3: rental led 17,322; instalment led 11,548; outright
and institutional first 8,084. Cumulative three year subscription
revenue: 147.1, 81.0 and 61.3 billion GNF on the stated ramps. The
ramps are labelled assumptions anchored on the reference cases
(Benin's roughly 6.65 percent conversion in about three years with
no toolkit; Kenya's instalment non acceleration), and the file
prints its empty slots: power bundle margin, institutional price
per site, churn inside the net ramps, and the homologation
classification that would kill every scenario at about 3,000,000
GNF per kit on the strict reading. The stress column prices the
printed VSAT spectrum table at 1,000,000 GNF per terminal per year:
by year 3 of the rental scenario it reaches 17.3 billion GNF a year,
about a fifth of that year's subscription revenue, which is the
arithmetic form of the finding that a negotiated spectrum heading
is a launch condition.

## 8. Dead models register

- The capacity blind tournament winner (tightness 1.851, capacity
  held at 1.0): killed by the unified rerun. Replacement: the
  unified grid and its tightest survivor at 1.279.
- Rwanda on borrowed median prices: killed by the real June 2026
  price file. Replacement: real prices, flagged exchange rate,
  conversion 9.13 percent with an attack range of 7.4 to 11.8.
- The readiness score, both versions: killed by the clean rerun
  under a frozen form. Replacement: none. The licensing and company
  choice sentence is the finding.
- The Ghana never paused control: already dead from Loop H1; Wave 3
  buries it in the models, where Ghana now runs as a paused market
  with open share 0.471.
- Kenya growth curves on satellite category points: killed by the
  Wave 2 correction. Replacement: Starlink only series, backtest
  6.1 to 6.7 percent.
- The single 50 percent gross margin: killed as an input.
  Replacement: threshold tables plus named empty slots.
- Diffusion ceilings as numbers: still dead, reconfirmed by the
  Ghana fit at 6.6 billion.

## 9. Continuation loops after the first Wave 3 build

Loop W3-A, comparison rerun on Wave 2 data (comparison_wave3_loocv.csv).
Eight countries now carry counts (Benin, Botswana and Cabo Verde
added; Zimbabwe both ways). Adding pause exposure to the access pair
does not improve the leave one country out error; without Zimbabwe
it makes it worse (mean absolute error 0.905 log points for the
access pair against 1.219 with pause added, ridge alpha 1). Pause
exposure is a within country timing and level fact, not a cross
country predictor, and the synthesis must not use it as one. Two
outliers are printed, not smoothed: Cabo Verde at about 8,291
subscribers per million (derived from a published share, small
island market) and Botswana at about 3,203 per million on its March
2025 point (secondary). Both sit far above the five original
countries and neither is explained by the access pair.

Loop W3-B, fibre served filter prototype for Ghana
(ghana_fibre_filter_prototype.csv). Removing 70 to 100 percent of a
Greater Accra sized slice (40 percent of the pool, flagged share)
lifts Ghana's conversion from 7.49 percent to 10.4 to 12.5 percent,
inside the reference case band. The capital city fibre overlap is
therefore large enough, on its own bounds, to move Ghana from the
paused giant band toward the reference band; the filter belongs in
the funnel before any capital city pool is quoted, and building it
properly needs a city level pool split that public data does not
publish. Named slot.

## 10. Second attack round

Reproducibility: both Wave 3 scripts and the Guinea ranking script
were rerun end to end; git status showed no changed file, so every
Wave 3 output regenerates byte for byte from the committed inputs.

Simulation attack: halving every scenario ramp halves cumulative
revenue (147.1 to 73.6 billion GNF in the rental scenario) and every
scenario still covers the 500,000,000 GNF licence counterpart inside
year 1 revenue. The printed VSAT spectrum stress reaches 19.8 to
24.1 percent of year 3 subscription revenue in all three scenarios,
so the stress conclusion does not depend on which strategy is
chosen: the negotiated heading is a launch condition under all of
them.

Low case falsification, rerun on rebuilt inputs: the funnel low case
still falls below actual subscribers in Ghana (19,489 against
22,706) and in Rwanda (2,328 against 4,002, now on real prices, so
the falsification is stronger than the one in RESULTS.md, which ran
on borrowed prices). It clears Nigeria, Kenya and Benin. Verdict
unchanged and widened: the low case as a whole is too harsh, most
likely in its combined affordability assumptions, and no low case
range may be quoted for Ghana or Rwanda.

## 11. Loop W3-C: the simulation at prefecture level

guinea_simulation_prefectures.csv rebuilds the rental led scenario
per prefecture from the Loops Q pool and power file. Conakry alone
carries 6,474 of the 17,376 year 3 subscribers; the next prefectures
(Siguiri 1,146, Kankan 687, Boke 621, Dubreka 570) are an order of
magnitude smaller, which is the town sequencing shape Wave 4 needs.
Power bundle revenue at the labelled attach shares (100 percent in
full power prefectures, 50 percent hybrid, 25 percent grid first)
totals about 19.8 billion GNF across the first three years of
buyers, against a year 3 subscription run rate of about 110.7
billion GNF a year: the bundle is a real second product, roughly a
seventh of subscription revenue on these assumptions, and in the 19
full power prefectures it is not optional. Two fences: the
prefecture pool allocation sums to 289,596 against the area build's
288,708 (a rounding and allocation difference of 0.3 percent between
two Loop P and Q builds, printed here rather than smoothed), and
the uniform 6 percent ramp is a modelling choice, because no
prefecture level conversion evidence exists.

## 12. Loop W3-D: what the capacity lie was worth, in pools

Old combined model pools (RESULTS.md, capacity held open in the
tournament): Nigeria 2,058,054, Kenya 411,319, Ghana 211,147,
Rwanda 13,979. Unified central pools: Nigeria 2,819,438 (higher,
because the central case is looser than the old winner on other
settings), Kenya 802,809, Ghana 303,288, Rwanda 43,821. The honest
comparison is at the tight end: the unified grid's tightest survivor
pools are Nigeria 1,086,705, Kenya 144,865, Ghana 40,570, Rwanda
6,480 and Benin 10,952, each still above its country's subscribers.
Ghana's tightest honest pool is a fifth of the old combined pool;
most of that difference is the Accra pause the old model assumed
away. The tightest variant is an edge of the grid, not a headline:
the central case stays the quotable pool, and the grid exists to
show how far the pool can honestly be pushed down before it breaks
against reality. Guinea simulation sensitivity on the Loop O2 pool
variants: at the same 6 percent year 3 ramp, the rental scenario
yields 23,790 subscribers on the loose pool (396,500), 17,322 on
the central pool and 4,404 on the strict pool (73,400). The pool
width, not the ramp, is the simulation's largest uncertainty, and
Wave 4 should quote the range, not the central row.

## 13. Loop W3-E: the ranking rewards power, and that cuts against unmet need

ranking_power_check.csv joins the Guinea prefecture ranking to the
HREA electricity reliability table. The ranking score correlates
with prefecture electricity reliability at Spearman 0.681. Part of
that is mechanical (the ranking rewards market size and measured
presence, and Conakry has both power and people), but the direction
matters for Wave 4: a ranking built on measured activity
systematically ranks dark prefectures down, while the unmet need
argument ranks them up. The ranking stays what it always was, a
ground check queue, and this correlation is one more reason the
ground check protocol starts with Gaoual, a dark prefecture the
variants cannot place, rather than with the ranking's own top rows.

## 14. Loop W3-G: the rental variant's kill condition, priced

The threshold table gives the rental variant an exact fence. The
operator carries about 2,860,000 GNF of kit cost per rental
subscriber (legal Mini landed cost on the sea freight restatement,
minus the activation fee). At a 20 percent gross margin the
contribution needs 26.9 months to recover it, beyond a 24 month
horizon; at 30 percent it recovers in 18.0 months; at 50 percent in
10.8. So the rental led scenario, the only one that makes day one
genuinely small, is viable exactly when the true margin is at or
above about 30 percent, and the margin is an empty slot only
Starlink can fill. That is the sharpest form Wave 3 can give the
question: the strategy's lead variant and its kill condition are
the same number. A second fence on the simulation: on the mobile
money only pool (about 172,500 households, Loop O2) instead of the
any account pool, the rental scenario's year 3 subscribers fall
from 17,322 to about 10,350, because in Guinea the payment filter
is a real filter, not a formality.

## 15. Loop W3-H: Nigeria's gap is partly a payment basis artefact

The central funnel counts payment access on any account ownership.
Nigeria's mobile money ownership is 32.8 percent against 63.3
percent for any account (Findex 2024), the widest split in the set.
Recomputing the central case on the mobile money basis: Nigeria's
pool falls to 1,461,423 and its conversion rises to 6.75 percent,
near the reference band, while Kenya (3.44 to 3.54 percent) and
Ghana (7.49 to 7.77) barely move. Which basis is right depends on
which rails Starlink Nigeria actually accepts and completes on,
which is a named empty slot (payment failures by method, RESULTS.md
section 9). Until it is filled, Nigeria's conversion must be quoted
as a range, 3.5 to 6.8 percent, with the basis printed. The
continental sentence "the paused giants convert at about 3.5
percent" survives for Kenya and becomes a range for Nigeria.

## Correction, Loops T, 5 December 2026: Rwanda and Benin capacity

The central conversions printed earlier in these notes for Rwanda
(9.13 percent) and Benin (6.65 percent) carried an undocumented
capacity value of 0.85 while the central file printed an open share
of 1.0. Fixed in src/models/wave3.py and rerun: Rwanda 7.76
percent, Benin 5.65 percent. All other central conversions are
unchanged. See WAVE3_EXTENSION_NOTES.md, Loops T correction.
