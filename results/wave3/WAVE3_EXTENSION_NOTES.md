# Wave 3 extension notes: Loops S, 5 December 2026

Working paper under the overnight programme charter. Nothing here is
final before the 08:12 gate. These loops attack Wave 3; they do not
repeat it. Code: src/models/wave3_extension.py, rerunnable end to end.

SUPERSESSION, Loops T, 5 December 2026: the S1 tables in this
note were rerun on the corrected capacity base. Rwanda's central
is 7.76 percent (not 9.13) and Benin's is 5.65 percent (not
6.65); the rerun tables are in sensitivity_attack.csv and
sensitivity_biggest_mover.csv, and the correction section at the
end of this note governs over the S1 text where they differ.

SECOND SUPERSESSION, bridge loops into Wave 5, 5 December 2026:
the Rwanda central of 7.76 percent and the monthly threshold
swing of 7.76 to 32.03 in the Loops T correction are superseded.
Both were computed on 4,002 subscribers, the June 2026 point the
source file labels satellite subscriptions, not Starlink by name.
On RURA's Starlink named count of 3,969 (June 2026) the central
is 7.70 percent and the monthly threshold swing is 7.70 to
31.76. The correction now lives in the model input (an override
in src/models/wave3.py), and sensitivity_attack.csv and
sensitivity_biggest_mover.csv have been regenerated from it.
The only quotable Rwanda central is 7.70 percent.
Every number is dated 5 December 2026 and carries its basis. Terms:
a conversion is actual subscribers divided by the funnel's final
pool of households that clear every filter. A burden threshold is
the largest share of monthly household income the funnel allows a
cost to take before the household fails that filter.

## S1. Sensitivity attack on the unified funnel

Method. One parameter at a time, inside the ranges the programme
already uses: the funnel's own low and high ranges for the kit
burden threshold (10 to 25 percent of monthly income, kit spread
over 12 months plus the plan), the monthly burden threshold (5 to
15 percent), the income adjustment (0.6 to 0.8 of GDP per person)
and the Gini (0.35 to 0.45); the labelled ranges for seller access
(0.4 to 0.8) and installation confidence (0.5 to 0.9), which have no
public source; the payment basis switch (any account against mobile
money only, Findex 2024); capacity a tenth either way in the paused
markets and the full undocumented range (0.70 to 1.00) in Rwanda
and Benin; prices plus or minus 25 percent; and the flagged Benin
and Rwanda input ranges Wave 3 printed. Full table:
sensitivity_attack.csv. The attack script reproduces Wave 3's five
central conversions exactly before varying anything.

The biggest single mover, per country (swing in percentage points
between the two ends of the range):

| Country | Biggest mover | Conversion across its range | Central |
| --- | --- | --- | --- |
| Nigeria | monthly threshold | 3.50 to 6.85 | 3.50 |
| Kenya | monthly threshold | 3.44 to 12.55 | 3.44 |
| Ghana | monthly threshold | 7.01 to 35.77 | 7.49 |
| Rwanda | monthly threshold | 9.13 to 37.68 | 9.13 |
| Benin | kit threshold | 3.47 to 17.94 | 6.65 |

Three readings Wave 4 must carry:

1. The monthly burden threshold is an assumption with no
   willingness to pay study behind it anywhere in this programme,
   and it is the largest mover in four of five countries. In Ghana
   and Rwanda its swing is a one sided cliff. Loosening it from the
   central 10 percent to 15 percent barely moves either conversion
   (the kit line then binds and caps the pool), while tightening it
   to 5 percent collapses the pool about fivefold in Ghana and
   fourfold in Rwanda and yields conversions of 35.8 and 37.7
   percent that no one would print. Ghana's 7.49 and Rwanda's 9.13
   therefore rest on the 10 percent line, on its tight side. Benin
   is the mirror case: its binding line is the kit line, and the
   kit threshold swings its conversion by a ratio of 5.2.
2. The two unsourced multipliers cap the precision of every level.
   Seller access and installation confidence move each conversion
   by exactly their range ratios, 2.00 and 1.80, in every country,
   because they are plain multiplications at the end of the funnel.
   Together they can move any conversion by a factor of about 0.48
   to 1.71 around its central value. They cannot change the country
   ordering, and no conversion level should be quoted more
   precisely than that fence allows.
3. The technical looking inputs are not the problem. The Gini
   moves at most 0.56 points anywhere (0.07 in Ghana, 0.08 in
   Kenya). The income adjustment moves 1.16 to 6.32 points.
   Capacity, a tenth either way, moves at most 0.90 points in the
   paused markets: the honest pause correction changed levels once,
   when first applied, and is not a continuing fragility. Ghana's
   kit price moves its conversion by only 0.49 points, because the
   monthly line binds there; the Wave 3 price response finding
   survives inside the attack.

Fragile flags, named:

- Rwanda 9.13 percent is the most fragile central number in the
  set. Monthly threshold ratio 4.1, kit threshold ratio 4.0, and
  its payment rates are the panel's oldest (Findex 2017: any
  account 50.0 percent, mobile money 31.1 percent); the payment
  basis switch alone swings it 5.55 points, to 14.68.
- Benin 6.65 percent rests on the kit threshold and on November
  2023 launch prices (Agence Ecofin) carried against a September
  2026 subscriber count. No Benin price after launch is on file.
  Its flagged exchange rate range moves it 5.62 to 8.05 and its
  household size estimate (4.5 to 5.2 against the central 4.8)
  moves it 6.09 to 7.18.
- Ghana 7.49 percent rests on the monthly threshold, and on the
  capacity share below. On every other input it is the most robust
  of the three higher converters.
- Nigeria and Kenya are the robust pair. No single variation moves
  Nigeria more than 3.35 points; Kenya's one large swing is the
  same monthly threshold cliff.

Correction on the capacity share, priced. Wave 3's central file
prints a capacity open share of 1.0 for Rwanda and Benin, but the
funnel code, given no documented entry for either, applied the
central case's undocumented capacity value of 0.85. The printed
conversions already carry that 15 percent haircut; the file does
not say so. At an effective share of 1.00 the conversions would be
Rwanda 7.76 and Benin 5.65; at 0.70, Rwanda 11.09 and Benin 8.07.
Wave 4 either prints the effective share beside the pause share or
quotes Rwanda as about 7.8 to 9.1 percent and Benin as about 5.7
to 6.7 percent on this input alone.

## S2. The Ghana fibre filter, second version

The filter, stated as a usable rule. A household that already has
home fibre available at its building is able but not available: it
has a substitute at a lower first year cost (Wave 1 Loop B: first
year cash for Starlink runs 2.2 to 2.9 times the fibre alternative
where fibre exists). The filter removes such households from the
final pool:

adjusted pool = pool x (1 minus slice share x overlap),

where the slice is the part of the pool living in the fibre served
city, and the overlap is the share of that slice with fibre at the
building or on the street. To run it properly a market needs three
inputs: the city's share of the pool, fibre subscriptions in the
city, and homes passed in the city. The subscription based overlap
(subscriptions in the slice divided by the pool in the slice,
capped at 1) and the homes passed based overlap bound each other.

Ghana on the grid (fibre_filter_v2.csv). At the flagged Accra
slice share of 0.40 (the panel note puts Greater Accra at about 40
percent of subscribers, not of the pool; the grid also runs 0.30
and 0.50): overlap 0.50 gives conversion 9.36 percent, 0.70 gives
10.40, 0.85 gives 11.34, 1.00 gives 12.48, against 7.49 unfiltered.
The subscription based overlap hits the cap: Accra fibre
subscriptions of roughly 168,000 (about 64 percent of the national
261,938, NCA Q4 2025, from Wave 1 Loop E1) stand against an Accra
pool slice of about 121,000. The homes passed based bound from
Loop E1 is 70 to 100 percent. Both routes put Ghana's filtered
conversion at about 10.4 to 12.5 percent, inside the reference
case band. What the filter changes in the Ghana reading: Ghana
stops being a paused giant that converts at 7.49 and becomes a
market whose capital is largely fibre served and whose remaining
pool converts like a reference case. After the filter, Ghana's
residual gap is mostly the monthly threshold fragility of S1, not
fibre and not pauses.

Guinea on the same shape. The filter can only bite in Conakry:
the seven licensed providers in ARPT's tariff observatory (Loop N)
sell fibre or local radio loop in Conakry only, at 380,000 to
800,000 GNF a month for shared residential unlimited. Conakry
holds 107,903 of the 288,708 able households in the Loops P area
pool, a slice share of 0.374. At overlaps of 0.50, 0.70, 0.85 and
1.00 the Guinea pool falls to 234,756, 213,176, 196,990 and
180,805, and the rental led scenario's year 3 subscribers at the
Wave 3 ramp of 6 percent fall in proportion, from 17,322 to about
14,100, 12,800, 11,800 and 10,850. The fence is sharp: Guinea's
overlap is unmeasured and cannot be bounded tonight, because no
source publishes Guinean fibre subscriber counts by provider (the
observatory publishes prices, not counts; the national fixed total
of 14,409 subscriptions at end 2025 counts every technology). The
named input that makes the filter usable in Guinea is provider
level fixed subscriber counts, which ARPT holds. Until then the
Guinea simulation should be quoted on the unfiltered pool with
this grid printed beside it, exactly as the census band is.

## S3. The Guinea simulation under both attacks

Attack one, the census band (Loops R). The Loops R band was built
on the national pool build (central 240,716; consistent census
scenarios about 224,000 to 300,000). Carrying its factors onto the
area pool the simulation runs on (288,708) is a labelled scaling,
not a rebuild. Year 3 subscribers (guinea_simulation_stress.csv):

| Pool variant | S1 rental led | S2 instalment led | S3 outright first |
| --- | --- | --- | --- |
| Area pool central, 288,708 | 17,322 | 11,548 | 8,084 |
| Census band low, scaled to 268,740 | 16,124 | 10,750 | 7,525 |
| Census band high, scaled to 360,062 | 21,604 | 14,402 | 10,082 |
| Mobile money only, scaled to 206,907 | 12,414 | 8,276 | 5,793 |
| Census low and mobile money, 192,598 | 11,556 | 7,704 | 5,393 |

No scenario dies on the census band and the ordering never
changes: the band moves every scenario by about minus 7 percent to
plus 25 percent. Basis fence: Wave 3 Loop W3-G quoted about 10,350
rental subscribers on the mobile money pool by applying the ramp
to the national build's 172,513 directly; this table scales the
area pool instead and gets 12,414. Both are printed; the
difference is the pool build, not the ramp.

Attack two, the rental margin kill condition, refined. The rental
variant's operator subsidy is about 2,860,000 GNF per subscriber
(legal Mini landed cost on the sea freight restatement minus the
activation fee) against a blended monthly price of 530,831 GNF.
Months of contribution to recover it: 26.9 at a 20 percent gross
margin, 21.6 at 25, 18.0 at 30, 13.5 at 40, 10.8 at 50. Wave 3's
grid put the kill line between 20 and 30 percent; the continuous
line is a margin of about 22.5 percent, at which recovery takes
exactly 24 months. Below about 22.5 percent the rental led
scenario does not recover its kit cost inside a 24 month horizon;
above it, it does, with only 2.4 months of slack at 25 percent.
One fence the threshold table cannot see: it assumes the average
subscriber stays; a renter who leaves early takes the unrecovered
kit cost with them, and no Guinea churn figure exists to price
that. The margin itself remains an empty slot only Starlink holds
(unit_economics_empty_slots.csv).

Verdict. The scenario that survives both attacks outright is S2,
the instalment led scenario. Its Mini instalment recovers in 2.6
to 6.5 months and its Standard instalment in 3.5 to 8.8 months
across the whole margin grid, so no tested margin kills it, and
the census band only scales it. S1, the rental led scenario,
survives the census band at every point and leads on subscribers
in all of them, but survives the margin attack only conditionally,
on a margin of about 22.5 percent or more that the programme
cannot verify. S3 survives both attacks trivially, because it
carries no operator subsidy for a margin to kill, and delivers the
fewest subscribers in every variant. All three scenarios still die
together on the unnegotiated printed VSAT spectrum heading (19.8
to 24.1 percent of year 3 subscription revenue, Wave 3 section
10); that kill condition does not depend on strategy and is not
relaxed by anything in these loops.

## S4. Nigeria's range: it stands, and here is the exact input

The range is a payment basis artefact (Wave 3 Loop W3-H): on any
account ownership (63.3 percent, Findex 2024) Nigeria converts at
3.50 percent; on mobile money ownership only (32.8 percent) at
6.75 percent. Because the payment filter is a single multiplication
after affordability, conversion is a smooth function of the
effective payment access rate (nigeria_payment_basis.csv): at an
effective rate of 40 percent the conversion is 5.53, at 45 percent
4.92, at 50 percent 4.43, at 55 percent 4.02.

Tonight's evidence on which basis is closer, all dated and none of
it decisive. Starlink's Nigerian checkout is card based. At the
January 2023 launch, with international transactions on naira
cards suspended, Starlink itself pointed Nigerian buyers to
virtual dollar card platforms (Payday and Barter) funded from
naira (Nigeria Communications Week, reporting the launch period
announcement). Guides dated 2026 still describe the same shape:
payment by an international or USD enabled debit or credit card
through Starlink's own site or app, with authorised resellers as
the local route, paying in naira by transfer and renewing on the
customer's behalf (DataGram Nigeria, 2026; Elowise, 2026). No
source found tonight states that Starlink Nigeria's checkout
accepts a mobile money wallet directly; Starlink's own support
text lists mobile money only as a method that depends on the
region. Two facts cut against reading the mobile money bound as
the truth: Nigerian fintech wallets issue virtual cards their
holders can pay with, so a mobile money only household is not
automatically unable to complete a card checkout; and the
reseller channel accepts naira transfer, bypassing the card
filter for the kit, though the monthly renewal still rides on a
card or on the reseller. The effective rate therefore sits
strictly inside the range, and public data cannot say where.

The range cannot be narrowed tonight. The exact input that
narrows it is one of two things, both held by Starlink or by a
survey, neither public: (1) Starlink Nigeria's payment completion
mix, the share of successful first payments and renewals by rail
(bank card, virtual card funded from a wallet, reseller paid by
transfer), which converts the basis question into a weighted
rate; or (2) a checkout completion survey of Nigerian able
households, asking which instrument each household could actually
complete a Starlink payment with, which measures the effective
rate directly. A partial public narrowing exists in principle in
Findex microdata (the overlap between mobile money only holders
and virtual card holders), but the microdata are not in this repo
and the cross tab is not published. Print rule for Wave 4 and the
synthesis: Nigeria's conversion is quoted as 3.5 to 6.8 percent
with the payment basis printed, or not quoted at all. The sentence
"the paused giants convert at about 3.5 percent" survives for
Kenya only, as Wave 3 already ruled.

## What Wave 4 inherits from Loops S

1. The monthly burden threshold is the funnel's weakest load
   bearing assumption. Any strategy number built on a pool should
   be stress printed at the 5 percent threshold for Ghana, Rwanda
   and Kenya, or carry the S1 fence.
2. Ghana, fibre filtered, converts at about 10.4 to 12.5 percent:
   a reference case with a fibre served capital, not a paused
   giant. The filter formula and its three named inputs are the
   usable form; Guinea's version waits on ARPT provider counts.
3. The Guinea scenario ranking survives the census band intact;
   the instalment led scenario is the only one that survives both
   attacks outright; the rental led scenario's kill line is a
   gross margin of about 22.5 percent, refined from the grid.
4. Nigeria is quoted as a range with its basis, 3.5 to 6.8
   percent, until Starlink's payment mix or a completion survey
   exists. Both are named inputs, not research tasks for public
   data.
5. The capacity share correction for Rwanda and Benin (effective
   0.85, printed 1.0) must be fixed or fenced wherever Wave 3's
   central file is quoted.

## Correction, Loops T, 5 December 2026 (about 00:35 Cairo): the capacity discrepancy is fixed, not fenced

The S1 correction above is now resolved in code. Root cause:
wave3.py run_with_capacity passed an empty documented map whenever
the pause exposure open share was 1.0, so funnel.capacity_rate fell
back to the central case's undocumented capacity value of 0.85 for
Rwanda and Benin. The fix passes the documented share always.
Rerun results, exact: Rwanda final pool 43,821 to 51,554 and
conversion 9.13 to 7.76 percent; Benin final pool 46,091 to 54,225
and conversion 6.65 to 5.65 percent. Nigeria, Kenya and Ghana do
not move. Zimbabwe keeps its labelled 0.85 and stays annexed.
Consequences Wave 4 must carry: every quote of Rwanda 9.13 or
Benin 6.65 from Wave 3 or from the first Loops S run is superseded;
the corrected centrals are Rwanda 7.76 and Benin 5.65. The S1
sensitivity tables are rerun on the corrected base
(sensitivity_attack.csv, sensitivity_biggest_mover.csv): Rwanda's
monthly threshold swing is now 7.76 to 32.03 and Benin's kit
threshold swing is now 2.95 to 15.25 across the tested ranges; the
fragility readings in S1 stand in direction. The old S1 sentence
quoting Rwanda as about 7.8 to 9.1 and Benin as about 5.7 to 6.7
on the capacity input alone is retired: 7.76 and 5.65 are now the
centrals, and 0.70 capacity remains a stress (11.09 and 8.07).
One side effect of the rerun: Ghana's pause aware diffusion
ceilings moved in the fourth significant figure only (logistic
6,632,190,765 to 6,633,516,739; bass 1,138,804 to 1,138,771), a
fitting jitter, not a finding; those ceilings were already flagged
never to quote bare.
