# Benin file: completion notes

Working notes, not conclusions. Compiled 4 December 2026 (Loops L and M). The two primary texts are archived in this folder: Decision 2024-108/ARCEP of 11 April 2024 (non terrestrial network service conditions) and Arrete interministeriel 2025 N°2215 of 30 July 2025 (frequency fee order). Decision 2024-108 is summarised in the programme work log (Loop L3) and in data/raw/SOURCES.md. This note completes the fee order and adds the equipment approval layer.

## The 2025 fee order, all 12 pages now read

Arrete interministeriel Année 2025 N°2215/MEF/MND/DC/SGM/CTJ/CJ/SA of 30 July 2025, signed at Cotonou by the Minister of Digital Affairs (Aurelie Adam Soule Zoumarou) and the Minister of Economy and Finance (Romuald Wadagni). It fixes the fees and charges for the use of frequency resources. It expressly covers the fixed satellite service "y compris les réseaux non terrestres" and the mobile satellite service including non terrestrial networks. A station is one earth station's transmit and receive frequency pair.

### Management charge (Chapter 2)

Two regimes.

1. Independent networks (Article 4): RG = T x KG per year. KG for fixed or mobile satellite service is 3,000,000 CFA. T scales with the number of stations in the network: 1 station, T = 1; 2 to 5, 1.75; 6 to 10, 3.5; 11 to 25, 6.5; 26 to 75, 10; 76 to 125, 30; 126 or more, 50. The management charge therefore caps at 150,000,000 CFA per year however large the terminal fleet grows.
2. Public networks (Article 5): RG = CG + k x CA per year, where CG is a constant of 10,000,000 CFA under the licence regime (or 50,000 CFA per commune under the authorisation regime), k is 0.005, and CA is the year's turnover. So a public network pays 10,000,000 CFA plus 0.5 percent of turnover.

### Usage charge (Chapter 3, Articles 6 to 9)

Annual usage charge per station: Ru = L x C x O x V x EF x D x Ku, in CFA francs.

- L is the assigned bandwidth in MHz (Article 6), except where a service section fixes it.
- C is the station class (Article 7): 1 for a public network under licence; 0.5 for an independent network; 0.5 for a public network under another authorisation.
- O is the location zone (Article 7), by arrondissement population: Zone 1 (50,000 people or more) 0.70 under licence, 0.6 otherwise; Zone 2 (10,000 to 49,999) 0.50 and 0.2; Zone 3 (under 10,000) 0.15 and 0.1. Service sections can override O.
- V is the band value (Article 8). For satellite services: C band 2; Ku band (11/14 and 12/14 GHz) 1.5; Ka band 0.5; L band 0.8; S band 0.8; others 0.5.
- EF is spectral efficiency; D is a throughput factor; Ku (Article 9) is a reference value in CFA: for fixed and mobile satellite service (hub, earth station, SNG, VSAT), 1,500,000 under licence, 500,000 under an authorisation open to the public, 1,000,000 for an independent network.

Service sections that matter here:

- Section 8.6, fixed satellite, hub and SNG stations: D and EF fixed at 1; L fixed at 1 where the sum of bandwidths is under 1 MHz; charge per station; V by band as above.
- Section 8.7, fixed satellite, VSAT stations: EF fixed at 1; L fixed at 1; charge per station; O fixed at 0.1; D fixed at 1 for broadband links and 0.25 for narrowband links; V by band as above.
- Section 8.8, mobile satellite: EF 1, L 1, O 0.1, D 1 broadband and 0.25 narrowband, charge per station.

### Worked example: one household VSAT terminal, computed 4 December 2026

A Starlink household terminal is a VSAT station in Ku band on a broadband link. Under section 8.7 every parameter is fixed by the order itself, so the annual usage charge per terminal can be computed exactly for each regime:

- Under an authorisation open to the public: Ru = 1 x 0.5 x 0.1 x 1.5 x 1 x 1 x 500,000 = 37,500 CFA per terminal per year.
- As an independent network: Ru = 1 x 0.5 x 0.1 x 1.5 x 1 x 1 x 1,000,000 = 75,000 CFA per terminal per year.
- Under licence: Ru = 1 x 1 x 0.1 x 1.5 x 1 x 1 x 1,500,000 = 225,000 CFA per terminal per year.

These are computations from the archived primary text, not figures printed in it. The management charge above is separate and, for an independent network, capped by station band rather than charged per terminal beyond 126 stations.

### Closing articles (Chapters 4 to 7)

- Article 10: application study fees and special service fees are set by decision of the ARCEP Benin regulatory council, not in this order, and are paid to ARCEP under article 139 of the digital code.
- Article 11: the management charge is invoiced by and paid to ARCEP. Article 12: the usage charge is due to the State, paid to the Public Treasury, and transferred in full to a national budget account.
- Article 13: exemptions from usage charges for public administrations' own non profit use, ASECNA and the civil aviation agency, and the Port Autonome de Cotonou, each for their own needs. Article 14: diplomatic and consular missions pay study and management fees but are exempt from usage charges for their own communications. Article 15: emergency, distress and safety of life frequencies are exempt.
- Article 16: fees due before this order and not yet settled are recalculated on this order's parameters. Article 17: ARCEP applies the order, which repeals all contrary earlier provisions.

## The CFA 3,125 per user per month figure: an arithmetically exact candidate origin, not proven

November 2023 launch reporting (Ecofin Agency, carried in Loops I1 and K1) says each Benin Starlink user pays a separate ARCEP spectrum fee of CFA 3,125 a month on top of the CFA 30,000 plan. No primary Benin text read before tonight contains that figure: decision 2024-108 names fee types only, and the 2025 fee order contains no per user monthly line.

Tonight's computation supplies a candidate origin. 37,500 CFA per year divided by 12 is exactly 3,125 CFA per month, and 37,500 CFA per year is exactly the usage charge the fee formula produces for one VSAT terminal under an authorisation open to the public (worked example above). The match is exact, and no other regime combination in the order produces 3,125 (independent gives 6,250 a month; licence gives 18,750 a month).

Status, stated plainly: consistent and arithmetically exact, not proven. The 2023 reporting predates the 2025 order, so the same parameters would have had to hold in the earlier fee order, which is still unpulled; and Starlink's own Benin licence or declaration terms, the other named home for the figure, are not public. Two consequences hold regardless. First, the figure should be described, if used at all, as a per terminal state usage charge expressed monthly, not as a Starlink charge and not as a verified current Benin price. Second, because Article 17 of the 2025 order repeals contrary earlier provisions, any per user fee that lived only in a pre 2025 fee order is dead law since 30 July 2025 unless it also lives in Starlink's own terms. Named remaining hunt: the pre 2025 Benin frequency fee order.

## Equipment approval (agrément): the layer decision 2024-108 does not contain

Decision 2024-108 has no terminal approval clause (Loop L3). The approval regime sits in separate texts, pulled 4 December 2026:

- Law 2017-20 of 20 April 2018 (code du numérique), articles 212 to 219, organises the approval regime. Article 212: terminal equipment intended to connect to an electronic communications network must be approved by the regulator. Article 213: no radio device for transmitting, receiving, or both may be manufactured, imported or sold for use in Benin without approval; an approved device may not be modified without the regulator's agreement. Breach is punishable under article 262 by a fine of 5,000,000 to 10,000,000 CFA (ARCEP Benin communiqué of October 2021, carried by CIO Mag).
- Decret N° 2016-445 of 27 July 2016 sets the approval and homologation conditions for terminal equipment and radio installations (arcep.bj, full text): approval is by type and by model (article 4), sanctioned by a certificate from ARCEP (article 5), on a file lodged by any manufacturer, importer or seller (article 7).
- Decision 2021-360/ARCEP BENIN fixes the procedure and conditions for approval of equipment and of national and international laboratories (named on ARCEP Benin's homologation page, arcep.bj).
- The national public services portal (service-public.bj, service PS00290) gives the equipment approval application file fee as 50,000 CFA, with online filing and the file contents listed (trade register copy, full technical documentation, declaration and certificate of conformity where available, test reports on electromagnetic compatibility, telecommunications aspects, electrical safety and health).
- A compliance firm's summary (Eleos Compliance, secondary, undated page read 4 December 2026) states the certificate is valid 5 years, renewable by the same procedure. Flagged secondary; the 5 year validity is not yet read in a primary text.

Practical reading for the Benin reference case: before a single kit can lawfully be sold, the terminal model needs an ARCEP approval certificate, applied for by the manufacturer, an importer or a seller, at a 50,000 CFA file fee per application on the portal's figure. That is a small, priced, published step, the opposite shape from Guinea's homologation classification fight (Loop F1: a 200,000 GNF file fee, with the classification question worth about 3,000,000 GNF per kit).

## What the completed Benin file now supports

- The state take on a Benin household terminal is computable from primary texts: a per terminal usage charge under a published formula (37,500 CFA a year on the authorisation open to the public reading), plus a management charge that is either capped by station band (independent networks, cap 150,000,000 CFA a year) or a constant plus 0.5 percent of turnover (public networks).
- At the ARCEP count of 3,063 subscribers (30 September 2026, Loop J4), the authorisation reading would put the fleet's annual usage charges at about 114,900,000 CFA (3,063 x 37,500), a computation, labelled as such.
- Benin's design remains: declaration regime for providers (decision 2024-108), the satellite network operator wholesale only by law (article 9), end users subscribing through authorised providers (article 10), terminal approval by type and model under separate texts, and fees under a published formula order.
