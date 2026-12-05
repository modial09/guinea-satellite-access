# The capacity layer: what the satellite capacity stage changes, and what it does not

Written 5 December 2026. Code: src/engine/capacity.py and
src/engine/build_capacity_inputs.py. Inputs: data/engine/capacity_inputs.csv.
Outputs: the capacity columns of results/engine/country_engine_outputs.csv.

## What this layer is, in plain English

The funnel pool counts households that could pay for and use the
service. It never asks whether the satellites can serve that many
households in one country at the busy hour. This layer asks that
question from public sources only. Every capacity figure in it is an
estimate, labelled with its source and date in the code and in the
input file. The layer adds one stage after the funnel pool. It never
changes the funnel pool, and it never changes a measured conversion:
the five measured conversions stay at Nigeria 3.50 percent, Kenya
3.44, Ghana 7.49, Rwanda 7.70 and Benin 5.65, exactly as before.

## How the estimate is built

A constellation spread roughly evenly around the Earth spends a
share of its time over a country in proportion to that country share
of the Earth surface. Land areas are World Bank WDI values pulled
5 December 2026. Total constellation capacity is the active satellite
estimate times the per satellite capacity estimate. The country
capacity is divided by an assumed busy hour demand per subscriber to
give an estimated maximum subscriber count for that country.

The three cases:

1. Central estimate: 8,000 active satellites at a blended 45 Gbps
   each. The blend sits between the published V1 class rate of about
   20 Gbps (Edge Multicloud capacity analysis, December 2024) and
   the V2 Mini stated aggregate downlink of 96 Gbps (SpaceX June
   2026 prospectus reporting). The active count sits between the
   6,600 satellite fleet described in December 2024 and the 10,790
   satellites SpaceX reported launched by the end of 2025, because
   not every launched satellite is active. Busy hour demand is an
   assumption of 2 megabits per second per subscriber. Starlink
   publishes no such figure.
2. Low case: 6,600 satellites at 20 Gbps, demand 4 megabits per
   second.
3. High case: 9,000 active satellites at 80 Gbps, demand 1 megabit
   per second.

Ground segment facts are printed in the input file, not used as a
multiplier: points of presence in Lagos, Nairobi and Johannesburg,
and a confirmed gateway deployment in Nigeria (OrbitMate ground
infrastructure report, October 2026). The Nairobi point of presence
opened in August 2024 and reported latency fell from about 229 ms to
about 41 ms after it opened. No in country point of presence or
gateway was found for any other market in the sources read.

## Where it changes a country reading

Central case, from results/engine/country_engine_outputs.csv as run
on 5 December 2026. The pool after the capacity stage is the smaller
of the funnel pool and the capacity ceiling estimate.

| Country | Funnel pool | Capacity ceiling estimate | Pool after capacity stage | Reading |
|---|---|---|---|---|
| Nigeria | 2,819,435 | 321,403 | 321,403 | Binds. The ceiling is about one ninth of the pool. |
| Kenya | 802,773 | 204,988 | 204,988 | Binds. About one quarter of the pool. |
| Ghana | 303,298 | 80,294 | 80,294 | Binds. About one quarter of the pool. |
| Rwanda | 51,554 | 8,386 | 8,386 | Binds hardest in share terms. About one sixth of the pool. |
| Benin | 54,224 | 39,792 | 39,792 | Binds lightly. About three quarters of the pool. |
| Zimbabwe (annex) | 173,959 | 136,516 | 136,516 | Binds lightly. Its count is a category count, so no headline rests on it. |
| Senegal | 342,168 | 67,942 | 67,942 | Binds. Senegal has no published count, so this caps a pool, not a conversion. |
| Guinea | 85,253 | 86,712 | 85,253 | Does not bind in the central case. The pool sits just below the ceiling estimate. |

For the measured markets the conversion against the smaller pool is
also printed in the outputs (Nigeria 30.69 percent, Kenya 13.47,
Ghana 28.28, Rwanda 47.33, Benin 7.70). Those are readings of the
capacity stage, not replacements for the measured conversions, and
the two sets of numbers must never be mixed in one sentence.

## Where it does not bind, and what it cannot explain

In the central case the ceiling sits above the real subscriber count
in every measured market (Nigeria 321,403 against 98,642 actual;
Kenya 204,988 against 27,616; Ghana 80,294 against 22,706; Rwanda
8,386 against 3,969; Benin 39,792 against 3,063). So this layer does
not explain why current counts are low. The gap between real counts
and the pool survives the capacity stage. What the layer changes is
the size of the prize: even a perfect sales effort could not pass
the central ceiling estimate without more constellation capacity,
more gateways, or lower busy hour demand per subscriber.

Guinea is the one computed market where the central ceiling does not
bind, and it only just does not bind: a pool of 85,253 against a
ceiling estimate of 86,712. That closeness is an artefact of the two
estimated central inputs, not a measured fact, and no conclusion
should rest on the small gap between the two numbers.

## The sensitivity range, and a failure inside it

The range is wide, because the public inputs are wide. At the high
case the ceiling stops binding in Kenya, Ghana, Benin and Guinea and
binds only lightly in Nigeria and Rwanda. At the low case the
ceiling falls below the real subscriber counts of Ghana (14,721
against 22,706 actual) and Rwanda (1,537 against 3,969 actual),
which is impossible for a true ceiling. The low case is therefore
falsified as a ceiling for those two markets: the true fleet and
demand combination cannot be as harsh as the low case there. That
failure is printed here rather than hidden. It rules out that one
harsh corner of the range and nothing more. It does not certify
the central case, which stays what it is: an illustrative middle
scenario built on two estimated inputs, not the right planning
case by proof. The falsified markets are both small land area
countries, so the failure is also consistent with the land area
method itself understating capacity for small countries, where
gateways, inter satellite links and cross border capacity matter
most. The central ceilings for Ghana and Rwanda should be read
with that warning attached.

## Limits

Satellites over oceans and over unlicensed countries cannot all
serve one market, inter satellite links move some capacity across
borders, and demand inside a country is not even: a sold out city
cell can bind while the national estimate does not, as the sold out
city record in data/inventory/sold_out_cities.csv shows for Lagos,
Abuja and Nairobi. Three further breaks are named here because the
method cannot see them. First, the constellation flies inclined
orbits, so satellite density is thinner near the equator and denser
toward the inclination limit; every measured market in this study
sits at low latitude, and the even spread assumption may misallocate
capacity in exactly that region. Second, capacity over a country is
only deliverable if traffic can reach a gateway or a point of
presence, in country or across inter satellite links; this layer
prints the gateway facts but does not use them, so a market with a
gateway and a market with none are treated alike per square
kilometre. Third, usable capacity also depends on spectrum reuse
across cells and on coordination limits, which the per satellite
figures bundle only in part. This layer is a national ceiling
estimate built from public sources. It is not a service promise for
any city, and it is not Starlink data.
