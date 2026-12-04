# Fetch log, extra World Bank pulls

Pulled on 2026-12-04 from the World Bank World Development Indicators API (api.worldbank.org, source 2, free, no key), years 2018 to 2025, for the same 28 countries as data/inventory/wdi_long.csv.
A failed indicator was retried once on its own before being logged as failed.

source 2 indicator SI.POV.GINI (gini_index): 33 values
source 2 indicator SI.DST.10TH.10 (income_share_top10_pct): 33 values
source 2 indicator SI.DST.FRST.20 (income_share_bottom20_pct): 33 values
source 2 indicator NY.GDP.PCAP.PP.CD (gdp_per_capita_ppp_usd): 216 values
source 2 indicator IT.CEL.SETS.P2 (mobile_subscriptions_per_100): 185 values
source 2 indicator IT.NET.BBND.P2 (fixed_broadband_subscriptions_per_100): 177 values

Failures: none. All six indicators returned on the first attempt, so the retry rule was not needed.

Extra WDI rows written to data/inventory/wdi_extra_long.csv: 677

## ITU DataHub attempt (separate from the World Bank pull above)

Attempted on 2026-12-04: the ITU DataHub free headline for fixed broadband subscriptions (total) in Guinea, to check the scope document figure of 882 total fixed broadband subscriptions in Guinea in 2022, sourced to ITU. Result: NOT OBTAINED from ITU directly. A direct fetch of https://datahub.itu.int/ on 2026-12-04 returned HTTP 403 (access denied), and no ITU DataHub page or download for this headline was retrieved in this session. No value is recorded from ITU in this repository from this attempt, and no value was invented. Corroboration only, not an ITU retrieval: secondary republications of the ITU World Telecommunication/ICT Indicators series, and the World Bank data page for the total fixed broadband subscriptions series (IT.NET.BBND) for Guinea, both show 882 for Guinea in 2022. The per 100 people version of the same underlying ITU series is in the World Bank pull above as IT.NET.BBND.P2 (fixed_broadband_subscriptions_per_100); for Guinea it gives 0.00627528568380372 per 100 people in 2022, which is consistent with a total in the hundreds, but it is a World Bank published rate, not the ITU headline total.
