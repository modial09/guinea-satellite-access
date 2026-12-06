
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

## Guinea able pool by area (Loops P, 4 Dec 2026)
data/processed/guinea_able_pool_areas.csv, built by
src/build_guinea_able_pool_areas.py. The national pool above split into
Conakry, other urban and rural. Area anchors from the same Poverty
Assessment, Table 1: poverty incidence Conakry 15.7 percent, urban 22.4,
rural 55.4; urban population share 35.4 percent; Conakry population share
15.9 percent and other urban poverty incidence 28.0 percent derived from
the printed shares of the poor (5.7 and 12.5 percent). Each area keeps
the national lognormal shape (Gini 29.6) with its mean solved to its
published poverty incidence. Electricity by area from the Wave 2 WDI
pull (urban 93.6 percent, rural 29.4 percent, 2024); payment rates stay
national (Findex publishes no Guinea area split in the panel). Fences:
the area pools sum above the national build (Mini on Lite 288,708
against 240,716) because area electricity rates let income and
electricity covary and because headcount calibration implies a national
mean about 8 percent above the quintile derived mean; the script header
prints both reasons, and a sigma sensitivity (area Gini 0.25 to 0.34)
moves the rural and Conakry Mini pools by under 2 percent.

## Guinea able pool by region and milieu (Loops P, 4 Dec 2026)
data/processed/guinea_able_pool_regions.csv, built by
src/build_guinea_able_pool_regions.py. The same Table 1 of the Poverty
Assessment read one level down: poverty incidence by region and milieu
for all eight regions, shares of the poor by region and milieu, and
each region's urban population share. Fifteen cells (Conakry is urban
only). Region population shares are derived from the printed shares of
the poor and sum to 100.0 percent; method and fences otherwise identical
to the area build above. Cross check: the fifteen cell Mini on Lite sum
is 289,627 against the area build's 288,708, a 0.3 percent difference
from Table 1's one decimal rounding, and the Conakry cell reproduces
the area build exactly. Geography in one line: Conakry 107,903;
Kankan region 50,012 (its rural cell alone, 24,055, is the largest
rural cell in the country, on a rural poverty incidence of only 34.2
percent); Kindia urban 29,320 against rural Kindia's 5,327, the widest
urban rural split of any region.

## Prefecture pool and power table (processed/guinea_prefecture_pool_power.csv, processed/prefecture_region_mapping.csv)

- Built 4 December 2026 (Loops Q1) by src/build_prefecture_pool_power.py, joining processed/hrea_prefecture_reliability.csv (HREA bands, Loop L1) to processed/guinea_able_pool_regions.csv (able pool by region and milieu, Loops P) through a sourced prefecture to region mapping.
- The mapping source: OCHA COD-AB, Guinea Subnational Administrative Boundaries, HDX dataset cod-ab-gin, file gin_admin2.geojson, archived at data/raw/boundaries/GIN_ADM2_OCHA.geojson (34 ADM2 features, each carrying adm1_name and adm2_pcode; valid_on 2016-03-04, version v01). The geoBoundaries gbHumanitarian ADM2 file for Guinea named as the input in the Loops P addendum does not exist: the geoBoundaries API returned Not Found for GIN at ADM0, ADM1 and ADM2 in the gbHumanitarian collection, checked 4 December 2026. The OCHA file is the same lineage as the repo's gbOpen ADM2 (stated source WFP and OCHA ROWCA) and carries both levels in one file. All 34 HREA prefecture names match an OCHA adm2_name exactly after accent, case and separator normalisation; no hand matching.
- What the pool columns are: the able pool is measured at region by milieu level only, so each prefecture row carries its region's pool under region_ prefixed columns. No prefecture level pool is printed, deliberately, because no prefecture level consumption distribution or urbanisation split is on disk and an allocation by total population would misstate the urban rural contrast the pool file exists to show. share_of_region_settlement_pop_pct is HREA arithmetic only.
- Bundle costs are Loop M2's by band: full_power_bundle takes Design 18H (Mini about 2,900,000 GNF, Standard about 6,700,000); hybrid_power takes Design 6H with solar fitted (Mini about 1,500,000, Standard about 2,900,000); grid_first takes Design 6H battery first (same 6H figures; Mini about 1,150,000 without the panel). Costs rest on CFA zone retail anchors converted at about 14.6 GNF per CFA franc plus a flagged installation allowance; the ground check replaces both.
- Verification: 34 rows; band counts 19 full power, 13 hybrid, 2 grid first, matching Loop L1; region pool totals on the joined rows sum to 289,627 households (Mini on Lite, any account), matching the pool file's fifteen cell sum; settlement population shares sum to 100 percent per region within rounding.

## Ghana subscriber count at Q1 2026 (Wave 5, 6 Dec 2026)
data/inventory/subscribers.csv, Ghana row at 2026-03-31: 28,612 Starlink
subscriptions. Source: National Communications Authority of Ghana (NCA),
Quarterly Statistical Bulletin Q1 2026 (Volume 11, Issue 1, covering
January to March 2026), section 3.7, Table 33, which states the count as
at the end of Q1 2026 and the rise of 26.01 percent from 22,706 in Q4
2025. Bulletin: https://nca.org.gh/wp-content/uploads/2026/06/Q1_2026_Statistical_Bulletin.pdf
Plan mix at this date, from the same bulletin as carried in the
subscribers.csv warning column: Residential 13,720 and Residential Lite
13,123, together about 93.8 percent of the base; Greater Accra 10,820,
about 37.8 percent. The same count and date are carried in
data/engine/country_inputs.csv (Ghana subscribers_latest 28,612,
subscribers_date 2026-03-31), so the engine and the Loop 5 reruns read
the new base. The trailing twelve month Ghana growth rate recomputed on
the Loop 1 method (9,316 at March 2025 to 28,612 at March 2026) is 9.80
percent a month; the newest quarter alone grew at 8.01 percent a month.
