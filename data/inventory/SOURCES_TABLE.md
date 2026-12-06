# Sources table for the adoption study data inventory

Compiled 4 December 2026 for the pivot build (Team A). Every dataset in
data/inventory/ is listed with its source, its coverage, and who it
excludes. The rule from the scope document: every number carries its
coverage beside it, and no adoption claim rests on one source alone.

Note on this file's own history: it was intended for the first Team A
commit on 4 December 2026, but a failed panel build in the same command
stopped the shell before the file was written, and the commit went ahead
without it. The skeptic review of 4 December 2026 correctly reported it
missing. It was restored the same night, with this note attached rather
than backdated.

| File | Source | Coverage | Who it excludes |
|---|---|---|---|
| launches.csv | Scope document sections 5 and 7 (4 Dec 2026), regulator and company announcements behind it | 22 African countries: launched with verified dates, launched with unverified dates, not launched | Countries whose launch dates could not be verified are marked launched_unverified_date and excluded from time sensitive models |
| subscribers.csv | National regulators: Nigeria NCC, Kenya Communications Authority, Ghana NCA, Rwanda RURA, Zimbabwe POTRAZ, as compiled in scope section 5.1 | Quarterly subscriber counts for 5 countries, 2023 to 2026 | All grey and unlicensed use (in Guinea, 100 percent of actual use). Zimbabwe is the VSAT category, mostly Starlink but not Starlink only. Rwanda's latest point in this file, 4,002 at 30 June 2026, is the satellite category total, labelled satellite and not Starlink by name; the RURA Starlink named count for the same date is 3,969, held in data/engine/country_inputs.csv and used by the engine and the brief |
| prices.csv | Starlink order pages checked 16 June 2026 by Tech.Africa, cited in scope section 5.2; Guinea-Bissau launch prices June 2025 | 7 markets, one dated snapshot | Reseller markups, activation and shipping fees except where noted. A snapshot, not a live quote. Guinea has no price because Guinea has no licence |
| pauses.csv | Scope section 5.4, from regulator reports and Space in Africa (23 July 2026) | Documented sold out and sign up freeze events, 2024 to 2026 | Pauses that were local, short, or unreported. Pause days are a floor, not a total |
| wdi_long.csv | World Bank World Development Indicators API, pulled 4 Dec 2026 by src/fetch_worldbank.py | 28 countries, 6 indicators, 2018 to 2025: population, GDP per person, electricity access, internet use, urban share, age 0 to 14 share | People national statistics do not count. Indicators lag 1 to 2 years. Electricity access was re-pulled after a first attempt timed out; see fetch_log.md |
| findex_long.csv | World Bank Global Findex database (API source 28), pulled 4 Dec 2026 | Account ownership and mobile money account ownership, adults 15+, survey years 2014, 2017, 2021, 2024, 28 countries | Children, and the adults with no account at all, whose payment behaviour no payment dataset can see. Survey samples of about 1,000 adults per country cannot describe small subgroups |
| wdi_extra_long.csv | World Bank WDI API, pulled 4 Dec 2026; see EXTRA_SOURCES.md | Gini index, income shares, GDP per person at local prices, mobile and fixed broadband subscription rates, 28 countries | Gini and income share values exist for only 22 of 28 countries and only in survey years; Ghana has none in 2018 to 2025 and Guinea has one value from 2018 |
| panel.csv | Built by src/build_panel.py from the files above | One row per country: launch status, indicators at launch year, latest subscribers, adoption per million people and per 100,000 households, kit price in months of GDP per person | Household size values are approximate DHS based estimates, flagged low confidence in the code; the tournament varies them |

Not obtained, logged honestly: Starlink internal data (not published at
any price; it becomes input slots, not a source); Zambia ZICTA Starlink
counts (no published count found); Afrobarometer Round 10 for Guinea
(Guinea is not in it); GSMA Consumer Survey microdata for Guinea (Guinea
is not a survey country); customs records as a kit counter (no unique
code exists for a Starlink kit); the ITU DataHub Guinea fixed broadband
headline (the ITU site returned access denied on 4 Dec 2026; see
EXTRA_SOURCES.md). Full reasoning in the scope document, section 4.
