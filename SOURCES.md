
## Pause exposure dataset (Loops O, 4 Dec 2026)
data/processed/pause_exposure.csv, built by src/build_pause_exposure.py from
data/inventory/availability_calendar.csv and data/inventory/subscribers.csv.
Implements work log Loop I5 Rule 1: pause months divided by months from launch
to the last subscriber observation, by type (capacity, regulatory, restriction),
union of months across cities. Open ended events are counted to the window end
and flagged as upper bounds; a sold out report with no end date counts as its
start month only. Benin and Botswana launch months come from work log evidence
(Ecofin launch reporting, November 2023; Mmegi, August 2024) because
launches.csv marks both unverified. Tanzania excluded: category total only,
Starlink unlicensed there.

## Guinea able pool (Loops O, 4 Dec 2026)
data/processed/guinea_able_pool.csv, built by src/build_guinea_able_pool.py.
Distribution: INS Guinea EHCVM 2018/19 via the World Bank Guinea Poverty
Assessment (2022): poverty line 5,006,362 GNF per person per year, quintile
shares 9 and 36 percent, richest quintile mean about 11,000,000 GNF per
person per year implying a national mean of about 6,110,000; Gini 29.6
(WDI 2018). Prices: Loop A legal stack, December 2026 francs, deflated by a
CPI bridge of 1.74 (World Bank FP.CPI.TOTL.ZG for Guinea, mid 2019 to end
2025). Filters mirror src/models/funnel.py (electricity 53.8 percent WDI
2024; joint kit and monthly affordability at the funnel's central
thresholds; Findex any account 36.0 percent, mobile money 25.8 percent,
2024). Seller access, capacity and installation confidence are not applied;
the output is the able pool before those unmeasured filters.
