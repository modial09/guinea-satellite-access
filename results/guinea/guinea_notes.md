# Guinea readiness ranking: notes

## What this ranking is, and what it is not

Guinea has no Starlink licence and no Guinea price. Nobody can honestly forecast sales in Guinea today, and this ranking does not try. It ranks the 34 prefectures of Guinea by how ready each place looks for a shared satellite access point, using only measured data that exists today. Its one job is to say where ground checks should go first: site visits, interviews with local resellers and officials, and checks on power and payment options. Read every rank below as a place in a queue for ground checks, never as a sales forecast.

All inputs are Guinea data: the Ookla speed test tiles for the third quarter of 2026 and the Meta and CIESIN 2020 population grid, joined by prefecture in data/processed/guinea_demand_surface_by_prefecture.csv. Guinea-Bissau is a different country. No Guinea-Bissau number is used anywhere in this ranking, and none of its figures should ever be presented as Guinea figures.

## The four components, in plain words

Each component is standardised to a scale from 0 to 1, where 1 is the strongest value among the 34 prefectures. The score is a weighted average of the four components.

1. Market size. The population of the prefecture. More people means more possible customers within reach of one access point. Population runs from about 108 thousand to about 1.98 million, so the logarithm of population is standardised rather than raw population. That stops the one very large city, Conakry, from flattening every other prefecture to near zero. The order inside this component is the same either way; only the spacing changes.
2. Existing connectivity presence. The share of the prefecture population living in tiles with measured speed test activity. A high share means people there already use connected devices, so a new access service lands on habits that already exist.
3. Unmet need. A push factor with two parts, averaged. The first part rewards low measured activity per person (few speed tests per 1,000 people). The second part rewards low average measured download speed. The logic is that people who are poorly served today have a reason to switch. The honest warning is that this component is ambiguous: low activity can also mean low income and few devices, which point the other way. That is why one weight variant removes this component entirely, and why the stability results below matter.
4. Current fixed activity. Fixed network speed tests per 1,000 people. This is a sign that some households or businesses in the place already pay for a fixed connection, which is the closest measured cousin of paying for a shared satellite access point.

Six prefectures have no measured speed tests at all: Koubia, Koundara, Lelouma, Lola, Mali and Tougue. For them the speed part of unmet need does not exist, so their unmet need score uses the activity part alone. That is flagged in guinea_ranking.csv in the column speed_data_missing. Their low ranks rest on thin evidence and say only that nothing is measured there, not that nobody there would pay.

## The top places under equal weights, and why

1. Conakry, score 0.823. First by a wide margin; the next score is 0.493. Conakry holds about 1.98 million people, 67.8 percent of them live in tiles with measured activity (the highest share in the country), and it has the second highest fixed activity per person. It is first under every one of the seven weight variants.
2. Siguiri, score 0.493. The second largest population, about 1.02 million people, a high unmet need score of 0.849, and modest presence. It sits between rank 2 and rank 4 across all variants, so its place near the top does not depend on the weights.
3. Faranah, score 0.448. Mid sized population, a presence share of about 18.0 percent (third highest in the country, behind Conakry and Coyah), and solid fixed activity. Its rank across variants runs from 3 to 8.
4. Coyah, score 0.441. Close to Conakry, with the second highest presence share in the country at about 18.2 percent and a high unmet need score. It reaches the top 5 in six of the seven variants.
5. Kankan, score 0.440. A large population of about 614 thousand and a very high unmet need score of 0.912, held back by low fixed activity. Its rank across variants runs from 3 to 10.

Dubreka (rank 6) and Nzerekore (rank 7) score 0.437 and 0.435, almost level with ranks 3 to 5. Places 2 to 10 all score between 0.40 and 0.49, so the order among them is soft and should not be quoted as precise.

One warning case: Gaoual ranks 8 under equal weights but swings from rank 2 to rank 24 across variants. The reason is visible in its data. It has the highest fixed activity per person in the country (3.36 fixed tests per 1,000 people) on a small population of about 229 thousand, and the highest total tests per person, which pushes its unmet need score down. Variants that reward fixed activity lift it; variants that reward population or unmet need drop it. Treat Gaoual as a place to check on the ground, not as a settled rank.

## Stability verdict

Seven weight variants were run: equal weights; one heavy variant for each component (population heavy, presence heavy, unmet need heavy, fixed activity heavy); population plus presence only; and unmet need excluded entirely. Full scores and ranks for every variant are in guinea_ranking_variants.csv.

The verdict, stated plainly: the top of the ranking is stable, the middle is not.

- Conakry is rank 1 under all seven variants. Siguiri is in the top 5 under all seven. Those two findings survive any reasonable weighting.
- The rank correlation of each variant against the equal weight ranking (Spearman rho, where 1 means identical order and 0 means no relationship) runs from 0.87 to 0.99. The weakest match is the population plus presence only variant at 0.87, then unmet need excluded at 0.90 and unmet need heavy at 0.91. The ambiguous unmet need component is, as warned, the one that moves the ranking most.
- Top 5 overlap with the equal weight top 5 is 3 to 4 places out of 5 in every variant. Top 10 overlap is 8 to 10 places out of 10. Eight different prefectures reach the top 5 under at least one variant, and 14 reach the top 10.
- The average rank of a prefecture moves by about 0.7 to 3.7 places depending on the variant, and the largest single move is 16 places (under unmet need heavy).

So the honest claim is narrow: Conakry first and Siguiri near the top are findings. A shortlist of about ten places for ground checks is a finding. The exact order of places 3 to 10 is not a finding, and no single rank below the top two should be quoted on its own. Every prefecture row in guinea_ranking.csv carries its best and worst rank across variants so the uncertainty travels with the number.

## Able households: scenario counts, not measurements

Households are population divided by an average household size of about 6 people. That household size is an estimate flagged in the scope document, not a measurement. The able share, meaning the share of households that could plausibly pay for shared access, is not measured at prefecture level for Guinea. Three scenario assumptions are therefore carried through the output and labelled as scenarios: 2 percent, 4 percent and 7 percent of households. They are placeholders pending the funnel model run for Guinea, and they must never be quoted as measurements.

Across all 34 prefectures (grid population about 13.12 million, about 2.19 million households), the three scenarios give about 43,733 able households at 2 percent, about 87,460 at 4 percent, and about 153,062 at 7 percent. For Conakry alone the figures are 6,586, 13,172 and 23,052. Per prefecture figures are in guinea_ranking.csv.

National context from the scope document, section 7, explains why the scenarios are kept low: electricity access is 53.8 percent (2024), account ownership is 36.0 percent of adults (Global Findex 2024), mobile money account ownership is 25.8 percent, and internet use is 33.3 percent (2024). These are national figures. No prefecture level values exist, so they are context only and are not used as ranking inputs.

## Machine learning decision: dropped, and why

Decision: no machine learning is used in this ranking. The simple weighted score stands on its own. This section is the documented dead end the method requires.

The rule for this project is that machine learning is used only if it beats the simple score under honest validation, and is dropped if it cannot. Honest validation needs a real outcome to check predictions against. That outcome does not exist, for two reasons.

First, Guinea itself has no adoption outcome. There has been no licensed launch in Guinea, so there is no observed take up in any prefecture that a model could be trained on or tested against. Any model fitted to Guinea inputs alone would be fitting its own assumptions.

Second, the one candidate outcome, the precommitted Guinea-Bissau out of sample test in docs/PRECOMMITMENT.md, cannot carry a validation. That test compares a model ranking of Guinea-Bissau sectors against how their share of national speed test activity moved after the Guinea-Bissau launch in June 2025. The precommitment fixed a sufficiency rule in advance: a sector counts only if it records at least 30 pooled tests in the pre window (the second quarter of 2024 to the first quarter of 2025) and at least 30 in the post window (the third quarter of 2025 to the second quarter of 2026), and the test is underpowered if fewer than 20 of the 39 sectors qualify. For this build that count was recomputed from the raw Ookla extracts in data/raw/ookla and the sector boundaries in data/raw/boundaries/GNB_ADM2.geojson. Exactly 2 of the 39 sectors qualify: the Bissau Autonomous Sector (2,875 pre window tests and 3,308 post window tests) and Setor de Safim (351 and 488). Two sectors cannot validate a ranking method; any correlation computed on two points is meaningless, and the precommitment itself declares this outcome underpowered. The precommitment also names a fallback test on Sierra Leone, but no Sierra Leone data exists in this repository, so that fallback cannot be run honestly from the data available here.

Conclusion: with no Guinea outcome and an underpowered Guinea-Bissau test, there is no honest way to show that a fitted model beats the simple score. Machine learning is therefore dropped for this ranking, and the drop is final for this deliverable unless a real outcome dataset arrives. If a future launch produces measured take up by area, this decision should be revisited and the simple score should be the benchmark any model has to beat.

## Other limits a reader should know

- Speed test data describes people who choose to run speed tests. They are not a random sample of the population, and places with more devices and more income produce more tests. Presence and fixed activity inherit that bias.
- Some average speeds rest on very few tests. Pita records 4 tests in total and Kissidougou 3, so their speed values should not be quoted.
- Population is the 2020 grid estimate. Prefectures have grown since, at different rates that this data does not capture.
- The ranking says nothing about price, because there is no Guinea price, and nothing about permission to operate, because there is no Guinea licence. Both would change any real launch order.

## Files

- guinea_ranking.csv: one row per prefecture with raw inputs, the four components, the equal weight score and rank, the best and worst rank across the seven variants, and able households under the three scenarios.
- guinea_ranking_variants.csv: one row per prefecture per weight variant, with the weights, score, rank, and the stability of that variant against the equal weight ranking.
- src/models/guinea_ranking.py: the code that builds both files, with every definition written out in its header.
