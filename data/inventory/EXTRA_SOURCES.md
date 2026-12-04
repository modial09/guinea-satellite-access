# Extra sources: what the new indicators are, what they are for, and who they leave out

All values below come from one pull made on 4 December 2026 from the World Bank World Development Indicators API (api.worldbank.org, source 2, free, no key), for the years 2018 to 2025 and the same 28 countries already in data/inventory/wdi_long.csv. The values themselves sit in data/inventory/wdi_extra_long.csv, and the pull is recorded in data/inventory/fetch_log_extra.md. Every value in that file is a published measurement or a published survey estimate from the source. Nothing in this note is a value I estimated, and no gap has been filled by hand.

## The six indicators in plain English

**Gini index (code SI.POV.GINI, stored as gini_index).** A single number for how unevenly income or spending is shared in a country. 0 would mean everyone has the same. 100 would mean one household has everything. It is built from a national household survey in one specific year, not measured every year.

**Income share held by the highest 10 percent (code SI.DST.10TH.10, stored as income_share_top10_pct).** Out of all the income or spending recorded in the same household survey, the percentage that goes to the richest tenth of people.

**Income share held by the lowest 20 percent (code SI.DST.FRST.20, stored as income_share_bottom20_pct).** The same idea at the other end: the percentage of all recorded income or spending that goes to the poorest fifth of people.

**GDP per person adjusted for local prices (code NY.GDP.PCAP.PP.CD, stored as gdp_per_capita_ppp_usd).** The size of the economy divided by the number of people, converted at purchasing power parity rates instead of market exchange rates. In plain terms, it values output by what money buys locally, so a dollar of income in a cheap country counts for more than a dollar converted at the market rate. It is an average for the whole economy. It says nothing about who gets what.

**Mobile subscriptions per 100 people (code IT.CEL.SETS.P2, stored as mobile_subscriptions_per_100).** The number of mobile phone subscriptions reported by operators, for every 100 people in the country. It counts subscriptions, not people, so it can go above 100.

**Fixed broadband subscriptions per 100 people (code IT.NET.BBND.P2, stored as fixed_broadband_subscriptions_per_100).** The number of fixed line high speed internet subscriptions (fibre, cable, DSL and similar, at download speeds of at least 256 kbit/s) reported to the International Telecommunication Union, for every 100 people. One subscription usually serves a whole household or a business, so the number of subscriptions is far smaller than the number of people who use the connection.

## What each one is used for in the funnel

The funnel needs to move from a whole population to the households that could plausibly pay for a shared satellite connection. Averages alone cannot do that, because an average hides how income is spread.

- The Gini index sets the spread of the household income distribution in the funnel. Given an average income level, the Gini is what lets the model say how large the better off tail is, instead of pretending every household earns the average.
- The income share of the highest 10 percent cross checks the able household share. If the distribution built from the Gini says a certain share of households can pay, the share of income held by the top tenth gives an independent published check on whether that tail is as rich as the model assumes.
- The income share of the lowest 20 percent is the mirror check at the bottom. It keeps the model honest about how little the poorest fifth holds, so the funnel does not quietly count them as able to pay.
- GDP per person at purchasing power parity supplies the income level that the distribution is built around, in units that reflect local prices. It is the level input; the Gini and the shares are the shape inputs.
- Mobile subscriptions per 100 people is a reach and behaviour check. A country where mobile subscriptions are near or above 100 per 100 people is a country where people already buy connectivity in small prepaid amounts, which is the buying pattern a shared access point depends on.
- Fixed broadband subscriptions per 100 people measures how much fixed internet already exists to compete with or to prove demand. In Guinea it is close to zero (0.00627528568380372 per 100 people in 2022, the last year Guinea reports in this pull, World Bank WDI pulled 4 December 2026), which is the gap the project is about.

## Coverage across the 28 countries

Counts below are values returned for 2018 to 2025 in the pull of 4 December 2026. A missing year means the source published no value. It does not mean the value was zero.

| Indicator as stored | Values | Countries covered | Years covered |
|---|---|---|---|
| gini_index | 33 | 22 of 28 | 2018 to 2023 |
| income_share_top10_pct | 33 | 22 of 28 | 2018 to 2023 |
| income_share_bottom20_pct | 33 | 22 of 28 | 2018 to 2023 |
| gdp_per_capita_ppp_usd | 216 | 27 of 28 | 2018 to 2025 |
| mobile_subscriptions_per_100 | 185 | 28 of 28 | 2018 to 2024 |
| fixed_broadband_subscriptions_per_100 | 177 | 28 of 28 | 2018 to 2024 |

**The three survey indicators are sparse, and they move together.** The Gini index and the two income shares come from the same household survey in the same year, so all three have exactly the same 33 country and year combinations. Six countries have no value at all in 2018 to 2025: Ghana, Cabo Verde, Botswana, Liberia, South Sudan and Namibia. No country has a value in 2024 or 2025. Most countries have only one or two survey years in the whole window, so for most countries the funnel will be using a distribution measured in one year and carried to other years. That is an assumption to state, not a fact to hide.

**GDP per person at purchasing power parity is the one complete series.** It has all 8 years for 27 countries. South Sudan is the only country with no values at all in 2018 to 2025.

**The two subscription series cover every country but stop at 2024**, and some countries stop earlier. Guinea reports mobile subscriptions only to 2023 and fixed broadband only to 2022 in this pull.

## Gini after 2015: the five core countries, plus Guinea

The question that matters for the funnel is which of the comparison countries have a Gini value recent enough to use. All values below are from the pull of 4 December 2026, World Bank WDI, code SI.POV.GINI. "After 2015" is judged inside the pulled window of 2018 to 2025.

| Country | Gini values in 2018 to 2025 | Usable recent Gini? |
|---|---|---|
| Nigeria | 35.1 in 2018; 33.9 in 2022 | Yes. Latest is 2022. |
| Kenya | 36.2 in 2020; 38.7 in 2021; 38.5 in 2022 | Yes. Three survey years, latest 2022. The strongest of the group. |
| Ghana | None | No. Ghana has no Gini value at all in 2018 to 2025 in this pull, so it has none after 2015 in the data the funnel can use. |
| Rwanda | 39.4 in 2023 | Yes. The most recent of the group, but a single year. |
| Zimbabwe | 50.3 in 2019 | Partly. One value only, from 2019. It is after 2015, but it is old and alone, so treat it as weak evidence. |
| Guinea | 29.6 in 2018 | Partly. One value only, from 2018, the first year of the window. Guinea own distribution in the funnel rests on this single 2018 survey value. |

So three of the six have a Gini from 2022 or 2023 (Nigeria, Kenya and Rwanda, with Rwanda the newest), Zimbabwe and Guinea have one old value each (2019 and 2018), and Ghana has none. Guinea and Guinea-Bissau are different countries and are never merged in this data: Guinea-Bissau (code GNB) separately has Gini values of 34.8 in 2018 and 33.4 in 2021, and none of those values describe Guinea (code GIN).

## Who each indicator excludes

**Gini index and the two income shares.** They describe people who live in households that a national survey reached and who answered it. They understate or miss people outside ordinary households, such as people with no fixed home and people in institutions. Rich households are the hardest to survey and their income is the most under reported, so the top of the distribution, the part the funnel cares most about, is the part measured with the most error. Income earned outside the formal economy is also easy to under record. Some countries build these numbers from spending surveys and others from income surveys, so the same number can mean slightly different things in different countries. And because each value belongs to one survey year, every year without a survey is excluded by construction.

**GDP per person at purchasing power parity.** It excludes nobody from the headcount, because it divides by the whole population, including children and people with no income. That is also its weakness: it excludes the whole question of distribution. Work in the informal economy is estimated rather than counted, so in countries where most work is informal the level itself carries real uncertainty.

**Mobile subscriptions per 100 people.** It counts subscriptions reported by operators, not people. One person with two SIM cards counts twice. A SIM that sits unused can still count while it is active on the network. Machine to machine subscriptions can be included. People who share one phone, and people with no phone at all, are invisible in it. A value above 100 does not mean everyone has a phone.

**Fixed broadband subscriptions per 100 people.** It counts subscriptions, and one subscription serves a household, a shop or an office, so it understates how many people use fixed internet and says nothing about how good the connection is. It excludes everyone whose only internet is mobile, everyone who uses shared or public access, and everyone using a connection that the operator reporting does not cover. In Guinea the series also stops in 2022, so it excludes the most recent years entirely.

## The ITU headline attempt

The scope document cites 882 total fixed broadband subscriptions in Guinea in 2022, sourced to the International Telecommunication Union. I attempted the ITU DataHub on 4 December 2026. A direct fetch of the DataHub returned HTTP 403 (access denied) and the headline was not obtained from ITU in this session. The full record is in data/inventory/fetch_log_extra.md. The 882 figure is therefore not confirmed from ITU here, and no ITU total has been added to any data file. What this pull does hold is the World Bank published rate from the same underlying ITU reporting, 0.00627528568380372 fixed broadband subscriptions per 100 people in Guinea in 2022, which is consistent with a national total in the hundreds. Consistent is not the same as confirmed, and the two should not be quoted as if they were one source.
