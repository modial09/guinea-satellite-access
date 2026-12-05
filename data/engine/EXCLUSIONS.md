# Markets left out of the country inputs, with reasons

Written 5 December 2026. The rule for inclusion is printed in
src/engine/build_country_inputs.py: a market enters the inputs if
Starlink has launched there, or if it is a credible unlaunched market
(a documented licence application, a regulator statement, or a
serious reported entry process). A market that meets neither test is
left out, and the reason is recorded here rather than hidden.

## Left out: a map listing is not an entry process

The following markets appear on Starlink own availability map as
starting in 2026 or coming soon (map read through dated reporting of
16 June 2026 and 18 November 2026), but no documented licence
application, regulator statement or serious reported entry process
was found for them in the searches of 5 December 2026. A company map
listing on its own is not treated as credible evidence of entry.

- Angola
- Burkina Faso
- Comoros
- Congo, Republic of the
- Gabon
- Gambia
- Mali
- Mauritania
- Mauritius
- Togo
- Tunisia

## Left out: no launch and no entry process found

No launch, no documented application and no regulator statement was
found for these markets in the searches of 5 December 2026.

- Algeria
- Djibouti
- Egypt
- Eritrea
- Libya
- Morocco
- Sudan

## Left out: a regulator statement that there is no process

- Ethiopia: the regulator has said it held no licensing talks with
  Starlink at all (reported in the Tech.Africa market guide checked
  16 June 2026). There is no application to carry.

## A count that is not carried as a Starlink count

- Tanzania satellite category: the TCRA figure of 308 satellite
  subscriptions at 30 September 2026 in the repository subscribers
  file is a technology category total for a country where Starlink
  is not licensed. It is not a Starlink count and is never used as
  one. Tanzania enters the inputs only as a credible unlaunched
  market, on its documented TCRA licence application of November
  2024.
- Zambia Starlink count: a July 2026 Space in Africa report states
  that Nigeria, Zimbabwe and Zambia together hold about 64 percent
  of about 300,000 African subscribers, but the country level Zambia
  count itself sits inside that paid report and no ZICTA Starlink
  count is published. A share of a continental estimate is not a
  country count, so Zambia stays launched with no count.

## Carried, but with inputs incomplete

These markets are in the inputs with their source class printed, and
the engine prints inputs incomplete for them because a needed input
(a price, an account rate, or a sourced household size) is not on
file. Missing inputs stay missing. They are never filled by
invention.

- Launched with no published count and at least one input missing:
  Botswana and Cabo Verde (counts exist, in the annex classes, but
  households or prices are missing), Mozambique, Malawi, Zambia,
  Sierra Leone, Guinea-Bissau, Liberia, Madagascar, Niger, Chad,
  South Sudan, Burundi, Central African Republic, DR Congo,
  Eswatini, Lesotho, Somalia, Sao Tome and Principe, Uganda,
  Cote d'Ivoire, Seychelles and Equatorial Guinea.
- Guinea and Guinea-Bissau are different countries. Guinea is the
  entry case with no licence. Guinea-Bissau is a launched market
  with no published count. Their data are never merged.
