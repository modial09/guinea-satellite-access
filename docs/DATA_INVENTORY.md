# Data inventory: what is actually in this repository, and where the gaps are

Compiled on 25 November 2026 from the files as pulled. The machine readable version of the Ookla table is data/processed/ookla_coverage_table.csv.

## Ookla tiles: 44 country extracts, 69,868 tests

Every quarter from the first quarter of 2024 to the third quarter of 2026, for fixed and mobile networks, for Guinea and for Guinea-Bissau. Tests per quarter (tiles in brackets):

| Quarter | Guinea fixed | Guinea mobile | Guinea-Bissau fixed | Guinea-Bissau mobile |
|---|---|---|---|---|
| 2024 Q1 | 1,043 (197) | 559 (182) | 583 (37) | 366 (54) |
| 2024 Q2 | 2,044 (213) | 838 (176) | 292 (30) | 140 (47) |
| 2024 Q3 | 2,057 (236) | 481 (168) | 568 (52) | 345 (57) |
| 2024 Q4 | 1,882 (231) | 1,405 (306) | 303 (40) | 265 (76) |
| 2025 Q1 | 1,827 (215) | 766 (233) | 777 (65) | 630 (96) |
| 2025 Q2 | 2,792 (262) | 733 (232) | 491 (85) | 370 (81) |
| 2025 Q3 | 5,065 (372) | 709 (256) | 721 (92) | 211 (54) |
| 2025 Q4 | 7,331 (463) | 1,110 (299) | 486 (85) | 397 (84) |
| 2026 Q1 | 8,545 (591) | 769 (323) | 700 (100) | 361 (78) |
| 2026 Q2 | 6,670 (584) | 680 (260) | 1,392 (131) | 221 (68) |
| 2026 Q3 | 10,322 (759) | 1,090 (365) | 1,294 (139) | 237 (78) |

Totals across the eleven quarters: Guinea 58,718 tests in 6,923 tile quarter records; Guinea-Bissau 11,150 tests in 1,629 tile quarter records.

What this table says, plainly. Coverage exists for every quarter the project needs, and Guinea's fixed coverage is growing fast (from 197 tiles in early 2024 to 759 in the third quarter of 2026). Guinea-Bissau's coverage is thin in every quarter and was flat through the launch year: 85 fixed tiles and about 490 tests in both the launch quarter and the quarter after. It grows only in 2026. Any test run on this data works with small numbers and must say so; the precommitment's pooling, thresholds and fallback exist for exactly this reason.

## Population grids: both countries, 2020 estimates

Guinea: 2,638,939 grid points in the downloaded file, of which the points inside Guinea's prefectures sum to 13,119,633 people, matching the country's 2020 population of about 13.1 million. Guinea-Bissau: 378,872 grid points. The grids describe 2020 and are no longer updated by their publisher; the design's cross check against WorldPop has not been pulled yet and is an open task below.

## Findex: Guinea covered, Guinea-Bissau absent

The file holds every published value for account ownership, mobile money accounts and mobile phone ownership for both countries. Guinea has values in five survey rounds including 2024 (36.0, 25.8 and 82.2 percent). Guinea-Bissau has no Findex records in any round. Ability to pay features for the backtest country must come from a substitute source that covers both countries; choosing it, inside the data freeze, is an open task below.

## Boundaries

Guinea 34 second level units (33 prefectures and Conakry), Guinea-Bissau 39 sectors, from geoBoundaries gbOpen. The Guinea file represents 2020; the Guinea-Bissau file represents 2017.

## The first demand surface (data/processed/)

Built by src/build_guinea_demand_surface.py from the third quarter of 2026, the latest quarter pulled. Headlines:

- 901 tiles carry measured activity in the quarter (11,333 tests after prefecture assignment), and 823 of those tiles hold grid population.
- Conakry dominates the measured country: 340 active tiles, 6,450 tests, and about 68 percent of its grid population living in tiles with measured activity.
- Six prefectures record no measured activity at all in the quarter: Koubia, Koundara, Lelouma, Lola, Mali and Tougue. Together they hold about 1.13 million people on the grid. A demand surface that shows where measurement is absent is as much a finding as one that shows where it is present, and these six are the first places the design's field questions should go.
- The median prefecture records 0.36 tests per thousand people in the quarter. Gaoual records the highest rate among larger prefectures (3.45 per thousand, almost all fixed, at a test weighted mean of about 48 megabits per second), an anomaly the model work will investigate rather than assume away.
- Some small prefecture speeds rest on very few tests (Telimele's mean rests on 182 tests). The surface reports counts beside every mean so thin numbers cannot pose as strong ones.

## Honest gaps and open tasks

1. WorldPop cross check of the population grids: not yet pulled.
2. A substitute ability to pay source covering Guinea-Bissau: not yet chosen.
3. Guinea-Bissau sector level sufficiency for the backtest (how many of the 39 sectors clear the precommitment's threshold of 30 pooled tests in each window): computable from the files now in the repository, and it belongs to the model week, because computing it is part of running the test setup, not part of this inventory. The national totals above suggest the count will be tight, and the Sierra Leone fallback is a live possibility, not a formality.
4. Tiles are assigned to countries and prefectures by their centres. Tiles on borders or on the coast can be misassigned; 79 of the quarter's tests fell in tiles whose centres sit outside every prefecture and were excluded from the surface.
5. The Ookla files record chosen tests, not a sample. Nothing in this inventory turns them into one.
