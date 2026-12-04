# Wave 2 dataset exclusion and access log, 4 December 2026

Every dataset the Wave 2 brief named, and what actually happened when it was pulled. A dataset that could not be pulled is a logged fact, not a silent gap.

## Pulled

1. World Bank WDI (source 2, api.worldbank.org, free, no key): new indicators in data/inventory/wdi_wave2_long.csv via src/fetch_worldbank_wave2.py. See fetch_log_wave2.md for per indicator counts and failures. Rural and urban electricity access are the finest geographic split WDI publishes; no subnational WDI series exists for this panel.
2. World Bank Global Findex (source 28): retry of the mobile money account code that returned zero values in the first pull, plus extra 2025 round indicators. See fetch_log_wave2.md.

## Not pulled, with the reason

3. ITU DataHub: direct fetch returned HTTP 403 on 2026-12-04 (first logged in fetch_log_extra.md). Not retried through another door in Wave 2, per programme discipline on denied access. ITU values used in this repo arrive through the World Bank republication of the ITU series (for example IT.NET.BBND.P2), and are labelled World Bank published, not ITU retrieved.
4. Afrobarometer: survey microdata and the online analysis tool require registration and acceptance of a data use agreement; no credential free bulk pull exists. Country level published results (for example electricity supply reliability and phone and internet access items in the Round 9 and Round 10 country releases) are citable as published tables only. Wave 2 status: NOT PULLED as data; published Afrobarometer country findings may be cited in prose with their round and date, and any such citation must say it is a published table, not a microdata pull.
5. GSMA: the State of the Industry Report on Mobile Money and the State of Mobile Internet Connectivity Report are published as report PDFs (citable, dated). The underlying Mobile Connectivity Index dataset and the mobile money dataset are distributed through GSMA Intelligence, a subscription product. Wave 2 status: reports citable; datasets NOT PULLED, subscription wall, no values invented from them.
6. Wayback Machine: the archive index and CDX routes returned 403 in Wave 1 Loops H4 and I4, and a direct capture URL also returned 403. Wave 2 does not retry the Wayback Machine in the same form; the price archive is built from dated live pages and dated reporting instead, and every historical price carries its observation date and evidence class so the missing archive captures are visible as a limit, not hidden.
