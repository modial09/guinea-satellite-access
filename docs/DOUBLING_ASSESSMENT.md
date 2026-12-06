# The doubling question, tested

Written 6 December 2026, from a three hour research loop on this repository's own engine, data and sourced record. Every number below passed two fact checkers against the repository before adoption. The full loop working files sit in the programme work log.

## The claim as first worded, and why it fails

The offer under test was: within six months, a plan, already starting implementation, that doubles Starlink's subscriber volume in Africa.

It fails twice. First, there is no countable African base to double. Regulators publish Starlink counts for five markets only, on mismatched dates. Their latest counts sum to 155,996 (Nigeria 98,642, Kenya 27,616, Ghana 22,706, Rwanda 3,969, Benin 3,063). Over twenty launched markets have no published count at all, and the one large extra figure in circulation, Zimbabwe at 86,488, is a satellite category count, not a Starlink count. A total that is not known cannot be doubled, and a doubling of it could never be checked.

Second, even against the counted base, six months is not enough. The combined scenario, run in this repository's machinery (src/loop2_combined_doubling.py), joins organic growth at each market's observed recent rate, the cheapest price lever per market, and churn. It reaches 210,926 at month six against a doubling target of 311,992. Organic growth alone reaches about 202,005. The price lever adds only about 8,919 net inside six months, because subscribers convert over time, not at once, though the same lever would eventually add about 73,083. Even instant conversion of the full modelled pool lift reaches only 275,088, because no single price lever doubles Nigeria at any cut, including a 100 percent cut.

## What the evidence does support

Doubling the counted base is reachable, later. Extending the same scenario (src/loop3_horizon.py) doubles the counted base in month 14, reaching 315,438. Adding the waitlist lever, Nigeria's documented deposit waitlist converted from month 8 at the rate the 2025 reopening actually achieved (25,468 added in the six months after reopening), brings doubling to month 13. Month 12 is out of reach in every variant run.

The priced cost of the lever side is 23,329,758 dollars of monthly price subsidy across four markets over six months at the pricing model's fixed conversion (Rwanda about 1.02 million, Benin about 1.20 million, Kenya about 10.83 million, Ghana about 10.29 million). Subsidy per added subscriber runs from 255.86 dollars in Rwanda to 453.22 dollars in Ghana. Nigeria is not in that bill: its lever is capacity clearance, not price.

## What binds, in order

1. Conversion speed. The pool exists; the clock is the constraint. The scenario's conversion ramp is borrowed from the Guinea entry simulation and has never been measured in the five markets. It is the weakest assumption in this document, and it moves both the month six failure and the month 13 to 14 doubling.
2. Starlink's own capacity closures. Nigeria and Kenya are not blocked by regulators. Starlink has closed residential sales where demand is largest: Lagos, Abuja and Port Harcourt sit at Priority with a deposit waitlist in the tens of thousands, and seven Kenyan counties including Nairobi and Mombasa have been waitlisted since July 2026 with no reopening date. The reopening precedent runs at about seven to eight months, longer than a six month window. Capacity, on the central estimate, binds nationally only in Rwanda, which lands at 94.7 percent of its ceiling estimate on doubling.
3. Supply pauses. Nigeria, Kenya and Ghana each lost about eight to nine months to capacity pauses, and bases fell about 9 to 11 percent during them. An unrestricted push invites the next pause.
4. The incumbent's procedural reply. In Senegal, the granted licence was suspended on Sonatel's equal treatment challenge, with the state appeal rejected on 3 November 2026, while Sonatel sells its own satellite offer. The same template aimed at a filing window kills time, which is the plan's scarcest resource. Kit rental is the lever Orange answers slowest: it can match a subsidised first month within days and instalments within a quarter from its money lending shelf, but outside Senegal it has no satellite product to rent.

## Guinea's place

Guinea contributes zero legal subscribers inside six months. The grant path runs 9 to 18 months, so the honest month six ceiling is zero, and even with a grant on day one the rental simulation gives only about 2,166 subscribers by month six. Guinea stays what the brief already makes it: the worked entry case and the proof of method, not a volume line.

## The honest offer

In six months I can take the counted base from 155,996 to about 210,926, a rise of about 35 percent, through organic growth and the first gains from the monthly price lever, with the Nigerian waitlist prepared for clearance, and report every step against regulator counts so Starlink can check it. On the same levers, the counted base doubles in month 13 to 14. That is the strongest version of the doubling claim the evidence carries.
