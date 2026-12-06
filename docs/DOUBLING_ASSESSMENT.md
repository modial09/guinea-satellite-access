# The doubling question, tested

Written 6 December 2026, from a three hour research loop on this repository's own engine, data and sourced record. Every number below passed two fact checkers against the repository before adoption. The full loop working files sit in the programme work log.

## The honest offer, first

In six months I can take the counted subscriber base in the five African markets where a regulator publishes the count, 161,902 today, to about 222,772, a rise of about 38 percent, through organic growth and the first gains from a monthly price lever, with the Nigerian deposit waitlist prepared for clearance, and report every step against regulator counts so Starlink can check it. On the same levers, and only if Starlink adds real capacity to the scarce Nigerian cells in time for a month 8 waitlist release, that counted base doubles in month 12, and in month 13 without that capacity, at the priced subsidy cost stated with its basis in the plan. I cannot honestly promise to double Starlink's African volume in six months, and the rest of this document shows why, number by number.

## The claim as first worded, and why it fails

The offer under test was: within six months, a plan, already starting implementation, that doubles Starlink's subscriber volume in Africa.

It fails twice. First, there is no countable African base to double. Regulators publish Starlink counts for five markets only, on mismatched dates. Their latest counts sum to 161,902 (Nigeria 98,642, Kenya 27,616, Ghana 28,612, Rwanda 3,969, Benin 3,063; Ghana updated on 6 December 2026 to the National Communications Authority count of 28,612 at 31 March 2026). Over twenty launched markets have no published count at all, and the one large extra figure in circulation, Zimbabwe at 86,488, is a satellite category count, not a Starlink count. A total that is not known cannot be doubled, and a doubling of it could never be checked.

Second, even against the counted base, six months is not enough. The combined scenario, run in this repository's machinery (src/loop5_combined_doubling.py), joins organic growth at each market's observed recent rate, the cheapest price lever per market, and churn. It reaches 222,772 at month six against a doubling target of 323,804. Organic growth alone reaches 213,130. The price lever adds only about 9,642 net inside six months, because subscribers convert over time, not at once, though the same lever would eventually add far more. Even the fastest conversion these markets have ever observed, Kenya's surge of June to December 2024 applied as the ramp, reaches only about 272,277 on the earlier base and still falls short; the slowest observed path, Nigeria's halt, falls below organic growth alone. No single price lever doubles Nigeria at any cut, including a 100 percent cut.

## What the evidence does support

Doubling the counted base is reachable, later. Extending the same scenario (src/loop5_horizon.py) doubles the counted base in month 13. Adding the waitlist lever, Nigeria's documented deposit waitlist converted from month 8, brings doubling to month 12. The waitlist conversion figure is the six month total from the single 2025 reopening precedent (25,468 added in the six months after reopening) divided by six. It is one observation used as an illustration, not a measured conversion rate, and a slower release moves the doubling to month 13 or later. Month 12 also needs Starlink to add real capacity to the scarce Nigerian cells, which it has not agreed to add.

The priced cost of the lever side is about 26.0 million dollars of monthly price subsidy across four markets (Rwanda about 1.02 million, Benin about 1.20 million, Kenya about 10.83 million, Ghana about 12.97 million on its updated count). That bill is priced on the pricing model basis, the full eventual added cohort in each market at the conversion that model fixes, and it is not a costed bill for the combined scenario or for month 12. Subsidy per added subscriber runs from 255.86 dollars in Rwanda to 453.22 dollars in Ghana. Nigeria is not in that bill: its lever is capacity clearance, not price.

## What binds, in order

1. Conversion speed. The pool exists; the clock is the constraint. The scenario's conversion ramp is borrowed from the Guinea entry simulation and has never been measured in the five markets. It is the weakest assumption in this document, and it moves both the month six failure and the month 13 to 14 doubling.
2. Starlink's own capacity closures. Nigeria and Kenya are not blocked by regulators. Starlink has closed residential sales where demand is largest: Lagos, Abuja and Port Harcourt sit at Priority with a deposit waitlist in the tens of thousands, and seven Kenyan counties including Nairobi and Mombasa have been waitlisted since July 2026 with no reopening date. The reopening precedent runs at about seven to eight months, longer than a six month window. Capacity, on the central estimate, binds nationally only in Rwanda, which lands at 94.7 percent of its ceiling estimate on doubling.
3. Supply pauses. Nigeria, Kenya and Ghana each lost about eight to nine months to capacity pauses, and bases fell about 9 to 11 percent during them. An unrestricted push invites the next pause.
4. The incumbent's procedural reply. In Senegal, the granted licence was suspended on Sonatel's equal treatment challenge, with the state appeal rejected on 3 November 2026, while Sonatel sells its own satellite offer. The same template aimed at a filing window kills time, which is the plan's scarcest resource. Kit rental is the lever Orange answers slowest: it can match a subsidised first month within days and instalments within a quarter from its money lending shelf, but outside Senegal it has no satellite product to rent.

## Guinea's place

Guinea contributes zero legal subscribers inside six months. The grant path runs 9 to 18 months, so the honest month six ceiling is zero, and even with a grant on day one the rental simulation gives only about 2,166 subscribers by month six. Guinea stays what the brief already makes it: the worked entry case and the proof of method, not a volume line.

## The honest offer

In six months I can take the counted base from 161,902 to about 222,772, a rise of about 38 percent, through organic growth and the first gains from the monthly price lever, with the Nigerian waitlist prepared for clearance, and report every step against regulator counts so Starlink can check it. On the same levers, the counted base doubles in month 12 to 13. Month 12 holds only on the capacity condition and the waitlist conversion figure set out above, and month 13 is the date the evidence carries without them. That is the strongest version of the doubling claim the evidence carries.
