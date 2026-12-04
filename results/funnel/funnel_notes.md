# Funnel model notes

Written 2026-12-04. Model code: src/models/funnel.py. Outputs:
funnel_by_country.csv (central case), funnel_ranges.csv (low and high
cases), sensitivity.csv (one fix at a time).

## What this model does, in plain English

Start with every household in a country. Then pass the households
through seven filters, in a fixed order. Each filter keeps only the
households that clear it. The count left at the end is called the final
pool. The final pool is an upper bound: the most households that could
buy and use the service if every rate and assumption in the model held.
It is not a forecast of how many households will buy.

The seven filters, in order:

1. Electricity access. A household needs power to run the kit. Sourced
   rate from the country panel (World Bank value at launch year).
2. Kit affordability. Can the household carry the kit cost? Method and
   assumptions below.
3. Monthly affordability. Can the household carry the monthly plan on
   its own? Method and assumptions below.
4. Payment access. Does an adult in the household have a way to pay that
   a seller can accept? Sourced Findex rates from the panel (account
   ownership in the central case; the low case counts mobile money
   accounts only).
5. Seller access. Can the household actually reach a seller? No public
   source exists for this. Labelled range 0.4 to 0.8, central 0.6.
6. Capacity availability. Was sign up open, or was the country paused?
   Built from the pauses file. Nigeria and Kenya each have 241
   documented pause days, which gives an open share of about 0.81 for
   Nigeria and about 0.77 for Kenya over the months to their latest
   subscriber counts. Countries with no documented pause use a labelled
   range of 0.70 to 1.00, central 0.85.
7. Installation confidence. Can the household get the dish placed and
   working without repeated paid help? No public source exists for
   this. Labelled range 0.5 to 0.9, central 0.7.

## The affordability method, stated exactly

Household income is modelled as a lognormal distribution. A lognormal
distribution is a spread of incomes where most households sit below the
average and a smaller number of richer households pull the average up.

Mean household monthly income is approximated as GDP per person times
household size times an income adjustment factor of 0.7 (varied 0.6 to
0.8), divided by 12. The spread comes from a Gini assumption of 0.40
(varied 0.35 to 0.45), because no sourced Gini is in the data. The Gini
is a standard measure of income inequality that runs from 0, where
every household earns the same, to 1, where one household earns
everything.

A household passes kit affordability if the kit cost, spread over 12
monthly payments, plus the monthly plan, takes no more than 15 percent
of monthly income (threshold varied 10 to 25 percent). A household
passes monthly affordability if the monthly plan alone takes no more
than 10 percent of monthly income (varied 5 to 15 percent).

Every one of these is a labelled assumption, never a finding: the
adjustment factor of 0.7, the Gini of 0.40, the 15 percent kit
threshold, the 10 percent monthly threshold, and the 12 month spread of
the kit cost.

Kit and monthly affordability both rest on the same household income,
so the model does not multiply them as if they were two separate
chances. A household passes both when its income clears the higher of
the two income lines. In most countries here the kit line is the
higher one, so the monthly filter removes few or no further
households. Ghana is the exception: its monthly plan is expensive
enough that the monthly line sits above the kit line, so in Ghana the
monthly plan, not the kit, is the binding affordability filter.

## Prices used, and their dates

Observed countries use the panel snapshot prices, checked against
Starlink order pages on 2026-06-16: Nigeria kit 406.90 dollars and
monthly 39.31 dollars; Kenya kit 386.82 dollars and monthly 50.39
dollars; Ghana kit 386.79 dollars and monthly 72.64 dollars; Zimbabwe
kit 389 dollars and monthly 50 dollars.

Rwanda has no price in the panel or the prices file. The model uses
the median kit and monthly snapshot prices of the other four observed
countries (kit 388 dollars, monthly 50.19 dollars). That is an
estimate, flagged in the output files, and Rwanda results should be
read with that warning attached.

Guinea scenario: Guinea has no licence and no price. The scenario uses
the Guinea-Bissau launch prices held in the panel for Guinea-Bissau
(kit 400 dollars, monthly 63.16 dollars, at the Guinea-Bissau launch on
2025-06-19). This is an anchor for a scenario, never a Guinea price.
Guinea and Guinea-Bissau are different countries and are never
conflated in these outputs.

One timing caution, added after the 4 December 2026 audit: the prices
are a single snapshot from 2026-06-16, while the subscriber counts
below are dated from 2025-12-31 to 2026-06-30. Ghana's count predates
the price snapshot by about six months and Zimbabwe's by about three
months, so affordability in those two countries is measured at prices
recorded after the counts were taken. The direction of any error this
creates is unknown, because prices moved in both directions across
2025 and 2026 in the documented record.

Subscriber counts are the latest regulator counts in the panel:
Nigeria 98,642 at 2026-06-30; Kenya 27,616 at 2026-06-30; Ghana 22,706
at 2025-12-31; Rwanda 4,002 at 2026-06-30; Zimbabwe 86,488 at
2026-03-31. The Zimbabwe count is a regulator VSAT category that is
mostly Starlink but not Starlink only, and the Rwanda count is labelled
satellite subscriptions and not Starlink by name. Both warnings travel
with the numbers.

## Central case results

Final pool against actual subscribers:

| Country | Final pool, central case | Actual subscribers | Pool divided by actual |
|---|---|---|---|
| Nigeria | 2,892,647 | 98,642 | about 29 times |
| Kenya | 798,450 | 27,616 | about 29 times |
| Ghana | 547,334 | 22,706 | about 24 times |
| Rwanda | 32,781 | 4,002 | about 8 times |
| Zimbabwe | 173,959 | 86,488 | about 2 times |
| Guinea scenario | 53,736 | none, no licence | not applicable |

The ratio of actual subscribers to the final pool is called the
conversion rate in the sensitivity file. It runs from about 3.4
percent in Nigeria to about 49.7 percent in Zimbabwe. Zimbabwe stands
out: half of its modelled pool already subscribes, which suggests the
model pool for Zimbabwe may be too small, its subscriber count may be
inflated by the wider VSAT category, or both. The model does not choose
between those readings.

## Validation: the floor test

Rule: the final pool must be larger than actual subscribers in every
observed country. Result: the central case passes in all five observed
countries. No filter was tuned to make it pass.

One warning belongs beside that pass. In the low case, where every
labelled assumption is set at its harsh end at once, the final pool
falls below actual subscribers in Rwanda (1,337 against 4,002) and in
Zimbabwe (16,245 against 86,488). Read plainly, the low case taken as a
whole is too harsh for those two countries. The affordability
assumptions are the most likely cause, because the low case combines
the lowest income adjustment (0.6), the widest income spread (Gini
0.45) and the tightest thresholds (10 percent for the kit line, 5
percent for the monthly line) at the same time. The low case is kept as
published, because changing it to pass would be silent tuning.

## Which filter removes the most households

Nigeria, central case: electricity removes the most households in
absolute terms, about 17.68 million of 45.58 million households,
because the sourced access rate is 61.2 percent. Kit affordability is
second, removing about 14.39 million of the households that remain, a
51.6 percent cut at that stage, the largest share cut of any filter in
Nigeria.

Guinea scenario, central case: electricity also removes the most in
absolute terms, about 1.14 million of 2.46 million households, on the
sourced access rate of 53.8 percent. Kit affordability is again the
largest share cut, removing about 905,000 of the 1.32 million
households that remain, a 68.4 percent cut at that stage. Payment
access is the third large cut in Guinea, removing about 267,000
households, because the sourced Findex account ownership rate for
Guinea is 36.0 percent of adults (2024).

These are tests of the study hypotheses, not verdicts on them. The
model is consistent with price being a heavy filter, because kit
affordability is the largest share cut in both cases. It cannot test
the weak distribution hypothesis directly, because seller access has no
public source and enters only as a labelled range. It cannot test the
weak localisation hypothesis at all, because no filter in this model
measures language, trust or local support.

## Sensitivity: one fix at a time

Each fix is applied alone to the central case. Extra subscribers are
worked out by applying the country conversion rate (actual subscribers
divided by the central case final pool) to the extra households. That
is scenario arithmetic, not a forecast. Guinea has no observed
conversion rate, so no subscriber figure is given for Guinea.

The five fixes:

1. Instalments: the kit cost is spread over 24 monthly payments
   instead of 12, so the monthly kit burden halves. Note that the
   central case already spreads the kit cost over 12 payments, as the
   affordability method states; this fix tests a longer spread.
2. Local mobile money payment: the payment filter rises by 15
   percentage points above account ownership, capped at 0.98. Labelled
   scenario assumption.
3. Assisted installation: the installation confidence filter rises to
   0.9, the top of its labelled range.
4. Full capacity: the capacity filter is removed, set to 1.0.
5. More sellers: the seller access filter rises to 0.8, the top of its
   labelled range.

Top fix by extra subscribers, per country: more sellers is first in
Nigeria (about 32,881), Kenya (about 9,205), Ghana (about 7,569),
Rwanda (about 1,334) and Zimbabwe (about 28,829). That result is
driven by the width of the labelled seller range, not by sourced
evidence, and must be read that way: the model says seller access
matters a great deal if the true rate sits near the bottom of the
range, and it cannot say where in the range the true rate sits.

Two country details matter. In Ghana the instalments fix gains zero
households, because the monthly income line already sits above the kit
income line there, so easing the kit line changes nothing; in Ghana
the monthly price is the affordability problem. In Zimbabwe the
payment fix (about 26,197 extra subscribers) and assisted installation
(about 24,711) come close to the seller fix, which fits a country
where half the modelled pool already subscribes.

For the Guinea scenario, ranked by extra households only: local mobile
money payment is first (about 22,360 extra households), then more
sellers (about 17,912), assisted installation (about 15,353), full
capacity (about 9,483) and instalments last (about 1,506). Instalments
gain so little in Guinea because the monthly income line sits close
below the kit income line under the anchor prices, so easing the kit
line alone frees few households; the monthly plan burden is nearly as
binding there.

## What the numbers mean, and what they do not mean

The funnel says the pool of households that could clear every filter
is far larger than the subscriber counts seen so far in Nigeria,
Kenya and Ghana, and only about twice the subscriber count in
Zimbabwe. It does not say why the gap exists. Awareness, trust,
delivery, activation and continued payment, stages the scope document
names but public data cannot measure, all sit inside that gap.

Every rate in this model is dated and sourced, or flagged as an
estimate with its assumption stated. Seller access and installation
confidence are ranges with no public source. Affordability is a set of
labelled assumptions built on GDP per person, which is an economy wide
average and not a measured household income. Treat the final pools as
upper bounds built stage by stage, which is the strongest claim the
public data can carry, and treat every sensitivity figure as
arithmetic on those bounds, never as a sales forecast.
